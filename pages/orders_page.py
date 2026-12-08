"""Order History / Invoices Page Object."""

from __future__ import annotations

from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class OrdersPage(BasePage):
    """Handles /account/invoices and individual invoice detail verification."""

    INVOICE_ROWS = (By.CSS_SELECTOR, "table tbody tr")
    INVOICE_NUMBER_FIELD = (By.CSS_SELECTOR, '[data-test="invoice-number"]')

    def open_invoices(self) -> None:
        self.open("/account/invoices")
        self.wait.until(lambda d: len(d.find_elements(*self.INVOICE_ROWS)) > 0)

    def get_invoice_rows_text(self) -> list[str]:
        return [row.text.strip() for row in self.driver.find_elements(*self.INVOICE_ROWS)]

    def open_invoice_details(self, invoice_number: str) -> None:
        rows = self.driver.find_elements(*self.INVOICE_ROWS)
        for row in rows:
            if invoice_number in row.text:
                details_link = row.find_element(By.CSS_SELECTOR, "a")
                self.scroll_into_view(details_link)
                details_link.click()
                self.wait_for_url_contains("/account/invoices/")
                self.wait.until(
                    lambda d: bool(
                        (self.find_visible(self.INVOICE_NUMBER_FIELD).get_attribute("value") or "").strip()
                    )
                )
                return
        raise AssertionError(f"Invoice {invoice_number} not found in order history.")

    def get_detail_invoice_number(self) -> str:
        return (self.find_visible(self.INVOICE_NUMBER_FIELD).get_attribute("value") or "").strip()

    def get_detail_page_text(self) -> str:
        self.find_visible(self.INVOICE_NUMBER_FIELD)
        return self.find_visible((By.CSS_SELECTOR, "app-details, main")).text
