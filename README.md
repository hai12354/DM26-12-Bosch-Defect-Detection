# DM26-12-Bosch-Defect-Detection

Đồ án môn Khai phá dữ liệu (Data Mining). Đề tài **Phát hiện sản phẩm lỗi trên dây chuyền sản xuất – So sánh phát hiện bất thường không giám sát và phân lớp có giám sát**.

Tuần 1 chuẩn bị dữ liệu và phân tích khám phá (exploratory data analysis, EDA) trên tệp có nhãn `train_numeric.csv` của [Bosch Production Line Performance](https://www.kaggle.com/c/bosch-production-line-performance/data). `Id` là mã sản phẩm, `Response=0` là đạt và `Response=1` là lỗi. Tập Test của đồ án được tách từ tệp có nhãn này.

## Cấu trúc

| Đường dẫn | Vai trò |
| --- | --- |
| [src/download.py](src/download.py) | Tải và giải nén tệp số của Bosch. |
| [src/week1.py](src/week1.py) | Đọc theo khối, tính thống kê, chia tập và xuất dữ liệu. |
| [notebooks/01_week1_bosch.ipynb](notebooks/01_week1_bosch.ipynb) | Hiển thị bảng, biểu đồ nhãn, dữ liệu thiếu và cấu trúc trạm. |
| [tests/](tests/) | Kiểm thử tự động (automated tests) với đầu vào nhỏ ở thư mục tạm. |
| [requirements.txt](requirements.txt), [environment.yml](environment.yml) | Khai báo môi trường Python 3.11 và thư viện. |
| `data/raw/`, `data/processed/` | Dữ liệu đầu vào và kết quả cục bộ. |
| [CHECKLIST.md](CHECKLIST.md) | Tiến độ thực hiện và các bước xác minh. |
| [WEEK1_ACCEPTANCE.md](WEEK1_ACCEPTANCE.md) | Báo cáo nghiệm thu tuần 1 trên máy chính. |

## Chạy trên máy chính

### 1. Lấy mã nguồn

```powershell
git clone https://github.com/hai12354/DM26-12-Bosch-Defect-Detection.git
cd DM26-12-Bosch-Defect-Detection
```

Nếu đã có bản clone, mở terminal ở thư mục gốc repository và chạy `git pull --ff-only`.

### 2. Tạo môi trường (environment)

Cài sẵn Conda trên máy chính nếu chọn cách này. Chạy lệnh từ thư mục gốc repository để Conda tìm được `requirements.txt`.

```powershell
conda env create -f environment.yml
conda activate bosch
```

Hoặc dùng Python 3.11 đã cài trên máy chính. Ví dụ với Windows PowerShell:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Sau khi kích hoạt môi trường theo một trong hai cách, đăng ký nhân Jupyter (Jupyter kernel) và chạy kiểm thử. Bộ kiểm thử tự tạo đầu vào nhỏ nên có thể chạy trước khi tải dữ liệu.

```powershell
python -m ipykernel install --user --name bosch --display-name "Python (bosch)"
python -m pytest -q
```

### 3. Tải dữ liệu qua Kaggle

Đăng nhập Kaggle, tham gia cuộc thi và chấp nhận điều khoản. Tạo thông tin xác thực API (API credentials) trong cài đặt tài khoản. Nếu dùng tệp xác thực kiểu cũ `kaggle.json`, đặt tệp ở `$HOME\.kaggle\kaggle.json` trên Windows. Nếu dùng token mới, cấu hình theo tài liệu Kaggle CLI và giữ bí mật token bên ngoài repository.

`python -m kaggle auth login` mở quy trình xác thực bằng trình duyệt nếu muốn dùng OAuth.

```powershell
python -m src.download
```

Script tải `train_numeric.csv.zip` bằng Kaggle CLI và giải nén vào `data/raw/train_numeric.csv`. Nếu đã tải ZIP qua trình duyệt, đặt vào `data/raw/train_numeric.csv.zip` rồi chạy cùng lệnh để giải nén. Nếu đã có CSV, đặt vào `data/raw/train_numeric.csv`. Dành đủ dung lượng đĩa cho tệp nén, CSV và kết quả Parquet trong lúc chạy. Với API token mới, có thể lưu token tại `$HOME\.kaggle\access_token`. Xem [trang dữ liệu cuộc thi](https://www.kaggle.com/competitions/bosch-production-line-performance/data) và [hướng dẫn Kaggle CLI](https://github.com/Kaggle/kaggle-cli/blob/main/docs/README.md).

### 4. Tạo báo cáo và mở notebook

```powershell
python -m src.week1 --chunk-size 5000 --seed 42
jupyter lab
```

Trong JupyterLab, mở `notebooks/01_week1_bosch.ipynb`, chọn `Python (bosch)` và chạy các ô theo thứ tự. Notebook dùng lại báo cáo nếu đã có, hoặc tạo báo cáo từ CSV khi chưa có.

Có thể giảm `--chunk-size` xuống `2000` nếu cần giảm bộ nhớ sử dụng. Khi chạy lại bằng CLI, chọn đường dẫn mới với `--output` để giữ kết quả cũ. Notebook đọc đường dẫn mặc định `data/processed/week1`; cập nhật biến `output` trong notebook nếu dùng đường dẫn khác.

## Cách xử lý dữ liệu

1. Lượt đầu chỉ đọc `Id` và `Response`. Kiểm tra mã duy nhất, kiểm tra hai nhãn hợp lệ và phân tầng (stratified split) riêng trong từng lớp theo tỷ lệ 60:20:20 cho Train, Validation và Test. Phần dư làm tròn được phân bổ theo phần lẻ lớn nhất trong mỗi lớp, nên tỷ lệ thực tế có thể lệch nhẹ do số dòng nguyên.
2. Sau khi chia tập, lấy mẫu giảm (undersampling) ngẫu nhiên trong Train. Giữ toàn bộ nhãn lỗi và giữ 10% nhãn đạt của Train, làm tròn đến số nguyên gần nhất. Validation và Test giữ tất cả dòng đã được phân vào hai tập đó. Seed mặc định `42` cho phép lặp lại phép chia với cùng dữ liệu và thứ tự dòng.
3. Lượt hai đọc theo khối (chunk reading). Cảm biến dùng `float32`, mã dùng `int64` và nhãn dùng `Int8`. Bộ nhớ chứa một khối dữ liệu rộng, các mảng mã và nhãn, cùng bộ tích lũy thống kê. Thiết kế hướng tới máy RAM 8 GB; mức sử dụng thực tế cần được đo trên máy chính.
4. Thống kê giá trị thiếu (missing data) theo cột và giải mã tên cột dạng `Lx_Sy_Fz` theo dây chuyền (line), trạm (station) và đặc trưng (feature). Một sản phẩm được tính có số đo tại trạm nếu ít nhất một đặc trưng tại trạm có giá trị. Các số đếm theo trạm có thể chồng lấp vì một sản phẩm có thể có số đo ở nhiều trạm.
5. Ghi kết quả Parquet theo từng nhóm dòng (row group) để giữ kiểu dữ liệu và giá trị thiếu. Mỗi lượt xử lý xuất vào thư mục tạm và chuyển sang thư mục đích sau khi ghi xong.

## Kết quả đầu ra

| Tệp trong `data/processed/week1/` | Nội dung |
| --- | --- |
| `summary.json` | Kích thước, seed, số khối, bộ nhớ DataFrame lớn nhất, số lượng nhãn theo thứ tự `[đạt, lỗi]` và kết quả đối chiếu ID/nhãn trên Parquet. `train_full` là số lượng Train trước lấy mẫu. |
| `columns.csv` | Kiểu đọc, số lượng và tỷ lệ thiếu của từng cột. |
| `features.csv` | Ánh xạ đặc trưng sang mã dây chuyền, trạm và đặc trưng. |
| `stations.csv` | Số đặc trưng, số dòng và tỷ lệ dòng có số đo theo trạm. |
| `train.parquet` | Tập Train sau lấy mẫu giảm. |
| `validation.parquet`, `test.parquet` | Hai tập đánh giá giữ nguyên thành phần sau phân tầng. |
| `label_distribution.csv`, `labels.png`, `missing.png`, `stations.png` | Bảng phân bố nhãn và ba biểu đồ được lưu khi chạy notebook. |

Các tệp Parquet giữ `Id` để đối chiếu sản phẩm và `Response` để đánh giá nhãn. Notebook dùng bảng tổng hợp để vẽ biểu đồ mà không cần nạp cả tệp Parquet vào bộ nhớ.
