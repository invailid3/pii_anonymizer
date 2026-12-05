"""Валидация контрольных сумм: СНИЛС, ИНН, алгоритм Луна (design §3, §7.1)."""

from __future__ import annotations

import re


def digits_only(text: str) -> str:
    """Оставить в строке только цифры."""
    return re.sub(r"\D", "", text)


def _int_digits(text: str) -> list[int]:
    return [int(ch) for ch in digits_only(text)]


def validate_snils(number: str) -> bool:
    """Проверить контрольное число СНИЛС (11 цифр, контроль = последние 2).

    Контрольное число = ``sum(d[i] * (9 - i)) % 101`` по первым 9 цифрам;
    если остаток равен 100, контрольное число принимается равным ``00``.
    """
    digits = _int_digits(number)
    if len(digits) != 11:
        return False
    control = sum(d * (9 - i) for i, d in enumerate(digits[:9])) % 101
    if control == 100:
        control = 0
    expected = f"{control:02d}"
    actual = f"{digits[9]}{digits[10]}"
    return expected == actual


def _inn_control(digits: list[int], weights: list[int]) -> int:
    return sum(d * w for d, w in zip(digits, weights)) % 11 % 10


def validate_inn(number: str) -> bool:
    """Проверить ИНН: 10 цифр (организация) или 12 цифр (физлицо)."""
    digits = _int_digits(number)
    if len(digits) == 10:
        weights = [2, 4, 10, 3, 5, 9, 4, 6, 8]
        return digits[9] == _inn_control(digits[:9], weights)
    if len(digits) == 12:
        w_first = [7, 2, 4, 10, 3, 5, 9, 4, 6, 8]
        w_second = [3, 7, 2, 4, 10, 3, 5, 9, 4, 6, 8]
        first_ok = digits[10] == _inn_control(digits[:10], w_first)
        second_ok = digits[11] == _inn_control(digits[:11], w_second)
        return first_ok and second_ok
    return False


def validate_luhn(number: str) -> bool:
    """Проверить номер карты по алгоритму Луна."""
    digits = _int_digits(number)
    if not digits:
        return False
    total = 0
    parity = len(digits) % 2
    for i, d in enumerate(digits):
        if i % 2 == parity:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0


__all__ = ["digits_only", "validate_snils", "validate_inn", "validate_luhn"]
