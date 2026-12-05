"""Тесты сборки набора данных (split по шаблонам, сборка, gold-тест)."""

import json

from training.dataset import (
    build_dataset,
    compute_stats,
    load_gold_test,
    load_split,
    split_templates,
)


def test_split_templates_disjoint_and_complete():
    templates = [f"t{i}" for i in range(20)]
    train, val, test = split_templates(templates, seed=1)
    assert len(train) + len(val) + len(test) == 20
    assert not (set(train) & set(val))
    assert not (set(train) & set(test))
    assert not (set(val) & set(test))


def test_compute_stats():
    splits = {
        "train": [{"spans": [{"type": "PER"}, {"type": "ADDR"}]}],
        "val": [{"spans": [{"type": "DATE"}]}],
    }
    stats = compute_stats(splits)
    assert stats["train"]["total_entities"] == 2
    assert stats["val"]["entities"] == {"DATE": 1}


def _write_nerel_split(tmp_path, split):
    d = tmp_path / "nerel" / split
    d.mkdir(parents=True, exist_ok=True)
    (d / "d1.txt").write_text("Барак Обама в Вашингтоне.", encoding="utf-8")
    (d / "d1.ann").write_text(
        "T1\tPERSON 0 11\tБарак Обама\nT2\tCITY 14 24\tВашингтоне\n",
        encoding="utf-8",
    )


def test_build_dataset_uses_template_split(tmp_path):
    for split in ("train", "dev", "test"):
        _write_nerel_split(tmp_path, split)

    out = tmp_path / "processed"
    stats = build_dataset(
        nerel_dir=tmp_path / "nerel",
        output_dir=out,
        synth_train=30,
        synth_val=10,
        synth_test=10,
        seed=2,
    )

    for split in ("train", "val", "test"):
        assert (out / f"{split}.jsonl").exists()

    template_ids = {}
    for split in ("train", "val", "test"):
        exs = load_split(out / f"{split}.jsonl")
        template_ids[split] = {ex["id"] for ex in exs if ex["source"] == "synthetic"}

    assert not (template_ids["train"] & template_ids["val"])
    assert not (template_ids["train"] & template_ids["test"])
    assert not (template_ids["val"] & template_ids["test"])

    assert stats["train"]["examples"] > 0
    # NEREL-документ попал в train (1 документ)
    assert any("PER" in s["entities"] for s in stats.values())


def test_load_gold_test(tmp_path):
    data = [
        {
            "data": {"text": "Иванов Иван, тел. 123."},
            "annotations": [
                {"result": [{"value": {"start": 0, "end": 11, "text": "Иванов Иван", "labels": ["PER"]}}]}
            ],
        }
    ]
    p = tmp_path / "gold.json"
    p.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    docs = load_gold_test(p)
    assert len(docs) == 1
    assert docs[0]["spans"][0]["type"] == "PER"
    assert "B-PER" in docs[0]["ner_tags"]
