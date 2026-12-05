"""Инференс NER-модели: загрузка чекпоинта и предсказание спанов.

Модель работает на подсловах; спаны возвращаются в символьных смещениях
исходного текста (метка слова берётся по первому подслову — как при обучении).
"""

from __future__ import annotations

import re
from pathlib import Path

from .span import METHOD_MODEL, Span

_TOKEN_RE = re.compile(r"\S+")


class NerModel:
    """Обёртка над дообученной моделью token-classification."""

    def __init__(self, model_dir: str | Path, device: str | None = None, o_threshold: float | None = None):
        import torch
        from transformers import AutoModelForTokenClassification, AutoTokenizer

        model_dir = str(model_dir)
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.tokenizer = AutoTokenizer.from_pretrained(model_dir)
        self.model = AutoModelForTokenClassification.from_pretrained(model_dir)
        self.model.to(self.device)
        self.model.eval()
        self.id2label = {int(k): v for k, v in self.model.config.id2label.items()}
        self.label2id = {v: k for k, v in self.id2label.items()}

        if o_threshold is None:
            thr_path = Path(model_dir) / "o_threshold.txt"
            o_threshold = float(thr_path.read_text().strip()) if thr_path.exists() else 0.5
        self.o_threshold = o_threshold

    def predict(self, text: str) -> list[Span]:
        import torch

        words = [(m.group(), m.start(), m.end()) for m in _TOKEN_RE.finditer(text)]
        if not words:
            return []

        # токенизация слов в подслова
        input_ids = [self.tokenizer.cls_token_id]
        word_ranges: list[tuple[int, int]] = []
        for w, _, _ in words:
            sub_ids = self.tokenizer.encode(w, add_special_tokens=False)
            start = len(input_ids)
            input_ids.extend(sub_ids)
            word_ranges.append((start, start + len(sub_ids)))
        input_ids.append(self.tokenizer.sep_token_id)

        input_t = torch.tensor([input_ids], dtype=torch.long).to(self.device)
        with torch.no_grad():
            logits = self.model(input_t).logits
        probs = torch.softmax(logits, dim=-1)[0].cpu().numpy()  # (L, C)

        o_idx = self.label2id.get("O", 0)
        labels: list[str] = []
        confs: list[float] = []
        for wi, (w, _, _) in enumerate(words):
            start, end = word_ranges[wi]
            if start >= end:
                labels.append("O")
                confs.append(0.0)
                continue
            p = probs[start]  # первый подслово слова
            if p[o_idx] >= self.o_threshold:
                labels.append("O")
                confs.append(float(p[o_idx]))
            else:
                non_o = p.copy()
                non_o[o_idx] = -1.0
                best = int(non_o.argmax())
                labels.append(self.id2label[best])
                confs.append(float(p[best]))

        return _bio_to_spans_with_conf(text, words, labels, confs)


def _bio_to_spans_with_conf(
    text: str,
    words: list[tuple[str, int, int]],
    labels: list[str],
    confs: list[float],
) -> list[Span]:
    spans: list[Span] = []
    cur_type: str | None = None
    cur_start = 0
    cur_end = 0
    cur_confs: list[float] = []

    def flush() -> None:
        nonlocal cur_type
        if cur_type is not None:
            spans.append(
                Span(
                    cur_type,
                    cur_start,
                    cur_end,
                    max(cur_confs) if cur_confs else 1.0,
                    METHOD_MODEL,
                    text[cur_start:cur_end],
                )
            )
        cur_type = None
        cur_confs = []

    for (_, start, end), label, conf in zip(words, labels, confs):
        if label.startswith("B-"):
            flush()
            cur_type = label[2:]
            cur_start = start
            cur_end = end
            cur_confs = [conf]
        elif label.startswith("I-") and cur_type is not None:
            cur_end = end
            cur_confs.append(conf)
        else:
            flush()
    flush()
    return spans


__all__ = ["NerModel"]
