"""Сборка набора данных: BIO-разметка, генерация, экспорт в JSONL."""

from __future__ import annotations

import json
import random
import re
from pathlib import Path

from pii.span import Span

from .templates import NEGATIVE_TEMPLATES, TEMPLATES, render

_TOKEN_RE = re.compile(r"\S+")


def bio_annotate(text: str, spans: list[Span]) -> tuple[list[str], list[str]]:
    """Разметить текст по BIO на основе спанов (токенизация по пробелам)."""
    tokens: list[str] = []
    labels: list[str] = []
    for m in _TOKEN_RE.finditer(text):
        tokens.append(m.group())
        label = "O"
        for span in spans:
            if span.start <= m.start() < span.end:
                label = ("B-" if m.start() == span.start else "I-") + span.type
                break
        labels.append(label)
    return tokens, labels


def _example(template, rng: random.Random) -> dict:
    text, spans = render(template.text, rng)
    tokens, labels = bio_annotate(text, spans)
    return {
        "id": template.id,
        "source": "synthetic",
        "genre": template.genre,
        "style": template.style,
        "text": text,
        "tokens": tokens,
        "ner_tags": labels,
        "spans": [
            {"type": s.type, "start": s.start, "end": s.end, "text": s.text} for s in spans
        ],
    }


def generate_from_templates(templates: list, n: int, seed: int) -> list[dict]:
    """Сгенерировать ``n`` примеров из заданного списка шаблонов."""
    rng = random.Random(seed)
    examples: list[dict] = []
    for _ in range(n):
        template = rng.choice(templates)
        examples.append(_example(template, rng))
    return examples


def generate_dataset(
    n: int = 1000,
    seed: int = 42,
    with_negatives: bool = True,
) -> list[dict]:
    """Сгенерировать ``n`` примеров (с отрицательными примерами по умолчанию)."""
    pool = list(TEMPLATES)
    if with_negatives:
        pool = pool + list(NEGATIVE_TEMPLATES)
    return generate_from_templates(pool, n, seed)


def to_jsonl(examples: list[dict], path: str | Path) -> Path:
    """Сохранить примеры в JSONL (формат, совместимый с HuggingFace ``datasets``)."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for ex in examples:
            f.write(json.dumps(ex, ensure_ascii=False) + "\n")
    return path


__all__ = ["bio_annotate", "generate_dataset", "generate_from_templates", "to_jsonl"]
