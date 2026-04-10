"""
Tests for the order system.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest
from models import Product, CartItem, Coupon, Order
from pricing import apply_coupon, compute_order_total, invalidate_cache
from app import init, place_order

@pytest.fixture(autouse=True)
def setup():
    invalidate_cache()
    init()

# ---- Basic pricing ----

def test_order_no_coupon():
    order = place_order("T-001", {"SKU-001": 1, "SKU-003": 1})
    # 29.99 + 39.99 = 69.98, tax 8% = 5.60 → 75.58
    assert order.total == 75.58
    assert order.discount_applied == 0.0

def test_fixed_coupon():
    order = place_order("T-002", {"SKU-001": 2}, coupon_code="SAVE10")
    # subtotal 59.98, discount 10, taxable 49.98, tax 4.00 → 53.98
    assert order.total == 53.98

# ---- THE FAILING TEST ----

def test_category_coupon_electronics_only():
    """
    ELEC20 gives 20% off electronics.
    Cart: 1x Keyboard ($89.99, electronics) + 1x Book ($39.99, books)
    Expected: 20% off $89.99 only = $18.00 discount
    Actual (BUG): 20% off full $129.98 = $26.00 discount
    """
    order = place_order("T-003",
                        {"SKU-002": 1, "SKU-003": 1},
                        coupon_code="ELEC20")
    expected_discount = round(89.99 * 0.20, 2)  # $18.00
    assert order.discount_applied == expected_discount, \
        f"Discount should be ${expected_discount} (electronics only), got ${order.discount_applied}"

def test_category_coupon_books():
    """BOOKS15 = 15% off books only."""
    order = place_order("T-004",
                        {"SKU-003": 2, "SKU-005": 1},
                        coupon_code="BOOKS15")
    # Books subtotal: 2 * 39.99 = 79.98
    # Home item (Desk Lamp) should NOT be discounted
    expected_discount = round(79.98 * 0.15, 2)  # $12.00
    assert order.discount_applied == expected_discount, \
        f"Discount should be ${expected_discount} (books only), got ${order.discount_applied}"
