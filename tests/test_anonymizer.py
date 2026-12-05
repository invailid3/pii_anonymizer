"""Тесты обезличивания (design §7.3): mask / tag / pseudo + журнал."""

from pii.anonymizer import anonymize
from pii.span import METHOD_MODEL, Span


class MockModel:
    def __init__(self, spans):
        self._spans = spans

    def predict(self, text):
        return list(self._spans)


def _per(text, start, end):
    return Span("PER", start, end, 0.95, METHOD_MODEL, text[start:end])


def test_mask_mode_phone():
    text = "Телефон +7 (912) 345-67-89."
    result = anonymize(text, mode="mask")
    assert "+7 (912) 345-67-89" not in result.text
    assert "[ТЕЛЕФОН]" in result.text


def test_journal_has_method_and_span():
    text = "Телефон +7 (912) 345-67-89."
    result = anonymize(text, mode="mask")
    assert len(result.journal) == 1
    entry = result.journal[0]
    assert entry.type == "PHONE"
    assert entry.method == "rule"
    assert entry.start == text.index("+7")
    assert entry.text == "+7 (912) 345-67-89"


def test_pseudo_person_dative():
    text = "Документы переданы Иванову."
    start = text.index("Иванову")
    model = MockModel([_per(text, start, start + len("Иванову"))])
    result = anonymize(text, mode="pseudo", model=model, seed=42)
    assert "Иванову" not in result.text
    replacement = result.journal[0].replacement
    # мужское имя в дательном падеже: фамилия заканчивается на «у»
    assert replacement.split()[0].endswith("у")


def test_pseudo_same_person_same_surrogate():
    text = "Иванов передал Иванову документы."
    s1 = text.index("Иванов")
    s2 = text.index("Иванову")
    model = MockModel([
        _per(text, s1, s1 + len("Иванов")),
        _per(text, s2, s2 + len("Иванову")),
    ])
    result = anonymize(text, mode="pseudo", model=model, seed=42)
    r1 = result.journal[0].replacement.split()[0]
    r2 = result.journal[1].replacement.split()[0]
    # один человек → одна и та же фамилия (в разных падежах)
    assert r1[:3] == r2[:3]


def test_tag_same_person_same_number():
    text = "Иванов передал Иванову документы. Петров согласился."
    s1 = text.index("Иванов")
    s2 = text.index("Иванову")
    s3 = text.index("Петров")
    model = MockModel([
        _per(text, s1, s1 + len("Иванов")),
        _per(text, s2, s2 + len("Иванову")),
        _per(text, s3, s3 + len("Петров")),
    ])
    result = anonymize(text, mode="tag", model=model)
    ids = [e.entity_id for e in result.journal]
    assert ids[0] == ids[1] == "PER_1"
    assert ids[2] == "PER_2"
    assert "[PER_1]" in result.text
    assert "[PER_2]" in result.text
