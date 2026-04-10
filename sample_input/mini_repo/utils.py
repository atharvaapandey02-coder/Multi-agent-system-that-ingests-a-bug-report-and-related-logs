def calculate_total(items, discount_item_index=None, discount_amount=0):
    total = 0
    for i, item in enumerate(items):
        price = item.get("price", 0)
        # BUG: Off-by-one error here. It applies discount to index + 1 instead of index
        if discount_item_index is not None and i == discount_item_index + 1:
            price = max(0, price - discount_amount)
        total += price
    return total
