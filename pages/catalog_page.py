"""Catalog Page Object for product search, category/brand filtering, sorting, and opening items."""

from __future__ import annotations

from selenium.common.exceptions import StaleElementReferenceException
from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class CatalogPage(BasePage):
    """Handles product browsing, keyword search, filters, and sorting on /."""

    PRODUCT_CARDS = (By.CSS_SELECTOR, 'a.card[data-test^="product-"]')
    PRODUCT_NAME = (By.CSS_SELECTOR, '[data-test="product-name"]')
    PRODUCT_PRICE = (By.CSS_SELECTOR, '[data-test="product-price"]')
    OUT_OF_STOCK_BADGE = (By.CSS_SELECTOR, '[data-test="out-of-stock"]')
    SEARCH_INPUT = (By.CSS_SELECTOR, '[data-test="search-query"]')
    SEARCH_SUBMIT = (By.CSS_SELECTOR, '[data-test="search-submit"]')
    SEARCH_RESET = (By.CSS_SELECTOR, '[data-test="search-reset"]')
    SORT_SELECT = (By.CSS_SELECTOR, '[data-test="sort"]')
    SEARCH_COMPLETED = (By.CSS_SELECTOR, '[data-test="search_completed"]')

    def load_home(self) -> None:
        self.open("/")
        self.wait.until(lambda d: len(d.find_elements(*self.PRODUCT_CARDS)) > 0)

    def search(self, query: str) -> None:
        self.type_text(self.SEARCH_INPUT, query)
        self.click(self.SEARCH_SUBMIT)
        self.find_present(self.SEARCH_COMPLETED)
        self.wait.until(lambda d: len(d.find_elements(*self.PRODUCT_CARDS)) > 0)

    def reset_search(self) -> None:
        previous_names = self.get_product_names()
        self.click(self.SEARCH_RESET)
        self.wait.until(
            lambda d: (names := self._safe_get_product_names()) and names != previous_names
        )

    @staticmethod
    def _xpath_literal(value: str) -> str:
        if "'" not in value:
            return f"'{value}'"
        if '"' not in value:
            return f'"{value}"'
        parts = value.split("'")
        return "concat(" + ", \"'\", ".join(f"'{p}'" for p in parts) + ")"

    def filter_by_category_name(self, category_name: str) -> None:
        before_names = self.get_product_names()
        checkbox_locator = (
            By.XPATH,
            f"//div[@id='filters']//label[normalize-space(.)={self._xpath_literal(category_name)}]/input[@type='checkbox']",
        )
        self.click(checkbox_locator)
        self.wait.until(
            lambda d: (names := self._safe_get_product_names()) and names != before_names
        )

    def sort_by(self, sort_value: str) -> None:
        before_names = self.get_product_names()
        self.select_by_value(self.SORT_SELECT, sort_value)
        self.wait.until(
            lambda d: (names := self._safe_get_product_names()) and names != before_names
        )

    def _safe_get_product_names(self) -> list[str]:
        try:
            return self.get_product_names()
        except StaleElementReferenceException:
            return []

    def get_product_names(self) -> list[str]:
        elements = self.driver.find_elements(*self.PRODUCT_NAME)
        return [el.text.strip() for el in elements if el.text.strip()]

    def get_product_prices(self) -> list[float]:
        elements = self.driver.find_elements(*self.PRODUCT_PRICE)
        return [float(el.text.replace("$", "").strip()) for el in elements if el.text.strip()]

    def open_in_stock_product(self, index: int = 0) -> tuple[str, float]:
        """Open the Nth in-stock product card and return (name, unit_price)."""
        self.wait.until(lambda d: len(d.find_elements(*self.PRODUCT_CARDS)) > 0)
        cards = self.driver.find_elements(*self.PRODUCT_CARDS)
        in_stock_cards = [
            card for card in cards if not card.find_elements(*self.OUT_OF_STOCK_BADGE)
        ]
        if len(in_stock_cards) <= index:
            raise AssertionError(
                f"Expected at least {index + 1} in-stock products, found {len(in_stock_cards)}."
            )
        target = in_stock_cards[index]
        name = target.find_element(*self.PRODUCT_NAME).text.strip()
        price_text = target.find_element(*self.PRODUCT_PRICE).text.replace("$", "").strip()
        self.scroll_into_view(target)
        target.click()
        self.find_visible(self.by_data_test("add-to-cart"))
        return name, float(price_text)
