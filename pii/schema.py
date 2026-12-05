"""Схема разметки BIO и типы сущностей (design §3)."""

from __future__ import annotations

from enum import Enum


class EntityType(str, Enum):
    """Типы обнаруживаемых персональных данных (design §3)."""

    PER = "PER"
    ADDR = "ADDR"
    ORG = "ORG"
    DATE = "DATE"
    PHONE = "PHONE"
    EMAIL = "EMAIL"
    URL = "URL"
    IP = "IP"
    PASSPORT = "PASSPORT"
    SNILS = "SNILS"
    INN = "INN"
    CARD = "CARD"
    ACCOUNT = "ACCOUNT"
    CAR_PLATE = "CAR_PLATE"


# Метка "вне сущности".
OUTSIDE = "O"


def b_label(entity_type: str) -> str:
    """BIO-метка начала сущности: ``B-<TYPE>``."""
    return f"B-{entity_type}"


def i_label(entity_type: str) -> str:
    """BIO-метка продолжения сущности: ``I-<TYPE>``."""
    return f"I-{entity_type}"


def all_labels() -> list[str]:
    """Полный список меток: ``O`` + ``B-*``/``I-*`` для каждого типа."""
    labels = [OUTSIDE]
    for entity_type in EntityType:
        labels.append(b_label(entity_type.value))
        labels.append(i_label(entity_type.value))
    return labels


# Обратное отображение BIO-метки в тип сущности.
LABEL_TO_TYPE: dict[str, str] = {}
for _t in EntityType:
    LABEL_TO_TYPE[b_label(_t.value)] = _t.value
    LABEL_TO_TYPE[i_label(_t.value)] = _t.value


def label_to_type(label: str) -> str | None:
    """Вернуть тип сущности по BIO-метке (``None`` для ``O``)."""
    if label == OUTSIDE:
        return None
    return LABEL_TO_TYPE.get(label)


__all__ = [
    "EntityType",
    "OUTSIDE",
    "b_label",
    "i_label",
    "all_labels",
    "LABEL_TO_TYPE",
    "label_to_type",
]
