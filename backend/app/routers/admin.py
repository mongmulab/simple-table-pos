from __future__ import annotations

from datetime import date, datetime

from fastapi import APIRouter, Body, Depends, HTTPException, Request
from sqlalchemy.orm import Session, joinedload

from .. import backup as backup_mod
from .. import auth, models, schemas
from ..auth import issue_token, require_admin, revoke_token, verify_password
from ..database import get_db

router = APIRouter(prefix="/api/admin", tags=["admin"])


@router.get("/status")
def admin_status(request: Request):
    """관리자 비밀번호를 정했는지, 지금 이 요청이 프로그램을 띄운 PC 에서 왔는지."""
    return {
        "password_set": auth.is_password_set(),
        "is_local": auth.is_local_request(request),
    }


@router.post("/setup")
def admin_setup(payload: schemas.AdminSetup, request: Request):
    """관리자 비밀번호를 처음 정한다.

    비밀번호가 아직 없을 때만, 그리고 프로그램을 띄운 PC 에서만 된다.
    같은 와이파이의 다른 기기가 먼저 비밀번호를 정해 버리는 일을 막는다.
    """
    if auth.is_password_set():
        raise HTTPException(400, "관리자 비밀번호가 이미 정해져 있습니다.")
    if not auth.is_local_request(request):
        raise HTTPException(
            403, "관리자 비밀번호는 프로그램을 실행한 PC 에서만 처음 정할 수 있습니다."
        )
    auth.set_password(payload.password)
    return {"token": issue_token()}


@router.post("/login")
def admin_login(payload: schemas.AdminLogin, request: Request):
    if not auth.is_password_set():
        raise HTTPException(
            409, "관리자 비밀번호가 아직 없습니다. 프로그램을 실행한 PC 에서 먼저 정해 주세요."
        )
    key = auth.client_key(request)
    auth.check_not_locked(key)
    if not verify_password(payload.password):
        auth.record_failure(key)
        raise HTTPException(401, "비밀번호가 올바르지 않습니다.")
    auth.record_success(key)
    token = issue_token()
    return {"token": token}


@router.post("/logout")
def admin_logout(token: str = Depends(require_admin)):
    revoke_token(token)
    return {"ok": True}


# ---------- 영업 마감 (PRD 19) ----------
@router.get("/closing/preview")
def closing_preview(db: Session = Depends(get_db), _: str = Depends(require_admin)):
    """미결제 테이블 확인 + 당일 매출 미리보기."""
    today = date.today().strftime("%Y-%m-%d")

    unpaid = (
        db.query(models.Order)
        .options(joinedload(models.Order.table))
        .filter(models.Order.status.in_(["OPEN", "WAIT_PAY"]))
        .all()
    )
    unpaid_list = [
        {
            "table_name": o.table.table_name if o.table else f"#{o.table_id}",
            "order_id": o.id,
            "amount": o.total_amount,
        }
        for o in unpaid
    ]

    paid = (
        db.query(models.Order)
        .options(joinedload(models.Order.payments))
        .filter(
            models.Order.status == "PAID",
            models.Order.paid_at >= f"{today} 00:00:00",
            models.Order.paid_at <= f"{today} 23:59:59",
        )
        .all()
    )
    cash = card = transfer = service = 0
    for o in paid:
        for p in o.payments:
            if p.payment_method == "CASH":
                cash += p.payment_amount
            elif p.payment_method == "CARD":
                card += p.payment_amount
            elif p.payment_method == "TRANSFER":
                transfer += p.payment_amount
            elif p.payment_method == "SERVICE":
                service += p.payment_amount

    return {
        "closing_date": today,
        "unpaid_tables": unpaid_list,
        "has_unpaid": len(unpaid_list) > 0,
        "total_sales": sum(o.final_amount for o in paid),
        "order_count": len(paid),
        "cash_sales": cash,
        "card_sales": card,
        "transfer_sales": transfer,
        "service_sales": service,
    }


@router.post("/closing")
def do_closing(
    memo: str = Body("", embed=True),
    db: Session = Depends(get_db),
    _: str = Depends(require_admin),
):
    """당일 매출 확정 + DB 백업 (PRD 19.2)."""
    today = date.today().strftime("%Y-%m-%d")

    paid = (
        db.query(models.Order)
        .options(joinedload(models.Order.payments))
        .filter(
            models.Order.status == "PAID",
            models.Order.paid_at >= f"{today} 00:00:00",
            models.Order.paid_at <= f"{today} 23:59:59",
        )
        .all()
    )
    cash = card = transfer = 0
    for o in paid:
        for p in o.payments:
            if p.payment_method == "CASH":
                cash += p.payment_amount
            elif p.payment_method == "CARD":
                card += p.payment_amount
            elif p.payment_method == "TRANSFER":
                transfer += p.payment_amount

    total = sum(o.final_amount for o in paid)

    existing = (
        db.query(models.DailyClosing)
        .filter(models.DailyClosing.closing_date == today)
        .first()
    )
    if existing:
        closing = existing
    else:
        closing = models.DailyClosing(closing_date=today)
        db.add(closing)

    closing.total_sales = total
    closing.cash_sales = cash
    closing.card_sales = card
    closing.transfer_sales = transfer
    closing.order_count = len(paid)
    closing.closed_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    closing.memo = memo
    db.commit()

    backup_path = backup_mod.create_backup(prefix="pos_closing")
    extra = backup_mod.copy_to_extra_folder(backup_path)

    return {
        "ok": True,
        "closing_date": today,
        "total_sales": total,
        "order_count": len(paid),
        "backup_file": backup_path.name,
        "extra_backup": extra,
    }


# ---------- 백업 / 복원 (PRD 20) ----------
@router.get("/backups")
def get_backups(_: str = Depends(require_admin)):
    return backup_mod.list_backups()


@router.post("/backups")
def make_backup(_: str = Depends(require_admin)):
    path = backup_mod.create_backup(prefix="pos_manual")
    return {
        "ok": True,
        "filename": path.name,
        "extra_backup": backup_mod.copy_to_extra_folder(path),
    }


@router.post("/backups/restore")
def restore(
    filename: str = Body(..., embed=True),
    force: bool = Body(False, embed=True),
    db: Session = Depends(get_db),
    _: str = Depends(require_admin),
):
    # 결제하지 않은 주문이 있으면 복원으로 그 주문이 사라진다. 알고 누른 경우(force)만 진행한다.
    unpaid = (
        db.query(models.Order)
        .filter(models.Order.status.in_(("OPEN", "WAIT_PAY")))
        .count()
    )
    db.close()
    if unpaid and not force:
        raise HTTPException(
            409,
            f"결제하지 않은 주문이 {unpaid}건 있습니다. 복원하면 이 주문이 사라집니다. "
            "결제나 취소를 마친 뒤 복원해 주세요.",
        )
    try:
        backup_mod.restore_backup(filename)
    except FileNotFoundError as e:
        raise HTTPException(404, str(e))
    except ValueError as e:
        raise HTTPException(400, str(e))
    except backup_mod.RestoreError as e:
        raise HTTPException(409, str(e))
    return {"ok": True, "message": "복원이 완료되었습니다."}
