"""Authentication Page Object covering Bangladeshi user registration and login."""

from __future__ import annotations

from dataclasses import dataclass
import os
import secrets

from selenium.webdriver.common.by import By

from pages.base_page import BasePage


@dataclass(frozen=True)
class UserProfile:
    """Test user profile using realistic Bangladeshi customer details."""

    first_name: str
    last_name: str
    dob: str
    country_code: str
    postal_code: str
    house_number: str
    street: str
    city: str
    state: str
    phone: str
    email: str
    password: str


def _resolve_test_password(password: str | None) -> str:
    if password is not None:
        return password
    return os.getenv("TEST_USER_PASSWORD") or f"Qa!1{secrets.token_urlsafe(12)}"


def build_bangladeshi_user(email: str, password: str | None = None) -> UserProfile:
    resolved_password = _resolve_test_password(password)
    return UserProfile(
        first_name="Rafiq",
        last_name="Ahmed",
        dob="1998-05-15",
        country_code="BD",
        postal_code="1205",
        house_number="12",
        street="Dhanmondi Road 27",
        city="Dhaka",
        state="Dhaka",
        phone="01711000000",
        email=email,
        password=resolved_password,
    )


class AuthPage(BasePage):
    """Handles /auth/register, /auth/login, and account verification."""

    NAV_MENU = (By.CSS_SELECTOR, '[data-test="nav-menu"]')
    NAV_SIGN_OUT = (By.CSS_SELECTOR, '[data-test="nav-sign-out"]')
    LOGIN_ERROR = (By.CSS_SELECTOR, '[data-test="login-error"]')
    PAGE_TITLE = (By.CSS_SELECTOR, '[data-test="page-title"]')

    def register(self, user: UserProfile) -> None:
        self.open("/auth/register")
        self.type_text(self.by_data_test("first-name"), user.first_name)
        self.type_text(self.by_data_test("last-name"), user.last_name)
        self.type_text(self.by_data_test("dob"), user.dob)
        self.select_by_value(self.by_data_test("country"), user.country_code)
        self.type_text(self.by_data_test("postal_code"), user.postal_code)
        self.type_text(self.by_data_test("house_number"), user.house_number)
        self.type_text(self.by_data_test("street"), user.street)
        self.type_text(self.by_data_test("city"), user.city)
        self.type_text(self.by_data_test("state"), user.state)
        self.type_text(self.by_data_test("phone"), user.phone)
        self.type_text(self.by_data_test("email"), user.email)
        self.type_text(self.by_data_test("password"), user.password)
        self.click(self.by_data_test("register-submit"))
        self.wait_for_url_contains("/auth/login")

    def login(self, email: str, password: str, expect_success: bool = True) -> None:
        self.open("/auth/login")
        self.type_text(self.by_data_test("email"), email)
        self.type_text(self.by_data_test("password"), password)
        self.click(self.by_data_test("login-submit"))
        if expect_success:
            self.wait_for_url_contains("/account")
            self.find_visible(self.NAV_MENU)

    def get_login_error(self) -> str:
        return self.find_visible(self.LOGIN_ERROR).text.strip()

    def get_logged_in_user_label(self) -> str:
        return self.find_visible(self.NAV_MENU).text.strip()

    def logout(self) -> None:
        self.click(self.NAV_MENU)
        self.click(self.NAV_SIGN_OUT)
        self.wait_for_url_contains("/auth/login")

    def submit_registration_inputs(self, email: str = "", password: str = "") -> None:
        """Open /auth/register, optionally fill email/password, and submit without other fields."""
        self.open("/auth/register")
        if email:
            self.type_text(self.by_data_test("email"), email)
        if password:
            self.type_text(self.by_data_test("password"), password)
        self.click(self.by_data_test("register-submit"))

    def submit_empty_login(self) -> None:
        """Open /auth/login and submit without entering credentials."""
        self.open("/auth/login")
        self.click(self.by_data_test("login-submit"))

    def get_field_error(self, field_name: str) -> str:
        """Return visible validation text for a form field's `<field>-error` element."""
        return self.find_visible(self.by_data_test(f"{field_name}-error")).text.strip()
