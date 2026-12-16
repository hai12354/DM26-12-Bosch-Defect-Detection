"""Rừng cô lập học các phép chia ngẫu nhiên trên sản phẩm đạt."""
import sys
from pathlib import Path

if __package__ in (None, ""):
    _root = str(Path(__file__).resolve().parents[1])
    if _root not in sys.path:
        sys.path.insert(0, _root)

from sklearn.ensemble import IsolationForest
from src.preprocessing import SEED


def candidates():
    """Sinh các cấu hình Isolation Forest ứng viên để đánh giá trên Validation."""
    for samples in (128, 512):
        yield {"n_estimators": 64, "max_samples": samples}, IsolationForest(
            n_estimators=64, max_samples=samples, n_jobs=1, random_state=SEED
        )
