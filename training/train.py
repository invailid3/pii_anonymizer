"""Обучение модели token-classification для NER (design §6).

Пример запуска (локально, CPU):
    python -m training.train --config training/config.yaml

На Kaggle/Colab — тот же скрипт с ``--config training/config_kaggle.yaml`` (GPU).
"""

from __future__ import annotations

import argparse
import json
import logging
import random
from collections import Counter
from pathlib import Path

import yaml

from .losses import FocalLoss, WeightedCrossEntropyLoss
from .tokenization import build_label_maps, tokenize_and_align

log = logging.getLogger(__name__)


def set_seed(seed: int) -> None:
    """Зафиксировать генераторы случайных чисел (воспроизводимость)."""
    random.seed(seed)
    try:
        import numpy as np

        np.random.seed(seed)
    except ImportError:
        pass
    try:
        import torch

        torch.manual_seed(seed)
        if torch.cuda.is_available():
            torch.cuda.manual_seed_all(seed)
    except ImportError:
        pass


def load_examples(path: str | Path) -> list[dict]:
    """Загрузить JSONL-сплит (формат из ``training.dataset``)."""
    examples: list[dict] = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.strip():
            examples.append(json.loads(line))
    return examples


def compute_class_weights(examples: list[dict], label2id: dict[str, int]):
    """Веса классов по обратной частоте (для взвешенного CE)."""
    import torch

    counts: Counter = Counter()
    for ex in examples:
        for label in ex["ner_tags"]:
            counts[label2id.get(label, label2id["O"])] += 1
    total = sum(counts.values())
    n = len(label2id)
    weights = torch.ones(n)
    for idx, c in counts.items():
        weights[idx] = total / (n * max(c, 1))
    return weights


def build_datasets(examples: list[dict], tokenizer, label2id: dict[str, int], max_length: int):
    """Подготовить ``input_ids``/``labels`` с выравниванием меток."""
    input_ids: list[list[int]] = []
    labels: list[list[int]] = []
    for ex in examples:
        ids, labs = tokenize_and_align(ex["tokens"], ex["ner_tags"], tokenizer, label2id, max_length)
        input_ids.append(ids)
        labels.append(labs)
    return input_ids, labels


def collate_fn(batch: list[dict], tokenizer) -> dict:
    """Паддинг батча до максимальной длины в батче."""
    import torch

    pad = tokenizer.pad_token_id if tokenizer.pad_token_id is not None else tokenizer.eos_token_id
    max_len = max(len(b["input_ids"]) for b in batch)
    input_ids, labels, attention_mask = [], [], []
    for b in batch:
        n = len(b["input_ids"])
        input_ids.append(b["input_ids"] + [pad] * (max_len - n))
        labels.append(b["labels"] + [-100] * (max_len - n))
        attention_mask.append([1] * n + [0] * (max_len - n))
    return {
        "input_ids": torch.tensor(input_ids, dtype=torch.long),
        "attention_mask": torch.tensor(attention_mask, dtype=torch.long),
        "labels": torch.tensor(labels, dtype=torch.long),
    }


def evaluate(model, loader, device, id2label: dict[int, str]) -> dict:
    """Оценить P/R/F1 на уровне сущностей (``seqeval``)."""
    import torch
    from seqeval.metrics import f1_score, precision_score, recall_score

    model.eval()
    true_all: list[list[str]] = []
    pred_all: list[list[str]] = []
    with torch.no_grad():
        for batch in loader:
            logits = model(
                input_ids=batch["input_ids"].to(device),
                attention_mask=batch["attention_mask"].to(device),
            ).logits
            preds = logits.argmax(dim=-1).cpu().numpy()
            labels = batch["labels"].cpu().numpy()
            for p, l in zip(preds, labels):
                true_seq = []
                pred_seq = []
                for pi, li in zip(p, l):
                    if li == -100:
                        continue
                    true_seq.append(id2label[li])
                    pred_seq.append(id2label[pi])
                true_all.append(true_seq)
                pred_all.append(pred_seq)
    p = precision_score(true_all, pred_all, average="micro", zero_division=0)
    r = recall_score(true_all, pred_all, average="micro", zero_division=0)
    f1 = f1_score(true_all, pred_all, average="micro", zero_division=0)
    return {"precision": float(p), "recall": float(r), "f1": float(f1)}


def find_best_o_threshold(model, loader, device, label2id: dict[str, int], id2label: dict[int, str]):
    """Подобрать порог метки ``O`` по F2 (приоритет полноты, design §6)."""
    import numpy as np
    import torch
    from seqeval.metrics import precision_score, recall_score

    model.eval()
    o_idx = label2id["O"]
    sentences: list[tuple[list, list, list]] = []
    with torch.no_grad():
        for batch in loader:
            logits = model(
                input_ids=batch["input_ids"].to(device),
                attention_mask=batch["attention_mask"].to(device),
            ).logits
            probs = torch.softmax(logits, dim=-1).cpu().numpy()
            labels = batch["labels"].cpu().numpy()
            for prob_row, lab_row in zip(probs, labels):
                o_probs, non_o_ids, true_ids = [], [], []
                for p, l in zip(prob_row, lab_row):
                    if l == -100:
                        continue
                    o_probs.append(float(p[o_idx]))
                    non_o = p.copy()
                    non_o[o_idx] = -1.0
                    non_o_ids.append(int(np.argmax(non_o)))
                    true_ids.append(id2label[int(l)])
                if o_probs:
                    sentences.append((o_probs, non_o_ids, true_ids))

    best_thr, best_f2 = 0.5, -1.0
    for thr in np.arange(0.1, 0.99, 0.05):
        true_all, pred_all = [], []
        for o_probs, non_o_ids, true_ids in sentences:
            pred = ["O" if op >= thr else id2label[n] for op, n in zip(o_probs, non_o_ids)]
            true_all.append(true_ids)
            pred_all.append(pred)
        p = precision_score(true_all, pred_all, average="micro", zero_division=0)
        r = recall_score(true_all, pred_all, average="micro", zero_division=0)
        f2 = (5 * p * r / (4 * p + r)) if (4 * p + r) > 0 else 0.0
        if f2 > best_f2:
            best_f2, best_thr = f2, float(thr)
    return best_thr, best_f2


def train(cfg: dict, max_steps: int | None = None) -> None:
    """Основной цикл обучения с ранней остановкой по F1 на val.

    ``max_steps`` ограничивает число шагов на эпоху (для смоук-теста).
    """
    import torch
    from torch.optim import AdamW
    from torch.utils.data import DataLoader
    from transformers import (
        AutoModelForTokenClassification,
        AutoTokenizer,
        get_linear_schedule_with_warmup,
    )

    set_seed(cfg.get("seed", 42))
    label2id, id2label, labels = build_label_maps()

    tokenizer = AutoTokenizer.from_pretrained(cfg["model_name"])
    model = AutoModelForTokenClassification.from_pretrained(
        cfg["model_name"],
        num_labels=len(labels),
        id2label=id2label,
        label2id=label2id,
        ignore_mismatched_sizes=True,
    )
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model.to(device)

    train_examples = load_examples(cfg["data"]["train"])
    val_examples = load_examples(cfg["data"]["val"])

    train_ids, train_lbls = build_datasets(train_examples, tokenizer, label2id, cfg["max_length"])
    val_ids, val_lbls = build_datasets(val_examples, tokenizer, label2id, cfg["max_length"])

    train_data = [{"input_ids": i, "labels": l} for i, l in zip(train_ids, train_lbls)]
    val_data = [{"input_ids": i, "labels": l} for i, l in zip(val_ids, val_lbls)]

    train_loader = DataLoader(
        train_data,
        batch_size=cfg["batch_size"],
        shuffle=True,
        collate_fn=lambda b: collate_fn(b, tokenizer),
    )
    val_loader = DataLoader(
        val_data,
        batch_size=cfg["batch_size"],
        shuffle=False,
        collate_fn=lambda b: collate_fn(b, tokenizer),
    )

    loss_cfg = cfg.get("loss") or {}
    loss_type = loss_cfg.get("type", "weighted")
    if loss_type == "focal":
        loss_fn = FocalLoss(gamma=loss_cfg.get("focal_gamma", 2.0), alpha=loss_cfg.get("focal_alpha"))
    elif loss_type == "weighted":
        loss_fn = WeightedCrossEntropyLoss(weight=compute_class_weights(train_examples, label2id).to(device))
    else:
        loss_fn = WeightedCrossEntropyLoss()

    no_decay = ["bias", "LayerNorm.weight"]
    optimizer = AdamW(
        [
            {
                "params": [p for n, p in model.named_parameters() if not any(nd in n for nd in no_decay)],
                "weight_decay": cfg.get("weight_decay", 0.01),
            },
            {
                "params": [p for n, p in model.named_parameters() if any(nd in n for nd in no_decay)],
                "weight_decay": 0.0,
            },
        ],
        lr=float(cfg["learning_rate"]),
    )
    total_steps = len(train_loader) * cfg.get("num_epochs", 5)
    warmup = int(total_steps * cfg.get("warmup_ratio", 0.1))
    scheduler = get_linear_schedule_with_warmup(optimizer, warmup, total_steps)

    output_dir = Path(cfg.get("output_dir", "models/rubert-tiny2"))
    output_dir.mkdir(parents=True, exist_ok=True)

    best_f1, patience = -1.0, 0
    for epoch in range(cfg.get("num_epochs", 5)):
        model.train()
        total_loss = 0.0
        for step, batch in enumerate(train_loader):
            logits = model(
                input_ids=batch["input_ids"].to(device),
                attention_mask=batch["attention_mask"].to(device),
            ).logits
            loss = loss_fn(logits, batch["labels"].to(device))
            loss.backward()
            optimizer.step()
            scheduler.step()
            optimizer.zero_grad()
            total_loss += loss.item()
            if max_steps is not None and step >= max_steps:
                break

        metrics = evaluate(model, val_loader, device, id2label)
        log.info(
            "epoch=%d loss=%.4f precision=%.4f recall=%.4f f1=%.4f",
            epoch,
            total_loss / max(1, len(train_loader)),
            metrics["precision"],
            metrics["recall"],
            metrics["f1"],
        )
        if metrics["f1"] > best_f1:
            best_f1 = metrics["f1"]
            patience = 0
            model.save_pretrained(output_dir)
            tokenizer.save_pretrained(output_dir)
            log.info("saved checkpoint to %s", output_dir)
        else:
            patience += 1
            if patience >= cfg.get("early_stopping_patience", 2):
                log.info("early stopping at epoch %d", epoch)
                break

    thr, f2 = find_best_o_threshold(model, val_loader, device, label2id, id2label)
    log.info("best O-threshold=%.3f (f2=%.4f)", thr, f2)
    (output_dir / "train_config.yaml").write_text(yaml.safe_dump(cfg, allow_unicode=True), encoding="utf-8")
    (output_dir / "o_threshold.txt").write_text(f"{thr}\n", encoding="utf-8")
    log.info("done. best_f1=%.4f", best_f1)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Обучение NER-модели")
    parser.add_argument("--config", default="training/config.yaml", help="Путь к YAML-конфигу.")
    parser.add_argument("--output-dir", default=None, help="Переопределить output_dir.")
    parser.add_argument("--max-steps", type=int, default=None, help="Ограничить число шагов на эпоху.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    cfg = yaml.safe_load(Path(args.config).read_text(encoding="utf-8"))
    if args.output_dir:
        cfg["output_dir"] = args.output_dir
    logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
    train(cfg, max_steps=args.max_steps)


if __name__ == "__main__":
    main()


