<<<<<<< HEAD
from pathlib import Path
import re
import numpy as np
import pandas as pd


class FeatureEngineer:
    """Class trích xuất các đặc trưng lộ trình sản xuất (Production Path Features)."""

    def __init__(self):
        pass

    def fit_transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """Tạo các đặc trưng về số lượng chỉ số, dây chuyền và trạm đã đi qua."""
        df_feat = df.copy()
        feature_cols = [c for c in df.columns if c not in ["Id", "Response"]]

        # Tách danh sách cột theo Line và Station
        stations = set()
        lines = set()
        for col in feature_cols:
            match = re.match(r"^(L\d+)_(S\d+)_F\d+$", col)
            if match:
                line, station = match.groups()
                lines.add(line)
                stations.add(f"{line}_{station}")

        # 1. Tổng số chỉ số đo lường có dữ liệu (chiều dài lộ trình ghi nhận)
        df_feat["path_feature_count"] = df[feature_cols].notnull().sum(axis=1)

        # 2. Đánh dấu các trạm (Station) mà sản phẩm đi qua
        for station in sorted(stations):
            st_cols = [c for c in feature_cols if c.startswith(f"{station}_")]
            if st_cols:
                df_feat[f"has_{station}"] = (
                    df[st_cols].notnull().any(axis=1).astype(int)
                )

        # 3. Đánh dấu các dây chuyền (Line) sản phẩm đi qua
        for line in sorted(lines):
            line_cols = [c for c in feature_cols if c.startswith(f"{line}_")]
            if line_cols:
                df_feat[f"has_{line}"] = (
                    df[line_cols].notnull().any(axis=1).astype(int)
                )

        # 4. Tổng số trạm sản phẩm ghé qua
        has_station_cols = [
            c for c in df_feat.columns if re.match(r"^has_L\d+_S\d+$", c)
        ]
        df_feat["total_stations_visited"] = df_feat[has_station_cols].sum(axis=1)

        print(
            f"✅ Đã tạo đặc trưng lộ trình thành công. Số cột mới: {df_feat.shape[1]}"
        )
        return df_feat


if __name__ == "__main__":
    print("✅ Module src/feature_engineering.py đã sẵn sàng!")
=======
﻿"""Tạo đặc trưng từ mặt nạ quan sát, trước khi điền các phép đo thiếu."""
import numpy as np
import pandas as pd

from src.week1 import production_structure


class RouteFeatures:
    def __init__(self, sensors):
        self.sensors = list(sensors)
        structure = production_structure(self.sensors)
        if len(structure) != len(self.sensors) or structure.empty:
            raise ValueError("Cần tên cảm biến dạng Lx_Sy_Fz.")
        self.stations = structure.groupby(["line", "station"], sort=True).indices

    def extract(self, frame):
        observed = frame[self.sensors].notna().to_numpy()
        visits = {}
        lines = {}
        for (line, station), indices in self.stations.items():
            seen = observed[:, indices].any(axis=1)
            visits[f"L{line}_S{station}_observed"] = seen
            lines[line] = lines.get(line, False) | seen
        flags = pd.DataFrame(visits, index=frame.index)
        count = observed.sum(axis=1)
        features = flags.assign(
            station_count=flags.sum(axis=1), line_count=np.stack(list(lines.values())).sum(axis=0),
            measurement_count=count, missing_count=len(self.sensors) - count,
            missing_fraction=1 - count / len(self.sensors),
        )
        # Chuỗi byte giữ chính xác tập trạm có số đo, không giả định thứ tự đi qua.
        patterns = [row.tobytes() for row in np.packbits(flags.to_numpy(), axis=1)]
        return features.astype("float32"), patterns
>>>>>>> a6a80a4b222512bde8874b600e2f17435694e954
