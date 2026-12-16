"""So sánh mật độ lân cận của sản phẩm mới với tập sản phẩm đạt."""
import sys
from pathlib import Path

if __package__ in (None, ""):
    _root = str(Path(__file__).resolve().parents[1])
    if _root not in sys.path:
        sys.path.insert(0, _root)

from sklearn.decomposition import PCA
from sklearn.neighbors import LocalOutlierFactor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from src.preprocessing import SEED


def candidates(n_components: int = 8):
    """Sinh các cấu hình LOF kết hợp StandardScaler và PCA để đánh giá trên Validation."""
    for neighbors in (15, 35):
        model = make_pipeline(
            StandardScaler(), PCA(n_components=n_components, svd_solver="randomized", random_state=SEED),
            LocalOutlierFactor(n_neighbors=neighbors, novelty=True, algorithm="kd_tree", n_jobs=1),
        )
        yield {"n_neighbors": neighbors, "pca_components": n_components}, model
