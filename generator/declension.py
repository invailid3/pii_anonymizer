"""Склонение имён.

Используется ``pymorphy3``, если он установлен; иначе — встроенный fallback на
правилах (фамилии и отчества по правилам, имена по таблице). Это позволяет
генерировать данные даже без pymorphy3 (см. docs/design.md §5.2, §12).
"""

from __future__ import annotations

import logging

log = logging.getLogger(__name__)

# Порядок не-именительных падежей в таблицах ниже.
_CASE_INDEX = {"gent": 0, "datv": 1, "accs": 2, "ablt": 3, "loct": 4}

# Имена → формы (gent, datv, accs, ablt, loct).
FIRST_NAMES_MALE: dict[str, tuple[str, ...]] = {
    "Иван": ("Ивана", "Ивану", "Ивана", "Иваном", "Иване"),
    "Пётр": ("Петра", "Петру", "Петра", "Петром", "Петре"),
    "Сергей": ("Сергея", "Сергею", "Сергея", "Сергеем", "Сергее"),
    "Андрей": ("Андрея", "Андрею", "Андрея", "Андреем", "Андрее"),
    "Николай": ("Николая", "Николаю", "Николая", "Николаем", "Николае"),
    "Михаил": ("Михаила", "Михаилу", "Михаила", "Михаилом", "Михаиле"),
    "Александр": ("Александра", "Александру", "Александра", "Александром", "Александре"),
    "Дмитрий": ("Дмитрия", "Дмитрию", "Дмитрия", "Дмитрием", "Дмитрие"),
    "Владимир": ("Владимира", "Владимиру", "Владимира", "Владимиром", "Владимире"),
    "Алексей": ("Алексея", "Алексею", "Алексея", "Алексеем", "Алексее"),
    "Павел": ("Павла", "Павлу", "Павла", "Павлом", "Павле"),
    "Юрий": ("Юрия", "Юрию", "Юрия", "Юрием", "Юрии"),
}

FIRST_NAMES_FEMALE: dict[str, tuple[str, ...]] = {
    "Анна": ("Анны", "Анне", "Анну", "Анной", "Анне"),
    "Мария": ("Марии", "Марии", "Марию", "Марией", "Марии"),
    "Елена": ("Елены", "Елене", "Елену", "Еленой", "Елене"),
    "Ольга": ("Ольги", "Ольге", "Ольгу", "Ольгой", "Ольге"),
    "Наталья": ("Натальи", "Наталье", "Наталью", "Натальей", "Наталье"),
    "Татьяна": ("Татьяны", "Татьяне", "Татьяну", "Татьяной", "Татьяне"),
    "Светлана": ("Светланы", "Светлане", "Светлану", "Светланой", "Светлане"),
    "Ирина": ("Ирины", "Ирине", "Ирину", "Ириной", "Ирине"),
    "Екатерина": ("Екатерины", "Екатерине", "Екатерину", "Екатериной", "Екатерине"),
    "Любовь": ("Любови", "Любови", "Любовь", "Любовью", "Любови"),
    "Надежда": ("Надежды", "Надежде", "Надежду", "Надеждой", "Надежде"),
    "Вера": ("Веры", "Вере", "Веру", "Верой", "Вере"),
}

FIRST_NAMES = {**FIRST_NAMES_MALE, **FIRST_NAMES_FEMALE}

# --- pymorphy3 (ленивая загрузка) -------------------------------------------

_MORPH_LOADED = False
_MORPH = None


def _morph():
    global _MORPH, _MORPH_LOADED
    if not _MORPH_LOADED:
        _MORPH_LOADED = True
        try:
            import pymorphy3  # type: ignore[import-not-found]

            _MORPH = pymorphy3.MorphAnalyzer()
        except Exception as exc:  # noqa: BLE001
            log.debug("pymorphy3 недоступен, используется fallback: %s", exc)
            _MORPH = None
    return _MORPH


# --- Fallback: склонение по правилам ----------------------------------------


def _decline_surname(word: str, gender: str, case: str) -> str:
    if case == "nomn":
        return word
    indeclinable = ("о", "е", "и", "ых", "их", "аго", "яго", "ко", "ук", "юк", "енко", "чук")
    if gender == "masc":
        if word.endswith(indeclinable):
            return word
        if word.endswith(("ский", "цкий", "ской", "ый", "ой")):
            base = word[:-2]
            return {
                "gent": base + "ого",
                "datv": base + "ому",
                "accs": base + "ого",
                "ablt": base + "им",
                "loct": base + "ом",
            }[case]
        if word.endswith(("ов", "ев", "ёв", "ин", "ын")):
            return {
                "gent": word + "а",
                "datv": word + "у",
                "accs": word + "а",
                "ablt": word + "ым",
                "loct": word + "е",
            }[case]
        return word
    # женский род
    if word.endswith(indeclinable):
        return word
    if word.endswith(("ская", "цкая", "ая")):
        base = word[:-2]
        return {
            "gent": base + "ой",
            "datv": base + "ой",
            "accs": base + "ую",
            "ablt": base + "ой",
            "loct": base + "ой",
        }[case]
    if word.endswith(("ова", "ева", "ёва", "ина", "ына")):
        base = word[:-1]
        return {
            "gent": base + "ой",
            "datv": base + "ой",
            "accs": base + "у",
            "ablt": base + "ой",
            "loct": base + "ой",
        }[case]
    return word


def _decline_patronymic(word: str, gender: str, case: str) -> str:
    if case == "nomn":
        return word
    if gender == "masc":
        if word.endswith(("ович", "евич", "ич")):
            return {
                "gent": word + "а",
                "datv": word + "у",
                "accs": word + "а",
                "ablt": word + "ем",
                "loct": word + "е",
            }[case]
        return word
    if word.endswith(("овна", "евна", "ична")):
        base = word[:-1]
        return {
            "gent": base + "ы",
            "datv": base + "е",
            "accs": base + "у",
            "ablt": base + "ой",
            "loct": base + "е",
        }[case]
    return word


def _decline_first(word: str, case: str) -> str:
    if case == "nomn":
        return word
    forms = FIRST_NAMES.get(word)
    if forms:
        return forms[_CASE_INDEX[case]]
    return word  # неизвестное имя — оставляем в именительном


# Тип имени → соответствующая граммема OpenCorpora для pymorphy3.
_KIND_TAG = {"surname": "Surn", "first": "Name", "patronymic": "Patr"}


def _decline_pymorphy(word: str, case: str, gender: str, kind: str) -> str:
    morph = _morph()
    if morph is None:
        return word
    parses = morph.parse(word)
    name_tag = _KIND_TAG.get(kind)

    def _matches(p) -> bool:
        if gender in ("masc", "femn") and p.tag.gender != gender:
            return False
        return True

    target = None
    # 1) предпочитаем разбор нужного типа имени (Surn/Name/Patr) + род
    if name_tag:
        for p in parses:
            if name_tag in str(p.tag) and _matches(p):
                target = p
                break
    # 2) любой разбор нужного рода
    if target is None:
        for p in parses:
            if _matches(p):
                target = p
                break
    # 3) первый разбор
    if target is None and parses:
        target = parses[0]
    if target is None:
        return word

    inflected = target.inflect({case})
    if not inflected:
        return word
    result = inflected.word
    # pymorphy3 возвращает форму в нижнем регистре — сохраняем регистр исходного слова.
    if word and word[0].isupper() and result:
        result = result[0].upper() + result[1:]
    return result


def decline_word(word: str, case: str, gender: str, kind: str) -> str:
    """Просклонять одно слово по падежу."""
    morph = _morph()
    if morph is not None:
        return _decline_pymorphy(word, case, gender, kind)
    if kind == "surname":
        return _decline_surname(word, gender, case)
    if kind == "patronymic":
        return _decline_patronymic(word, gender, case)
    if kind == "first":
        return _decline_first(word, case)
    return word


def decline_full_name(
    surname: str,
    first: str,
    patronymic: str,
    gender: str,
    case: str = "nomn",
) -> str:
    """Просклонять полное ФИО в заданный падеж."""
    parts = [
        decline_word(surname, case, gender, "surname"),
        decline_word(first, case, gender, "first"),
        decline_word(patronymic, case, gender, "patronymic"),
    ]
    return " ".join(p for p in parts if p)


__all__ = [
    "FIRST_NAMES",
    "FIRST_NAMES_MALE",
    "FIRST_NAMES_FEMALE",
    "decline_word",
    "decline_full_name",
]

