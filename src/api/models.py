"""
Pydantic‑модели для сущностей Swagger Petstore 3.
"""

from __future__ import annotations

from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, Field


class PetStatus(str, Enum):
    """Перечисление возможных статусов питомца."""

    AVAILABLE = "available"
    PENDING = "pending"
    SOLD = "sold"


class Category(BaseModel):
    """Модель категории питомца."""

    id: Optional[int] = Field(
        default=None, description="Уникальный идентификатор категории."
    )
    name: str = Field(..., description="Название категории.")


class Tag(BaseModel):
    """Модель тега питомца."""

    id: Optional[int] = Field(
        default=None, description="Уникальный идентификатор тега."
    )
    name: str = Field(..., description="Название тега.")


class Pet(BaseModel):
    """Модель Pet из Swagger Petstore 3.

    Атрибуты:
        id: Уникальный идентификатор питомца.
        name: Имя питомца.
        status: Статус доступности питомца.
        category: Категория питомца.
        photoUrls: Список ссылок на фото.
        tags: Необязательный список тегов питомца.
    """

    id: Optional[int] = Field(
        default=None, description="Уникальный идентификатор питомца."
    )
    name: str = Field(..., description="Имя питомца.")
    status: PetStatus = Field(..., description="Статус питомца.")
    category: Optional[Category] = Field(
        default=None,
        description="Категория, к которой относится питомец.",
    )
    photoUrls: List[str] = Field(
        default_factory=list,
        description="Ссылки на фотографии питомца.",
    )
    tags: Optional[List[Tag]] = Field(
        default=None,
        description="Необязательные теги питомца.",
    )


class ApiResponse(BaseModel):
    """Общая модель ответа API, используемая некоторыми эндпоинтами Petstore."""

    code: int = Field(..., description="Код ответа.")
    type: str | None = Field(default=None, description="Тип ответа.")
    message: str | None = Field(default=None, description="Человекочитаемое сообщение.")
