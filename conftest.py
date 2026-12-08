"""Cross-browser pytest configuration, WebDriver factory, and failure screenshots."""

from __future__ import annotations

import os
import re
from pathlib import Path
from urllib.parse import urlparse

import pytest
from selenium import webdriver


def _validate_base_url(raw_url: str) -> str:
    parsed = urlparse(raw_url.strip())
    is_local_http = parsed.scheme == "http" and parsed.hostname in {"localhost", "127.0.0.1", "::1"}
    if not parsed.netloc or (parsed.scheme != "https" and not is_local_http):
        raise ValueError(
            f"Unsafe BASE_URL {raw_url!r}: only https:// or local http://localhost URLs are allowed."
        )
    return raw_url.strip().rstrip("/")


BASE_URL = _validate_base_url(os.getenv("BASE_URL", "https://practicesoftwaretesting.com"))
SUPPORTED_BROWSERS = ("chrome", "firefox", "edge")
SCREENSHOT_DIR = Path(__file__).parent / "reports" / "screenshots"


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption(
        "--browsers",
        action="store",
        default="chrome,firefox,edge",
        help="Comma-separated list of browsers to run against (chrome,firefox,edge).",
    )
    parser.addoption(
        "--headed",
        action="store_true",
        default=False,
        help="Run browsers with visible UI instead of headless mode.",
    )


def pytest_generate_tests(metafunc: pytest.Metafunc) -> None:
    if "browser" in metafunc.fixturenames:
        raw = metafunc.config.getoption("--browsers")
        browsers = [b.strip().lower() for b in raw.split(",") if b.strip()]
        invalid = [b for b in browsers if b not in SUPPORTED_BROWSERS]
        if invalid:
            raise pytest.UsageError(
                f"Unsupported browser(s): {invalid}. Choose from {SUPPORTED_BROWSERS}."
            )
        metafunc.parametrize("browser", browsers)


def _build_driver(browser: str, headed: bool) -> webdriver.Remote:
    if browser == "chrome":
        options = webdriver.ChromeOptions()
        if not headed:
            options.add_argument("--headless=new")
        options.add_argument("--window-size=1920,1080")
        return webdriver.Chrome(options=options)

    if browser == "firefox":
        options = webdriver.FirefoxOptions()
        if not headed:
            options.add_argument("-headless")
        driver = webdriver.Firefox(options=options)
        driver.set_window_size(1920, 1080)
        return driver

    if browser == "edge":
        options = webdriver.EdgeOptions()
        if not headed:
            options.add_argument("--headless=new")
        options.add_argument("--window-size=1920,1080")
        return webdriver.Edge(options=options)

    raise ValueError(f"Unsupported browser: {browser}")


@pytest.fixture
def base_url() -> str:
    return BASE_URL


@pytest.fixture
def driver(request: pytest.FixtureRequest, browser: str):
    """Launch a clean WebDriver session for the requested browser."""
    headed = bool(request.config.getoption("--headed"))
    drv = _build_driver(browser, headed=headed)
    drv.set_page_load_timeout(30)
    yield drv
    drv.quit()


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo):
    """Save a PNG screenshot on test failure for cross-browser debugging."""
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" and report.failed:
        drv = item.funcargs.get("driver")
        if drv is not None:
            SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
            safe_name = re.sub(r"[^A-Za-z0-9_.-]+", "_", item.nodeid)
            screenshot_path = SCREENSHOT_DIR / f"{safe_name}.png"
            try:
                drv.save_screenshot(str(screenshot_path))
            except Exception:
                pass
