"""Pydantic 요청/응답 스키마."""
from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field

# 금액 칸에 넣을 수 있는 가장 큰 값(원). 잘못 누른 값이 매출을 망가뜨리지 않게 한다.
MAX_AMOUNT = 100_000_000
# 주문 한 건에 담을 수 있는 줄 수.
MAX_ORDER_LINES = 200


# ---------- Category ----------
class CategoryBase(BaseModel):
    name: str = Field(min_length=1, max_length=50)
    sort_order: int = 0
    is_active: int = 1


class CategoryCreate(CategoryBase):
    pass


class CategoryUpdate(BaseModel):
    name: Optional[str] = None
    sort_order: Optional[int] = None
    is_active: Optional[int] = None


class CategoryOut(CategoryBase):
    id: int

    class Config:
        from_attributes = True


# ---------- Menu ----------
class MenuBase(BaseModel):
    category_id: Optional[int] = None
    name: str = Field(min_length=1, max_length=100)
    price: int = Field(ge=0, le=MAX_AMOUNT)
    is_active: int = 1
    sort_order: int = 0


class MenuCreate(MenuBase):
    pass


class MenuUpdate(BaseModel):
    category_id: Optional[int] = None
    name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    price: Optional[int] = Field(default=None, ge=0, le=MAX_AMOUNT)
    is_active: Optional[int] = None
    sort_order: Optional[int] = None


class MenuOut(MenuBase):
    id: int

    class Config:
        from_attributes = True


# ---------- Table ----------
class TableBase(BaseModel):
    table_name: str = Field(min_length=1, max_length=50)
    capacity: int = Field(default=0, ge=0, le=999)
    sort_order: int = 0
    is_active: int = 1


class TableCreate(TableBase):
    pass


class TableUpdate(BaseModel):
    table_name: Optional[str] = None
    capacity: Optional[int] = None
    sort_order: Optional[int] = None
    is_active: Optional[int] = None


class TableOut(TableBase):
    id: int

    class Config:
        from_attributes = True


# ---------- Layout ----------
class LayoutItem(BaseModel):
    table_id: int
    x: int = 0
    y: int = 0
    width: int = 160
    height: int = 110
    shape: str = "RECT"
    rotation: int = 0
    z_index: int = 0
    is_visible: int = 1


class LayoutSave(BaseModel):
    layouts: List[LayoutItem]


class LayoutObjectItem(BaseModel):
    id: Optional[int] = None
    object_type: str
    label: Optional[str] = None
    x: int = 0
    y: int = 0
    width: int = 160
    height: int = 80
    rotation: int = 0
    z_index: int = 0
    is_visible: int = 1


class LayoutObjectSave(BaseModel):
    objects: List[LayoutObjectItem]


# ---------- Order ----------
class OrderItemIn(BaseModel):
    menu_id: Optional[int] = None
    menu_name: str = Field(min_length=1, max_length=100)
    unit_price: int = Field(ge=0, le=MAX_AMOUNT)
    quantity: int = Field(ge=1, le=999)
    memo: Optional[str] = Field(default=None, max_length=200)


class OrderCreate(BaseModel):
    table_id: int
    guest_count: int = Field(default=0, ge=0, le=999)
    memo: Optional[str] = Field(default=None, max_length=200)
    items: List[OrderItemIn] = Field(default_factory=list, max_length=MAX_ORDER_LINES)


class OrderUpdate(BaseModel):
    guest_count: Optional[int] = Field(default=None, ge=0, le=999)
    memo: Optional[str] = Field(default=None, max_length=200)
    status: Optional[str] = None
    items: Optional[List[OrderItemIn]] = Field(default=None, max_length=MAX_ORDER_LINES)


class OrderItemOut(BaseModel):
    id: int
    menu_id: Optional[int]
    menu_name: str
    unit_price: int
    quantity: int
    amount: int
    memo: Optional[str]

    class Config:
        from_attributes = True


class OrderOut(BaseModel):
    id: int
    table_id: int
    status: str
    guest_count: int
    total_amount: int
    discount_amount: int
    final_amount: int
    memo: Optional[str]
    opened_at: Optional[str]
    paid_at: Optional[str]
    canceled_at: Optional[str]
    items: List[OrderItemOut] = Field(default_factory=list)

    class Config:
        from_attributes = True


# ---------- Payment ----------
class PayRequest(BaseModel):
    payment_method: str  # CASH / CARD / TRANSFER / SERVICE
    payment_amount: Optional[int] = Field(default=None, ge=0, le=MAX_AMOUNT)
    discount_amount: int = Field(default=0, ge=0, le=MAX_AMOUNT)


# ---------- Auth ----------
class AdminLogin(BaseModel):
    password: str = Field(max_length=200)


class AdminSetup(BaseModel):
    password: str = Field(max_length=200)


# ---------- Settings ----------
class SettingsUpdate(BaseModel):
    store_name: Optional[str] = Field(default=None, min_length=1, max_length=50)
    admin_password: Optional[str] = Field(default=None, max_length=200)
    refresh_interval_sec: Optional[int] = Field(default=None, ge=5, le=600)
    high_amount_threshold: Optional[int] = Field(default=None, ge=0, le=MAX_AMOUNT)
    server_port: Optional[int] = Field(default=None, ge=1024, le=65535)
    lan_access: Optional[bool] = None
    show_today_sales: Optional[bool] = None
    extra_backup_dir: Optional[str] = Field(default=None, max_length=260)
