"""Тесты токенизации: выравнивание BIO-меток по подсловам (design §6)."""

from training.tokenization import IGNORE_INDEX, build_label_maps, tokenize_and_align


class FakeTokenizer:
    cls_token_id = 101
    sep_token_id = 102

    def encode(self, token, add_special_tokens=False):
        return [ord(c) for c in token]


def test_build_label_maps():
    label2id, id2label, labels = build_label_maps()
    assert label2id["O"] == 0
    assert len(labels) == 29  # O + 14 типов * (B-/I-)
    assert id2label[label2id["B-PER"]] == "B-PER"
    assert id2label[label2id["I-PER"]] == "I-PER"


def test_tokenize_and_align_first_subword_gets_label():
    tok = FakeTokenizer()
    label2id = {"O": 0, "B-PER": 1, "I-PER": 2}
    ids, labs = tokenize_and_align(["Иван", "Иванов"], ["B-PER", "I-PER"], tok, label2id, 20)
    assert ids[0] == tok.cls_token_id
    assert ids[-1] == tok.sep_token_id
    # "Иван" (4 подслова): первый — B-PER, остальные — -100
    assert labs[1] == 1
    assert labs[2:5] == [IGNORE_INDEX] * 3
    # "Иванов" (6 подслов): первый — I-PER, остальные — -100
    assert labs[5] == 2
    assert labs[6:11] == [IGNORE_INDEX] * 5
    assert labs[-1] == IGNORE_INDEX


def test_tokenize_and_align_truncates_to_max_length():
    tok = FakeTokenizer()
    label2id = {"O": 0, "B-PER": 1}
    ids, labs = tokenize_and_align(
        ["длинноеслово", "ещё", "слова"], ["B-PER", "O", "O"], tok, label2id, max_length=6
    )
    assert len(ids) == 6
    assert len(labs) == 6
    assert ids[0] == tok.cls_token_id
    assert ids[-1] == tok.sep_token_id
