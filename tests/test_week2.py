"""Kiểm tra dữ liệu thiếu, rò rỉ nhãn, xếp hạng và chấm sản phẩm mới."""
import joblib
import numpy as np
import pandas as pd
import pytest

from src import isolation_forest, lof
from src.baseline import random_ranking
from src.evaluation import metrics, normal_sample, score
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
