"""
Pricing engine: calculates totals, applies coupons, handles tax.
"""
from models import Order, Coupon, CartItem
from typing import List, Optional

TAX_RATE = 0.08  # 8% tax

# ----- In-memory price cache (simulates a Redis/Memcached layer) -----
_price_cache: dict = {}

def _get_cached_price(product_id: str) -> Optional[float]:
    return _price_cache.get(product_id)

def _set_cached_price(product_id: str, price: float):
    _price_cache[product_id] = price

def invalidate_cache(product_id: str = None):
    if product_id:
        _price_cache.pop(product_id, None)
    else:
        _price_cache.clear()

# ------------------------------------------------------------------

def calculate_item_price(item: CartItem) -> float:
    """
    Returns the effective price for a cart item, using cache when available.
    """
    cached = _get_cached_price(item.product.id)
    if cached is not None:
        return cached * item.quantity

    price = item.product.price
    _set_cached_price(item.product.id, price)
    return price * item.quantity


def apply_coupon(subtotal: float, coupon: Optional[Coupon], items: List[CartItem]) -> float:
    """
    Applies a coupon and returns the discount amount.

    BUG: When coupon.applicable_categories is set, the function filters items
    but then calculates the percentage discount on the FULL subtotal instead of
    only the eligible subtotal. This means customers get a bigger discount than
    intended when their cart has a mix of eligible and ineligible items.
    """
    if coupon is None:
        return 0.0

    if subtotal < coupon.min_order:
        return 0.0

    if coupon.discount_type == "fixed":
        return min(coupon.value, subtotal)

    elif coupon.discount_type == "percentage":
        if coupon.applicable_categories:
            # We check that at least one item qualifies...
            eligible = [i for i in items if i.product.category in coupon.applicable_categories]
            if not eligible:
                return 0.0
            # BUG: should compute discount on eligible subtotal only,
            #       but we use the full subtotal instead.
            eligible_subtotal = subtotal  # <-- THIS IS THE BUG (should sum eligible items only)
            return round(eligible_subtotal * (coupon.value / 100), 2)
        else:
            return round(subtotal * (coupon.value / 100), 2)

    return 0.0


def calculate_tax(amount: float) -> float:
    return round(amount * TAX_RATE, 2)


def compute_order_total(order: Order) -> Order:
    """
    End-to-end pricing pipeline: subtotal → coupon → tax → total.
    """
    subtotal = sum(calculate_item_price(item) for item in order.items)
    discount = apply_coupon(subtotal, order.coupon, order.items)
    taxable = subtotal - discount
    tax = calculate_tax(taxable)

    order.discount_applied = discount
    order.total = round(taxable + tax, 2)
    return order
