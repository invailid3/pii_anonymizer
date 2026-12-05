"""Тесты слияния спанов (design §7.1)."""

from pii.merger import merge_spans
from pii.span import METHOD_MODEL, METHOD_RULE, Span


def _s(type_, start, end, method, conf):
    return Span(type_, start, end, conf, method, "x" * (end - start))


def test_checksum_rule_wins_over_model():
    rule = _s("SNILS", 0, 11, METHOD_RULE, 1.0)
    model = _s("PER", 0, 11, METHOD_MODEL, 0.9)
    merged = merge_spans([rule], [model])
    assert len(merged) == 1
    assert merged[0].type == "SNILS"
    assert merged[0].method == METHOD_RULE


def test_longest_wins_on_overlap():
    short = _s("PER", 0, 5, METHOD_MODEL, 0.9)
    long = _s("PER", 0, 11, METHOD_MODEL, 0.8)
    merged = merge_spans([], [short, long])
    assert len(merged) == 1
    assert merged[0].end - merged[0].start == 11


def test_non_overlapping_both_kept():
    a = _s("PHONE", 0, 5, METHOD_RULE, 0.9)
    b = _s("DATE", 10, 20, METHOD_RULE, 0.9)
    merged = merge_spans([a], [b])
    assert len(merged) == 2


def test_rule_beats_model_on_overlap():
    rule = _s("PHONE", 0, 15, METHOD_RULE, 0.9)
    model = _s("PER", 0, 20, METHOD_MODEL, 0.9)
    merged = merge_spans([rule], [model])
    assert len(merged) == 1
    assert merged[0].method == METHOD_RULE
