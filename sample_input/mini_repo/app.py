"""
Order service: the main entry point that wires pricing + inventory.
"""
import logging
from models import Order, Product, CartItem, Coupon, OrderStatus
from pricing import compute_order_total, invalidate_cache
from inventory import load_inventory, check_stock, reserve_stock

logger = logging.getLogger(__name__)

# Seed products
CATALOG = [
    Product(id="SKU-001", name="Wireless Mouse", price=29.99, category="electronics", stock=50),
    Product(id="SKU-002", name="Mechanical Keyboard", price=89.99, category="electronics", stock=30),
    Product(id="SKU-003", name="Python Crash Course (Book)", price=39.99, category="books", stock=100),
    Product(id="SKU-004", name="USB-C Hub", price=49.99, category="electronics", stock=20),
    Product(id="SKU-005", name="Desk Lamp", price=24.99, category="home", stock=40),
]

def init():
    load_inventory(CATALOG)

def get_product(sku: str) -> Product:
    for p in CATALOG:
        if p.id == sku:
            return p
    raise ValueError(f"Unknown SKU: {sku}")

def place_order(order_id: str, sku_quantities: dict, coupon_code: str = None) -> Order:
    """
    High-level order placement.
    sku_quantities: {"SKU-001": 2, "SKU-003": 1}
    """
    items = []
    for sku, qty in sku_quantities.items():
        product = get_product(sku)
        items.append(CartItem(product=product, quantity=qty))

    coupon = None
    if coupon_code:
        coupon = _resolve_coupon(coupon_code)

    order = Order(id=order_id, items=items, coupon=coupon)

    # Check stock
    oos = check_stock(items)
    if oos:
        logger.error(f"Out of stock: {oos}")
        raise RuntimeError(f"Items out of stock: {oos}")

    # Reserve
    if not reserve_stock(items):
        raise RuntimeError("Stock reservation failed")

    # Price
    order = compute_order_total(order)
    order.status = OrderStatus.CONFIRMED
    logger.info(f"Order {order.id} confirmed. Total: ${order.total}, Discount: ${order.discount_applied}")
    return order

# Coupon registry
_COUPONS = {
    "ELEC20": Coupon(code="ELEC20", discount_type="percentage", value=20,
                     min_order=50.0, applicable_categories=["electronics"]),
    "SAVE10": Coupon(code="SAVE10", discount_type="fixed", value=10.0, min_order=30.0),
    "BOOKS15": Coupon(code="BOOKS15", discount_type="percentage", value=15,
                      min_order=0.0, applicable_categories=["books"]),
}

def _resolve_coupon(code: str) -> Coupon:
    c = _COUPONS.get(code.upper())
    if c is None:
        raise ValueError(f"Invalid coupon: {code}")
    return c
