"""Тесты детекторов на правилах (позитивные и отрицательные кейсы)."""

from pii.regex_detectors import detect


def _span_texts(text: str, entity_type: str) -> list[str]:
    return [s.text for s in detect(text) if s.type == entity_type]


# --- PHONE ------------------------------------------------------------------

def test_phone():
    spans = _span_texts("Позвоните +7 (912) 345-67-89 или 89123456789.", "PHONE")
    assert "+7 (912) 345-67-89" in spans
    assert "89123456789" in spans


def test_phone_variants():
    assert "8(912)3456789" in _span_texts("Телефон 8(912)3456789.", "PHONE")
    assert "8 (912) 345-67-89" in _span_texts("Телефон 8 (912) 345-67-89.", "PHONE")


def test_phone_negative():
    assert not _span_texts("Номер 12345 и дата 12.03.1985.", "PHONE")


# --- EMAIL ------------------------------------------------------------------

def test_email():
    assert "ivanov@example.com" in _span_texts("Пишите на ivanov@example.com.", "EMAIL")
    assert "test.user+tag@mail.ru" in _span_texts("Почта test.user+tag@mail.ru.", "EMAIL")


def test_email_negative():
    assert not _span_texts("Это не адрес: user@ и @example.com", "EMAIL")


# --- URL --------------------------------------------------------------------

def test_url():
    spans = _span_texts("Сайт https://example.com/path и www.example.org.", "URL")
    assert "https://example.com/path" in spans
    assert "www.example.org" in spans


def test_url_negative():
    assert not _span_texts("Просто example.com без протокола.", "URL")


# --- IP ---------------------------------------------------------------------

def test_ip():
    spans = _span_texts("Адреса 192.168.1.1 и 10.0.0.255.", "IP")
    assert "192.168.1.1" in spans
    assert "10.0.0.255" in spans


def test_ip_negative():
    assert not _span_texts("Не IP: 999.999.999.999 и 1.2.3", "IP")


# --- PASSPORT ---------------------------------------------------------------

def test_passport_with_context():
    assert "45 08 123456" in _span_texts("паспорт серии 45 08 123456", "PASSPORT")


def test_passport_spaced_no_context():
    assert "45 08 123456" in _span_texts("Номер 45 08 123456 выдан УФМС.", "PASSPORT")


def test_passport_contiguous_needs_context():
    assert not _span_texts("Число 4508123456 ничего не значит.", "PASSPORT")
    assert "4508123456" in _span_texts("Паспорт 4508123456.", "PASSPORT")


# --- SNILS ------------------------------------------------------------------

def test_snils():
    assert "112-233-445 95" in _span_texts("СНИЛС 112-233-445 95.", "SNILS")


def test_snils_invalid():
    assert not _span_texts("СНИЛС 112-233-445 96.", "SNILS")


# --- INN --------------------------------------------------------------------

def test_inn():
    assert "7707083893" in _span_texts("ИНН 7707083893.", "INN")
    assert "500100732259" in _span_texts("ИНН 500100732259.", "INN")


def test_inn_invalid():
    assert not _span_texts("ИНН 7707083894.", "INN")


# --- CARD -------------------------------------------------------------------

def test_card():
    assert "4111111111111111" in _span_texts("Карта 4111111111111111.", "CARD")


def test_card_invalid():
    assert not _span_texts("Карта 4111111111111112.", "CARD")


# --- ACCOUNT ----------------------------------------------------------------

def test_account():
    assert "40817810099910004312" in _span_texts("р/с 40817810099910004312", "ACCOUNT")


def test_account_negative():
    assert not _span_texts("Число 1234567890123456789.", "ACCOUNT")


# --- CAR_PLATE --------------------------------------------------------------

def test_car_plate():
    assert "А123ВС 77" in _span_texts("Госномер А123ВС 77.", "CAR_PLATE")
    assert "а123вс777" in _span_texts("Госномер а123вс777.", "CAR_PLATE")


def test_car_plate_negative():
    assert not _span_texts("Не номер: А12ВС 77 и 123АВС.", "CAR_PLATE")


# --- DATE -------------------------------------------------------------------

def test_date():
    assert "12.03.1985" in _span_texts("Родился 12.03.1985.", "DATE")
    assert "12 марта 1985 г." in _span_texts("Родился 12 марта 1985 г.", "DATE")


def test_date_negative():
    assert not _span_texts("Не дата: 12.13.1985.", "DATE")
