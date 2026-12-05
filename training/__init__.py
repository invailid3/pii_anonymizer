"""Сборка набора данных и обучение модели (вехи M3–M4)."""

from .dataset import build_dataset, compute_stats, load_split, split_templates
from .nerel import NEREL_TO_SCHEMA, convert_nerel_document, load_nerel_split

__all__ = [
    "build_dataset",
    "compute_stats",
    "load_split",
    "split_templates",
    "NEREL_TO_SCHEMA",
    "convert_nerel_document",
    "load_nerel_split",
]

