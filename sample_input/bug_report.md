# Bug Report: Category-Scoped Coupon Applies Discount to Entire Cart

## Title
Category-scoped coupons (e.g. `ELEC20`) discount the full cart instead of only eligible items.

## Description
When a customer applies the `ELEC20` coupon (20% off **electronics**), the discount is calculated on the **entire** cart subtotal — including non-electronics items such as books and home goods. This leads to customers receiving a significantly larger discount than intended.

The issue was first noticed during a pricing audit when order `ORD-20260408-4417` showed a $26.00 discount on a $129.98 cart, but the cart only contained $89.99 worth of electronics.

## Expected Behavior
`ELEC20` (20% off electronics) applied to a cart containing:
- 1x Mechanical Keyboard ($89.99, category: electronics)
- 1x Python Crash Course ($39.99, category: books)

**Expected discount**: 20% of $89.99 = **$18.00**
**Expected total** (after tax): ($129.98 - $18.00) × 1.08 = **$120.94**

## Actual Behavior
**Actual discount**: 20% of $129.98 = **$26.00** (includes the book!)
**Actual total** (after tax): ($129.98 - $26.00) × 1.08 = **$112.30**

The customer is getting $8.00 more off than they should.

## Environment
- Language: Python 3.10
- OS: Ubuntu 22.04 (production) / also reproducible locally
- Affected module: `pricing.py` → `apply_coupon()`
- Database: N/A (in-memory pricing)

## Reproduction Hints
1. Run the existing test suite: `pytest tests/test_app.py -v`
2. The test `test_category_coupon_electronics_only` should fail.
3. The issue appears to be in `pricing.py`, in the `apply_coupon` function where `eligible_subtotal` is calculated.

## Impact
- Revenue leakage on every order using a category-scoped coupon with a mixed cart.
- Affects coupons: `ELEC20`, `BOOKS15`, and any future category-targeted promotions.
