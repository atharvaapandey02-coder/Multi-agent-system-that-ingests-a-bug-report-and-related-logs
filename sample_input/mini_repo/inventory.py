"""
Inventory service: stock checks and reservation.
"""
from models import Product, CartItem
from typing import List, Dict

# Simulated inventory store
_inventory: Dict[str, int] = {}

def load_inventory(products: List[Product]):
    for p in products:
        _inventory[p.id] = p.stock

def check_stock(items: List[CartItem]) -> List[str]:
    """
    Returns a list of product IDs that are out of stock.
    """
    out_of_stock = []
    for item in items:
        available = _inventory.get(item.product.id, 0)
        if available < item.quantity:
            out_of_stock.append(item.product.id)
    return out_of_stock

def reserve_stock(items: List[CartItem]) -> bool:
    """
    Atomically reserves stock for all items. Returns False if any item
    cannot be fulfilled.
    """
    # Pre-check
    for item in items:
        if _inventory.get(item.product.id, 0) < item.quantity:
            return False

    # Deduct
    for item in items:
        _inventory[item.product.id] -= item.quantity
    return True

def release_stock(items: List[CartItem]):
    for item in items:
        _inventory[item.product.id] = _inventory.get(item.product.id, 0) + item.quantity
