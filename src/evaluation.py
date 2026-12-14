from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.metrics import auc, matthews_corrcoef, precision_recall_curve


def precision_at_k(
    y_true: np.ndarray,
    y_scores: np.ndarray,
    k: int = 1000,
) -> float:
    """Tính Precision@k dựa trên top k sản phẩm có điểm bất thường cao nhất."""
    y_true_arr = np.asarray(y_true)
    y_scores_arr = np.asarray(y_scores)
    if len(y_scores_arr) == 0 or k <= 0:
        return 0.0

    top_k_indices = np.argsort(y_scores_arr)[::-1][:k]
    return float(np.mean(y_true_arr[top_k_indices]))


def recall_at_k(
    y_true: np.ndarray,
    y_scores: np.ndarray,
    k: int = 1000,
) -> float:
    """Tính Recall@k dựa trên top k sản phẩm có điểm bất thường cao nhất."""
    y_true_arr = np.asarray(y_true)
    y_scores_arr = np.asarray(y_scores)
    if len(y_scores_arr) == 0 or k <= 0:
        return 0.0

    top_k_indices = np.argsort(y_scores_arr)[::-1][:k]
    total_positives = np.sum(y_true_arr)
    if total_positives == 0:
        return 0.0
    return float(np.sum(y_true_arr[top_k_indices]) / total_positives)


def evaluate_model(
    y_true: np.ndarray,
    y_scores: np.ndarray,
    top_k: int = 1000,
) -> dict:
    """Tính toán toàn bộ 4 chỉ số đánh giá theo yêu cầu Tuần 2."""
    y_true_arr = np.asarray(y_true)
    y_scores_arr = np.asarray(y_scores)

    precision, recall, _ = precision_recall_curve(y_true_arr, y_scores_arr)
    pr_auc = auc(recall, precision)

    # Chọn ngưỡng phân loại theo top k sản phẩm nghi ngờ nhất
    if len(y_scores_arr) > 0:
        cutoff_idx = min(max(top_k - 1, 0), len(y_scores_arr) - 1)
        threshold = np.sort(y_scores_arr)[::-1][cutoff_idx]
        y_pred = (y_scores_arr >= threshold).astype(int)
    else:
        y_pred = np.array([], dtype=int)

    mcc = matthews_corrcoef(y_true_arr, y_pred) if len(y_pred) > 0 else 0.0
    p_k = precision_at_k(y_true_arr, y_scores_arr, k=top_k)
    r_k = recall_at_k(y_true_arr, y_scores_arr, k=top_k)

    return {
        "PR-AUC": round(float(pr_auc), 4),
        "MCC": round(float(mcc), 4),
        f"Precision@{top_k}": round(p_k, 4),
        f"Recall@{top_k}": round(r_k, 4),
    }


if __name__ == "__main__":
    print("✅ Module src/evaluation.py đã sẵn sàng!")