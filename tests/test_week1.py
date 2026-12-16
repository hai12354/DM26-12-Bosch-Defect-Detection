"""Kiểm thử quy trình tuần 1 bằng dữ liệu mẫu nhỏ trên máy chính."""

import json
import sys
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

if __package__ in (None, ""):
    _root = str(Path(__file__).resolve().parents[1])
    if _root not in sys.path:
        sys.path.insert(0, _root)

import numpy as np
import pandas as pd
import pytest

from src.download import CSV_NAME, download
from src.week1 import assignment_masks, build_week1, labels_from, stratified_assignment


def test_stratification_then_sampling():
    labels = np.repeat([0, 1], [100, 25])
    assignment = stratified_assignment(labels, seed=42)
    np.testing.assert_array_equal(assignment, stratified_assignment(labels, seed=42))
    masks = assignment_masks(assignment)
    assert np.all(sum(masks[name].astype(int) for name in ("train_full", "validation", "test")) == 1)
    assert np.all(~masks["train"] | masks["train_full"])
    expected = {"train_full": [60, 15], "validation": [20, 5], "test": [20, 5], "train": [6, 15]}
    for name, counts in expected.items():
        assert np.bincount(labels[masks[name]], minlength=2).tolist() == counts


@pytest.mark.parametrize("invalid", [None, -1, 2])
def test_invalid_labels(invalid):
    frame = pd.DataFrame({"Response": pd.array([0, invalid], dtype="Int8")})
    with pytest.raises(ValueError, match="Response"):
        labels_from(frame)


def test_chunked_exports(tmp_path):
    source = tmp_path / "train_numeric.csv"
    output = tmp_path / "results"
    # Tệp đầu vào nhỏ có hai trạm, một cột thiếu hoàn toàn và hai lớp.
    with source.open("w", encoding="utf-8", newline="") as handle:
        handle.write("Id,L0_S0_F0,L0_S0_F1,L1_S2_F2,Response\n")
        for index in range(125):
            first = "1.5" if index % 2 == 0 else ""
            second = "2.5" if index % 2 == 1 else ""
            handle.write(f"{index},{first},{second},,{int(index >= 100)}\n")

    summary = build_week1(source, output, chunk_size=17)
    assert summary == json.loads((output / "summary.json").read_text(encoding="utf-8"))
    assert (summary["rows"], summary["columns"], summary["labels"]) == (125, 5, [100, 25])
    assert summary["splits"] == {
        "train_full": [60, 15], "validation": [20, 5], "test": [20, 5], "train": [6, 15],
    }
    assert summary["chunk_metrics"]["blocks"] == 8
    assert summary["chunk_metrics"]["max_rows"] == 17
    assert summary["audit"]["duplicate_ids"] == 0
    assert summary["audit"]["overlapping_ids"] == 0
    assert {name: info["rows"] for name, info in summary["audit"]["exports"].items()} == {
        "train": 21, "validation": 25, "test": 25,
    }
    columns = pd.read_csv(output / "columns.csv").set_index("column")
    assert columns.loc["L0_S0_F0", "missing_count"] == 62
    assert columns.loc["L1_S2_F2", "missing_rate"] == 1
    assert columns.loc["L0_S0_F0", "dtype"] == "float32"
    stations = pd.read_csv(output / "stations.csv").set_index(["line", "station"])
    assert stations.loc[(0, 0), "observed_rows"] == 125
    assert stations.loc[(1, 2), "observed_rows"] == 0
    exported_ids = set()
    for name in ("train", "validation", "test"):
        frame = pd.read_parquet(output / f"{name}.parquet")
        counts = frame["Response"].value_counts().reindex([0, 1], fill_value=0)
        assert counts.tolist() == summary["splits"][name]
        assert exported_ids.isdisjoint(frame["Id"])
        exported_ids.update(frame["Id"])
    assert len(set(range(100, 125)) & exported_ids) == 25
    with pytest.raises(FileExistsError):
        build_week1(source, output)


def test_duplicate_ids(tmp_path):
    source = tmp_path / "train_numeric.csv"
    source.write_text("Id,L0_S0_F0,Response\n1,3,0\n1,4,1\n", encoding="utf-8")
    output = tmp_path / "results"
    with pytest.raises(ValueError, match="Id"):
        build_week1(source, output, chunk_size=1)
    assert not output.exists()


def test_week1_edge_cases(tmp_path):
    with pytest.raises(FileNotFoundError):
        build_week1(tmp_path / "missing.csv", tmp_path / "out")
    with pytest.raises(ValueError, match="0 và 1"):
        stratified_assignment(np.array([0, 2]), seed=42)


def test_download_uses_local_archive(tmp_path):
    payload = "Id,L0_S0_F0,Response\n1,3,0\n"
    archive_path = tmp_path / f"{CSV_NAME}.zip"
    with ZipFile(archive_path, "w") as archive:
        archive.writestr(f"bosch/{CSV_NAME}", payload)

    csv_path = download(tmp_path)

    assert csv_path == tmp_path / CSV_NAME
    assert csv_path.read_text(encoding="utf-8") == payload
    assert archive_path.is_file()


def test_download_uses_competition_bundle(tmp_path):
    nested = BytesIO()
    with ZipFile(nested, "w") as archive:
        archive.writestr(CSV_NAME, "Id,Response\n10,1\n")
    with ZipFile(tmp_path / "bosch-production-line-performance.zip", "w") as outer:
        outer.writestr(f"{CSV_NAME}.zip", nested.getvalue())
    assert download(tmp_path).read_text() == "Id,Response\n10,1\n"


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-v"]))
