"""Shared base Page Object with explicit waits and cross-browser interaction helpers."""

from __future__ import annotations

from selenium.common.exceptions import ElementClickInterceptedException
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait


class BasePage:
    """Base helper providing explicit WebDriverWait actions."""

    def __init__(self, driver: WebDriver, base_url: str, timeout: int = 15) -> None:
        self.driver = driver
        self.base_url = base_url.rstrip("/")
        self.wait = WebDriverWait(driver, timeout)

    def open(self, path: str = "/") -> None:
        normalized = path if path.startswith("/") else f"/{path}"
        self.driver.get(f"{self.base_url}{normalized}")

    def find_visible(self, locator: tuple[str, str]) -> WebElement:
        return self.wait.until(EC.visibility_of_element_located(locator))

    def find_present(self, locator: tuple[str, str]) -> WebElement:
        return self.wait.until(EC.presence_of_element_located(locator))

    def click(self, locator: tuple[str, str]) -> None:
        element = self.wait.until(EC.element_to_be_clickable(locator))
        self.scroll_into_view(element)
        try:
            element.click()
        except ElementClickInterceptedException:
            # Fallback if a sticky header or transient overlay briefly overlaps the target.
            self.driver.execute_script("arguments[0].click();", element)

    def type_text(self, locator: tuple[str, str], value: str, clear_first: bool = True) -> None:
        element = self.find_visible(locator)
        self.scroll_into_view(element)
        if clear_first:
            element.clear()
        element.send_keys(value)

    def select_by_value(self, locator: tuple[str, str], value: str) -> None:
        element = self.find_visible(locator)
        self.scroll_into_view(element)
        Select(element).select_by_value(value)

    def scroll_into_view(self, element: WebElement) -> None:
        self.driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center', inline: 'nearest'});",
            element,
        )

    def wait_for_url_contains(self, fragment: str) -> None:
        self.wait.until(EC.url_contains(fragment))

    @staticmethod
    def by_data_test(name: str) -> tuple[str, str]:
        return (By.CSS_SELECTOR, f'[data-test="{name}"]')
