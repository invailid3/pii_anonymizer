"""Генераторы значений персональных данных.

Для СНИЛС / ИНН / карт генерируются корректные контрольные суммы, которые
проходят проверку из ``pii.validators`` (см. docs/design.md §5.2).
"""

from __future__ import annotations

import random

from faker import Faker

from .declension import FIRST_NAMES_FEMALE, FIRST_NAMES_MALE

fake = Faker("ru_RU")

_DOMAINS = ("mail.ru", "gmail.com", "yandex.ru", "rambler.ru", "example.com")
_CAR_LETTERS = "АВЕКМНОРСТУХ"
_MONTHS_GEN = (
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

# Типы, для которых контрольная сумма не должна ломаться шумом-опечаткой.
CHECKSUMMED_TYPES = {"SNILS", "INN", "CARD"}


def _digits(rng: random.Random, n: int) -> str:
    return "".join(str(rng.randint(0, 9)) for _ in range(n))


def generate_phone(rng: random.Random) -> str:
    d1, d2, d3, d4 = _digits(rng, 3), _digits(rng, 3), _digits(rng, 2), _digits(rng, 2)
    return rng.choice(
        [
            f"+7 ({d1}) {d2}-{d3}-{d4}",
            f"+7{d1}{d2}{d3}{d4}",
            f"8 ({d1}) {d2}-{d3}-{d4}",
            f"8({d1}){d2}-{d3}-{d4}",
            f"8{d1}{d2}{d3}{d4}",
            f"+7 {d1} {d2} {d3} {d4}",
        ]
    )


def generate_email(rng: random.Random) -> str:
    username = "".join(rng.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(rng.randint(5, 9)))
    return f"{username}{rng.randint(1, 99)}@{rng.choice(_DOMAINS)}"


def generate_url(rng: random.Random) -> str:
    return f"https://{rng.choice(_DOMAINS)}/page{rng.randint(1, 99)}"


def generate_ip(rng: random.Random) -> str:
    return ".".join(str(rng.randint(1, 254)) for _ in range(4))


def generate_passport(rng: random.Random) -> str:
    return f"{rng.randint(10, 99)} {rng.randint(10, 99)} {_digits(rng, 6)}"


def generate_snils(rng: random.Random) -> str:
    body = [rng.randint(0, 9) for _ in range(9)]
    control = sum(d * (9 - i) for i, d in enumerate(body)) % 101
    if control == 100:
        control = 0
    digits = "".join(map(str, body)) + f"{control:02d}"
    return f"{digits[:3]}-{digits[3:6]}-{digits[6:9]} {digits[9:]}"


def generate_inn(rng: random.Random, length: int | None = None) -> str:
    length = length or rng.choice((10, 12))
    if length == 10:
        body = [rng.randint(0, 9) for _ in range(9)]
        weights = [2, 4, 10, 3, 5, 9, 4, 6, 8]
        control = sum(d * w for d, w in zip(body, weights)) % 11 % 10
        return "".join(map(str, body)) + str(control)
    body = [rng.randint(0, 9) for _ in range(10)]
    w1 = [7, 2, 4, 10, 3, 5, 9, 4, 6, 8]
    c1 = sum(d * w for d, w in zip(body, w1)) % 11 % 10
    body2 = body + [c1]
    w2 = [3, 7, 2, 4, 10, 3, 5, 9, 4, 6, 8]
    c2 = sum(d * w for d, w in zip(body2, w2)) % 11 % 10
    return "".join(map(str, body2)) + str(c2)


def _luhn_check_digit(partial: list[int]) -> int:
    total = 0
    for i, d in enumerate(reversed(partial)):
        if i % 2 == 0:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return (10 - total % 10) % 10


def generate_card(rng: random.Random, length: int = 16) -> str:
    body = [rng.randint(0, 9) for _ in range(length - 1)]
    digits = "".join(map(str, body)) + str(_luhn_check_digit(body))
    return " ".join(digits[i : i + 4] for i in range(0, len(digits), 4))


def generate_account(rng: random.Random) -> str:
    return _digits(rng, 20)


def generate_car_plate(rng: random.Random) -> str:
    letter1 = rng.choice(_CAR_LETTERS)
    digits = _digits(rng, 3)
    letters = rng.choice(_CAR_LETTERS) + rng.choice(_CAR_LETTERS)
    region = _digits(rng, rng.choice((2, 3)))
    return f"{letter1}{digits}{letters} {region}"


def generate_date(rng: random.Random) -> str:
    year = rng.randint(1950, 2010)
    month = rng.randint(1, 12)
    day = rng.randint(1, 28)
    if rng.random() < 0.5:
        return f"{day:02d}.{month:02d}.{year}"
    return f"{day} {_MONTHS_GEN[month - 1]} {year} г."


def generate_address(rng: random.Random) -> str:
    return f"{fake.city()}, {fake.street_name()}, д. {fake.building_number()}, кв. {rng.randint(1, 200)}"


def generate_org(rng: random.Random) -> str:
    return fake.company()


def generate_person(rng: random.Random, gender: str | None = None) -> dict[str, str]:
    gender = gender or rng.choice(("masc", "femn"))
    if gender == "masc":
        return {
            "gender": gender,
            "surname": fake.last_name_male(),
            "first": rng.choice(list(FIRST_NAMES_MALE)),
            "patronymic": fake.middle_name_male(),
        }
    return {
        "gender": gender,
        "surname": fake.last_name_female(),
        "first": rng.choice(list(FIRST_NAMES_FEMALE)),
        "patronymic": fake.middle_name_female(),
    }


VALUE_GENERATORS: dict[str, object] = {
    "PHONE": generate_phone,
    "EMAIL": generate_email,
    "URL": generate_url,
    "IP": generate_ip,
    "PASSPORT": generate_passport,
    "SNILS": generate_snils,
    "INN": generate_inn,
    "CARD": generate_card,
    "ACCOUNT": generate_account,
    "CAR_PLATE": generate_car_plate,
    "DATE": generate_date,
    "ADDR": generate_address,
    "ORG": generate_org,
}


def apply_value_noise(value: str, rng: random.Random, is_checksummed: bool = False) -> str:
    """Добавить реалистичный шум к значению (нижний регистр / опечатка).

    Опечатка не применяется к типам с контрольной суммой (СНИЛС/ИНН/карта),
    чтобы сгенерированные номера оставались валидными.
    """
    if rng.random() < 0.15:
        value = value.lower()
    if not is_checksummed and rng.random() < 0.05 and len(value) >= 2:
        i = rng.randint(0, len(value) - 2)
        value = value[:i] + value[i + 1] + value[i] + value[i + 2 :]
    return value


__all__ = [
    "VALUE_GENERATORS",
    "CHECKSUMMED_TYPES",
    "apply_value_noise",
    "generate_person",
    "generate_phone",
    "generate_email",
    "generate_url",
    "generate_ip",
    "generate_passport",
    "generate_snils",
    "generate_inn",
    "generate_card",
    "generate_account",
    "generate_car_plate",
    "generate_date",
    "generate_address",
    "generate_org",
]

