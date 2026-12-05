# pii-anonymizer

Гибридная система поиска и обезличивания персональных данных в русскоязычных текстах.

Система сочетает три части (см. `docs/design.md`):

1. **Правила с проверкой контрольных сумм** — для данных с жёстким форматом
   (СНИЛС, ИНН, паспорт, карты, телефон, email, госномер).
2. **Дообученная модель-трансформер (ruBERT)** — для данных, понятных только из
   контекста (ФИО, адреса, организации, даты).
3. **Модуль замены с поддержкой падежей** — суррогаты ставятся в нужную
   грамматическую форму, одинаковые упоминания одного человека заменяются одинаково.

## Установка

Требуется Python 3.11 или 3.12 (часть NLP-зависимостей нестабильна на 3.13).

```bash
# базовые зависимости (CLI, конфигурация)
pip install -e .

# для разработки (тесты, линтер)
pip install -e ".[dev]"

# NLP-зависимости (вехи M2–M6)
pip install -e ".[nlp]"

# сервис и демо (веха M7)
pip install -e ".[app]"
```

## Использование

```bash
pii-anonymizer --help
pii-anonymizer detect --text "Иванов Иван Иванович"
pii-anonymizer anonymize --file input.txt --mode tag
pii-anonymizer generate --output data/synthetic/dataset.jsonl
pii-anonymizer evaluate
```

> Команды `detect`, `anonymize`, `generate`, `evaluate` — заглушки на текущий
> момент; они будут реализованы по ходу вех (см. `docs/milestones.md`).

## Структура проекта

```
pii-anonymizer/
├── data/            # raw (NEREL), synthetic, gold_test
├── generator/       # шаблоны, Faker-провайдеры, валидаторы, склонение
├── training/        # train.py, config.yaml, notebook для Kaggle
├── pii/             # regex_detectors.py, ner_model.py, merger.py, anonymizer.py
├── eval/            # метрики, leak rate, отчёты
├── app/             # FastAPI + Streamlit
├── tests/           # тесты
└── docs/            # design.md, milestones.md
```

## Тесты

```bash
pytest
```

## Статус

Ход работ и вехи описаны в `docs/milestones.md`.
