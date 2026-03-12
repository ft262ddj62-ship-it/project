"""
Pytest‑фикстуры для UI‑тестов (Playwright).
"""

from __future__ import annotations

from collections.abc import Generator

import allure
import pytest
from playwright.sync_api import Browser, BrowserContext, Page, sync_playwright

from src.config import Config
from src.ui.main_page import MainPage


@pytest.fixture(scope="session")
def playwright_browser(app_config: Config) -> Generator[Browser, None, None]:
    """Предоставить экземпляр браузера Playwright на время сессии тестов.

    Args:
        app_config: Глобальная конфигурация.

    Yields:
        Экземпляр браузера Playwright (`Browser`).
    """
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=app_config.playwright_headless)
        yield browser
        browser.close()


@pytest.fixture
def browser_context(
    playwright_browser: Browser,
) -> Generator[BrowserContext, None, None]:
    """Предоставить новый контекст браузера для каждого теста.

    Args:
        playwright_browser: Общий экземпляр браузера.

    Yields:
        Новый экземпляр `BrowserContext`.
    """
    context = playwright_browser.new_context()
    try:
        yield context
    finally:
        context.close()


@pytest.fixture
def page(browser_context: BrowserContext) -> Generator[Page, None, None]:
    """Предоставить новую вкладку (страницу) браузера для каждого теста.

    Args:
        browser_context: Контекст браузера, в котором создаётся страница.

    Yields:
        Новый экземпляр `Page` Playwright.
    """
    page = browser_context.new_page()
    try:
        yield page
    finally:
        page.close()


@pytest.fixture
def main_page(page: Page) -> MainPage:
    """Предоставить инициализированный экземпляр `MainPage`.

    Args:
        page: Экземпляр `Page` Playwright.

    Returns:
        Экземпляр `MainPage`.
    """
    return MainPage(page)


@pytest.fixture(autouse=True)
def attach_screenshot_on_failure(
    request: pytest.FixtureRequest,
    page: Page,
) -> Generator[None, None, None]:
    """Автоматически прикреплять скриншот в Allure при падении теста.

    Args:
        request: Объект запроса pytest.
        page: Текущая страница Playwright.

    Yields:
        None.
    """
    yield
    # После теста: если он упал, прикрепить скриншот
    rep_call = getattr(request.node, "rep_call", None)
    if rep_call is not None and getattr(rep_call, "failed", False):
        with allure.step("Прикрепить скриншот при падении теста"):
            screenshot_bytes = page.screenshot(full_page=True)
            allure.attach(
                screenshot_bytes,
                name=f"screenshot-{request.node.name}",
                attachment_type=allure.attachment_type.PNG,
            )


def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo) -> None:
    """Хук, добавляющий результат выполнения теста в объект item для использования в фикстурах.

    Args:
        item: Объект теста.
        call: Информация о вызове.
    """
    if "page" in item.fixturenames:
        setattr(item, f"rep_{call.when}", call)
