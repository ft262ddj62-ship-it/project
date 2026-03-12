from __future__ import annotations

"""
Глобальная конфигурация pytest и общие фикстуры.
"""

import logging
import os
from collections.abc import Generator

import pytest
from dotenv import load_dotenv

from src.config import Config, config


def pytest_configure(config: pytest.Config) -> None:  # type: ignore[unused-argument]
    """Настроить pytest до начала сбора тестов.

    Args:
        config: Объект конфигурации pytest.
    """
    # Загрузить переменные окружения из .env перед запуском тестов
    load_dotenv(override=False)

    # Базовая настройка логирования
    log_level_str: str = os.getenv("LOG_LEVEL", "INFO").upper()
    log_level = getattr(logging, log_level_str, logging.INFO)

    logging.basicConfig(
        level=log_level,
        format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
    )


@pytest.fixture(scope="session")
def app_config() -> Config:
    """Предоставить общую конфигурацию приложения для тестов.

    Returns:
        Глобальный экземпляр конфигурации.
    """
    return config



