from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler


class DataPreprocessor:
    """Class xử lý làm sạch dữ liệu, lọc missing rate > 95% và chuẩn hóa."""

    def __init__(self, missing_threshold: float = 0.95):
        self.missing_threshold = missing_threshold
        self.selected_columns = []
        self.imputer = SimpleImputer(strategy="median")
        self.scaler = StandardScaler()

    def fit_transform(self, df: pd.DataFrame, is_train: bool = True) -> pd.DataFrame:
        """Lọc cột missing > 95%, điền giá trị thiếu và chuẩn hóa dữ liệu."""
        feature_cols = [c for c in df.columns if c not in ["Id", "Response"]]

        if is_train:
            # 1. Tính tỷ lệ missing trên tập Train
            missing_rates = df[feature_cols].isnull().mean()
            self.selected_columns = missing_rates[
                missing_rates <= self.missing_threshold
            ].index.tolist()
            print(
                f"📊 Số lượng cột ban đầu: {len(feature_cols)} "
                f"-> Sau khi lọc (missing <= {self.missing_threshold * 100}%): "
                f"{len(self.selected_columns)}"
            )

        # Giữ lại các cột đạt tiêu chuẩn
        X = df[self.selected_columns].values

        # 2. Imputation (Điền dữ liệu thiếu bằng Median) & Scaling
        if is_train:
            X_imputed = self.imputer.fit_transform(X)
            X_scaled = self.scaler.fit_transform(X_imputed)
        else:
            X_imputed = self.imputer.transform(X)
            X_scaled = self.scaler.transform(X_imputed)

        # 3. Tạo DataFrame kết quả
        df_processed = pd.DataFrame(
            X_scaled,
            columns=self.selected_columns,
            index=df.index,
        )

        if "Id" in df.columns:
            df_processed.insert(0, "Id", df["Id"].values)
        if "Response" in df.columns:
            df_processed["Response"] = df["Response"].values

        return df_processed


if __name__ == "__main__":
    print("✅ Module src/preprocessing.py đã sẵn sàng!")