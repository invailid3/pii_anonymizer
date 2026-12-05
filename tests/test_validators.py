"""Тесты валидаторов контрольных сумм."""

from pii.validators import digits_only, validate_inn, validate_luhn, validate_snils


def test_digits_only():
    assert digits_only("45 08-123") == "4508123"


def test_snils_valid():
    assert validate_snils("112-233-445 95")
    assert validate_snils("11223344595")


def test_snils_invalid():
    assert not validate_snils("112-233-445 96")
    assert not validate_snils("12345")


def test_inn_org_valid():
    assert validate_inn("7707083893")


def test_inn_person_valid():
    assert validate_inn("500100732259")


def test_inn_invalid():
    assert not validate_inn("7707083894")
    assert not validate_inn("1234567890")
    assert not validate_inn("12345")


def test_luhn_valid():
    assert validate_luhn("4111111111111111")


def test_luhn_invalid():
    assert not validate_luhn("4111111111111112")
    assert not validate_luhn("1234567890123456")
