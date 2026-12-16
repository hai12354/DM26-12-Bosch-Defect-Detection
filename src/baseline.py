"""Xếp hạng ngẫu nhiên tái lập để ước lượng lợi ích của mô hình."""
import sys
from pathlib import Path
from time import perf_counter

if __package__ in (None, ""):
    _root = str(Path(__file__).resolve().parents[1])
    if _root not in sys.path:
        sys.path.insert(0, _root)

import numpy as np
from src.preprocessing import SEED


def random_ranking(size: int, seed: int = SEED) -> tuple[np.ndarray, float]:
    """Sinh điểm xếp hạng ngẫu nhiên tái lập trong [0, 1) cho tập có kích thước size."""
    if size < 1:
        raise ValueError("Kích thước tập đánh giá phải lớn hơn 0.")
    start = perf_counter()
    scores = np.random.default_rng(seed).random(size)
    return scores, perf_counter() - start
