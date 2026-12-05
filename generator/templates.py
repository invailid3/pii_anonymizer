"""Шаблоны жанров и рендеринг в (текст, спаны).

Плейсхолдеры: ``{TYPE}`` или ``{TYPE|падеж}``, где падеж — одно из
``nomn/gent/datv/accs/ablt/loct`` (для ``PER``). Остальные типы падеж игнорируют.
"""

from __future__ import annotations

import random
import re
from dataclasses import dataclass

from pii.schema import EntityType
from pii.span import METHOD_RULE, Span

from . import values
from .declension import decline_full_name

T = EntityType

_PLACEHOLDER_RE = re.compile(r"\{([A-Z_]+)(?:\|([a-z]+))?\}")


@dataclass(frozen=True)
class Template:
    id: str
    genre: str
    style: str
    text: str


TEMPLATES: list[Template] = [
    # заявление
    Template("appl-1", "заявление", "formal", "Я, {PER}, проживаю по адресу {ADDR}, прошу предоставить отпуск с {DATE}."),
    Template("appl-2", "заявление", "formal", "Прошу принять заявление от {PER|gent}. Контактный телефон: {PHONE}."),
    Template("appl-3", "заявление", "formal", "Прошу выдать справку. Паспорт {PASSPORT}, СНИЛС {SNILS}."),
    # договор
    Template("contract-1", "договор", "formal", "Договор заключён между {ORG} и {PER|ablt}. ИНН {INN}, расчётный счёт {ACCOUNT}."),
    Template("contract-2", "договор", "formal", "Исполнитель {ORG} обязуется оказать услуги заказчику {PER|datv}."),
    Template("contract-3", "договор", "formal", "Оплата производится по карте {CARD} в срок до {DATE}."),
    # жалоба
    Template("complaint-1", "жалоба", "formal", "Жалоба от {PER|gent} на действия {ORG}. Обратная связь: {EMAIL}."),
    Template("complaint-2", "жалоба", "formal", "Прошу разобраться в ситуации. Мой телефон {PHONE}, адрес {ADDR}."),
    # чат
    Template("chat-1", "чат", "chat", "привет, это {PER}. мой телефон {PHONE}, напишите на {EMAIL}"),
    Template("chat-2", "чат", "chat", "здравствуйте, я {PER}, заказ по адресу {ADDR}, когда привезёте?"),
    # резюме
    Template("resume-1", "резюме", "formal", "{PER}, дата рождения {DATE}. Контакты: {PHONE}, {EMAIL}."),
    Template("resume-2", "резюме", "formal", "Опыт работы в {ORG}, адрес офиса {ADDR}. Образование высшее."),
    # справка
    Template("cert-1", "справка", "formal", "Справка выдана {PER|datv} о трудоустройстве в {ORG}."),
    Template("cert-2", "справка", "formal", "Документы переданы {PER|datv}. Почтовый адрес: {ADDR}."),
    # письмо
    Template("letter-1", "письмо", "formal", "Уважаемый {PER}! Направляем документы по адресу {ADDR}."),
    Template("letter-2", "письмо", "formal", "В ответ на ваше письмо от {DATE} сообщаем реквизиты: ИНН {INN}."),
]

# Трудные отрицательные примеры (design §5.3) — без ПД, все токены помечаются ``O``.
NEGATIVE_TEMPLATES: list[Template] = [
    Template("neg-1", "отрицательный", "formal", "Заказ № 45231 на сумму 1299 рублей оформлен в 2021 году по статье 158."),
    Template("neg-2", "отрицательный", "formal", "Цена товара 5990 рублей, артикул 784512, год выпуска 2020."),
    Template("neg-3", "отрицательный", "formal", "Красная роза стоит 150 рублей. Вера в лучшее помогает. Любовь к музыке вечна."),
]


def render(template: str, rng: random.Random) -> tuple[str, list[Span]]:
    """Подставить значения в шаблон и вернуть (текст, спаны)."""
    person: dict[str, str] | None = None
    parts: list[str] = []
    spans: list[Span] = []
    offset = 0
    last = 0

    for m in _PLACEHOLDER_RE.finditer(template):
        parts.append(template[last : m.start()])
        offset += len(template[last : m.start()])

        entity_type = m.group(1)
        case = m.group(2) or "nomn"

        if entity_type == T.PER.value:
            if person is None:
                person = values.generate_person(rng)
            value = decline_full_name(
                person["surname"],
                person["first"],
                person["patronymic"],
                person["gender"],
                case,
            )
        else:
            value = values.VALUE_GENERATORS[entity_type](rng)  # type: ignore[operator]

        is_checksummed = entity_type in values.CHECKSUMMED_TYPES
        value = values.apply_value_noise(value, rng, is_checksummed)

        parts.append(value)
        spans.append(Span(entity_type, offset, offset + len(value), 1.0, METHOD_RULE, value))
        offset += len(value)
        last = m.end()

    parts.append(template[last:])
    return "".join(parts), spans


__all__ = ["Template", "TEMPLATES", "NEGATIVE_TEMPLATES", "render"]
