"""초기 데이터 시드. DB 가 비어 있을 때만 예시 카테고리/메뉴/테이블을 만든다.

여기 있는 메뉴와 가격은 화면을 바로 눌러 볼 수 있게 넣어 둔 예시다.
실제 매장 것이 아니며, 관리자 화면에서 모두 고치거나 지울 수 있다.
"""
from __future__ import annotations

from sqlalchemy.orm import Session

from . import models

SAMPLE_MENUS = [
    ("식사", [
        ("김치찌개", 9000),
        ("된장찌개", 9000),
        ("제육볶음", 10000),
        ("비빔밥", 9000),
        ("칼국수", 8000),
    ]),
    ("안주", [
        ("계란말이", 12000),
        ("해물파전", 15000),
        ("두부김치", 14000),
    ]),
    ("주류", [
        ("소주", 5000),
        ("맥주", 5000),
        ("막걸리", 4000),
    ]),
    ("음료", [
        ("탄산음료", 2000),
        ("생수", 1000),
    ]),
]

SAMPLE_TABLE_COUNT = 8


def seed_if_empty(db: Session) -> None:
    if db.query(models.Category).count() > 0:
        return

    # 카테고리 (2-depth: 카테고리 → 메뉴)
    for cat_order, (cat_name, items) in enumerate(SAMPLE_MENUS, start=1):
        cat = models.Category(name=cat_name, sort_order=cat_order)
        db.add(cat)
        db.flush()
        for i, (name, price) in enumerate(items, start=1):
            db.add(
                models.Menu(category_id=cat.id, name=name, price=price, sort_order=i)
            )

    # 테이블 + 기본 배치 (자동 격자 배열)
    cols = 4
    cell_w, cell_h = 180, 130
    margin_x, margin_y = 40, 40
    for i in range(1, SAMPLE_TABLE_COUNT + 1):
        t = models.StoreTable(table_name=f"{i}번 테이블", capacity=4, sort_order=i)
        db.add(t)
        db.flush()
        row = (i - 1) // cols
        col = (i - 1) % cols
        layout = models.TableLayout(
            table_id=t.id,
            x=margin_x + col * cell_w,
            y=margin_y + row * cell_h,
            width=160,
            height=110,
            shape="RECT",
        )
        db.add(layout)

    db.commit()
