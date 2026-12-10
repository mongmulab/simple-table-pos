from __future__ import annotations

import urllib.parse
from datetime import date, datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from .. import excel_export, sales_query
from ..auth import require_admin
from ..database import get_db

# 매출 조회·상세·엑셀은 모두 관리자만 볼 수 있다.
# 로그인 없이 보이는 것은 /api/today-sales 의 오늘 합계 한 줄뿐이다.
router = APIRouter(
    prefix="/api/sales",
    tags=["sales"],
    dependencies=[Depends(require_admin)],
)

MAX_RANGE_DAYS = 92  # 약 3개월


def _parse(d: str) -> date:
    try:
        return datetime.strptime(d, "%Y-%m-%d").date()
    except ValueError:
        raise HTTPException(400, "날짜 형식이 올바르지 않습니다. (YYYY-MM-DD)")


def _validate_range(start_date: str, end_date: str) -> None:
    s = _parse(start_date)
    e = _parse(end_date)
    if e < s:
        raise HTTPException(400, "종료일이 시작일보다 빠릅니다.")
    if (e - s).days > MAX_RANGE_DAYS:
        raise HTTPException(
            400,
            "조회 기간은 최대 3개월까지만 선택할 수 있습니다. 기간을 다시 선택해주세요.",
        )


@router.get("/summary")
def sales_summary(
    start_date: str,
    end_date: str,
    payment_method: str | None = None,
    table_id: int | None = None,
    include_canceled: bool = True,
    db: Session = Depends(get_db),
):
    _validate_range(start_date, end_date)
    orders = sales_query.base_order_query(
        db, start_date, end_date, payment_method, table_id, include_canceled
    ).all()
    return sales_query.compute_summary(orders)


@router.get("/orders")
def sales_orders(
    start_date: str,
    end_date: str,
    payment_method: str | None = None,
    table_id: int | None = None,
    include_canceled: bool = True,
    page: int = Query(1, ge=1),
    page_size: int = Query(25),
    db: Session = Depends(get_db),
):
    _validate_range(start_date, end_date)
    if page_size not in (25, 50, 100):
        page_size = 25

    from .. import models

    query = sales_query.base_order_query(
        db, start_date, end_date, payment_method, table_id, include_canceled
    ).order_by(models.Order.id.desc())
    total = query.count()
    total_pages = max((total + page_size - 1) // page_size, 1)
    page = min(page, total_pages)
    rows_orm = query.offset((page - 1) * page_size).limit(page_size).all()

    name_map = sales_query.table_name_map(db)
    rows = [sales_query.order_to_row(db, o, name_map) for o in rows_orm]

    return {
        "page": page,
        "page_size": page_size,
        "total": total,
        "total_pages": total_pages,
        "rows": rows,
    }


@router.get("/menu-summary")
def sales_menu_summary(
    start_date: str,
    end_date: str,
    db: Session = Depends(get_db),
):
    _validate_range(start_date, end_date)
    orders = sales_query.base_order_query(
        db, start_date, end_date, include_canceled=False
    ).all()
    return sales_query.menu_sales_summary(orders)


@router.get("/export/excel")
def export_excel(
    start_date: str,
    end_date: str,
    payment_method: str | None = None,
    table_id: int | None = None,
    include_canceled: bool = True,
    db: Session = Depends(get_db),
):
    _validate_range(start_date, end_date)
    orders = sales_query.base_order_query(
        db, start_date, end_date, payment_method, table_id, include_canceled
    ).all()

    orders.sort(key=lambda o: o.id, reverse=True)
    name_map = sales_query.table_name_map(db)
    summary = sales_query.compute_summary(orders)
    rows = [sales_query.order_to_row(db, o, name_map) for o in orders]
    menu_rows = sales_query.menu_sales_summary(orders)

    content = excel_export.build_excel(start_date, end_date, summary, rows, menu_rows)

    fname = f"sales_{start_date.replace('-', '')}_{end_date.replace('-', '')}.xlsx"
    quoted = urllib.parse.quote(fname)
    headers = {
        "Content-Disposition": f"attachment; filename=\"{fname}\"; filename*=UTF-8''{quoted}"
    }
    return StreamingResponse(
        iter([content]),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers=headers,
    )
