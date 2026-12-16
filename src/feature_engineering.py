"""Tạo đặc trưng từ mặt nạ quan sát, trước khi điền các phép đo thiếu."""
import sys
from pathlib import Path

if __package__ in (None, ""):
    _root = str(Path(__file__).resolve().parents[1])
    if _root not in sys.path:
        sys.path.insert(0, _root)

import numpy as np
import pandas as pd

from src.week1 import production_structure


class RouteFeatures:
    """Trích xuất đặc trưng lộ trình sản xuất và mức độ quan sát từ mặt nạ giá trị thiếu."""

    def __init__(self, sensors):
        self.sensors = list(sensors)
        structure = production_structure(self.sensors)
        if len(structure) != len(self.sensors) or structure.empty:
            raise ValueError("Cần tên cảm biến dạng Lx_Sy_Fz.")
        self.stations = structure.groupby(["line", "station"], sort=True).indices

    def extract(self, frame: pd.DataFrame) -> tuple[pd.DataFrame, list[bytes]]:
        """Tính cờ quan sát theo trạm, số lượng phép đo và mẫu lộ trình cho từng dòng."""
        missing_cols = [col for col in self.sensors if col not in frame.columns]
        if missing_cols:
            raise KeyError(f"Thiếu {len(missing_cols)} cột cảm biến đầu vào, ví dụ: {missing_cols[:3]}")

        observed = frame[self.sensors].notna().to_numpy()
        visits = {}
        lines = {}
        for (line, station), indices in self.stations.items():
            seen = observed[:, indices].any(axis=1)
            visits[f"L{line}_S{station}_observed"] = seen
            lines[line] = seen if line not in lines else (lines[line] | seen)
        flags = pd.DataFrame(visits, index=frame.index)
        count = observed.sum(axis=1)
        line_matrix = np.column_stack(list(lines.values()))
        features = flags.assign(
            station_count=flags.sum(axis=1),
            line_count=line_matrix.sum(axis=1),
            measurement_count=count,
            missing_count=len(self.sensors) - count,
            missing_fraction=1.0 - count / len(self.sensors),
        )
        # Chuỗi byte giữ chính xác tập trạm có số đo, không giả định thứ tự đi qua.
        patterns = [row.tobytes() for row in np.packbits(flags.to_numpy(), axis=1)]
        return features.astype("float32"), patterns
