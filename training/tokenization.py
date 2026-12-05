"""Токенизация для NER: выравнивание BIO-меток по подсловам (design §6).

Метку получает первая часть слова, остальным подсловам присваивается
``IGNORE_INDEX`` (-100), чтобы они не участвовали в функции потерь.
"""

from __future__ import annotations

from pii.schema import all_labels

IGNORE_INDEX = -100


def build_label_maps() -> tuple[dict[str, int], dict[int, str], list[str]]:
    """Вернуть ``(label2id, id2label, labels)`` по схеме BIO из ``pii.schema``."""
    labels = all_labels()
    label2id = {label: i for i, label in enumerate(labels)}
    id2label = {i: label for label, i in label2id.items()}
    return label2id, id2label, labels


def tokenize_and_align(
    tokens: list[str],
    labels: list[str],
    tokenizer,
    label2id: dict[str, int],
    max_length: int,
) -> tuple[list[int], list[int]]:
    """Токенизировать слова с выравниванием меток по подсловам.

    Возвращает ``(input_ids, label_ids)`` с ``[CLS]``/``[SEP]``; ``-100`` ставится
    специальным токенам и не-первым подсловам слова.
    """
    input_ids: list[int] = []
    label_ids: list[int] = []
    o_id = label2id["O"]
    content_limit = max_length - 2  # место под [CLS] и [SEP]

    for token, label in zip(tokens, labels):
        sub_ids = tokenizer.encode(token, add_special_tokens=False)
        for j, sub_id in enumerate(sub_ids):
            if len(input_ids) >= content_limit:
                break
            input_ids.append(sub_id)
            label_ids.append(label2id.get(label, o_id) if j == 0 else IGNORE_INDEX)
        if len(input_ids) >= content_limit:
            break

    return (
        [tokenizer.cls_token_id] + input_ids + [tokenizer.sep_token_id],
        [IGNORE_INDEX] + label_ids + [IGNORE_INDEX],
    )


__all__ = ["IGNORE_INDEX", "build_label_maps", "tokenize_and_align"]
