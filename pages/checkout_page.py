"""Multi-step Checkout Page Object."""

from __future__ import annotations

import re

from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from pages.base_page import BasePage


class CheckoutPage(BasePage):
    """Handles Cart -> Sign-in -> Billing Address -> Payment -> Order Confirmation."""

    PROCEED_1 = (By.CSS_SELECTOR, '[data-test="proceed-1"]')
    PROCEED_2 = (By.CSS_SELECTOR, '[data-test="proceed-2"]')
    PROCEED_3 = (By.CSS_SELECTOR, '[data-test="proceed-3"]')
    STREET = (By.CSS_SELECTOR, 'app-address [data-test="street"]')
    HOUSE_NUMBER = (By.CSS_SELECTOR, 'app-address [data-test="house_number"]')
    PAYMENT_METHOD = (By.CSS_SELECTOR, '[data-test="payment-method"]')
    FINISH_BTN = (By.CSS_SELECTOR, '[data-test="finish"]')
    PAYMENT_SUCCESS = (By.CSS_SELECTOR, '[data-test="payment-success-message"]')
    ORDER_CONFIRMATION = (By.CSS_SELECTOR, "#order-confirmation")

    def complete_cash_on_delivery_checkout(self, house_number: str = "12") -> str:
        """Complete all checkout steps and return the generated invoice number."""
        self.click(self.PROCEED_1)
        self.click(self.PROCEED_2)

        # Wait for Angular to populate the async profile address before filling house_number,
        # otherwise the profile patch resets house_number back to empty.
        self.wait.until(
            lambda d: bool((self.find_visible(self.STREET).get_attribute("value") or "").strip())
        )
        house_input = self.find_visible(self.HOUSE_NUMBER)
        if not house_input.get_attribute("value"):
            house_input.send_keys(house_number)
        self.click(self.PROCEED_3)

        self.select_by_value(self.PAYMENT_METHOD, "cash-on-delivery")
        # First finish click submits payment; second click confirms the order and creates the invoice.
        self.click(self.FINISH_BTN)
        self.find_visible(self.PAYMENT_SUCCESS)

        # Wait briefly for the layout shift after the success banner before the second Confirm click,
        # and retry once if the first confirmation click occurred mid-transition.
        for _ in range(2):
            self.click(self.FINISH_BTN)
            try:
                confirmation_el = WebDriverWait(self.driver, 6).until(
                    EC.visibility_of_element_located(self.ORDER_CONFIRMATION)
                )
                break
            except TimeoutException:
                continue
        else:
            confirmation_el = self.find_visible(self.ORDER_CONFIRMATION)

        confirmation_text = confirmation_el.text.strip()
        match = re.search(r"(INV-\d+)", confirmation_text)
        if not match:
            raise AssertionError(
                f"Expected invoice number in confirmation text, got: {confirmation_text!r}"
            )
        return match.group(1)
