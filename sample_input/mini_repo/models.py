"""
Data models for the e-commerce order system.
"""
from dataclasses import dataclass, field
from typing import List, Optional
from enum import Enum

class OrderStatus(Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    SHIPPED = "shipped"
    CANCELLED = "cancelled"

@dataclass
class Product:
    id: str
    name: str
    price: float
    category: str
    stock: int = 0

@dataclass
class CartItem:
    product: Product
    quantity: int

    @property
    def subtotal(self):
        return self.product.price * self.quantity

@dataclass
class Coupon:
    code: str
    discount_type: str  # "percentage" or "fixed"
    value: float
    min_order: float = 0.0
    applicable_categories: Optional[List[str]] = None

@dataclass
class Order:
    id: str
    items: List[CartItem] = field(default_factory=list)
    coupon: Optional[Coupon] = None
    status: OrderStatus = OrderStatus.PENDING
    total: float = 0.0
    discount_applied: float = 0.0
