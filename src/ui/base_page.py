"""
Базовый объект страницы (Page Object) для UI‑тестов на Playwright.
"""

from __future__ import annotations

from typing import Optional

import allure
from playwright.sync_api import Locator, Page

from src.config import Config, config


class BasePage:
    """Базовый Page Object, предоставляющий общие операции Playwright."""

    def __init__(self, page: Page, cfg: Config | None = None) -> None:
        """Инициализировать базовую страницу.

        Args:
            page: Экземпляр `Page` Playwright.
            cfg: Необязательная переопределённая конфигурация.
        """
        self.page: Page = page
        self._config: Config = cfg if cfg is not None else config

    @property
    def base_url(self) -> str:
        """Вернуть базовый URL UI из конфигурации.

        Returns:
            Базовый URL тестируемого UI.
        """
        return self._config.ui_base_url

    @allure.step("Открыть URL: {relative_url}")
    def open(self, relative_url: str = "/") -> None:
        """Открыть страницу по относительному URL.

        Args:
            relative_url: Относительный URL для открытия (по умолчанию `/`).
        """
        target_url = f"{self.base_url.rstrip('/')}/{relative_url.lstrip('/')}"
        self.page.goto(target_url)

    @allure.step("Ожидать селектор: {selector}")
    def wait_for_selector(
        self,
        selector: str,
        *,
        timeout: float | None = None,
        state: str = "visible",
    ) -> Locator:
        """Ожидать появления элемента, соответствующего селектору.

        Args:
            selector: CSS‑ или текстовый селектор.
            timeout: Необязательный таймаут в миллисекундах.
            state: Желаемое состояние (например, "attached", "detached", "visible", "hidden").

        Returns:
            Объект `Locator` Playwright для найденного элемента.
        """
        locator: Locator = self.page.locator(selector)
        locator.wait_for(timeout=timeout, state=state)
        return locator

    @allure.step("Клик по элементу: {selector}")
    def click_element(self, selector: str, *, timeout: float | None = None) -> None:
        """Кликнуть по элементу, найденному по селектору.

        Args:
            selector: CSS‑ или текстовый селектор.
            timeout: Необязательный таймаут в миллисекундах.
        """
        self.wait_for_selector(selector, timeout=timeout)
        self.page.click(selector, timeout=timeout)

    @allure.step("Заполнить элемент: {selector}")
    def fill_element(
        self,
        selector: str,
        value: str,
        *,
        timeout: float | None = None,
    ) -> None:
        """Заполнить поле ввода указанным значением.

        Args:
            selector: CSS‑ или текстовый селектор поля ввода.
            value: Текст для ввода.
            timeout: Необязательный таймаут в миллисекундах.
        """
        self.wait_for_selector(selector, timeout=timeout)
        self.page.fill(selector, value, timeout=timeout)

    @allure.step("Получить текст элемента: {selector}")
    def get_text(self, selector: str, *, timeout: float | None = None) -> str:
        """Получить текстовое содержимое элемента.

        Args:
            selector: CSS‑ или текстовый селектор.
            timeout: Необязательный таймаут в миллисекундах.

        Returns:
            Текстовое содержимое элемента.
        """
        locator = self.wait_for_selector(selector, timeout=timeout)
        text: str = locator.inner_text(timeout=timeout)
        return text

    @allure.step("Проверить видимость элемента: {selector}")
    def is_visible(
        self,
        selector: str,
        *,
        timeout: float | None = None,
    ) -> bool:
        """Проверить, что элемент видим на странице.

        Args:
            selector: CSS‑ или текстовый селектор.
            timeout: Необязательный таймаут в миллисекундах.

        Returns:
            True, если элемент видим, иначе False.
        """
        try:
            locator = self.wait_for_selector(selector, timeout=timeout)
            return locator.is_visible()
        except Exception:
            return False

    def url(self) -> str:
        """Получить текущий URL страницы.

        Returns:
            Текущий URL в виде строки.
        """
        return self.page.url

    def title(self) -> str:
        """Получить заголовок (title) текущей страницы.

        Returns:
            Текущий заголовок страницы.
        """
        return self.page.title()

