"""
Объект главной страницы для примера локального сайта.
"""

from __future__ import annotations

import allure
from playwright.sync_api import Page

from src.ui.base_page import BasePage


class MainPage(BasePage):
    """Главная страница локального сайта, который мы тестируем.

    В примере предполагается простой лендинг или страница авторизации.
    """

    # Пример локаторов (нужно подстроить под реальное приложение)
    _title_selector: str = "h1"
    _login_button_selector: str = "button#login-btn"

    def __init__(self, page: Page) -> None:
        """Инициализировать объект главной страницы.

        Args:
            page: Экземпляр `Page` Playwright.
        """
        super().__init__(page)

    @allure.step("Открыть главную страницу")
    def open_main_page(self) -> None:
        """Открыть корневой путь локального сайта."""
        self.open("/")

    @allure.step("Клик по кнопке логина")
    def click_login_button(self) -> None:
        """Кликнуть по кнопке логина на главной странице."""
        self.click_element(self._login_button_selector)

    @allure.step("Получить текст заголовка главной страницы")
    def get_header_text(self) -> str:
        """Получить текст основного заголовка.

        Returns:
            Текстовое содержимое элемента‑заголовка.
        """
        return self.get_text(self._title_selector)


