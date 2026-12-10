from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload

from .. import models, schemas
from ..database import get_db

router = APIRouter(prefix="/api", tags=["orders"])


def _now() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _recompute_totals(order: models.Order) -> None:
    total = sum(it.amount for it in order.items)
    order.total_amount = total
    order.final_amount = max(total - (order.discount_amount or 0), 0)


def _load_order(db: Session, order_id: int) -> models.Order:
    order = (
        db.query(models.Order)
        .options(joinedload(models.Order.items))
        .filter(models.Order.id == order_id)
        .first()
    )
    if not order:
        raise HTTPException(404, "주문을 찾을 수 없습니다.")
    return order


def _apply_items(order: models.Order, items: list[schemas.OrderItemIn]) -> None:
    order.items.clear()
    for it in items:
        amount = it.unit_price * it.quantity
        order.items.append(
            models.OrderItem(
                menu_id=it.menu_id,
                menu_name=it.menu_name,
                unit_price=it.unit_price,
                quantity=it.quantity,
                amount=amount,
                memo=it.memo,
            )
        )


@router.get("/orders/{order_id}", response_model=schemas.OrderOut)
def get_order(order_id: int, db: Session = Depends(get_db)):
    """진행 중인 주문만 돌려준다.

    결제가 끝났거나 취소된 주문은 매출 기록이므로 여기서 내주지 않는다.
    주문 번호를 1부터 차례로 넣어 지난 매출을 훑어보는 일을 막는다.
    지난 주문은 관리자 매출 조회에서 본다.
    """
    order = _load_order(db, order_id)
    if order.status not in ("OPEN", "WAIT_PAY"):
        raise HTTPException(404, "주문을 찾을 수 없습니다.")
    return order


@router.get("/tables/{table_id}/active-order", response_model=schemas.OrderOut | None)
def get_active_order(table_id: int, db: Session = Depends(get_db)):
    """테이블의 진행 중(OPEN/WAIT_PAY) 주문을 반환. 없으면 null."""
    order = (
        db.query(models.Order)
        .options(joinedload(models.Order.items))
        .filter(
            models.Order.table_id == table_id,
            models.Order.status.in_(["OPEN", "WAIT_PAY"]),
        )
        .order_by(models.Order.id.desc())
        .first()
    )
    return order


@router.post("/orders", response_model=schemas.OrderOut)
def create_order(payload: schemas.OrderCreate, db: Session = Depends(get_db)):
    table = db.get(models.StoreTable, payload.table_id)
    if not table or not table.is_active:
        raise HTTPException(404, "테이블을 찾을 수 없습니다.")

    # 이미 진행 중 주문이 있으면 거기에 합치도록 안내 (중복 OPEN 방지)
    existing = (
        db.query(models.Order)
        .filter(
            models.Order.table_id == payload.table_id,
            models.Order.status.in_(["OPEN", "WAIT_PAY"]),
        )
        .first()
    )
    if existing:
        raise HTTPException(
            400, "이미 진행 중인 주문이 있습니다. 기존 주문을 수정해주세요."
        )

    order = models.Order(
        table_id=payload.table_id,
        status="OPEN",
        guest_count=payload.guest_count,
        memo=payload.memo,
        opened_at=_now(),
    )
    _apply_items(order, payload.items)
    _recompute_totals(order)
    db.add(order)
    db.commit()
    db.refresh(order)
    return order


@router.put("/orders/{order_id}", response_model=schemas.OrderOut)
def update_order(
    order_id: int, payload: schemas.OrderUpdate, db: Session = Depends(get_db)
):
    order = _load_order(db, order_id)
    if order.status in ("PAID", "CANCELED"):
        raise HTTPException(400, "이미 마감된 주문은 수정할 수 없습니다.")

    if payload.guest_count is not None:
        order.guest_count = payload.guest_count
    if payload.memo is not None:
        order.memo = payload.memo
    if payload.status is not None:
        if payload.status not in ("OPEN", "WAIT_PAY"):
            raise HTTPException(400, "허용되지 않는 상태입니다.")
        order.status = payload.status
    if payload.items is not None:
        _apply_items(order, payload.items)

    _recompute_totals(order)
    order.updated_at = _now()
    db.commit()
    db.refresh(order)
    return order


@router.post("/orders/{order_id}/pay", response_model=schemas.OrderOut)
def pay_order(
    order_id: int, payload: schemas.PayRequest, db: Session = Depends(get_db)
):
    """결제 완료 처리 (PRD 12.3)."""
    if payload.payment_method not in ("CASH", "CARD", "TRANSFER", "SERVICE"):
        raise HTTPException(400, "결제 수단이 올바르지 않습니다.")

    order = _load_order(db, order_id)
    if order.status == "PAID":
        raise HTTPException(400, "이미 결제 완료된 주문입니다.")
    if order.status == "CANCELED":
        raise HTTPException(400, "취소된 주문은 결제할 수 없습니다.")
    if not order.items:
        raise HTTPException(400, "주문 항목이 없습니다.")

    discount = payload.discount_amount or 0
    if discount > sum(it.amount for it in order.items):
        raise HTTPException(400, "할인 금액이 주문 금액보다 큽니다.")
    order.discount_amount = discount
    _recompute_totals(order)

    # 받은 금액은 화면이 보낸 값을 믿지 않고 서버가 계산한 최종 금액으로 기록한다.
    # 보낸 값이 다르면 화면과 서버가 어긋난 것이므로 결제를 멈춘다.
    amount = order.final_amount
    if payload.payment_amount is not None and payload.payment_amount != amount:
        raise HTTPException(
            400, "결제 금액이 주문 금액과 다릅니다. 화면을 새로 고친 뒤 다시 시도해 주세요."
        )

    order.status = "PAID"
    order.paid_at = _now()
    db.add(
        models.Payment(
            order_id=order.id,
            payment_method=payload.payment_method,
            payment_amount=amount,
        )
    )
    db.commit()
    db.refresh(order)
    return order


@router.post("/orders/{order_id}/cancel", response_model=schemas.OrderOut)
def cancel_order(order_id: int, db: Session = Depends(get_db)):
    order = _load_order(db, order_id)
    if order.status == "PAID":
        raise HTTPException(400, "결제 완료된 주문은 취소할 수 없습니다.")
    order.status = "CANCELED"
    order.canceled_at = _now()
    db.commit()
    db.refresh(order)
    return order
