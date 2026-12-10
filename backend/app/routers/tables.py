from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload

from datetime import date

from .. import models, sales_query, schemas
from ..auth import require_admin
from ..config import load_settings
from ..database import get_db

router = APIRouter(prefix="/api", tags=["tables"])


def _open_order_for_table(db: Session, table_id: int) -> models.Order | None:
    return (
        db.query(models.Order)
        .options(joinedload(models.Order.items))
        .filter(
            models.Order.table_id == table_id,
            models.Order.status.in_(["OPEN", "WAIT_PAY"]),
        )
        .order_by(models.Order.id.desc())
        .first()
    )


@router.get("/tables", response_model=list[schemas.TableOut])
def list_tables(include_inactive: bool = False, db: Session = Depends(get_db)):
    q = db.query(models.StoreTable)
    if not include_inactive:
        q = q.filter(models.StoreTable.is_active == 1)
    return q.order_by(models.StoreTable.sort_order, models.StoreTable.id).all()


@router.get("/today-sales")
def today_sales(db: Session = Depends(get_db)):
    """상단 줄과 현황판에 보여 주는 오늘 매출 합계 (결제 완료 기준).

    날짜는 서버 PC 의 오늘이다. 화면 쪽에서 날짜를 계산해 보내지 않는다.
    환경 설정에서 끄면 금액을 내보내지 않는다.
    """
    if not load_settings().get("show_today_sales", True):
        return {"visible": False, "total_sales": None}
    today = date.today().strftime("%Y-%m-%d")
    orders = sales_query.base_order_query(db, today, today).all()
    return {"visible": True, "total_sales": sum(o.final_amount for o in orders)}


@router.get("/tables/status")
def tables_status(db: Session = Depends(get_db)):
    """테이블 현황 조회 (PRD 22.1). 각 테이블의 현재 주문 상태/금액/경과시간 등."""
    settings = load_settings()
    threshold = int(settings.get("high_amount_threshold", 50000))

    tables = (
        db.query(models.StoreTable)
        .filter(models.StoreTable.is_active == 1)
        .order_by(models.StoreTable.sort_order, models.StoreTable.id)
        .all()
    )

    result = []
    for t in tables:
        order = _open_order_for_table(db, t.id)
        info = {
            "table_id": t.id,
            "table_name": t.table_name,
            "capacity": t.capacity,
            "status": "EMPTY",
            "order_id": None,
            "total_amount": 0,
            "guest_count": 0,
            "opened_at": None,
            "item_summary": "",
            "is_high": False,
        }
        if order:
            info.update(
                {
                    "status": order.status,  # OPEN / WAIT_PAY
                    "order_id": order.id,
                    "total_amount": order.total_amount,
                    "guest_count": order.guest_count,
                    "opened_at": order.opened_at,
                    "item_summary": ", ".join(
                        f"{it.menu_name} x{it.quantity}" for it in order.items
                    ),
                    "is_high": order.total_amount >= threshold,
                }
            )
        result.append(info)
    return result


@router.post("/admin/tables", response_model=schemas.TableOut)
def create_table(
    payload: schemas.TableCreate,
    db: Session = Depends(get_db),
    _: str = Depends(require_admin),
):
    table = models.StoreTable(**payload.model_dump())
    db.add(table)
    db.flush()
    # 기본 배치 자동 부여 (격자 다음 위치)
    count = db.query(models.TableLayout).count()
    cols = 4
    layout = models.TableLayout(
        table_id=table.id,
        x=40 + (count % cols) * 180,
        y=40 + (count // cols) * 130,
    )
    db.add(layout)
    db.commit()
    db.refresh(table)
    return table


@router.put("/admin/tables/{table_id}", response_model=schemas.TableOut)
def update_table(
    table_id: int,
    payload: schemas.TableUpdate,
    db: Session = Depends(get_db),
    _: str = Depends(require_admin),
):
    table = db.get(models.StoreTable, table_id)
    if not table:
        raise HTTPException(404, "테이블을 찾을 수 없습니다.")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(table, k, v)
    db.commit()
    db.refresh(table)
    return table


@router.delete("/admin/tables/{table_id}")
def delete_table(
    table_id: int,
    db: Session = Depends(get_db),
    _: str = Depends(require_admin),
):
    """주문 이력이 있으면 비활성화(is_active=0) (PRD 15.2)."""
    table = db.get(models.StoreTable, table_id)
    if not table:
        raise HTTPException(404, "테이블을 찾을 수 없습니다.")
    open_order = _open_order_for_table(db, table_id)
    if open_order:
        raise HTTPException(400, "진행 중인 주문이 있어 삭제할 수 없습니다.")
    has_history = (
        db.query(models.Order).filter(models.Order.table_id == table_id).count()
    )
    if has_history:
        table.is_active = 0
        db.commit()
        return {"ok": True, "soft_deleted": True}
    if table.layout:
        db.delete(table.layout)
    db.delete(table)
    db.commit()
    return {"ok": True, "soft_deleted": False}
