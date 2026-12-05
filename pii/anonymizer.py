"""Обезличивание: связывание упоминаний, режимы замены, журнал (design §7)."""

from __future__ import annotations

import random
import re
from dataclasses import dataclass

from generator.declension import decline_full_name

from .merger import merge_spans
from .regex_detectors import detect as detect_rules
from .span import Span

# Русские метки типов для режима ``mask``.
TYPE_LABELS = {
    "PER": "ФИО",
    "ADDR": "АДРЕС",
    "ORG": "ОРГАНИЗАЦИЯ",
    "DATE": "ДАТА",
    "PHONE": "ТЕЛЕФОН",
    "EMAIL": "EMAIL",
    "URL": "URL",
    "IP": "IP",
    "PASSPORT": "ПАСПОРТ",
    "SNILS": "СНИЛС",
    "INN": "ИНН",
    "CARD": "КАРТА",
    "ACCOUNT": "СЧЁТ",
    "CAR_PLATE": "ГОСНОМЕР",
}

CASES = {"nomn", "gent", "datv", "accs", "ablt", "loct"}
_INITIAL_RE = re.compile(r"^[А-ЯЁ]\.$")

_SURNAME_SUFFIXES = (
    "ов", "ев", "ёв", "ин", "ын", "ова", "ева", "ёва", "ина", "ына",
    "ский", "ская", "цкий", "цкая", "ой", "ая", "ый", "их", "ых",
)

# Вымышленные ФИО для режима ``pseudo`` (тот же пол, любой падеж).
_SURROGATE_MALE = [
    ("Смирнов", "Алексей", "Николаевич", "masc"),
    ("Кузнецов", "Дмитрий", "Сергеевич", "masc"),
    ("Попов", "Михаил", "Андреевич", "masc"),
    ("Васильев", "Николай", "Петрович", "masc"),
]
_SURROGATE_FEMALE = [
    ("Смирнова", "Елена", "Николаевна", "femn"),
    ("Кузнецова", "Ольга", "Сергеевна", "femn"),
    ("Попова", "Анна", "Андреевна", "femn"),
    ("Васильева", "Мария", "Петровна", "femn"),
]


@dataclass
class JournalEntry:
    type: str
    start: int
    end: int
    text: str
    method: str
    confidence: float
    replacement: str
    entity_id: str | None = None


@dataclass
class AnonymizationResult:
    text: str
    journal: list[JournalEntry]
    spans: list[Span]


_MORPH = None
_MORPH_LOADED = False


def _get_morph():
    global _MORPH, _MORPH_LOADED
    if not _MORPH_LOADED:
        _MORPH_LOADED = True
        try:
            import pymorphy3  # type: ignore[import-not-found]

            _MORPH = pymorphy3.MorphAnalyzer()
        except Exception:  # noqa: BLE001
            _MORPH = None
    return _MORPH


def _is_initial(word: str) -> bool:
    return bool(_INITIAL_RE.match(word))


def _person_info(span_text: str, morph) -> dict:
    """Извлечь фамилию (лемму), пол и падеж из фрагмента PER."""
    words = [w for w in span_text.split() if not _is_initial(w)] or span_text.split()
    surname = None
    gender = None
    case = "nomn"

    if morph is not None:
        for w in words:
            for p in morph.parse(w):
                if "Surn" in str(p.tag):
                    surname = p.normal_form
                    g = str(p.tag.gender)
                    gender = g if g in ("masc", "femn") else None
                    c = str(p.tag.case)
                    case = c if c in CASES else "nomn"
                    break
            if surname:
                break

    if surname is None:
        for w in words:
            if w.lower().endswith(_SURNAME_SUFFIXES):
                surname = w.lower()
                gender = "femn" if w.endswith(("а", "я")) else "masc"
                break
    if surname is None and words:
        surname = words[0].lower()
    if gender is None:
        gender = "femn" if surname.endswith(("а", "я")) else "masc"

    return {"surname": surname, "gender": gender, "case": case}


def _person_key(span_text: str, morph) -> str:
    return _person_info(span_text, morph)["surname"] or span_text.lower()


def _group_persons(spans: list[Span], morph) -> dict[str, list[Span]]:
    groups: dict[str, list[Span]] = {}
    for s in spans:
        if s.type == "PER":
            groups.setdefault(_person_key(s.text, morph), []).append(s)
    return groups


def _fake_phone(rng: random.Random) -> str:
    d = lambda n: "".join(str(rng.randint(0, 9)) for _ in range(n))
    return f"+7 ({d(3)}) {d(3)}-{d(2)}-{d(2)}"


def _year_of(date_text: str) -> str:
    m = re.search(r"\d{4}", date_text)
    return m.group(0) if m else "XXXX"


def _pseudo_replacement(span: Span, rng: random.Random, morph, surrogates: dict) -> str:
    """Значение-суррогат для режима ``pseudo``."""
    if span.type == "PER":
        info = _person_info(span.text, morph)
        gender = info["gender"] or "masc"
        key = info["surname"] or span.text
        if key not in surrogates:
            pool = _SURROGATE_MALE if gender == "masc" else _SURROGATE_FEMALE
            surrogates[key] = rng.choice(pool)
        sur = surrogates[key]
        return decline_full_name(sur[0], sur[1], sur[2], sur[3], info["case"])
    if span.type == "PHONE":
        return _fake_phone(rng)
    if span.type == "DATE":
        return _year_of(span.text)
    # прочие типы — заглушка-метка
    return f"[{TYPE_LABELS.get(span.type, span.type)}]"


def _make_replacement(
    span: Span,
    mode: str,
    rng: random.Random,
    morph,
    per_numbers: dict[str, int],
    type_counters: dict[str, int],
    surrogates: dict,
) -> tuple[str, str | None]:
    if mode == "mask":
        return f"[{TYPE_LABELS.get(span.type, span.type)}]", None
    if mode == "tag":
        if span.type == "PER":
            n = per_numbers.get(_person_key(span.text, morph), 0)
            return f"[PER_{n}]", f"PER_{n}"
        n = type_counters.get(span.type, 0) + 1
        type_counters[span.type] = n
        return f"[{span.type}_{n}]", f"{span.type}_{n}"
    if mode == "pseudo":
        return _pseudo_replacement(span, rng, morph, surrogates), None
    raise ValueError(f"Неизвестный режим замены: {mode}")


def anonymize(
    text: str,
    mode: str = "mask",
    model=None,
    seed: int = 42,
) -> AnonymizationResult:
    """Обезличить текст: правила + модель → слияние → связывание → замена.

    Args:
        text: входной текст.
        mode: ``mask`` | ``tag`` | ``pseudo``.
        model: объект с методом ``predict(text) -> list[Span]`` (опционально).
        seed: для воспроизводимости суррогатов.
    """
    rng = random.Random(seed)
    morph = _get_morph()

    rule_spans = detect_rules(text)
    model_spans = model.predict(text) if model is not None else []
    spans = merge_spans(rule_spans, model_spans)

    # нумерация людей (PER) — один человек — один номер
    per_groups = _group_persons(spans, morph)
    per_numbers: dict[str, int] = {}
    for i, key in enumerate(sorted(per_groups, key=lambda k: min(s.start for s in per_groups[k]))):
        per_numbers[key] = i + 1

    type_counters: dict[str, int] = {}
    surrogates: dict = {}

    journal: list[JournalEntry] = []
    result = text
    for span in sorted(spans, key=lambda s: -s.start):
        replacement, entity_id = _make_replacement(
            span, mode, rng, morph, per_numbers, type_counters, surrogates
        )
        result = result[: span.start] + replacement + result[span.end :]
        journal.append(
            JournalEntry(
                type=span.type,
                start=span.start,
                end=span.end,
                text=span.text,
                method=span.method,
                confidence=span.confidence,
                replacement=replacement,
                entity_id=entity_id,
            )
        )

    journal.reverse()
    return AnonymizationResult(text=result, journal=journal, spans=spans)


__all__ = [
    "TYPE_LABELS",
    "JournalEntry",
    "AnonymizationResult",
    "anonymize",
]

