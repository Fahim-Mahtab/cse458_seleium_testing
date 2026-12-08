"""Shopping Cart and Product Detail Page Object."""

from __future__ import annotations

import sys

from selenium.common.exceptions import StaleElementReferenceException, TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait

from pages.base_page import BasePage


class CartPage(BasePage):
    """Handles adding items from product detail pages and updating/removing cart items."""

    ADD_TO_CART_BTN = (By.CSS_SELECTOR, '[data-test="add-to-cart"]')
    NAV_CART = (By.CSS_SELECTOR, '[data-test="nav-cart"]')
    CART_BADGE = (By.CSS_SELECTOR, '[data-test="cart-quantity"]')
    CART_ROWS = (By.CSS_SELECTOR, "app-cart table tbody tr")
    CART_TITLES = (By.CSS_SELECTOR, 'app-cart [data-test="product-title"]')
    CART_QUANTITIES = (By.CSS_SELECTOR, 'app-cart [data-test="product-quantity"]')
    CART_TOTAL = (By.CSS_SELECTOR, '[data-test="cart-total"]')
    PROCEED_STEP_1 = (By.CSS_SELECTOR, '[data-test="proceed-1"]')

    def add_current_product_to_cart(self, expected_badge_count: int) -> None:
        self.click(self.ADD_TO_CART_BTN)
        self.wait.until(
            lambda d: self.find_visible(self.CART_BADGE).text.strip() == str(expected_badge_count)
        )

    def open_cart(self) -> None:
        self.click(self.NAV_CART)
        self.find_visible(self.PROCEED_STEP_1)
        self.wait.until(lambda d: len(d.find_elements(*self.CART_ROWS)) > 0)

    def get_cart_item_titles(self) -> list[str]:
        return [el.text.strip() for el in self.driver.find_elements(*self.CART_TITLES)]

    def update_item_quantity(self, row_index: int, quantity: int) -> None:
        previous_total = self.get_cart_total()
        modifier = Keys.COMMAND if sys.platform == "darwin" else Keys.CONTROL
        for attempt in range(2):
            qty_inputs = self.driver.find_elements(*self.CART_QUANTITIES)
            target = qty_inputs[row_index]
            self.scroll_into_view(target)
            target.click()
            target.send_keys(modifier, "a")
            target.send_keys(str(quantity))
            target.send_keys(Keys.ENTER)
            try:
                WebDriverWait(
                    self.driver,
                    8,
                    ignored_exceptions=(StaleElementReferenceException,),
                ).until(lambda d: self.get_cart_total() != previous_total)
                return
            except TimeoutException:
                if attempt == 1:
                    raise

    def remove_item(self, row_index: int) -> None:
        initial_count = len(self.driver.find_elements(*self.CART_ROWS))
        delete_locator = (
            By.CSS_SELECTOR,
            f"app-cart table tbody tr:nth-of-type({row_index + 1}) a.btn-danger",
        )
        for attempt in range(2):
            try:
                self.click(delete_locator)
                break
            except StaleElementReferenceException:
                if attempt == 1:
                    raise
        self.wait.until(lambda d: len(d.find_elements(*self.CART_ROWS)) == initial_count - 1)

    def get_cart_total(self) -> float:
        text = self.find_visible(self.CART_TOTAL).text.replace("$", "").strip()
        return float(text)
