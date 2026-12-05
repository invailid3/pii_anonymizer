"""Тесты склонения имён (fallback, т.к. pymorphy3 может отсутствовать)."""

from generator.declension import decline_full_name, decline_word


def test_full_name_dative_masc():
    assert decline_full_name("Иванов", "Иван", "Иванович", "masc", "datv") == "Иванову Ивану Ивановичу"


def test_full_name_genitive_masc():
    assert decline_full_name("Иванов", "Иван", "Иванович", "masc", "gent") == "Иванова Ивана Ивановича"


def test_full_name_instrumental_masc():
    assert decline_full_name("Иванов", "Иван", "Иванович", "masc", "ablt") == "Ивановым Иваном Ивановичем"


def test_full_name_dative_femn():
    assert decline_full_name("Иванова", "Анна", "Ивановна", "femn", "datv") == "Ивановой Анне Ивановне"


def test_full_name_nominative():
    assert decline_full_name("Иванов", "Иван", "Иванович", "masc", "nomn") == "Иванов Иван Иванович"


def test_surname_rules():
    assert decline_word("Смирнов", "datv", "masc", "surname") == "Смирнову"
    assert decline_word("Пушкин", "gent", "masc", "surname") == "Пушкина"
    assert decline_word("Ивановская", "datv", "femn", "surname") == "Ивановской"


def test_patronymic_rules():
    assert decline_word("Иванович", "datv", "masc", "patronymic") == "Ивановичу"
    assert decline_word("Ивановна", "datv", "femn", "patronymic") == "Ивановне"
