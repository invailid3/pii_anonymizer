"""Конвертация NEREL (BRAT-формат) в схему ``PER/ADDR/ORG/DATE`` (design §5.1).

NEREL — набор русскоязычных новостей с вложенными именованными сущностями.
Мы берём только типы, соответствующие персональным данным, и «сплющиваем»
вложенные сущности в плоскую BIO-разметку (предпочитая более длинный фрагмент).
"""

from __future__ import annotations

import re
from pathlib import Path

from generator.dataset import bio_annotate
from pii.span import Span

# NEREL-тип -> наша схема. Остальные типы отбрасываются (не относятся к ПД).
NEREL_TO_SCHEMA: dict[str, str] = {
    "PERSON": "PER",
    "CITY": "ADDR",
    "COUNTRY": "ADDR",
    "DISTRICT": "ADDR",
    "LOCATION": "ADDR",
    "STATE_OR_PROVINCE": "ADDR",
    "STATE_OR_PROV": "ADDR",
    "FACILITY": "ADDR",
    "ORGANIZATION": "ORG",
    "DATE": "DATE",
    "AGE": "DATE",
}

# Строки сущностей: T<id>\t<TYPE> <start> <end>\t<text>
_ENTITY_RE = re.compile(r"^(T\d+)\t([A-Z_]+) (\d+) (\d+)\t(.*)$")


def parse_nerel_ann(ann_text: str) -> list[tuple[str, int, int, str]]:
    """Разобрать ``.ann``, вернув список ``(тип, start, end, текст)`` для строк ``T*``."""
    entities: list[tuple[str, int, int, str]] = []
    for line in ann_text.splitlines():
        m = _ENTITY_RE.match(line)
        if m:
            entities.append((m.group(2), int(m.group(3)), int(m.group(4)), m.group(5)))
    return entities


def flatten_spans(spans: list[Span]) -> list[Span]:
    """Убрать пересечения (вложенные сущности NEREL): предпочесть более длинный."""
    ordered = sorted(spans, key=lambda s: (s.start, -(s.end - s.start)))
    selected: list[Span] = []
    for s in ordered:
        if not any(s.start < o.end and o.start < s.end for o in selected):
            selected.append(s)
    return sorted(selected, key=lambda s: s.start)


def convert_nerel_document(txt: str, ann: str, doc_id: str = "") -> dict:
    """Преобразовать один документ NEREL в пример с BIO-разметкой."""
    spans: list[Span] = []
    for ntype, start, end, text in parse_nerel_ann(ann):
        schema_type = NEREL_TO_SCHEMA.get(ntype)
        if schema_type is None:
            continue
        spans.append(Span(schema_type, start, end, 1.0, "gold", text))

    spans = flatten_spans(spans)
    tokens, labels = bio_annotate(txt, spans)
    return {
        "id": doc_id,
        "source": "nerel",
        "genre": "news",
        "style": "formal",
        "text": txt,
        "tokens": tokens,
        "ner_tags": labels,
        "spans": [
            {"type": s.type, "start": s.start, "end": s.end, "text": s.text} for s in spans
        ],
    }


def load_nerel_split(data_dir: str | Path) -> list[dict]:
    """Загрузить все документы NEREL из каталога (пары ``.txt``/``.ann``)."""
    data_dir = Path(data_dir)
    docs: list[dict] = []
    for ann_path in sorted(data_dir.glob("*.ann")):
        txt_path = ann_path.with_suffix(".txt")
        if not txt_path.exists():
            continue
        txt = txt_path.read_text(encoding="utf-8")
        ann = ann_path.read_text(encoding="utf-8")
        docs.append(convert_nerel_document(txt, ann, doc_id=ann_path.stem))
    return docs


__all__ = [
    "NEREL_TO_SCHEMA",
    "parse_nerel_ann",
    "flatten_spans",
    "convert_nerel_document",
    "load_nerel_split",
]
