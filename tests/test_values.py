"""Тесты генераторов значений: валидные контрольные суммы и детектируемость."""

import random

from pii.regex_detectors import detect
from pii.validators import digits_only, validate_inn, validate_luhn, validate_snils

from generator.values import (
    generate_card,
    generate_date,
    generate_inn,
    generate_phone,
    generate_snils,
)


def test_generated_snils_valid():
    rng = random.Random(1)
    for _ in range(30):
        assert validate_snils(generate_snils(rng))


def test_generated_inn_valid():
    rng = random.Random(2)
    for _ in range(30):
        assert validate_inn(generate_inn(rng, 10))
        assert validate_inn(generate_inn(rng, 12))


def test_generated_card_valid():
    rng = random.Random(3)
    for _ in range(30):
        assert validate_luhn(digits_only(generate_card(rng)))


def test_generated_phone_detectable():
    rng = random.Random(4)
    for _ in range(20):
        phone = generate_phone(rng)
        assert any(s.type == "PHONE" for s in detect(phone))


def test_generated_date_detectable():
    rng = random.Random(5)
    for _ in range(20):
        date = generate_date(rng)
        assert any(s.type == "DATE" for s in detect(date))


def test_generated_snils_inn_card_detectable():
    rng = random.Random(6)
    for _ in range(20):
        assert any(s.type == "SNILS" for s in detect(generate_snils(rng)))
        assert any(s.type == "INN" for s in detect(generate_inn(rng, 10)))
        assert any(s.type == "CARD" for s in detect(generate_card(rng)))
