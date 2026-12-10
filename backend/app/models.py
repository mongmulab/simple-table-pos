"""ORM 모델 — PRD 21장 DB 설계 기반."""
from __future__ import annotations

from datetime import datetime

from sqlalchemy import (
    Column,
    ForeignKey,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.orm import relationship

from .database import Base


def _now() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


class Category(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(Text, nullable=False)
    sort_order = Column(Integer, default=0)
    is_active = Column(Integer, default=1)
    created_at = Column(Text, default=_now)
    updated_at = Column(Text, default=_now, onupdate=_now)

    menus = relationship("Menu", back_populates="category")


class Menu(Base):
    __tablename__ = "menus"

    id = Column(Integer, primary_key=True, autoincrement=True)
    category_id = Column(Integer, ForeignKey("categories.id"))
    name = Column(Text, nullable=False)
    price = Column(Integer, nullable=False)
    is_active = Column(Integer, default=1)
    sort_order = Column(Integer, default=0)
    created_at = Column(Text, default=_now)
    updated_at = Column(Text, default=_now, onupdate=_now)

    category = relationship("Category", back_populates="menus")


class StoreTable(Base):
    __tablename__ = "store_tables"

    id = Column(Integer, primary_key=True, autoincrement=True)
    table_name = Column(Text, nullable=False)
    capacity = Column(Integer, default=0)
    sort_order = Column(Integer, default=0)
    is_active = Column(Integer, default=1)
    created_at = Column(Text, default=_now)
    updated_at = Column(Text, default=_now, onupdate=_now)

    layout = relationship(
        "TableLayout", back_populates="table", uselist=False, cascade="all, delete-orphan"
    )


class TableLayout(Base):
    __tablename__ = "table_layouts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    table_id = Column(Integer, ForeignKey("store_tables.id"), nullable=False)
    x = Column(Integer, nullable=False, default=0)
    y = Column(Integer, nullable=False, default=0)
    width = Column(Integer, nullable=False, default=160)
    height = Column(Integer, nullable=False, default=110)
    shape = Column(Text, nullable=False, default="RECT")
    rotation = Column(Integer, default=0)
    z_index = Column(Integer, default=0)
    is_visible = Column(Integer, default=1)
    created_at = Column(Text, default=_now)
    updated_at = Column(Text, default=_now, onupdate=_now)

    table = relationship("StoreTable", back_populates="layout")


class LayoutObject(Base):
    __tablename__ = "layout_objects"

    id = Column(Integer, primary_key=True, autoincrement=True)
    object_type = Column(Text, nullable=False)
    label = Column(Text)
    x = Column(Integer, nullable=False, default=0)
    y = Column(Integer, nullable=False, default=0)
    width = Column(Integer, nullable=False, default=160)
    height = Column(Integer, nullable=False, default=80)
    rotation = Column(Integer, default=0)
    z_index = Column(Integer, default=0)
    is_visible = Column(Integer, default=1)
    created_at = Column(Text, default=_now)
    updated_at = Column(Text, default=_now, onupdate=_now)


class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, autoincrement=True)
    table_id = Column(Integer, ForeignKey("store_tables.id"), nullable=False)
    status = Column(Text, nullable=False, default="OPEN")
    guest_count = Column(Integer, default=0)
    total_amount = Column(Integer, default=0)
    discount_amount = Column(Integer, default=0)
    final_amount = Column(Integer, default=0)
    memo = Column(Text)
    opened_at = Column(Text, default=_now)
    paid_at = Column(Text)
    canceled_at = Column(Text)
    created_at = Column(Text, default=_now)
    updated_at = Column(Text, default=_now, onupdate=_now)

    items = relationship(
        "OrderItem", back_populates="order", cascade="all, delete-orphan"
    )
    payments = relationship(
        "Payment", back_populates="order", cascade="all, delete-orphan"
    )
    table = relationship("StoreTable")


class OrderItem(Base):
    __tablename__ = "order_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False)
    menu_id = Column(Integer, ForeignKey("menus.id"))
    menu_name = Column(Text, nullable=False)
    unit_price = Column(Integer, nullable=False)
    quantity = Column(Integer, nullable=False)
    amount = Column(Integer, nullable=False)
    memo = Column(Text)
    created_at = Column(Text, default=_now)
    updated_at = Column(Text, default=_now, onupdate=_now)

    order = relationship("Order", back_populates="items")


class Payment(Base):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False)
    payment_method = Column(Text, nullable=False)
    payment_amount = Column(Integer, nullable=False)
    paid_at = Column(Text, default=_now)

    order = relationship("Order", back_populates="payments")


class DailyClosing(Base):
    __tablename__ = "daily_closing"

    id = Column(Integer, primary_key=True, autoincrement=True)
    closing_date = Column(Text, nullable=False)
    total_sales = Column(Integer, default=0)
    cash_sales = Column(Integer, default=0)
    card_sales = Column(Integer, default=0)
    transfer_sales = Column(Integer, default=0)
    order_count = Column(Integer, default=0)
    closed_at = Column(Text, default=_now)
    memo = Column(Text)


class AppSetting(Base):
    __tablename__ = "app_settings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    setting_key = Column(Text, nullable=False, unique=True)
    setting_value = Column(Text)
    updated_at = Column(Text, default=_now, onupdate=_now)
