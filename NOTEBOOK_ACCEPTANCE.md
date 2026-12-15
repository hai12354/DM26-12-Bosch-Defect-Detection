# Nghiệm thu notebook học thuật DM26-12

Đã chạy tuần tự bằng Python 3.11.18 trong Conda dm12. Mỗi notebook dùng nhân mới, xóa toàn bộ đầu ra cũ trước khi chạy. Thời gian chạy notebook 63.3 giây.

| Notebook theo thứ tự thực thi | Ô | Bảng | Hình | Nhận xét động | Thực thi | Lỗi |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| [01_load_data.ipynb](notebooks/01_load_data.ipynb) | 13 | 2 | 1 | 3 | PASS | 0 |
| [01_week1_bosch.ipynb](notebooks/01_week1_bosch.ipynb) | 19 | 3 | 7 | 10 | PASS | 0 |
| [02_preprocessing.ipynb](notebooks/02_preprocessing.ipynb) | 11 | 3 | 1 | 4 | PASS | 0 |
| [03_feature_engineering.ipynb](notebooks/03_feature_engineering.ipynb) | 13 | 3 | 1 | 4 | PASS | 0 |
| [04_baseline.ipynb](notebooks/04_baseline.ipynb) | 11 | 1 | 1 | 2 | PASS | 0 |
| [05_isolation_forest.ipynb](notebooks/05_isolation_forest.ipynb) | 15 | 3 | 1 | 4 | PASS | 0 |
| [06_lof.ipynb](notebooks/06_lof.ipynb) | 17 | 4 | 1 | 5 | PASS | 0 |
| [08_random_forest.ipynb](notebooks/08_random_forest.ipynb) | 15 | 3 | 1 | 4 | PASS | 0 |
| [09_label_budget.ipynb](notebooks/09_label_budget.ipynb) | 13 | 2 | 1 | 3 | PASS | 0 |
| [07_evaluation.ipynb](notebooks/07_evaluation.ipynb) | 13 | 3 | 2 | 5 | PASS | 0 |
| [10_cases.ipynb](notebooks/10_cases.ipynb) | 17 | 4 | 1 | 5 | PASS | 0 |
| [11_rules.ipynb](notebooks/11_rules.ipynb) | 11 | 2 | 1 | 3 | PASS | 0 |
| **Tổng 12 notebook** | 168 | 33 | 19 | 52 | PASS | 0 |

Bảng và hình được đếm từ đầu ra HTML và PNG thực tế. Mỗi đầu ra có đúng một nhận xét Markdown ngay sau trong cùng ô, gồm kết quả quan sát, ý nghĩa và hướng phát triển cụ thể. Kết luận và đáp án vấn đáp được tính riêng khỏi số nhận xét.
Đã xác minh 64 dấu vân tay trước và sau thực thi. Các bảng so sánh, cấu hình, mô hình, điểm Test và Parquet gốc khớp bản đã nghiệm thu. Bộ notebook chính thức duy nhất nằm tại `notebooks/`, gồm cả đầu ra, và được ghi dấu vân tay tại `results/study/notebooks_manifest.json`.
Đối chiếu độc lập 42 dòng kết quả Validation và Test từ các điểm đã lưu. Đã kiểm tra số lượt, TP/FP/FN, precision, recall, MCC, AP, diện tích PR hình thang và ROC-AUC.

## Chạy lại

Từ thư mục dự án, thực hiện:

```powershell
conda activate dm12
python -m src.notebook_review
```

Trong JupyterLab, mở notebook trong `notebooks/`, chọn nhân dùng môi trường dm12 rồi chọn **Restart Kernel and Run All Cells** (khởi động lại nhân và chạy tất cả các ô). Để đăng ký nhân có tên riêng khi cần, dùng `python -m ipykernel install --user --name dm12 --display-name "Python (dm12)"`. Các notebook tự tìm gốc dự án từ thư mục hiện tại, dùng các tệp của nghiên cứu đã lưu cục bộ. Chạy lệnh nghiệm thu trên để cập nhật bộ notebook chính thức và manifest sau khi sửa nguồn.

Nhận xét so sánh cao nhất, thấp nhất và chênh lệch trên các đại lượng cùng đơn vị. Độ hiếm, tầm quan trọng của biến và sự đồng xuất hiện của các trạm chỉ cung cấp giả thuyết cần đối chiếu tại nhà máy.
