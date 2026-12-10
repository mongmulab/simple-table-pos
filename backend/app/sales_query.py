"""매출 조회 공통 로직 (PRD 16~18장). 매출 기준 = 결제 완료(paid_at)."""
from __future__ import annotations

from typing import Optional

from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

from . import models

METHOD_LABELS = {
    "CASH": "현금",
    "CARD": "카드",
    "TRANSFER": "계좌이체",
    "SERVICE": "서비스",
}

STATUS_LABELS = {
    "PAID": "결제완료",
    "CANCELED": "취소",
    "OPEN": "주문중",
    "WAIT_PAY": "계산대기",
}


def _date_filter(query, start_date: Optional[str], end_date: Optional[str]):
    """paid_at(또는 canceled_at) 기준 [start 00:00, end 23:59] 범위 필터."""
    if start_date:
        query = query.filter(
            func.coalesce(models.Order.paid_at, models.Order.canceled_at)
            >= f"{start_date} 00:00:00"
        )
    if end_date:
        query = query.filter(
            func.coalesce(models.Order.paid_at, models.Order.canceled_at)
            <= f"{end_date} 23:59:59"
        )
    return query


def base_order_query(
    db: Session,
    start_date: Optional[str],
    end_date: Optional[str],
    payment_method: Optional[str] = None,
    table_id: Optional[int] = None,
    include_canceled: bool = False,
):
    statuses = ["PAID"]
    if include_canceled:
        statuses.append("CANCELED")

    query = (
        db.query(models.Order)
        .options(joinedload(models.Order.items), joinedload(models.Order.payments))
        .filter(models.Order.status.in_(statuses))
    )
    query = _date_filter(query, start_date, end_date)

    if table_id:
        query = query.filter(models.Order.table_id == table_id)
    if payment_method:
        query = query.filter(
            models.Order.payments.any(
                models.Payment.payment_method == payment_method
            )
        )
    return query


def menu_summary(order: models.Order) -> str:
    parts = [f"{it.menu_name} x{it.quantity}" for it in order.items]
    return ", ".join(parts)


def compute_summary(orders: list[models.Order]) -> dict:
    paid = [o for o in orders if o.status == "PAID"]
    canceled = [o for o in orders if o.status == "CANCELED"]

    total_sales = sum(o.final_amount for o in paid)
    order_count = len(paid)
    avg = round(total_sales / order_count) if order_count else 0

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

    cancel_amount = sum(o.final_amount or o.total_amount for o in canceled)

    return {
        "total_sales": total_sales,
        "order_count": order_count,
        "avg_amount": avg,
        "cash_sales": cash,
        "card_sales": card,
        "transfer_sales": transfer,
        "service_sales": service,
        "cancel_amount": cancel_amount,
        "cancel_count": len(canceled),
    }


def order_to_row(db: Session, order: models.Order, table_name_map: dict) -> dict:
    method = order.payments[0].payment_method if order.payments else ""
    return {
        "paid_at": order.paid_at or order.canceled_at or "",
        "order_id": order.id,
        "table_name": table_name_map.get(order.table_id, f"#{order.table_id}"),
        "menu_summary": menu_summary(order),
        "total_amount": order.total_amount,
        "discount_amount": order.discount_amount,
        "final_amount": order.final_amount,
        "payment_method": method,
        "payment_method_label": METHOD_LABELS.get(method, method),
        "guest_count": order.guest_count,
        "status": order.status,
        "status_label": STATUS_LABELS.get(order.status, order.status),
        "memo": order.memo or "",
    }


def menu_sales_summary(orders: list[models.Order]) -> list[dict]:
    agg: dict[str, dict] = {}
    for o in orders:
        if o.status != "PAID":
            continue
        for it in o.items:
            row = agg.setdefault(it.menu_name, {"qty": 0, "amount": 0})
            row["qty"] += it.quantity
            row["amount"] += it.amount
    result = [
        {"menu_name": k, "quantity": v["qty"], "amount": v["amount"]}
        for k, v in agg.items()
    ]
    result.sort(key=lambda r: r["amount"], reverse=True)
    return result


def table_name_map(db: Session) -> dict:
    return {t.id: t.table_name for t in db.query(models.StoreTable).all()}
