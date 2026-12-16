<<<<<<< HEAD
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.neighbors import LocalOutlierFactor


class LOFDetector:
    """Class huấn luyện và dự đoán điểm bất thường bằng Local Outlier Factor."""

    def __init__(self, n_neighbors: int = 20, contamination: float = 0.005):
        self.model = LocalOutlierFactor(
            n_neighbors=n_neighbors,
            contamination=contamination,
            novelty=True,
            n_jobs=-1,
        )

    def fit(self, X: pd.DataFrame) -> "LOFDetector":
        """Huấn luyện mô hình LOF trên tập dữ liệu X."""
        print("🔍 Đang huấn luyện mô hình Local Outlier Factor (LOF)...")
        self.model.fit(X)
        return self

    def predict_anomaly_score(self, X: pd.DataFrame) -> np.ndarray:
        """Tính điểm bất thường (giá trị càng lớn càng dễ bất thường)."""
        return -self.model.score_samples(X)

    def save_model(self, path: Path | str) -> None:
        """Lưu mô hình LOF đã huấn luyện xuống đĩa."""
        output_path = Path(path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(self.model, output_path)
        print(f"💾 Đã lưu mô hình LOF tại: {output_path}")


if __name__ == "__main__":
    print("✅ Module src/lof.py đã sẵn sàng!")
=======
﻿"""So sánh mật độ lân cận của sản phẩm mới với tập sản phẩm đạt."""
from sklearn.decomposition import PCA
from sklearn.neighbors import LocalOutlierFactor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from src.preprocessing import SEED


def candidates():
    for neighbors in (15, 35):
        model = make_pipeline(
            StandardScaler(), PCA(n_components=8, svd_solver="randomized", random_state=SEED),
            LocalOutlierFactor(n_neighbors=neighbors, novelty=True, algorithm="kd_tree", n_jobs=1),
        )
        yield {"n_neighbors": neighbors, "pca_components": 8}, model
>>>>>>> a6a80a4b222512bde8874b600e2f17435694e954
