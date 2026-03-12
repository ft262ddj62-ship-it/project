"""
Pytest‑фикстуры для API‑тестов.
"""

from __future__ import annotations

import itertools
from collections.abc import Generator
from typing import Callable

import allure
import pytest

from src.api.models import Pet, PetStatus
from src.api.pet_client import PetClient
from src.config import Config


@pytest.fixture(scope="session")
def pet_client(app_config: Config) -> PetClient:
    """Предоставить экземпляр `PetClient` для API‑тестов.

    Args:
        app_config: Глобальная конфигурация приложения.

    Returns:
        Инициализированный `PetClient`.
    """
    return PetClient(
        base_url=app_config.api_base_url,
        timeout=app_config.request_timeout,
        cfg=app_config,
    )


@pytest.fixture(scope="session")
def _pet_id_counter() -> Callable[[], int]:
    """Простой генератор увеличивающихся идентификаторов для питомцев.

    Returns:
        Функция, возвращающая новый целочисленный ID при каждом вызове.
    """
    counter = itertools.count(start=1)

    def _next_id() -> int:
        return next(counter)

    return _next_id


@pytest.fixture
def new_pet(
    pet_client: PetClient,
    _pet_id_counter: Callable[[], int],
) -> Generator[Pet, None, None]:
    """Создать питомца перед тестом и гарантированно удалить его после.

    Данная фикстура демонстрирует корректный setup/teardown для ресурсов API.

    Args:
        pet_client: API‑клиент для Petstore.
        _pet_id_counter: Генератор возрастающих идентификаторов.

    Yields:
        Созданный экземпляр модели `Pet`.
    """
    pet_id = _pet_id_counter()
    pet = Pet(
        id=pet_id,
        name=f"test-pet-{pet_id}",
        status=PetStatus.AVAILABLE,
        photoUrls=[],
        tags=[],
    )

    with allure.step("Создать питомца через фикстуру"):
        created_pet = pet_client.create_pet(pet)

    try:
        yield created_pet
    finally:
        with allure.step("Teardown: удалить питомца, созданного фикстурой"):
            try:
                pet_client.delete_pet(created_pet.id or pet_id)
            except AssertionError:
                # Питомец мог быть уже удалён в самом тесте — игнорируем эту ошибку.
                pass
