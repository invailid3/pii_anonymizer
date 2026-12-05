"""Тесты рендеринга шаблонов, BIO-разметки и сборки датасета."""

import random

from pii.span import Span

from generator.dataset import bio_annotate, generate_dataset
from generator.templates import render


def _stem(word: str) -> str:
    return word.rstrip("ауеыойиюя")


def test_render_spans_align_with_text():
    rng = random.Random(0)
    text, spans = render("Я, {PER}, тел. {PHONE}, СНИЛС {SNILS}.", rng)
    for span in spans:
        assert text[span.start : span.end] == span.text


def test_render_per_coreference():
    rng = random.Random(1)
    _, spans = render("От {PER|gent} к {PER|datv}.", rng)
    per = [s for s in spans if s.type == "PER"]
    assert len(per) == 2
    gent_words = per[0].text.split()
    datv_words = per[1].text.split()
    assert len(gent_words) == len(datv_words) == 3
    for gw, dw in zip(gent_words, datv_words):
        assert _stem(gw) == _stem(dw)


def test_render_dative_declines_surname():
    rng = random.Random(2)
    text, spans = render("Документы переданы {PER|datv}.", rng)
    per = [s for s in spans if s.type == "PER"]
    assert len(per) == 1
    # фамилия в дательном падеже должна заканчиваться на типичное окончание
    surname = per[0].text.split()[0]
    assert surname.endswith(("у", "ой", "е"))


def test_bio_annotate():
    text = "Я Иван Иванов."
    spans = [Span("PER", 2, 13, 1.0, "rule", "Иван Иванов")]
    tokens, labels = bio_annotate(text, spans)
    assert tokens == ["Я", "Иван", "Иванов."]
    assert labels == ["O", "B-PER", "I-PER"]


def test_generate_dataset():
    examples = generate_dataset(n=50, seed=42)
    assert len(examples) == 50
    for ex in examples:
        assert set(ex) >= {"text", "tokens", "ner_tags", "spans"}
        assert len(ex["tokens"]) == len(ex["ner_tags"])
        for span in ex["spans"]:
            assert ex["text"][span["start"] : span["end"]] == span["text"]


def test_negative_templates_are_all_O():
    examples = generate_dataset(n=200, seed=7, with_negatives=True)
    negatives = [ex for ex in examples if ex["genre"] == "отрицательный"]
    assert negatives, "ожидались отрицательные примеры"
    for ex in negatives:
        assert all(label == "O" for label in ex["ner_tags"])
