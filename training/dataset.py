"""Сборка набора данных: NEREL (реальный) + синтетика → train/val/test (design §5.5).

Синтетика разбивается **по шаблонам**, а не по примерам, чтобы модель не запомнила
шаблоны. NEREL использует собственное разбиение train/dev/test.
"""

from __future__ import annotations

import json
import random
from collections import Counter
from pathlib import Path

from generator.dataset import bio_annotate, generate_from_templates, to_jsonl
from generator.templates import NEGATIVE_TEMPLATES, TEMPLATES
from pii.span import Span

from .nerel import load_nerel_split

DEFAULT_NEREL_DIR = "data/raw/NEREL-master/NEREL-v1.0"
DEFAULT_OUTPUT_DIR = "data/processed"

# Доли разбиения синтетических шаблонов.
SYNTH_TRAIN_RATIO = 0.7
SYNTH_VAL_RATIO = 0.15


def split_templates(templates: list, seed: int = 42) -> tuple[list, list, list]:
    """Разбить шаблоны на три непересекающиеся группы (train/val/test)."""
    rng = random.Random(seed)
    shuffled = list(templates)
    rng.shuffle(shuffled)
    n = len(shuffled)
    n_train = int(n * SYNTH_TRAIN_RATIO)
    n_val = int(n * SYNTH_VAL_RATIO)
    return (
        shuffled[:n_train],
        shuffled[n_train : n_train + n_val],
        shuffled[n_train + n_val :],
    )


def build_dataset(
    nerel_dir: str | Path = DEFAULT_NEREL_DIR,
    output_dir: str | Path = DEFAULT_OUTPUT_DIR,
    synth_train: int = 5000,
    synth_val: int = 500,
    synth_test: int = 500,
    seed: int = 42,
) -> dict:
    """Собрать train/val/test и записать в JSONL. Возвращает статистику."""
    nerel_dir = Path(nerel_dir)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # 1) NEREL по собственным сплитам (train/dev/test).
    nerel = {
        "train": load_nerel_split(nerel_dir / "train"),
        "val": load_nerel_split(nerel_dir / "dev"),
        "test": load_nerel_split(nerel_dir / "test"),
    }

    # 2) Синтетика: разбиение шаблонов по группам.
    train_tpl, val_tpl, test_tpl = split_templates(TEMPLATES, seed=seed)
    synth = {
        "train": generate_from_templates(train_tpl + list(NEGATIVE_TEMPLATES), synth_train, seed),
        "val": generate_from_templates(val_tpl, synth_val, seed + 1),
        "test": generate_from_templates(test_tpl, synth_test, seed + 2),
    }

    # 3) Слияние и запись.
    splits: dict[str, list[dict]] = {}
    for split_name in ("train", "val", "test"):
        examples = nerel[split_name] + synth[split_name]
        to_jsonl(examples, output_dir / f"{split_name}.jsonl")
        splits[split_name] = examples

    return compute_stats(splits)


def compute_stats(splits: dict[str, list[dict]]) -> dict:
    """Подсчитать статистику по типам сущностей и количеству примеров."""
    stats: dict[str, dict] = {}
    for name, examples in splits.items():
        counts: Counter = Counter()
        for ex in examples:
            for span in ex["spans"]:
                counts[span["type"]] += 1
        stats[name] = {
            "examples": len(examples),
            "entities": dict(sorted(counts.items())),
            "total_entities": sum(counts.values()),
        }
    return stats


def load_split(path: str | Path) -> list[dict]:
    """Прочитать JSONL-сплит обратно в список примеров."""
    examples: list[dict] = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.strip():
            examples.append(json.loads(line))
    return examples


def load_gold_test(path: str | Path) -> list[dict]:
    """Загрузить gold-тест из Label Studio JSON-экспорта (design §5.5).

    Ожидаемый формат: список задач, у каждой ``data.text`` и ``annotations[]``
    с ``result[]``, где ``value.start/end/labels`` — размеченные фрагменты.
    Сама разметка 200–300 текстов — отдельная ручная работа.
    """
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    examples: list[dict] = []
    for i, task in enumerate(raw):
        text = task["data"]["text"]
        spans: list[Span] = []
        for ann in task.get("annotations", []):
            for r in ann.get("result", []):
                value = r.get("value", {})
                start, end = value.get("start"), value.get("end")
                labels = value.get("labels", [])
                if start is None or end is None or not labels:
                    continue
                start, end = int(start), int(end)
                spans.append(Span(labels[0], start, end, 1.0, "gold", text[start:end]))
        spans = sorted(spans, key=lambda s: (s.start, s.end))
        tokens, labels = bio_annotate(text, spans)
        examples.append(
            {
                "id": f"gold-{i}",
                "source": "gold",
                "genre": "gold",
                "style": "formal",
                "text": text,
                "tokens": tokens,
                "ner_tags": labels,
                "spans": [
                    {"type": s.type, "start": s.start, "end": s.end, "text": s.text}
                    for s in spans
                ],
            }
        )
    return examples


__all__ = [
    "build_dataset",
    "compute_stats",
    "load_split",
    "load_gold_test",
    "split_templates",
]
