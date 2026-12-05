"""Тесты воспроизводимости."""

import random

from pii.repro import set_seed


def test_set_seed_is_deterministic():
    set_seed(42)
    first = random.random()
    set_seed(42)
    second = random.random()
    assert first == second
