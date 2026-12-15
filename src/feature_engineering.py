"""Tạo đặc trưng từ mặt nạ quan sát, trước khi điền các phép đo thiếu."""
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
