"""Bộ biến đổi chung của thí nghiệm bốn tuần, học riêng trên Train đạt."""
from collections import Counter
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from src.feature_engineering import RouteFeatures


def frames(data, split, columns=None):
    with pq.ParquetFile(data / f"{split}.parquet") as source:
        for batch in source.iter_batches(columns=columns, batch_size=2048, use_threads=False):
            yield batch.to_pandas(use_threads=False)


class MedianRoute:
    def fit(self, data):
        with pq.ParquetFile(data / "train.parquet") as source:
            sensors = [c for c in source.schema_arrow.names if c not in ("Id", "Response")]
        self.route = RouteFeatures(sensors)
        self.patterns = Counter()
        self.rows = 0
        counts = np.zeros(len(sensors), dtype=int)
        for block in frames(data, "train"):
            normal = block.loc[block.Response == 0]
            _, keys = self.route.extract(normal)
            self.patterns.update(keys)
            self.rows += len(normal)
            counts += normal[sensors].count().to_numpy()
        if not self.rows:
            raise ValueError("Thiếu sản phẩm đạt trong Train")
        self.columns = [s for s, count in zip(sensors, counts) if count * 20 >= self.rows]
        medians = []
        # Trung vị chính xác theo nhóm cột để tránh tạo ma trận rộng trong RAM.
        for start in range(0, len(self.columns), 32):
            group = self.columns[start:start+32]
            values = pd.concat([f.loc[f.Response == 0, group] for f in frames(data, "train", ["Response", *group])])
            medians.extend(values.median().tolist())
        self.medians = np.array(medians, dtype="float32")
        return self

    def transform(self, block):
        route, keys = self.route.extract(block)
        for line in sorted({line for line, _ in self.route.stations}):
            cols = [f"L{line}_S{s}_observed" for l,s in self.route.stations if l == line]
            route[f"L{line}_observed"] = route[cols].max(axis=1)
        route["route_frequency"] = np.array([self.patterns[k]/self.rows for k in keys], dtype="float32")
        features = block[self.columns].to_numpy(dtype="float32")
        matrix = np.column_stack([np.where(np.isnan(features), self.medians, features), route])
        return matrix.astype("float32", copy=False), [*self.columns, *route.columns]


def materialize(data, split, processor, output):
    with pq.ParquetFile(data / f"{split}.parquet") as source:
        rows = source.metadata.num_rows
    offset = 0
    for block in frames(data, split):
        matrix, names = processor.transform(block)
        if offset == 0:
            dest = np.lib.format.open_memmap(output / f"{split}.npy", mode="w+", dtype="float32", shape=(rows,len(names)))
        dest[offset:offset+len(block)] = matrix
        offset += len(block)
    del dest
    if offset != rows:
        raise ValueError("Sai số dòng khi biến đổi")
    return names


def prepare(data, output):
    processor = MedianRoute().fit(data)
    joblib.dump(processor, output / "processor.joblib")
    for split in ("train", "validation"):
        print("Tạo ma trận", split, flush=True)
        names = materialize(data, split, processor, output)
    pd.Series(names, name="feature").to_csv(output / "features.csv", index=False)
    example = next(frames(data,"train")).head(8)
    example[["Id","Response",*processor.columns[:5]]].to_csv(output/"before.csv",index=False)
    pd.DataFrame(processor.transform(example)[0],columns=names).iloc[:,:5].to_csv(output/"after.csv",index=False)
    pd.DataFrame([dict(normal_rows=processor.rows,raw=len(processor.route.sensors),retained=len(processor.columns),
                       routes=len(processor.patterns),features=len(names))]).to_csv(output/"schema.csv",index=False)


def metadata(data, split):
    return pd.concat(frames(data, split, ["Id", "Response"]), ignore_index=True)
