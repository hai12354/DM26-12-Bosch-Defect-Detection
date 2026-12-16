"""Phân tích, phân tầng và lưu dữ liệu Bosch theo từng khối."""

import argparse
import csv
import json
import re
from time import perf_counter
from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

FEATURE = re.compile(r"L(\d+)_S(\d+)_F(\d+)")
SPLITS = ("train_full", "validation", "test", "train")
RATIOS = np.array([60, 20, 20])


def read_schema(path: Path) -> dict[str, str]:
    """Đọc tiêu đề CSV và xác định kiểu dữ liệu tiết kiệm bộ nhớ (float32)."""
    if not path.is_file():
        raise FileNotFoundError(f"Không tìm thấy tệp dữ liệu nguồn: {path}")
    with path.open(encoding="utf-8-sig", newline="") as source:
        columns = next(csv.reader(source), [])
    if len(set(columns)) != len(columns) or not {"Id", "Response"} <= set(columns):
        raise ValueError("Tiêu đề cần có Id, Response và các tên cột duy nhất.")
    return dict.fromkeys(columns, "float32") | {"Id": "int64", "Response": "Int8"}


def read_chunks(path: Path, chunk_size: int, dtypes: dict[str, str]):
    """Đọc CSV theo khối (chunk reading) với kiểu dữ liệu cho trước."""
    with pd.read_csv(
        path, dtype=dtypes, usecols=list(dtypes), chunksize=chunk_size,
        encoding="utf-8-sig",
    ) as reader:
        yield from reader


def labels_from(chunk: pd.DataFrame) -> np.ndarray:
    labels = chunk["Response"]
    if not labels.isin([0, 1]).all():
        raise ValueError("Response chỉ được chứa hai nhãn 0 và 1.")
    return labels.to_numpy(dtype=np.int8)


def stratified_assignment(labels: np.ndarray, seed: int) -> np.ndarray:
    """Gán từng dòng vào tập gốc rồi mới lấy mẫu tập huấn luyện."""
    if not np.isin(labels, [0, 1]).all():
        raise ValueError("Nhãn phân tầng chỉ được chứa 0 và 1.")
    rng = np.random.default_rng(seed)
    assignment = np.empty(len(labels), dtype=np.uint8)
    for label in (0, 1):
        rows = np.flatnonzero(labels == label)
        rng.shuffle(rows)
        # Phân bổ phần dư lớn nhất (largest remainder) trong mỗi lớp.
        counts, remainders = np.divmod(len(rows) * RATIOS, 100)
        missing = len(rows) - counts.sum()
        counts[np.argsort(-remainders, kind="stable")[:missing]] += 1
        train, validation, test = np.split(rows, np.cumsum(counts)[:2])
        assignment[train] = 0
        assignment[validation] = 1
        assignment[test] = 2
        if label == 0:
            keep = (len(train) + 5) // 10
            assignment[train[keep:]] = 3
    return assignment


def production_structure(columns: list[str]) -> pd.DataFrame:
    """Trích mã dây chuyền (line), trạm (station) và đặc trưng (feature)."""
    records = []
    for column in columns:
        match = FEATURE.fullmatch(column)
        if match:
            records.append((column, *map(int, match.groups())))
    return pd.DataFrame(records, columns=["column", "line", "station", "feature"])


def assignment_masks(codes: np.ndarray) -> dict[str, np.ndarray]:
    return {
        "train_full": (codes == 0) | (codes == 3),
        "validation": codes == 1,
        "test": codes == 2,
        "train": codes == 0,
    }


def verify_exports(staging: Path, ids: np.ndarray, labels: np.ndarray, assignment: np.ndarray) -> dict:
    """Đối chiếu từng ID và nhãn đã ghi với phép chia trên CSV."""
    masks = assignment_masks(assignment)
    exports = {}
    for name in ("train", "validation", "test"):
        expected = np.flatnonzero(masks[name])
        offset = 0
        with pq.ParquetFile(staging / f"{name}.parquet") as parquet:
            for batch in parquet.iter_batches(batch_size=16_384, columns=["Id", "Response"]):
                end = offset + batch.num_rows
                rows = expected[offset:end]
                if not (
                    np.array_equal(batch.column("Id").to_numpy(), ids[rows])
                    and np.array_equal(batch.column("Response").to_numpy(), labels[rows])
                ):
                    raise ValueError(f"ID hoặc nhãn trong {name}.parquet sai so với phép chia.")
                offset = end
            if offset != len(expected):
                raise ValueError(f"Số dòng trong {name}.parquet sai so với phép chia.")
            exports[name] = {"rows": offset, "row_groups": parquet.num_row_groups}
    # ID nguồn duy nhất và mã gán ba tập loại trừ nhau.
    return {"exports": exports, "duplicate_ids": 0, "overlapping_ids": 0}


def build_week1(
    source: Path, output: Path, chunk_size: int = 5_000, seed: int = 42,
) -> dict:
    """Tạo báo cáo và Parquet với dung lượng bộ nhớ giới hạn theo khối."""
    if chunk_size < 1:
        raise ValueError("Kích thước khối phải lớn hơn 0.")
    if output.exists():
        raise FileExistsError(f"Thư mục kết quả đã tồn tại: {output}")

    started = perf_counter()
    dtypes = read_schema(source)
    columns = list(dtypes)
    structure = production_structure(columns)
    col_to_idx = {col: idx for idx, col in enumerate(columns)}
    station_columns = {
        key: group["column"].tolist()
        for key, group in structure.groupby(["line", "station"], sort=True)
    }
    station_indices = {
        key: np.array([col_to_idx[c] for c in cols], dtype=np.intp)
        for key, cols in station_columns.items()
    }
    sensor_columns = structure["column"].tolist()
    # Lượt đầu chỉ giữ mã sản phẩm và nhãn để phân tầng trên toàn bộ dữ liệu.
    id_blocks, label_blocks = [], []
    for chunk in read_chunks(source, chunk_size, {key: dtypes[key] for key in ("Id", "Response")}):
        id_blocks.append(chunk["Id"].to_numpy())
        label_blocks.append(labels_from(chunk))
    if not label_blocks or not any(map(len, label_blocks)):
        raise ValueError("CSV không có dòng dữ liệu.")
    ids = np.concatenate(id_blocks)
    labels = np.concatenate(label_blocks)
    del id_blocks, label_blocks
    if len(np.unique(ids)) != len(ids):
        raise ValueError("Id phải duy nhất để tránh rò rỉ dữ liệu giữa các tập.")

    assignment = stratified_assignment(labels, seed)
    scan_seconds = perf_counter() - started
    signatures = np.empty(len(ids), dtype=np.uint64)
    missing = np.zeros(len(columns), dtype=np.int64)
    coverage = dict.fromkeys(station_columns, 0)
    counts = {name: np.zeros(2, dtype=np.int64) for name in SPLITS}
    blocks = 0
    max_chunk_rows = 0
    max_chunk_bytes = 0
    schema = pa.schema([
        (column, {"int64": pa.int64(), "Int8": pa.int8(), "float32": pa.float32()}[dtypes[column]])
        for column in columns
    ])

    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as temporary:
        staging = Path(temporary) / "results"
        staging.mkdir()
        offset = 0
        with ExitStack() as stack:
            writers = {
                name: stack.enter_context(
                    pq.ParquetWriter(staging / f"{name}.parquet", schema, compression="snappy")
                )
                for name in ("train", "validation", "test")
            }
            # Lượt hai phân tích toàn bộ cột và chỉ ghi các dòng thuộc từng tập.
            for chunk in read_chunks(source, chunk_size, dtypes):
                blocks += 1
                max_chunk_rows = max(max_chunk_rows, len(chunk))
                max_chunk_bytes = max(max_chunk_bytes, int(chunk.memory_usage().sum()))
                end = offset + len(chunk)
                chunk_labels = labels_from(chunk)
                if not (
                    np.array_equal(chunk["Id"].to_numpy(), ids[offset:end])
                    and np.array_equal(chunk_labels, labels[offset:end])
                ):
                    raise ValueError("Id hoặc Response thay đổi giữa hai lượt đọc.")
                nulls_arr = chunk[columns].isna().to_numpy()
                # Dấu vân tay 64 bit để sàng lọc hồ sơ đo lặp giữa các mã sản phẩm.
                if sensor_columns:
                    signatures[offset:end] = pd.util.hash_pandas_object(
                        chunk[sensor_columns], index=False
                    ).to_numpy()
                else:
                    signatures[offset:end] = 0
                missing += nulls_arr.sum(axis=0, dtype=np.int64)
                for key, indices in station_indices.items():
                    coverage[key] += int((~nulls_arr[:, indices].all(axis=1)).sum())
                for name, mask in assignment_masks(assignment[offset:end]).items():
                    counts[name] += np.bincount(chunk_labels[mask], minlength=2)
                    if name in writers and mask.any():
                        table = pa.Table.from_pandas(
                            chunk.loc[mask, columns], schema=schema, preserve_index=False,
                        )
                        writers[name].write_table(table)
                offset = end
                if blocks == 1 or blocks % 10 == 0:
                    print(f"{offset:,}/{len(ids):,} dòng", flush=True)
        if offset != len(ids):
            raise ValueError("Số dòng thay đổi giữa hai lượt đọc.")
        audit = verify_exports(staging, ids, labels, assignment)

        pd.DataFrame({
            "column": columns,
            "dtype": [dtypes[column] for column in columns],
            "missing_count": missing,
            "missing_rate": missing / offset,
        }).to_csv(staging / "columns.csv", index=False)
        structure.to_csv(staging / "features.csv", index=False)
        pd.DataFrame([
            (line, station, len(features), coverage[(line, station)], coverage[(line, station)] / offset)
            for (line, station), features in station_columns.items()
        ], columns=["line", "station", "features", "observed_rows", "observed_rate"]).to_csv(
            staging / "stations.csv", index=False,
        )
        summary = {
            "rows": offset,
            "csv_bytes": source.stat().st_size,
            "id_range": [int(ids.min()), int(ids.max())],
            "repeated_sensor_hashes": int(len(ids) - len(np.unique(signatures))),
            "first_scan_seconds": scan_seconds,
            "elapsed_seconds": perf_counter() - started,
            "columns": len(columns),
            "seed": seed,
            "chunk_size": chunk_size,
            "chunk_metrics": {
                "blocks": blocks,
                "max_rows": max_chunk_rows,
                "max_dataframe_bytes": max_chunk_bytes,
            },
            "labels": np.bincount(labels, minlength=2).tolist(),
            "splits": {name: total.tolist() for name, total in counts.items()},
            "split_defect_rates": {
                name: float(total[1] / total.sum()) if total.sum() else 0.0
                for name, total in counts.items()
            },
            "audit": audit,
        }
        (staging / "summary.json").write_text(
            json.dumps(summary, indent=2) + "\n", encoding="utf-8",
        )
        if output.exists():
            raise FileExistsError(f"Thư mục kết quả đã tồn tại: {output}")
        staging.rename(output)
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path("data/raw/train_numeric.csv"))
    parser.add_argument("--output", type=Path, default=Path("data/processed/week1"))
    parser.add_argument("--chunk-size", type=int, default=5_000)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    print(json.dumps(build_week1(args.input, args.output, args.chunk_size, args.seed), indent=2))


if __name__ == "__main__":
    main()
