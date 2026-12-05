"""Слияние спанов правил и модели (design §7.1).

Правила:
- фрагмент с подтверждённой контрольной суммой (СНИЛС/ИНН/карта) побеждает;
- при прочих пересечениях выбирается более длинный фрагмент.
"""

from __future__ import annotations

from .span import Span

CHECKSUMMED_TYPES = {"SNILS", "INN", "CARD"}


def _priority(span: Span) -> int:
    if span.method == "rule" and span.type in CHECKSUMMED_TYPES:
        return 3  # подтверждённая контрольная сумма
    if span.method == "rule":
        return 2  # прочие правила
    return 1  # модель


def _overlap(a: Span, b: Span) -> bool:
    return a.start < b.end and b.start < a.end


def merge_spans(rule_spans: list[Span], model_spans: list[Span]) -> list[Span]:
    """Объединить спаны правил и модели, разрешив пересечения."""
    spans = list(rule_spans) + list(model_spans)
    spans.sort(key=lambda s: (-_priority(s), -(s.end - s.start), s.start))
    selected: list[Span] = []
    for span in spans:
        if not any(_overlap(span, kept) for kept in selected):
            selected.append(span)
    return sorted(selected, key=lambda s: s.start)


__all__ = ["CHECKSUMMED_TYPES", "merge_spans"]
