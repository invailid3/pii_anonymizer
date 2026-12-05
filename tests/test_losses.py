"""Тесты функций потерь (пропускаются, если torch не установлен)."""

import pytest

torch = pytest.importorskip("torch")

from training.losses import FocalLoss, WeightedCrossEntropyLoss  # noqa: E402


def test_weighted_ce_loss_scalar():
    loss_fn = WeightedCrossEntropyLoss()
    logits = torch.randn(2, 5, 29)
    labels = torch.randint(0, 29, (2, 5))
    loss = loss_fn(logits, labels)
    assert loss.dim() == 0
    assert loss.item() > 0


def test_weighted_ce_ignores_minus100():
    loss_fn = WeightedCrossEntropyLoss()
    logits = torch.randn(1, 4, 29)
    labels = torch.tensor([[-100, 3, -100, 7]])
    loss = loss_fn(logits, labels)
    assert loss.dim() == 0


def test_focal_loss_scalar():
    loss_fn = FocalLoss(gamma=2.0)
    logits = torch.randn(2, 5, 29)
    labels = torch.randint(0, 29, (2, 5))
    loss = loss_fn(logits, labels)
    assert loss.dim() == 0
    assert loss.item() > 0


def test_focal_loss_downweights_confident():
    loss_fn = FocalLoss(gamma=2.0)
    # уверенный правильный прогноз должен давать меньший вклад, чем неуверенный
    confident = torch.tensor([[[0.0, 10.0]]])
    unconfident = torch.tensor([[[0.1, 0.3]]])
    labels = torch.tensor([[1]])
    l_conf = loss_fn(confident, labels)
    l_unconf = loss_fn(unconfident, labels)
    assert l_conf.item() < l_unconf.item()
