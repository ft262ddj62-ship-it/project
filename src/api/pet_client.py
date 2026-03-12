"""
API‑клиент для эндпоинтов /pet Swagger Petstore 3.
"""

from __future__ import annotations

from typing import Any, Dict

import allure

from src.api.base_client import BaseApiClient
from src.api.models import ApiResponse, Pet


class PetClient(BaseApiClient):
    """Клиент для взаимодействия с эндпоинтами `/pet` Petstore."""

    @allure.step("Создать нового питомца")
    def create_pet(self, pet: Pet) -> Pet:
        """Создать нового питомца.

        Args:
            pet: Модель `Pet` с данными, которые нужно отправить в запросе.

        Returns:
            Созданный экземпляр `Pet` из ответа API.
        """
        payload: Dict[str, Any] = pet.model_dump(mode="json", exclude_none=True)
        return self._request(
            method="POST",
            path="/pet",
            expected_status=200,
            json_body=payload,
            response_model=Pet,
        )

    @allure.step("Получить питомца по ID: {pet_id}")
    def get_pet(self, pet_id: int) -> Pet:
        """Получить питомца по его идентификатору.

        Args:
            pet_id: Уникальный идентификатор питомца.

        Returns:
            Экземпляр `Pet`, отражающий текущее состояние питомца.
        """
        return self._request(
            method="GET",
            path=f"/pet/{pet_id}",
            expected_status=200,
            response_model=Pet,
        )

    @allure.step("Удалить питомца по ID: {pet_id}")
    def delete_pet(self, pet_id: int) -> ApiResponse:
        """Удалить питомца по его идентификатору.

        Args:
            pet_id: Уникальный идентификатор питомца, которого нужно удалить.

        Returns:
            Модель `ApiResponse` с деталями удаления.
        """
        return self._request(
            method="DELETE",
            path=f"/pet/{pet_id}",
            expected_status=200,
            #response_model=ApiResponse,
        )


