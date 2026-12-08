"""End-to-end Selenium test suite for an e-commerce application across Chrome, Firefox, and Edge."""

from __future__ import annotations

import time
import uuid

import pytest

from pages.auth_page import AuthPage, build_bangladeshi_user
from pages.cart_page import CartPage
from pages.catalog_page import CatalogPage
from pages.checkout_page import CheckoutPage
from pages.orders_page import OrdersPage


def _unique_email(browser: str) -> str:
    return f"qa.{browser}.{int(time.time())}.{uuid.uuid4().hex[:6]}@example.com"


def _log_step(browser: str, message: str) -> None:
    print(f"[{browser}] {message}", flush=True)


@pytest.mark.e2e
@pytest.mark.auth
def test_signup_and_login(driver, base_url: str, browser: str) -> None:
    """Register a Bangladeshi customer, verify login, negative login, and re-login."""
    auth = AuthPage(driver, base_url)
    user = build_bangladeshi_user(_unique_email(browser))

    auth.register(user)
    _log_step(browser, f"Registered user {user.email}")
    auth.login(user.email, user.password, expect_success=True)
    assert f"{user.first_name} {user.last_name}" in auth.get_logged_in_user_label()

    auth.logout()
    auth.login(user.email, f"{user.password}_wrong", expect_success=False)
    assert "Invalid email or password" in auth.get_login_error()
    _log_step(browser, "Verified invalid-password error on login.")

    auth.login(user.email, user.password, expect_success=True)
    assert f"{user.first_name} {user.last_name}" in auth.get_logged_in_user_label()
    _log_step(browser, "Verified re-login succeeded.")


@pytest.mark.e2e
@pytest.mark.catalog
def test_product_search_and_filtering(driver, base_url: str, browser: str) -> None:
    """Search by keyword, filter by category, and sort products by price ascending."""
    catalog = CatalogPage(driver, base_url)
    catalog.load_home()

    catalog.search("Pliers")
    searched_names = catalog.get_product_names()
    assert len(searched_names) > 0
    assert all("pliers" in name.lower() for name in searched_names)
    _log_step(browser, f"Search 'Pliers' returned {len(searched_names)} matching products.")

    catalog.reset_search()
    catalog.filter_by_category_name("Hammer")
    hammer_names = catalog.get_product_names()
    assert len(hammer_names) > 0
    assert all("hammer" in name.lower() for name in hammer_names)
    _log_step(browser, f"Category 'Hammer' returned {len(hammer_names)} products.")

    catalog.sort_by("price,asc")
    prices = catalog.get_product_prices()
    assert len(prices) > 0
    assert prices == sorted(prices)
    _log_step(browser, f"Verified ascending price sort across {len(prices)} products.")


@pytest.mark.e2e
@pytest.mark.cart
def test_cart_add_update_and_remove(driver, base_url: str, browser: str) -> None:
    """Add two in-stock products, update quantity, remove one item, and verify totals."""
    catalog = CatalogPage(driver, base_url)
    cart = CartPage(driver, base_url)

    catalog.load_home()
    name_1, price_1 = catalog.open_in_stock_product(index=0)
    cart.add_current_product_to_cart(expected_badge_count=1)

    catalog.load_home()
    name_2, price_2 = catalog.open_in_stock_product(index=1)
    cart.add_current_product_to_cart(expected_badge_count=2)

    cart.open_cart()
    titles = cart.get_cart_item_titles()
    assert name_1 in titles
    assert name_2 in titles
    assert cart.get_cart_total() == pytest.approx(round(price_1 + price_2, 2), abs=0.01)
    _log_step(browser, f"Added '{name_1}' and '{name_2}' to cart.")

    cart.update_item_quantity(row_index=0, quantity=2)
    assert cart.get_cart_total() == pytest.approx(round((price_1 * 2) + price_2, 2), abs=0.01)

    cart.remove_item(row_index=1)
    remaining_titles = cart.get_cart_item_titles()
    assert remaining_titles == [name_1]
    assert cart.get_cart_total() == pytest.approx(round(price_1 * 2, 2), abs=0.01)
    _log_step(browser, f"Updated quantity and removed '{name_2}'; final total ${price_1 * 2:.2f}.")


@pytest.mark.e2e
@pytest.mark.checkout
def test_checkout_and_order_history(driver, base_url: str, browser: str) -> None:
    """Complete a Cash on Delivery checkout and verify the invoice in Order History."""
    auth = AuthPage(driver, base_url)
    catalog = CatalogPage(driver, base_url)
    cart = CartPage(driver, base_url)
    checkout = CheckoutPage(driver, base_url)
    orders = OrdersPage(driver, base_url)

    user = build_bangladeshi_user(_unique_email(browser))
    auth.register(user)
    auth.login(user.email, user.password, expect_success=True)

    catalog.load_home()
    product_name, product_price = catalog.open_in_stock_product(index=0)
    cart.add_current_product_to_cart(expected_badge_count=1)
    cart.open_cart()

    invoice_number = checkout.complete_cash_on_delivery_checkout(house_number=user.house_number)
    assert invoice_number.startswith("INV-")

    orders.open_invoices()
    rows_text = orders.get_invoice_rows_text()
    matching_rows = [row for row in rows_text if invoice_number in row]
    assert matching_rows, f"Expected {invoice_number} in invoices table, got: {rows_text}"
    assert f"${product_price:.2f}" in matching_rows[0]

    orders.open_invoice_details(invoice_number)
    assert orders.get_detail_invoice_number() == invoice_number
    assert product_name in orders.get_detail_page_text()
    _log_step(browser, f"Verified invoice {invoice_number} in order history.")


@pytest.mark.e2e
@pytest.mark.validation
def test_form_input_validation(driver, base_url: str, browser: str) -> None:
    """Verify registration and login required-field, email-format, and password-length validation."""
    auth = AuthPage(driver, base_url)

    _log_step(browser, "Submitting empty registration form...")
    auth.submit_registration_inputs()
    assert "First name is required" in auth.get_field_error("first-name")
    assert "Last name is required" in auth.get_field_error("last-name")
    assert "Email is required" in auth.get_field_error("email")
    assert "Password is required" in auth.get_field_error("password")
    _log_step(browser, "Empty registration validation errors verified.")

    _log_step(browser, "Submitting invalid email format and short password...")
    auth.submit_registration_inputs(email="not-an-email", password="123")
    email_err = auth.get_field_error("email")
    pass_err = auth.get_field_error("password")
    assert "Email format is invalid" in email_err
    assert "Password must be minimal 6 characters long" in pass_err
    _log_step(browser, f"Invalid input errors verified: email={email_err!r}")

    _log_step(browser, "Submitting empty login form...")
    auth.submit_empty_login()
    assert "Email is required" in auth.get_field_error("email")
    assert "Password is required" in auth.get_field_error("password")
    _log_step(browser, "Empty login validation errors verified.")
