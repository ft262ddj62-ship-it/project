"""
Конфигурация приложения, загружаемая из переменных окружения.

При наличии файла .env значения подхватываются с помощью python-dotenv.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Final

from dotenv import load_dotenv

# Загрузить переменные из .env один раз при импорте модуля
load_dotenv(override=False)


@dataclass(frozen=True)
class Config:
    """Конфигурация приложения.

    Атрибуты:
        api_base_url: Базовый URL для тестируемого API.
        ui_base_url: Базовый URL для тестируемого UI.
        request_timeout: Таймаут HTTP-запросов по умолчанию (в секундах).
        log_level: Уровень логирования (например, "INFO").
        playwright_headless: Флаг запуска Playwright в headless-режиме.
    """

    api_base_url: str
    ui_base_url: str
    request_timeout: int
    log_level: str
    playwright_headless: bool


def _str_to_bool(value: str | None, default: bool = True) -> bool:
    """Преобразовать строковое значение переменной окружения в bool.

    Args:
        value: Строковое значение для преобразования.
        default: Значение по умолчанию, если преобразование невозможно.

    Returns:
        Булево представление указанной строки.
    """
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "y", "on"}


def load_config() -> Config:
    """Загрузить конфигурацию из переменных окружения.

    Returns:
        Экземпляр конфигурации.
    """
    api_base_url: str = os.getenv(
        "API_BASE_URL",
        "https://petstore3.swagger.io/api/v3",
    )
    ui_base_url: str = os.getenv(
        "UI_BASE_URL",
        "http://localhost:8000",
    )
    request_timeout_str: str = os.getenv("REQUEST_TIMEOUT", "10")
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    playwright_headless_str: str | None = os.getenv("PLAYWRIGHT_HEADLESS")

    request_timeout: int = int(request_timeout_str)
    playwright_headless: bool = _str_to_bool(playwright_headless_str, default=True)

    return Config(
        api_base_url=api_base_url,
        ui_base_url=ui_base_url,
        request_timeout=request_timeout,
        log_level=log_level.upper(),
        playwright_headless=playwright_headless,
    )


# Синглтон-конфигурация, используемая во всём фреймворке
config: Final[Config] = load_config()



