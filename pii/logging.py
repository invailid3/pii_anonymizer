"""Настройка логирования."""

from __future__ import annotations

import logging

DEFAULT_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"


def setup_logging(level: str = "INFO", fmt: str = DEFAULT_FORMAT) -> None:
    """Настроить корневой логгер с заданным уровнем и форматом."""
    logging.basicConfig(level=level.upper(), format=fmt)
