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