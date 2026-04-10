import sys
sys.path.insert(0, 'C:\\Users\\nandi\\Desktop\\Agent_assignment\\Agent_assignment\\sample_input\\mini_repo')
from models import Product, CartItem, Coupon
from pricing import apply_coupon, calculate_item_price

cart = [CartItem(Product('KB001', 'Keyboard', 89.99, 'electronics', 10), 1), CartItem(Product('MO001', 'Mouse', 9.99, 'electronics', 5), 1)]
coupon = Coupon('ELEC20', 'percentage', 0.20)
subtotal = sum(calculate_item_price(item) for item in cart)
result = apply_coupon(subtotal, coupon, cart)
expected = 98.99 * 0.80
assert result == expected, f'BUG: got {result}, expected {expected}'