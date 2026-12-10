from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from .. import models, schemas
from ..auth import require_admin
from ..database import get_db

router = APIRouter(prefix="/api", tags=["layout"])


@router.get("/layout/tables")
def get_table_layout(db: Session = Depends(get_db)):
    """테이블 배치 + 테이블 정보 조인 조회 (PRD 22.2)."""
    tables = (
        db.query(models.StoreTable)
        .filter(models.StoreTable.is_active == 1)
        .order_by(models.StoreTable.sort_order, models.StoreTable.id)
        .all()
    )
    result = []
    for t in tables:
        lay = t.layout
        if not lay:
            lay = models.TableLayout(table_id=t.id, x=40, y=40)
            db.add(lay)
            db.commit()
            db.refresh(lay)
        result.append(
            {
                "table_id": t.id,
                "table_name": t.table_name,
                "x": lay.x,
                "y": lay.y,
                "width": lay.width,
                "height": lay.height,
                "shape": lay.shape,
                "rotation": lay.rotation,
                "z_index": lay.z_index,
                "is_visible": lay.is_visible,
            }
        )
    return result


@router.put("/admin/layout/tables")
def save_table_layout(
    payload: schemas.LayoutSave,
    db: Session = Depends(get_db),
    _: str = Depends(require_admin),
):
    """변경된 x,y,크기 등 배치 저장 (PRD 22.3)."""
    for item in payload.layouts:
        lay = (
            db.query(models.TableLayout)
            .filter(models.TableLayout.table_id == item.table_id)
            .first()
        )
        if not lay:
            lay = models.TableLayout(table_id=item.table_id)
            db.add(lay)
        lay.x = item.x
        lay.y = item.y
        lay.width = item.width
        lay.height = item.height
        lay.shape = item.shape
        lay.rotation = item.rotation
        lay.z_index = item.z_index
        lay.is_visible = item.is_visible
    db.commit()
    return {"ok": True, "count": len(payload.layouts)}


@router.post("/admin/layout/tables/reset")
def reset_table_layout(
    db: Session = Depends(get_db),
    _: str = Depends(require_admin),
):
    """기본 자동 격자 배열로 복원 (PRD 9.3 배치 초기화)."""
    tables = (
        db.query(models.StoreTable)
        .filter(models.StoreTable.is_active == 1)
        .order_by(models.StoreTable.sort_order, models.StoreTable.id)
        .all()
    )
    cols = 4
    for i, t in enumerate(tables):
        lay = t.layout or models.TableLayout(table_id=t.id)
        lay.x = 40 + (i % cols) * 180
        lay.y = 40 + (i // cols) * 130
        lay.width = 160
        lay.height = 110
        lay.shape = "RECT"
        lay.rotation = 0
        lay.is_visible = 1
        if not t.layout:
            db.add(lay)
    db.commit()
    return {"ok": True}


@router.get("/layout/objects")
def get_layout_objects(db: Session = Depends(get_db)):
    objs = db.query(models.LayoutObject).filter(models.LayoutObject.is_visible == 1).all()
    return [
        {
            "id": o.id,
            "object_type": o.object_type,
            "label": o.label,
            "x": o.x,
            "y": o.y,
            "width": o.width,
            "height": o.height,
            "rotation": o.rotation,
            "z_index": o.z_index,
            "is_visible": o.is_visible,
        }
        for o in objs
    ]


@router.put("/admin/layout/objects")
def save_layout_objects(
    payload: schemas.LayoutObjectSave,
    db: Session = Depends(get_db),
    _: str = Depends(require_admin),
):
    db.query(models.LayoutObject).delete()
    for item in payload.objects:
        db.add(
            models.LayoutObject(
                object_type=item.object_type,
                label=item.label,
                x=item.x,
                y=item.y,
                width=item.width,
                height=item.height,
                rotation=item.rotation,
                z_index=item.z_index,
                is_visible=item.is_visible,
            )
        )
    db.commit()
    return {"ok": True, "count": len(payload.objects)}
