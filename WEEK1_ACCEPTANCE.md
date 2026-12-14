# Nghiệm thu tuần 1 · Bosch Production Line Performance

**Trạng thái ngày 10/12/2026 — Đã kiểm thử dữ liệu giả lập trên máy chính, chờ nghiệm thu dữ liệu Bosch.**

## Máy và tài nguyên

| Mục | Kết quả |
| --- | --- |
| Hệ điều hành | Windows |
| GPU xác nhận bằng `nvidia-smi` | GeForce RTX 3060, 12.288 MiB VRAM |
| RAM Windows nhận diện | Khoảng 7,87 GiB, còn 1,37 GiB tại thời điểm kiểm tra |
| Dung lượng trống ổ D chứa dự án | Khoảng 51,56 GiB |
| Conda và Python có sẵn | Conda 25.5.1, Python 3.13.5 trong môi trường `base` |
| Môi trường tuần 1 | `bosch` tại `E:\anaconda3\envs\bosch`, Python 3.11.13 |

Windows chặn bản Python tải từ Conda-forge. Bản Python 3.11.13 từ kênh Anaconda `defaults` chạy được và đã cài đủ thư viện trong `requirements.txt`. `environment.yml` dùng kênh `defaults`.

## Kiểm thử giả lập

- `python -m pytest -q` trên `bosch` cho kết quả **7 bài kiểm thử đạt trong 17,44 giây**, gồm cả giải nén ZIP cục bộ, kiểm tra nhãn, phân tầng, lấy mẫu và ID trùng.
- Lần chạy notebook dùng 125 dòng, 5 cột và seed 42. Lượt đọc đầy đủ có 8 khối, mỗi khối tối đa 17 dòng. DataFrame khối lớn nhất dùng 506 byte theo pandas. Đây là dung lượng DataFrame, còn mức RAM đỉnh của tiến trình trên dữ liệu Bosch đang chờ đo.
- Ba tệp Parquet đã được mở lại và đối chiếu từng ID, nhãn với dữ liệu đầu vào theo kết quả phân tầng. Số ID trùng và số ID giao nhau giữa các tập đều bằng 0.
- Kernel Jupyter `Python (bosch)` đã được đăng ký. Notebook chạy thành công với kernel này và đã lưu notebook thực thi, ba biểu đồ PNG, các bảng CSV, `summary.json` và Parquet trong `data/processed/week1_synthetic/`.

| Tập | Đạt | Lỗi | Tổng |
| --- | ---: | ---: | ---: |
| Toàn bộ | 100 | 25 | 125 |
| Train trước lấy mẫu | 60 | 15 | 75 |
| Train sau lấy mẫu | 6 | 15 | 21 |
| Validation | 20 | 5 | 25 |
| Test | 20 | 5 | 25 |

## Dữ liệu Bosch

Lệnh tải `train_numeric.csv.zip` qua Kaggle CLI trả về `Authentication required to call the Kaggle API`. Thư mục `data/raw/` chưa có ZIP hoặc CSV tại thời điểm kiểm tra. Các mục còn mở gồm lần chạy đầy đủ với số đo RAM đỉnh, EDA và nhận xét tiếng Việt theo số liệu Bosch, bảng phân tầng và lấy mẫu, cùng đối chiếu Parquet trên dữ liệu thật.
