"""Детекторы на правилах: регулярные выражения + контрольные суммы (design §3).

Каждый детектор возвращает ``list[Span]``. Функция :func:`detect` запускает все
детекторы и возвращает спаны, отсортированные по позиции.
"""

from __future__ import annotations

import re

from .schema import EntityType
from .span import METHOD_RULE, Span
from .validators import digits_only, validate_inn, validate_luhn, validate_snils

T = EntityType

# --- Регулярные выражения ---------------------------------------------------

# Телефон: +7 / 8 + 10 цифр, произвольные разделители (скобки/пробелы/дефисы).
PHONE_RE = re.compile(
    r"(?<!\d)(?:\+7|8)[\s\-()]*\d{3}[\s\-()]*\d{3}[\s\-]*\d{2}[\s\-]*\d{2}(?!\d)"
)

EMAIL_RE = re.compile(
    r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}\b"
)

URL_RE = re.compile(r"\b(?:https?://|ftp://|www\.)[^\s<>\"'()\[\]{}]+")

_IP_OCTET = r"(?:25[0-5]|2[0-4]\d|1?\d?\d)"
IP_RE = re.compile(rf"(?<![\d.])(?:{_IP_OCTET}\.){{3}}{_IP_OCTET}(?!\d)(?!\.\d)")

# Паспорт: серия из 2+2 цифр + 6 цифр номера (с пробелами) — без контекста;
# слитный 10-значный номер — только при наличии контекста.
PASSPORT_SPACED_RE = re.compile(r"(?<!\d)\d{2}\s+\d{2}\s+\d{6}(?!\d)")
PASSPORT_CONTIGUOUS_RE = re.compile(r"(?<!\d)\d{10}(?!\d)")
PASSPORT_CONTEXT = ("паспорт", "сери")

SNILS_RE = re.compile(r"(?<!\d)\d{3}[\s-]?\d{3}[\s-]?\d{3}[\s-]?\d{2}(?!\d)")

INN_RE = re.compile(r"(?<!\d)\d{10}(?!\d)|(?<!\d)\d{12}(?!\d)")

# Номер карты: 13–19 цифр (с необязательными одиночными разделителями).
CARD_RE = re.compile(r"(?<!\d)(?:\d[\s-]?){12,18}\d(?!\d)")

# Расчётный счёт: 20 цифр.
ACCOUNT_RE = re.compile(r"(?<!\d)\d{20}(?!\d)")

# Госномер: буква + 3 цифры + 2 буквы + регион (2–3 цифры).
_CAR_LETTERS = "АВЕКМНОРСТУХавкмнорстух"
CAR_PLATE_RE = re.compile(
    rf"(?<![А-Яа-яЁё])[{_CAR_LETTERS}]\d{{3}}[{_CAR_LETTERS}]{{2}}\s?\d{{2,3}}(?!\d)"
)

_MONTHS = (
    "января",
    "февраля",
    "марта",
    "апреля",
    "мая",
    "июня",
    "июля",
    "августа",
    "сентября",
    "октября",
    "ноября",
    "декабря",
)
DATE_NUMERIC_RE = re.compile(r"(?<!\d)(\d{1,2})[./-](\d{1,2})[./-](\d{2,4})(?!\d)")
DATE_TEXTUAL_RE = re.compile(
    rf"(?<!\d)\d{{1,2}}\s+(?:{'|'.join(_MONTHS)})\s+\d{{4}}\s*(?:г\.|года)?(?!\d)"
)


# --- Вспомогательные функции ------------------------------------------------

def _has_context(text: str, start: int, keywords: tuple[str, ...], window: int = 60) -> bool:
    """Есть ли хотя бы одно ключевое слово слева от ``start`` в окне ``window``."""
    left = text[max(0, start - window) : start].lower()
    return any(k in left for k in keywords)


def _spans_from_regex(
    text: str,
    pattern: re.Pattern[str],
    entity_type: str,
    confidence: float,
) -> list[Span]:
    return [
        Span(entity_type, m.start(), m.end(), confidence, METHOD_RULE, m.group())
        for m in pattern.finditer(text)
    ]


# --- Детекторы --------------------------------------------------------------

def detect_phones(text: str) -> list[Span]:
    return _spans_from_regex(text, PHONE_RE, T.PHONE.value, 0.9)


def detect_emails(text: str) -> list[Span]:
    return _spans_from_regex(text, EMAIL_RE, T.EMAIL.value, 0.95)


def detect_urls(text: str) -> list[Span]:
    spans: list[Span] = []
    for m in URL_RE.finditer(text):
        raw = m.group().rstrip(".,;:!?")
        if raw:
            spans.append(
                Span(T.URL.value, m.start(), m.start() + len(raw), 0.9, METHOD_RULE, raw)
            )
    return spans


def detect_ips(text: str) -> list[Span]:
    return _spans_from_regex(text, IP_RE, T.IP.value, 0.95)


def detect_passports(text: str) -> list[Span]:
    spans: list[Span] = []
    spans.extend(_spans_from_regex(text, PASSPORT_SPACED_RE, T.PASSPORT.value, 0.9))
    for m in PASSPORT_CONTIGUOUS_RE.finditer(text):
        if _has_context(text, m.start(), PASSPORT_CONTEXT):
            spans.append(
                Span(T.PASSPORT.value, m.start(), m.end(), 0.85, METHOD_RULE, m.group())
            )
    return spans


def detect_snils(text: str) -> list[Span]:
    spans: list[Span] = []
    for m in SNILS_RE.finditer(text):
        if validate_snils(m.group()):
            spans.append(Span(T.SNILS.value, m.start(), m.end(), 1.0, METHOD_RULE, m.group()))
    return spans


def detect_inn(text: str) -> list[Span]:
    spans: list[Span] = []
    for m in INN_RE.finditer(text):
        if validate_inn(m.group()):
            spans.append(Span(T.INN.value, m.start(), m.end(), 1.0, METHOD_RULE, m.group()))
    return spans


def detect_cards(text: str) -> list[Span]:
    spans: list[Span] = []
    for m in CARD_RE.finditer(text):
        if validate_luhn(digits_only(m.group())):
            spans.append(Span(T.CARD.value, m.start(), m.end(), 1.0, METHOD_RULE, m.group()))
    return spans


def detect_accounts(text: str) -> list[Span]:
    return _spans_from_regex(text, ACCOUNT_RE, T.ACCOUNT.value, 0.9)


def detect_car_plates(text: str) -> list[Span]:
    return _spans_from_regex(text, CAR_PLATE_RE, T.CAR_PLATE.value, 0.9)


def detect_dates(text: str) -> list[Span]:
    spans: list[Span] = []
    for m in DATE_NUMERIC_RE.finditer(text):
        day, month, year = int(m.group(1)), int(m.group(2)), int(m.group(3))
        if 1 <= day <= 31 and 1 <= month <= 12:
            spans.append(Span(T.DATE.value, m.start(), m.end(), 0.9, METHOD_RULE, m.group()))
    spans.extend(_spans_from_regex(text, DATE_TEXTUAL_RE, T.DATE.value, 0.95))
    return spans


# --- Агрегатор --------------------------------------------------------------

DETECTORS: dict[str, object] = {
    T.PHONE.value: detect_phones,
    T.EMAIL.value: detect_emails,
    T.URL.value: detect_urls,
    T.IP.value: detect_ips,
    T.PASSPORT.value: detect_passports,
    T.SNILS.value: detect_snils,
    T.INN.value: detect_inn,
    T.CARD.value: detect_cards,
    T.ACCOUNT.value: detect_accounts,
    T.CAR_PLATE.value: detect_car_plates,
    T.DATE.value: detect_dates,
}


def detect(text: str) -> list[Span]:
    """Запустить все детекторы и вернуть спаны, отсортированные по позиции."""
    spans: list[Span] = []
    for detector in DETECTORS.values():
        spans.extend(detector(text))  # type: ignore[arg-type]
    spans.sort(key=lambda s: (s.start, -s.end))
    return spans


__all__ = [
    "detect",
    "DETECTORS",
    "detect_phones",
    "detect_emails",
    "detect_urls",
    "detect_ips",
    "detect_passports",
    "detect_snils",
    "detect_inn",
    "detect_cards",
    "detect_accounts",
    "detect_car_plates",
    "detect_dates",
]

