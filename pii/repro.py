"""Воспроизводимость: фиксация генераторов случайных чисел."""

from __future__ import annotations

import logging
import random

log = logging.getLogger(__name__)


def set_seed(seed: int) -> None:
    """Зафиксировать ``seed`` для всех доступных генераторов случайных чисел.

    Фиксируются генераторы Python, а также (если установлены) NumPy и PyTorch.
    Отсутствующие библиотеки безопасно пропускаются.
    """
    random.seed(seed)

    try:
        import numpy  # type: ignore[import-not-found]
    except ImportError:
        numpy = None  # type: ignore[assignment]
    if numpy is not None:
        numpy.random.seed(seed)

    try:
        import torch  # type: ignore[import-not-found]
    except ImportError:
        torch = None  # type: ignore[assignment]
    if torch is not None:
        torch.manual_seed(seed)
        if torch.cuda.is_available():
            torch.cuda.manual_seed_all(seed)

    log.debug("Зафиксирован seed=%s", seed)
