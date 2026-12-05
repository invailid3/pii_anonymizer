"""Генерация синтетических данных (веха M2)."""

from .dataset import bio_annotate, generate_dataset, to_jsonl
from .templates import NEGATIVE_TEMPLATES, TEMPLATES, render

__all__ = [
    "bio_annotate",
    "generate_dataset",
    "to_jsonl",
    "TEMPLATES",
    "NEGATIVE_TEMPLATES",
    "render",
]

