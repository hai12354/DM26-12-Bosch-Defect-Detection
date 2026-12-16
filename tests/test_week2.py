"""Kiểm tra dữ liệu thiếu, rò rỉ nhãn, xếp hạng và chấm sản phẩm mới."""
import sys
from pathlib import Path

if __package__ in (None, ""):
    _root = str(Path(__file__).resolve().parents[1])
    if _root not in sys.path:
        sys.path.insert(0, _root)

import joblib
import numpy as np
import pandas as pd
import pytest

from src import isolation_forest, lof
from src.baseline import random_ranking
from src.evaluation import metrics, metrics_at_budgets, normal_sample, score
from src.preprocessing import Preprocessor


def test_preprocessing_train_only(tmp_path):
    # 1/20 giá trị có mặt đúng ngưỡng giữ. Cột thứ ba hoàn toàn thiếu ở Train.
    frame = pd.DataFrame({
        "Id": np.arange(20), "Response": [0, 1]*10,
        "L0_S0_F0": np.arange(20.), "L1_S1_F1": [4.] + [np.nan]*19,
        "L1_S2_F2": [np.nan]*20,
    })
    proc = Preprocessor().fit([frame.iloc[:8], frame.iloc[8:]])
    assert proc.columns == ["L0_S0_F0", "L1_S1_F1"]
    new = frame.iloc[:1].copy()
    new.loc[:, ["L0_S0_F0", "L1_S1_F1", "L1_S2_F2"]] = [np.nan, np.nan, 7.]
    features, _ = proc.route.extract(new)
    assert features.iloc[0][["station_count", "line_count", "measurement_count", "missing_count"]].tolist() == [1,1,1,2]
    assert features.iloc[0].missing_fraction == pytest.approx(2/3)
    assert features.iloc[0].L1_S2_observed == 1
    transformed = proc.transform(new)
    assert transformed[0,:2].tolist() == [9.5, 4.]
    assert transformed[0,-1] == 0
    assert transformed.dtype == np.float32
    path = tmp_path / "pre.joblib"
    joblib.dump(proc, path)
    np.testing.assert_array_equal(transformed, joblib.load(path).transform(new.assign(Id=-1, Response=1)))


def test_budget_ties_and_seed():
    labels = np.zeros(205, dtype=int)
    labels[[0, 2, 10, 15]] = 1
    scores = np.ones(len(labels))
    row = metrics(labels, scores)
    assert (row["k"], row["hits"], row["precision"], row["recall"]) == (2,1,.5,.25)
    assert row["AP"] == pytest.approx(labels.mean())
    np.testing.assert_array_equal(random_ranking(205)[0], random_ranking(205)[0])
    assert not np.array_equal(random_ranking(205)[0], random_ranking(205, 43)[0])


@pytest.mark.parametrize("factory", [isolation_forest.candidates, lof.candidates])
def test_normal_fit_and_scores(factory):
    rng = np.random.default_rng(42)
    matrix = rng.normal(size=(800, 12)).astype("float32")
    labels = np.zeros(800, dtype=int)
    labels[:50] = 1
    matrix[:50] = 99
    reference = normal_sample(matrix, labels, 550)
    assert len(reference) == 550
    assert not (reference == 99).any()
    np.testing.assert_array_equal(reference, normal_sample(matrix, labels, 550))
    unseen = rng.normal(size=(101, 12)).astype("float32")
    for _, model in factory():
        model.fit(reference)
        scores, seconds = score(model, unseen)
        assert seconds >= 0 and scores.shape == (101,) and np.isfinite(scores).all()
        np.testing.assert_allclose(scores, -model.score_samples(unseen))
    empty_scores, empty_seconds = score(model, unseen[:0])
    assert empty_scores.shape == (0,) and empty_seconds == 0.0


def test_median_normal_only_and_multi_budgets():
    frame = pd.DataFrame({
        "Id": np.arange(20),
        "Response": [0] * 15 + [1] * 5,
        "L0_S0_F0": list(range(15)) + [1000.0] * 5,
    })
    proc = Preprocessor(strategy="median", normal_only=True).fit([frame])
    assert proc.rows == 15
    test_row = pd.DataFrame({"Id": [99], "Response": [0], "L0_S0_F0": [np.nan]})
    transformed = proc.transform(test_row)
    assert transformed[0, 0] == pytest.approx(7.0)

    with pytest.raises(KeyError):
        proc.route.extract(pd.DataFrame({"Id": [1]}))

    y = np.zeros(400, dtype=int)
    y[:4] = 1
    scores = np.linspace(1.0, 0.0, 400)
    rows = metrics_at_budgets(y, scores, budgets=(0.5, 1.0, 2.0))
    assert [r["k"] for r in rows] == [2, 4, 8]
    assert [r["hits"] for r in rows] == [2, 4, 4]
    assert all(0.0 <= r["PR_AUC"] <= 1.0 and 0.0 <= r["ROC_AUC"] <= 1.0 for r in rows)


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-v"]))
