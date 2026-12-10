from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import models, schemas
from ..auth import require_admin
from ..database import get_db

router = APIRouter(prefix="/api", tags=["menus"])


@router.get("/menus", response_model=list[schemas.MenuOut])
def list_menus(
    category_id: int | None = None,
    include_inactive: bool = False,
    db: Session = Depends(get_db),
):
    q = db.query(models.Menu)
    if not include_inactive:
        q = q.filter(models.Menu.is_active == 1)
    if category_id:
        q = q.filter(models.Menu.category_id == category_id)
    return q.order_by(models.Menu.sort_order, models.Menu.id).all()


@router.post("/admin/menus", response_model=schemas.MenuOut)
def create_menu(
    payload: schemas.MenuCreate,
    db: Session = Depends(get_db),
    _: str = Depends(require_admin),
):
    menu = models.Menu(**payload.model_dump())
    db.add(menu)
    db.commit()
    db.refresh(menu)
    return menu


@router.put("/admin/menus/{menu_id}", response_model=schemas.MenuOut)
def update_menu(
    menu_id: int,
    payload: schemas.MenuUpdate,
    db: Session = Depends(get_db),
    _: str = Depends(require_admin),
):
    menu = db.get(models.Menu, menu_id)
    if not menu:
        raise HTTPException(404, "메뉴를 찾을 수 없습니다.")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(menu, k, v)
    db.commit()
    db.refresh(menu)
    return menu


@router.delete("/admin/menus/{menu_id}")
def delete_menu(
    menu_id: int,
    db: Session = Depends(get_db),
    _: str = Depends(require_admin),
):
    """주문 이력이 있으면 비활성화(is_active=0), 없으면 물리 삭제 (PRD 14.2)."""
    menu = db.get(models.Menu, menu_id)
    if not menu:
        raise HTTPException(404, "메뉴를 찾을 수 없습니다.")
    has_history = (
        db.query(models.OrderItem).filter(models.OrderItem.menu_id == menu_id).count()
    )
    if has_history:
        menu.is_active = 0
        db.commit()
        return {"ok": True, "soft_deleted": True}
    db.delete(menu)
    db.commit()
    return {"ok": True, "soft_deleted": False}
