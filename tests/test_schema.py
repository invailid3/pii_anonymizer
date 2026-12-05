"""Тесты схемы разметки BIO."""

from pii.schema import (
    EntityType,
    OUTSIDE,
    all_labels,
    b_label,
    i_label,
    label_to_type,
)


def test_entity_types_count():
    assert len(list(EntityType)) == 14


def test_all_labels_count():
    labels = all_labels()
    assert OUTSIDE in labels
    # 14 типов * 2 метки (B-/I-) + O = 29
    assert len(labels) == 29
    assert len(set(labels)) == len(labels)


def test_bio_labels():
    assert b_label("PER") == "B-PER"
    assert i_label("PHONE") == "I-PHONE"


def test_label_to_type():
    assert label_to_type("B-SNILS") == "SNILS"
    assert label_to_type("I-SNILS") == "SNILS"
    assert label_to_type("O") is None
    assert label_to_type("B-UNKNOWN") is None
