"""
UI‑тесты для локального сайта с использованием Playwright.
"""

from __future__ import annotations

import allure
import pytest

from src.ui.main_page import MainPage


@pytest.mark.ui
@allure.title("Главная страница успешно загружается и имеет корректный title")
def test_main_page_loads(main_page: MainPage) -> None:
    """Проверить, что главная страница загружается и имеет непустой заголовок."""
    main_page.open_main_page()

    with allure.step("Проверить, что заголовок страницы не пустой"):
        title = main_page.title()
        assert isinstance(title, str)
        assert title.strip() != "", "Заголовок страницы не должен быть пустым."


@pytest.mark.ui
@allure.title("Клик по кнопке логина приводит к изменению URL или содержимого страницы")
def test_login_button_click(main_page: MainPage) -> None:
    """Проверить, что клик по кнопке логина меняет URL или содержимое страницы.

    Это демонстрационный тест; локаторы и проверки при необходимости
    нужно подстроить под реальное приложение.
    """
    main_page.open_main_page()
    initial_url = main_page.url()

    main_page.click_login_button()

    with allure.step(
        "Проверить изменение URL или содержимого после клика по кнопке логина"
    ):
        new_url = main_page.url()
        # Пример ожидания: навигация на /login или изменение URL
        assert (
            new_url != initial_url
        ), "URL должен измениться после клика по кнопке логина."


@pytest.mark.ui
@allure.title("Заголовок главной страницы соответствует ожидаемому тексту")
def test_main_page_header_text(main_page: MainPage) -> None:
    """Проверить, что текст основного заголовка на главной странице соответствует ожидаемому."""
    main_page.open_main_page()

    expected_header = "Добро пожаловать"

    with allure.step("Получить текст заголовка и сверить его с ожидаемым"):
        header_text = main_page.get_header_text()
        assert isinstance(header_text, str)
        assert (
            expected_header in header_text
        ), "Текст заголовка главной страницы не соответствует ожидаемому."


@pytest.mark.ui
@allure.title("Кнопка логина отображается на главной странице")
def test_login_button_is_visible(main_page: MainPage) -> None:
    """Проверить, что кнопка логина отображается на главной странице."""
    main_page.open_main_page()

    with allure.step("Убедиться, что кнопка логина видима"):
        # Используем внутренний локатор страницы напрямую
        assert main_page.is_visible(
            "button#login-btn"
        ), "Кнопка логина должна быть видимой на главной странице."
