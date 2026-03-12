"""
API‑тесты для эндпоинтов /pet Swagger Petstore 3.
"""

from __future__ import annotations

import allure
import pytest

from src.api.models import ApiResponse, Pet, PetStatus, Category, Tag
from src.api.pet_client import PetClient


@pytest.mark.api
@allure.title("Создание нового питомца")
def test_create_pet(new_pet: Pet) -> None:
    """Проверить, что новый питомец успешно создаётся.

    Тест использует фикстуру `new_pet`, которая создаёт и валидирует питомца через API.
    """
    assert new_pet.id is not None, "ID питомца должен быть присвоен API."
    assert new_pet.name.startswith(
        "test-pet-"
    ), "Имя питомца должно соответствовать тестовому шаблону."
    assert new_pet.status == PetStatus.AVAILABLE


@pytest.mark.api
@allure.title("Получение существующего питомца по ID")
def test_get_pet_by_id(
    pet_client: PetClient,
    new_pet: Pet,
) -> None:
    """Проверить, что существующий питомец может быть получен по ID."""
    with allure.step("Получить питомца по ID"):
        retrieved: Pet = pet_client.get_pet(new_pet.id or 0)

    assert retrieved.id == new_pet.id
    assert retrieved.name == new_pet.name
    assert retrieved.status == new_pet.status


@pytest.mark.api
@allure.title("Удаление питомца и проверка его отсутствия")
def test_delete_pet(
    pet_client: PetClient,
    new_pet: Pet,
) -> None:
    """E2E‑сценарий удаления: удалить питомца и убедиться, что его больше нет."""
    pet_id = new_pet.id
    assert pet_id is not None, "У питомца должен быть ID для сценария удаления."

    with allure.step("Удалить питомца"):
        response = pet_client.delete_pet(pet_id)

    assert response.status_code == 200
    assert (
        response.text == "Pet deleted"
    ), f"Ожидали текст 'Pet deleted', но получили: {response.text}"

    with allure.step("Попробовать получить удалённого питомца и ожидать 404"):
        # Мы намеренно ожидаем, что вызов завершится статусом != 200.
        # Чтобы переиспользовать базовый клиент, вызываем его приватный метод `_request`.
        # В реальном фреймворке можно было бы выделить для этого отдельный публичный метод.
        try:
            pet_client._request(  # type: ignore[attr-defined]
                method="GET",
                path=f"/pet/{pet_id}",
                expected_status=404,
                response_model=None,
            )
        except AssertionError as exc:
            pytest.fail(
                f"Ожидали статус 404 при запросе удалённого питомца, получили другой статус: {exc}"
            )


@pytest.mark.api
@allure.title("Создание питомца с категорией и тегами")
def test_create_pet_with_category_and_tags(
    pet_client: PetClient, _pet_id_counter: callable
) -> None:
    """Проверить создание питомца с заполненными полями `category` и `tags`."""
    pet_id = _pet_id_counter()
    pet = Pet(
        id=pet_id,
        name=f"test-pet-full-{pet_id}",
        status=PetStatus.AVAILABLE,
        category={"id": 1, "name": "dogs"},
        photoUrls=["https://example.com/photo1.jpg"],
        tags=[{"id": 1, "name": "tag1"}],
    )

    with allure.step("Создать питомца с категорией и тегами"):
        created = pet_client.create_pet(pet)

    assert created.category is not None
    assert created.category.name == "dogs"
    assert created.tags is not None
    assert any(tag.name == "tag1" for tag in created.tags)


@pytest.mark.api
@allure.title("Запрос несуществующего питомца возвращает 404")
def test_get_non_existing_pet_returns_404(pet_client: PetClient) -> None:
    """Проверить, что запрос несуществующего питомца возвращает HTTP 404."""
    non_existing_id = 999999999

    with allure.step("Сделать запрос питомца с несуществующим ID и ожидать 404"):
        try:
            pet_client._request(  # type: ignore[attr-defined]
                method="GET",
                path=f"/pet/{non_existing_id}",
                expected_status=404,
                response_model=None,
            )
        except AssertionError as exc:
            pytest.fail(
                f"Ожидали статус 404 для несуществующего питомца, получили другой статус: {exc}"
            )
