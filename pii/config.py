"""Конфигурация приложения: загрузка YAML поверх значений по умолчанию."""

from __future__ import annotations

import dataclasses
import pathlib
from typing import Any

import yaml

DEFAULT_SEED = 42
DEFAULT_LOG_LEVEL = "INFO"
DEFAULT_LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"


@dataclasses.dataclass
class LoggingConfig:
    """Настройки логирования."""

    level: str = DEFAULT_LOG_LEVEL
    format: str = DEFAULT_LOG_FORMAT

    @classmethod
    def from_mapping(cls, data: Any) -> "LoggingConfig":
        if not isinstance(data, dict):
            return cls()
        return cls(
            level=str(data.get("level", DEFAULT_LOG_LEVEL)),
            format=str(data.get("format", DEFAULT_LOG_FORMAT)),
        )


@dataclasses.dataclass
class Config:
    """Корневая конфигурация проекта."""

    seed: int = DEFAULT_SEED
    logging: LoggingConfig = dataclasses.field(default_factory=LoggingConfig)

    @classmethod
    def from_mapping(cls, data: Any) -> "Config":
        if not isinstance(data, dict):
            return cls()
        return cls(
            seed=int(data.get("seed", DEFAULT_SEED)),
            logging=LoggingConfig.from_mapping(data.get("logging")),
        )


def load_config(path: str | pathlib.Path | None = None) -> Config:
    """Загрузить конфигурацию из YAML-файла поверх значений по умолчанию.

    Если ``path`` не задан, возвращается конфигурация со значениями по умолчанию.
    """
    if path is None:
        return Config()

    path = pathlib.Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Файл конфигурации не найден: {path}")

    raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    if not isinstance(raw, dict):
        raise ValueError(f"Конфигурация должна быть словарём YAML, получено: {type(raw)!r}")

    return Config.from_mapping(raw)
