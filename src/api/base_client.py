"""
Базовый API‑клиент с общей HTTP‑сессией и вспомогательными методами.
"""

from __future__ import annotations

import json
import logging
from typing import Any, Dict, Optional, Type, TypeVar

import allure
import requests
from pydantic import BaseModel

from src.config import Config, config

logger = logging.getLogger(__name__)

T = TypeVar("T", bound=BaseModel)


class BaseApiClient:
    """Базовый класс для всех API‑клиентов.

    Предоставляет общую `requests.Session`, работу с базовым URL,
    логирование, обработку ошибок и валидацию ответов.
    """

    def __init__(
        self,
        base_url: str | None = None,
        *,
        timeout: int | None = None,
        cfg: Config | None = None,
    ) -> None:
        """Инициализировать базовый API‑клиент.

        Args:
            base_url: Необязательный базовый URL; по умолчанию берётся из конфигурации.
            timeout: Необязательный таймаут запросов в секундах.
            cfg: Необязательный экземпляр конфигурации.
        """
        self._config: Config = cfg if cfg is not None else config
        self._base_url: str = base_url or self._config.api_base_url
        self._timeout: int = (
            timeout if timeout is not None else self._config.request_timeout
        )
        self._session: requests.Session = requests.Session()
        # Явно просим у сервера JSON-ответы
        self._session.headers.update(
            {
                "Content-Type": "application/json",
                "Accept": "application/json",
            },
        )

    @property
    def session(self) -> requests.Session:
        """Вернуть внутреннюю HTTP‑сессию.

        Returns:
            Общий экземпляр `requests.Session`.
        """
        return self._session

    def _build_url(self, path: str) -> str:
        """Построить полный URL из базового URL и относительного пути.

        Args:
            path: Относительный путь, например "/pet/1".

        Returns:
            Полный URL‑адрес.
        """
        return f"{self._base_url.rstrip('/')}/{path.lstrip('/')}"

    @allure.step("Выполнить {method} запрос к {path}")
    def _request(
        self,
        method: str,
        path: str,
        *,
        expected_status: int,
        params: Optional[Dict[str, str]] = None,
        json_body: Optional[Dict[str, Any]] = None,
        response_model: Optional[Type[T]] = None,
    ) -> T | requests.Response:
        """Выполнить HTTP‑запрос и при необходимости провалидировать JSON‑ответ.

        Args:
            method: HTTP‑метод (GET, POST, DELETE и т.д.).
            path: Относительный путь запроса.
            expected_status: Ожидаемый HTTP‑код ответа.
            params: Необязательные query‑параметры.
            json_body: Необязательное JSON‑тело запроса.
            response_model: Необязательный класс Pydantic‑модели для валидации ответа.

        Returns:
            Экземпляр Pydantic‑модели, если указан `response_model`,
            иначе «сырой» объект `requests.Response`.

        Raises:
            AssertionError: Если код ответа не совпадает с ожидаемым.
        """
        url = self._build_url(path)
        logger.debug(
            "Request: %s %s | params=%s body=%s",
            method,
            url,
            params,
            (
                json.dumps(json_body, ensure_ascii=False)
                if json_body is not None
                else None
            ),
        )

        response = self._session.request(
            method=method.upper(),
            url=url,
            params=params,
            json=json_body,
            timeout=self._timeout,
        )

        logger.debug(
            "Response: %s %s | status=%s body=%s",
            method,
            url,
            response.status_code,
            response.text,
        )

        with allure.step("Проверка HTTP‑кода ответа"):
            assert (
                response.status_code == expected_status
            ), f"Expected status {expected_status}, got {response.status_code}: {response.text}"

        if response_model is not None:
            with allure.step(f"Парсинг ответа в модель {response_model.__name__}"):
                try:
                    data = response.json()
                except ValueError as exc:
                    # Сервер вернул не-JSON, хотя мы ожидали JSON
                    raise AssertionError(
                        f"Ожидали JSON-ответ, но получили: {response.text}",
                    ) from exc
                return response_model.model_validate(data)

        return response
