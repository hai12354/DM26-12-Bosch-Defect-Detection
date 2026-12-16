<<<<<<< HEAD
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest


class IsolationForestDetector:
    """Class huấn luyện và dự đoán điểm bất thường bằng Isolation Forest."""

    def __init__(self, contamination: float = 0.005, random_state: int = 42):
        self.model = IsolationForest(
            contamination=contamination,
            random_state=random_state,
            n_jobs=-1,
        )

    def fit(self, X: pd.DataFrame) -> "IsolationForestDetector":
        """Huấn luyện mô hình Isolation Forest trên tập dữ liệu X."""
        print("🌲 Đang huấn luyện mô hình Isolation Forest...")
        self.model.fit(X)
        return self

    def predict_anomaly_score(self, X: pd.DataFrame) -> np.ndarray:
        """Tính điểm bất thường (giá trị càng cao càng dễ bất thường)."""
        return -self.model.score_samples(X)

    def save_model(self, path: Path | str) -> None:
        """Lưu mô hình đã huấn luyện xuống đĩa."""
        output_path = Path(path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(self.model, output_path)
        print(f"💾 Đã lưu mô hình tại: {output_path}")


if __name__ == "__main__":
    print("✅ Module src/isolation_forest.py đã sẵn sàng!")
=======
﻿"""Rừng cô lập học các phép chia ngẫu nhiên trên sản phẩm đạt."""
from sklearn.ensemble import IsolationForest
from src.preprocessing import SEED


def candidates():
    for samples in (128, 512):
        yield {"n_estimators": 64, "max_samples": samples}, IsolationForest(
            n_estimators=64, max_samples=samples, n_jobs=1, random_state=SEED
        )
>>>>>>> a6a80a4b222512bde8874b600e2f17435694e954
