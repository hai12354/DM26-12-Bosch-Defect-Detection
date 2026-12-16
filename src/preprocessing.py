"""Học phép điền thiếu, ngưỡng giữ cột và tần suất lộ trình riêng trên Train."""
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
import json
import os
import sys

if __package__ in (None, ""):
    _root = str(Path(__file__).resolve().parents[1])
    if _root not in sys.path:
        sys.path.insert(0, _root)

import joblib
import numpy as np
import pyarrow.parquet as pq

from src.feature_engineering import RouteFeatures

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/processed/week1"
CACHE = ROOT / "data/processed/week2"
MODELS = ROOT / "results/models"
METRICS = ROOT / "results/metrics"
TABLES = ROOT / "results/tables"
FIGURES = ROOT / "results/figures"
SEED = 42


def batches(split, batch_size=2048):
    """Đọc dữ liệu Parquet theo từng lô để giới hạn dung lượng RAM."""
    path = DATA / f"{split}.parquet"
    if not path.is_file():
        raise FileNotFoundError(f"Không tìm thấy tệp Parquet cho tập '{split}': {path}")
    with pq.ParquetFile(path) as source:
        for batch in source.iter_batches(batch_size=batch_size, use_threads=False):
            yield batch.to_pandas(use_threads=False)


class Preprocessor:
    """Bộ tiền xử lý học trên Train: lọc cột thiếu > 95%, điền thiếu và tạo đặc trưng lộ trình."""

    def __init__(self, strategy: str = "mean", normal_only: bool = False):
        if strategy not in ("mean", "median"):
            raise ValueError("Chiến lược điền thiếu phải là 'mean' hoặc 'median'.")
        self.strategy = strategy
        self.normal_only = normal_only

    def fit(self, chunks):
        """Học danh sách cột giữ lại, giá trị điền thiếu và tần suất lộ trình từ Train."""
        self.patterns = Counter()
        self.rows = 0
        counts = None
        totals = None
        median_buffers = None

        for frame in chunks:
            if self.normal_only and "Response" in frame.columns:
                frame = frame.loc[frame["Response"] == 0]
            if frame.empty:
                continue
            if not hasattr(self, "route") or self.rows == 0:
                sensor_cols = [c for c in frame.columns if c not in ("Id", "Response")]
                self.route = RouteFeatures(sensor_cols)
                counts = np.zeros(len(self.route.sensors), dtype=np.int64)
                if self.strategy == "mean":
                    totals = np.zeros_like(counts, dtype=np.float64)
                else:
                    median_buffers = [[] for _ in self.route.sensors]

            values = frame[self.route.sensors].to_numpy(dtype="float32")
            finite_mask = np.isfinite(values)
            counts += finite_mask.sum(axis=0)
            if self.strategy == "mean":
                totals += np.nansum(values, axis=0, dtype=np.float64)
            else:
                for idx in range(len(self.route.sensors)):
                    col_vals = values[finite_mask[:, idx], idx]
                    if len(col_vals):
                        median_buffers[idx].append(col_vals)

            _, patterns = self.route.extract(frame)
            self.patterns.update(patterns)
            self.rows += len(frame)

        if not self.rows:
            raise ValueError("Train rỗng hoặc không có dòng hợp lệ để học tiền xử lý.")

        # Giữ cột có ít nhất 5% giá trị quan sát (loại cột thiếu > 95%).
        keep = counts * 20 >= self.rows
        self.columns = [name for name, ok in zip(self.route.sensors, keep) if ok]
        if self.strategy == "mean":
            self.means = (totals[keep] / counts[keep]).astype("float32")
        else:
            medians = [
                float(np.median(np.concatenate(median_buffers[idx]))) if median_buffers[idx] else 0.0
                for idx, ok in enumerate(keep) if ok
            ]
            self.means = np.array(medians, dtype="float32")
        return self

    def transform(self, frame):
        """Biến đổi một lô dữ liệu bằng các tham số đã học trên Train."""
        if not hasattr(self, "columns"):
            raise RuntimeError("Cần gọi fit() trước khi gọi transform().")
        derived, patterns = self.route.extract(frame)
        derived["route_frequency"] = np.fromiter(
            (self.patterns[key] / self.rows for key in patterns), dtype="float32", count=len(frame)
        )
        if not self.columns:
            return derived.to_numpy(dtype="float32")
        raw = frame[self.columns].to_numpy(dtype="float32")
        raw = np.where(np.isnan(raw), self.means, raw)
        return np.column_stack([raw, derived.to_numpy(dtype="float32")])


def fit_train():
    start = perf_counter()
    MODELS.mkdir(parents=True, exist_ok=True)
    processor = Preprocessor().fit(batches("train"))
    joblib.dump(processor, MODELS / "preprocessing.joblib")
    info = dict(train_rows=processor.rows, retained=len(processor.columns),
                dropped=len(processor.route.sensors)-len(processor.columns),
                route_patterns=len(processor.patterns), fit_seconds=perf_counter()-start)
    METRICS.mkdir(parents=True, exist_ok=True)
    (METRICS / "preprocessing.json").write_text(json.dumps(info, indent=2), encoding="utf8")
    return info


def prepare(split):
    """Ghi ma trận float32 theo khối để mô hình đọc lát cắt từ đĩa."""
    processor = joblib.load(MODELS / "preprocessing.joblib")
    CACHE.mkdir(parents=True, exist_ok=True)
    with pq.ParquetFile(DATA / f"{split}.parquet") as parquet:
        rows = parquet.metadata.num_rows
    start = perf_counter()
    with TemporaryDirectory(dir=CACHE) as folder:
        path = Path(folder) / f"{split}.npy"
        offset = 0
        for block, frame in enumerate(batches(split)):
            matrix = processor.transform(frame)
            if block == 0:
                output = np.lib.format.open_memmap(path, mode="w+", dtype="float32", shape=(rows, matrix.shape[1]))
            end = offset + len(frame)
            output[offset:end] = matrix
            offset = end
            if block % 25 == 0:
                print(f"{split} {end:,}/{rows:,}", flush=True)
        if offset != rows or rows == 0:
            raise ValueError("Số dòng đầu ra không hợp lệ.")
        del output
        os.replace(path, CACHE / path.name)
    return dict(split=split, rows=rows, features=matrix.shape[1], seconds=perf_counter()-start)


def inputs(split):
    """Nạp ma trận float32 (memmap) và nhãn Response tương ứng."""
    matrix_path = CACHE / f"{split}.npy"
    parquet_path = DATA / f"{split}.parquet"
    if not matrix_path.is_file():
        raise FileNotFoundError(f"Chưa tạo ma trận tiền xử lý cho '{split}': {matrix_path}")
    if not parquet_path.is_file():
        raise FileNotFoundError(f"Không tìm thấy tệp Parquet cho '{split}': {parquet_path}")
    matrix = np.load(matrix_path, mmap_mode="r")
    labels = pq.read_table(parquet_path, columns=["Response"], use_threads=False).column(0).to_numpy()
    if len(matrix) != len(labels):
        raise ValueError("Sai số dòng ma trận.")
    return matrix, labels
