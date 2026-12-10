"""엑셀 다운로드 생성 (PRD 18장) — 3개 시트: 요약 / 상세 / 메뉴별 판매량."""
from __future__ import annotations

import io

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

_HEADER_FILL = PatternFill("solid", fgColor="2F5597")
_HEADER_FONT = Font(color="FFFFFF", bold=True, size=11)
_TITLE_FONT = Font(bold=True, size=14)
_CENTER = Alignment(horizontal="center", vertical="center")
_WON = "#,##0"


def _style_header(ws, row_idx: int, ncols: int):
    for c in range(1, ncols + 1):
        cell = ws.cell(row=row_idx, column=c)
        cell.fill = _HEADER_FILL
        cell.font = _HEADER_FONT
        cell.alignment = _CENTER


def _autofit(ws, widths: list[int]):
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w


_FORMULA_START = ("=", "+", "-", "@", "\t", "\r", "\n")


def safe_text(value):
    """사람이 입력한 글자가 엑셀에서 수식으로 실행되지 않게 한다.

    메뉴명이나 메모가 = + - @ 로 시작하면 엑셀은 수식으로 읽는다. 주문 입력은
    로그인 없이 되므로, 앞에 작은따옴표를 붙여 글자로만 보이게 한다.
    """
    if isinstance(value, str) and value.startswith(_FORMULA_START):
        return "'" + value
    return value


def build_excel(
    start_date: str,
    end_date: str,
    summary: dict,
    rows: list[dict],
    menu_rows: list[dict],
) -> bytes:
    wb = Workbook()

    # ---- Sheet 1: 매출 요약 ----
    ws1 = wb.active
    ws1.title = "매출 요약"
    ws1["A1"] = "매출 요약"
    ws1["A1"].font = _TITLE_FONT
    info = [
        ("조회 시작일", start_date),
        ("조회 종료일", end_date),
        ("총 매출", summary["total_sales"]),
        ("주문 건수", summary["order_count"]),
        ("평균 주문 금액", summary["avg_amount"]),
        ("카드 매출", summary["card_sales"]),
        ("현금 매출", summary["cash_sales"]),
        ("계좌이체 매출", summary["transfer_sales"]),
        ("서비스 매출", summary["service_sales"]),
        ("취소 금액", summary["cancel_amount"]),
    ]
    for i, (k, v) in enumerate(info, start=3):
        ws1.cell(row=i, column=1, value=k).font = Font(bold=True)
        cell = ws1.cell(row=i, column=2, value=v)
        if isinstance(v, int):
            cell.number_format = _WON
    _autofit(ws1, [18, 22])

    # ---- Sheet 2: 매출 상세 ----
    ws2 = wb.create_sheet("매출 상세")
    headers = [
        "결제일시", "주문번호", "테이블명", "메뉴요약", "주문금액",
        "할인금액", "결제금액", "결제수단", "인원수", "상태", "메모",
    ]
    ws2.append(headers)
    _style_header(ws2, 1, len(headers))
    for r in rows:
        ws2.append([
            r["paid_at"], r["order_id"], safe_text(r["table_name"]), safe_text(r["menu_summary"]),
            r["total_amount"], r["discount_amount"], r["final_amount"],
            r["payment_method_label"], r["guest_count"], r["status_label"], safe_text(r["memo"]),
        ])
    for row in ws2.iter_rows(min_row=2, min_col=5, max_col=7):
        for cell in row:
            cell.number_format = _WON
    _autofit(ws2, [18, 10, 14, 30, 12, 10, 12, 10, 8, 10, 20])

    # ---- Sheet 3: 메뉴별 판매량 ----
    ws3 = wb.create_sheet("메뉴별 판매량")
    ws3.append(["메뉴명", "판매수량", "매출금액"])
    _style_header(ws3, 1, 3)
    for m in menu_rows:
        ws3.append([safe_text(m["menu_name"]), m["quantity"], m["amount"]])
    for row in ws3.iter_rows(min_row=2, min_col=3, max_col=3):
        for cell in row:
            cell.number_format = _WON
    _autofit(ws3, [24, 12, 14])

    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    return buf.getvalue()
