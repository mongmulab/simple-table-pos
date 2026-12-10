from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import models, schemas
from ..auth import require_admin
from ..database import get_db

router = APIRouter(prefix="/api", tags=["categories"])


@router.get("/categories", response_model=list[schemas.CategoryOut])
def list_categories(include_inactive: bool = False, db: Session = Depends(get_db)):
    q = db.query(models.Category)
    if not include_inactive:
        q = q.filter(models.Category.is_active == 1)
    return q.order_by(models.Category.sort_order, models.Category.id).all()


@router.post("/admin/categories", response_model=schemas.CategoryOut)
def create_category(
    payload: schemas.CategoryCreate,
    db: Session = Depends(get_db),
    _: str = Depends(require_admin),
):
    cat = models.Category(**payload.model_dump())
    db.add(cat)
    db.commit()
    db.refresh(cat)
    return cat


@router.put("/admin/categories/{category_id}", response_model=schemas.CategoryOut)
def update_category(
    category_id: int,
    payload: schemas.CategoryUpdate,
    db: Session = Depends(get_db),
    _: str = Depends(require_admin),
):
    cat = db.get(models.Category, category_id)
    if not cat:
        raise HTTPException(404, "카테고리를 찾을 수 없습니다.")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(cat, k, v)
    db.commit()
    db.refresh(cat)
    return cat


@router.delete("/admin/categories/{category_id}")
def delete_category(
    category_id: int,
    db: Session = Depends(get_db),
    _: str = Depends(require_admin),
):
    cat = db.get(models.Category, category_id)
    if not cat:
        raise HTTPException(404, "카테고리를 찾을 수 없습니다.")
    # 메뉴가 연결돼 있으면 비활성화, 없으면 물리 삭제
    has_menu = db.query(models.Menu).filter(models.Menu.category_id == category_id).count()
    if has_menu:
        cat.is_active = 0
        db.commit()
        return {"ok": True, "soft_deleted": True}
    db.delete(cat)
    db.commit()
    return {"ok": True, "soft_deleted": False}
