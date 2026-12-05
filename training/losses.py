"""Функции потерь для NER (design §6): взвешенный CE и focal loss."""

from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F


class WeightedCrossEntropyLoss(nn.Module):
    """CrossEntropy с весами классов (для дисбаланса ~90% меток ``O``)."""

    def __init__(self, weight=None, ignore_index: int = -100):
        super().__init__()
        self.weight = weight
        self.ignore_index = ignore_index

    def forward(self, logits: torch.Tensor, labels: torch.Tensor) -> torch.Tensor:
        # logits: (B, L, C), labels: (B, L) → сглаживаем в (B*L, C) и (B*L,)
        return F.cross_entropy(
            logits.view(-1, logits.size(-1)),
            labels.view(-1),
            weight=self.weight,
            ignore_index=self.ignore_index,
        )


class FocalLoss(nn.Module):
    """Focal loss (Lin et al., 2017) для токен-классификации."""

    def __init__(self, gamma: float = 2.0, alpha=None, ignore_index: int = -100):
        super().__init__()
        self.gamma = gamma
        self.alpha = alpha
        self.ignore_index = ignore_index

    def forward(self, logits: torch.Tensor, labels: torch.Tensor) -> torch.Tensor:
        flat_logits = logits.view(-1, logits.size(-1))
        flat_labels = labels.view(-1)
        ce = F.cross_entropy(
            flat_logits, flat_labels, reduction="none", ignore_index=self.ignore_index
        )
        pt = torch.exp(-ce)
        loss = ((1.0 - pt) ** self.gamma) * ce
        if self.alpha is not None:
            alpha_t = self.alpha[flat_labels.clamp(min=0)]
            mask = (flat_labels != self.ignore_index).to(loss.dtype)
            loss = loss * alpha_t * mask
        return loss.mean()


__all__ = ["WeightedCrossEntropyLoss", "FocalLoss"]
