"""Типы данных для результатов детекции."""

from __future__ import annotations

import dataclasses

# Источники детекции.
METHOD_RULE = "rule"
METHOD_MODEL = "model"


@dataclasses.dataclass
class Span:
    """Фрагмент текста, найденный детектором.

    Attributes:
        type: тип сущности (значение ``pii.schema.EntityType``).
        start: индекс начала фрагмента (включительно).
        end: индекс конца фрагмента (исключительно).
        confidence: уверенность в диапазоне ``0..1``.
        method: источник детекции (``rule`` или ``model``).
        text: найденный текст (для удобства отладки).
    """

    type: str
    start: int
    end: int
    confidence: float = 1.0
    method: str = METHOD_RULE
    text: str = ""

    @property
    def length(self) -> int:
        return self.end - self.start


__all__ = ["Span", "METHOD_RULE", "METHOD_MODEL"]
