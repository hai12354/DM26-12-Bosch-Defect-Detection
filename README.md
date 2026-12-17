[![TAH · Bosch Defect Detection · Industrial ML](https://raw.githubusercontent.com/trananhhai2006/trananhhai2006/main/assets/banners/DM26-12-Bosch-Defect-Detection-v3.svg)](https://github.com/trananhhai2006)

## Bosch Defect Detection · Evaluated

Rank products for a limited inspection budget. **320 of 1,376 test defects found at 1%.**

### Problem and objective

Which ranking identifies the most defects when inspectors can check only a small fraction of the production line?

| Project overview | Implementation |
| --- | --- |
| Dataset and inputs | Bosch Production Line Performance · 1,183,747 products, including 6,879 defects. |
| Method and architecture | Build features → fit supervised and anomaly models → select on validation → rank the locked test split at equal budgets. |
| Technology stack | Random Forest · Isolation Forest · LOF |
| Repository structure | [notebooks](notebooks) · [src](src) · [results](results) · [tests](tests) |

### Installation and usage

Install `requirements.txt` with pip. Run `python run_all.py --smoke` on synthetic inputs. Follow §11–12 for the full study and test-release protocol.

### Experimental results, limitations and next steps

Random Forest recovered 320 of 1,376 test defects at 1% (23.26% recall). Most defects remain undetected at this budget. Explore drift across production periods.

**Author and project context** · [Tran Anh Hai](https://github.com/trananhhai2006) · Industrial ML. See the original Vietnamese documentation below for scope and credits.

---

# DM26-12 · Phát hiện sản phẩm lỗi trên dây chuyền sản xuất Bosch

| Tổng quan | Bosch Defect Detection |
| --- | --- |
| Kiến trúc | Quy trình M1–M7 xếp hạng sản phẩm theo rủi ro để ưu tiên kiểm tra khi nguồn lực có hạn. |
| Kết quả thực nghiệm | Với ngân sách kiểm tra 1%, Random Forest dùng toàn bộ nhãn lỗi huấn luyện phát hiện **320/1.376** sản phẩm lỗi trên tập Test. |
| Bắt đầu | Mục 11 hướng dẫn chạy thử với dữ liệu nhân tạo. Xem mục 7 và 12 trước khi tái lập đánh giá trên dữ liệu Bosch. |

Đồ án môn **Khai phá dữ liệu** (Data Mining), đề tài **Phát hiện sản phẩm lỗi trên dây chuyền sản xuất – So sánh phát hiện bất thường không giám sát và phân lớp có giám sát**.

Dây chuyền Bosch ghi lại nhiều phép đo cảm biến đã ẩn danh cho từng sản phẩm. Mỗi sản phẩm là một véc-tơ rất thưa gồm 968 phép đo; nhãn cuối chuyền `Response=0` là đạt và `Response=1` là lỗi. Năng lực kiểm tra cuối chuyền có hạn, nên bài toán không phải là dự đoán nhãn cho toàn bộ sản lượng mà là **xếp hạng sản phẩm để chọn ra một tỷ lệ nhỏ cần kiểm tra trước**. Đồ án so sánh ba hướng: xếp hạng ngẫu nhiên làm mốc, phát hiện bất thường không giám sát (Isolation Forest, LOF) và phân lớp có giám sát (Random Forest có trọng số lớp). Ba mô hình học dùng chung một ma trận 536 đặc trưng; cả bốn phương án dùng cùng thứ tự dòng, cùng tập Validation/Test, cùng ba ngân sách kiểm tra và cùng một giao thức đánh giá.

## Bàn giao nhanh

- **Báo cáo:** [PDF 20 trang](reports/final/ban_nop/Bao_cao.pdf) · [Word chỉnh sửa](reports/final/ban_nop/Bao_cao.docx) · [12 slide](reports/final/ban_nop/Thuyet_trinh.pptx) · [60 câu vấn đáp](reports/final/VAN_DAP.md).
- **Notebook:** [12 notebook chính thức đã thực thi](notebooks/) · [Manifest đầu ra](results/study/notebooks_manifest.json) · [Nghiệm thu notebook](NOTEBOOK_ACCEPTANCE.md).
- **Kết quả khóa:** [Bảng Test 21 dòng](results/study/final/budgets.csv) · [20 hồ sơ sản phẩm](results/study/final/cases.csv) · [Độ nhạy theo ba seed](results/study/sensitivity/README.md) · [15 luật Apriori](results/study/mining/rules.csv).
- **Nghiệm thu:** [Đối chiếu M1–M7](CHECKLIST.md) · [Tuần 1](WEEK1_ACCEPTANCE.md) · [Tuần 2](WEEK2_ACCEPTANCE.md) · [Tuần 3](WEEK3_ACCEPTANCE.md) · [Tuần 4](WEEK4_ACCEPTANCE.md).

### Kết quả trong một khung

| Hạng mục | Kết quả |
| --- | --- |
| Dữ liệu | 1.183.747 sản phẩm; 6.879 lỗi (0,581%); 970 cột |
| Chia tập | Train 74.739 · Validation 236.750 · Test 236.749 sản phẩm |
| Đầu vào | 536 đặc trưng dùng chung cho IF, LOF và RF |
| Ngân sách | 0,5% · 1% · 2% tương ứng 1.183 · 2.367 · 4.734 lượt Test |
| Test tại 1% | Random Forest với 100% nhãn lỗi Train đạt 320/1.376 lỗi; precision 13,52%; recall 23,26%; lift 23,26 |
| Mốc so sánh | Random 15 lỗi · Isolation Forest 20 · LOF 12 tại 1% |
| Ít nhãn nhất | Random Forest với 412 nhãn đạt 238 lỗi tại 1% |
| Tín hiệu | `L3_S32`, `L3_S33`, `route_frequency`; 7 luật trạm mạnh có lift Validation 7,6–16,6 |
| Hồ sơ | 20 ca, 5 ca mỗi nhóm TP, FP, FN, TN |
| Bàn giao | PDF 20 trang · 12 slide · 60 câu Q&A · 12 notebook |

Điểm đáng chú ý là **phân lớp có giám sát vượt hai bộ phát hiện bất thường ngay ở mức nhãn nhỏ nhất đã thử**, nhưng recall tuyệt đối vẫn khiêm tốn: tại 1%, mô hình tốt nhất bỏ sót 1.056 trong 1.376 lỗi Test. Vì vậy kết quả phù hợp để **hỗ trợ phân loại ưu tiên kiểm tra**, chưa đủ để tự động hóa quyết định chất lượng.

## 1. Tổng quan

### 1.1. Bối cảnh

Cuộc thi [Bosch Production Line Performance](https://www.kaggle.com/competitions/bosch-production-line-performance) cung cấp dữ liệu cảm biến từ các dây chuyền sản xuất. Mỗi dòng là một sản phẩm; các cột có dạng `L{line}_S{station}_F{feature}`, trong đó `L` là dây chuyền, `S` là trạm và `F` là phép đo. Dữ liệu đã ẩn danh nên không có đơn vị đo, thứ tự thời gian, nguyên nhân hỏng hay thông tin lô.

Trong vận hành thực tế, không phải sản phẩm nào cũng được kiểm tra kỹ. Nếu chỉ kiểm tra được 1% sản lượng, cần trả lời: **sản phẩm nào nên được kiểm tra trước?** Một mô hình hữu ích phải đưa lỗi thật vào phần đầu của danh sách, đồng thời kiểm soát số sản phẩm đạt bị gọi kiểm tra nhầm.

### 1.2. Hai cách tiếp cận

- **Không giám sát:** chỉ học từ sản phẩm đạt, không dùng nhãn lỗi khi huấn luyện. Isolation Forest tìm điểm dễ bị cô lập bởi các phép chia ngẫu nhiên; LOF tìm điểm có mật độ thấp so với hàng xóm. Cách này phù hợp khi chưa có nhãn hoặc nhãn đắt.
- **Có giám sát:** dùng một phần nhãn lỗi Train để học ranh giới phân lớp. Random Forest có trọng số lớp, được thử ở bốn mức nhãn 10%, 25%, 50% và 100%. Cách này phù hợp khi đã có kết quả kiểm tra cuối chuyền được liên kết đúng `Id`.

Đồ án không so sánh các mô hình trên dữ liệu khác nhau. Ba mô hình học nhận cùng 536 cột đầu vào; cả bốn phương án dùng cùng thứ tự dòng, cùng tập Validation/Test và cùng ba ngân sách. Nhờ vậy, khác biệt giữa ba mô hình học chủ yếu đến từ **cách dùng nhãn**, không từ tiền xử lý; mốc ngẫu nhiên đo phần may mắn của một lần xếp hạng.

### 1.3. Phạm vi

- Chỉ dùng `train_numeric.csv` (tệp số có nhãn), không dùng các tệp categorical, date hay `test_numeric.csv` của Kaggle.
- Tập Test của đồ án được tách từ chính tệp có nhãn này, không phải leaderboard Kaggle.
- Không dùng `Id` làm đặc trưng, không dùng thông tin Test để chọn cấu hình.
- Không huấn luyện lại mô hình trong notebook; notebook đọc điểm và bảng đã khóa.

## 2. Bài toán và câu hỏi nghiên cứu

### 2.1. Quy ước bài toán

| Thành phần | Quy ước |
| --- | --- |
| Đơn vị phân tích | Một sản phẩm, khóa `Id` |
| Nhãn | `Response=0` đạt, `Response=1` lỗi |
| Đầu ra mô hình | Điểm số liên tục; điểm cao hơn được ưu tiên kiểm tra |
| Quyết định | Kiểm tra `k` sản phẩm đứng đầu, `k = floor(N × ngân sách)` |
| Ngân sách chính | 0,5%, 1%, 2% |
| Ngân sách 1% trên Test | 2.367 lượt kiểm tra |
| Mốc so sánh | Xếp hạng ngẫu nhiên có seed 42 |
| Chỉ số chính | Số lỗi tìm thấy, precision, recall, MCC, lift, AP, PR-AUC, ROC-AUC |

Không dùng accuracy vì lớp đạt chiếm khoảng 99,4%. Một mô hình luôn dự đoán “đạt” vẫn đạt accuracy 99,4% nhưng bỏ sót toàn bộ lỗi. Vì vậy báo cáo tập trung vào **precision và recall tại top-k**, nơi quyết định vận hành thực sự diễn ra.

### 2.2. Bốn câu hỏi nghiên cứu

- **Q1:** Nếu chỉ học từ sản phẩm đạt, Isolation Forest và LOF có tìm được nhiều lỗi hơn xếp hạng ngẫu nhiên tại 1% không?
- **Q2:** Nếu có một phần nhãn lỗi, Random Forest vượt hai bộ phát hiện bất thường ở mức nhãn nhỏ nhất nào? Hiệu quả tăng thêm của nhãn giảm ra sao?
- **Q3:** Trạm hoặc tổ hợp trạm nào có tỷ lệ lỗi cao hơn tỷ lệ nền? Các luật này còn giữ được trên Validation không?
- **Q4:** Khi nào một ngoại lệ lại là sản phẩm đạt, và khi nào một lỗi trông bình thường? 20 hồ sơ cụ thể cho thấy điều gì?

## 3. Dữ liệu

### 3.1. Nguồn và quy mô

| Thuộc tính | Giá trị |
| --- | --- |
| Nguồn | Kaggle Bosch Production Line Performance |
| Tệp dùng cho đồ án | `train_numeric.csv` |
| Dung lượng CSV | 2.139.901.506 byte (khoảng 2,14 GB) |
| Số sản phẩm | 1.183.747 |
| Số cột | 970, gồm `Id`, `Response` và 968 phép đo `float32` |
| Số lỗi | 6.879 (0,581%) |
| Khoảng `Id` | 4–2.367.495 |
| Cấu trúc | 4 dây chuyền, 50 trạm |
| Độ thiếu trung bình theo cột | 81,1% |
| Trung vị độ thiếu theo cột | 95,44% |
| Dòng lặp dấu vân tay cảm biến 64 bit | 25.458 |

Tên cột cho biết cấu trúc vật lý: `L0_S0_F0` là phép đo `F0` tại trạm `S0` của dây chuyền `L0`. Dây chuyền `L1` có 513 trong 968 cột; riêng trạm `L1_S25` có 284 cột. Trạm `L2_S28` thiếu khoảng 99,22% số ô trên Train. Các con số này cho thấy độ thưa không đồng đều: một số trạm ghi rất nhiều phép đo, một số trạm gần như không xuất hiện.

### 3.2. Chia Train, Validation, Test

Phép chia được thực hiện **trước khi lấy mẫu**, phân tầng theo `Response`, seed 42, tỷ lệ 60/20/20. Với mỗi lớp, số dòng lẻ được phân bổ theo phương pháp phần dư lớn nhất. Sau đó, chỉ 10% sản phẩm đạt của phần Train được giữ lại để giảm chi phí; toàn bộ 4.127 sản phẩm lỗi của phần Train vẫn được giữ.

| Tập | Đạt | Lỗi | Tổng | Vai trò |
| --- | ---: | ---: | ---: | --- |
| `train_full` (60% trước lấy mẫu) | 706.121 | 4.127 | 710.248 | Thống kê, không dùng để học |
| `train` (10% hàng đạt + toàn bộ lỗi của `train_full`) | 70.612 | 4.127 | 74.739 | Huấn luyện |
| `validation` (20%) | 235.374 | 1.376 | 236.750 | Chọn cấu hình |
| `test` (20%) | 235.373 | 1.376 | 236.749 | Chấm một lần sau khi khóa |

`train_full` không được xuất thành Parquet riêng; ba tệp làm việc là `train.parquet`, `validation.parquet` và `test.parquet`. Tỷ lệ lỗi tăng từ 0,581% trên toàn bộ dữ liệu lên **5,522%** trên Train lấy mẫu. Vì precision phụ thuộc mạnh vào tỷ lệ nền, mọi so sánh cuối kỳ được chấm trên Validation/Test có tỷ lệ tự nhiên, không chấm trên Train lấy mẫu.

### 3.3. Kiểm tra chất lượng

- Đã đối chiếu từng `Id` và `Response` trong ba Parquet với CSV gốc: 0 `Id` trùng, 0 `Id` giao giữa các tập.
- `Id` là duy nhất và được loại khỏi ma trận đặc trưng để tránh mô hình học mã sản phẩm.
- 25.458 dòng có cùng dấu vân tay véc-tơ đo 64 bit. Hai `Id` khác nhau vẫn có thể có cùng dấu vân tay; dấu vân tay chỉ dùng để sàng lọc, chưa chứng minh hai dòng là cùng một sản phẩm.
- Dữ liệu số không có thời gian, đơn vị đo, loại sản phẩm hay nguyên nhân hỏng. Sự vắng mặt của một phép đo chỉ chứng minh ô đó không được ghi, không chứng minh sản phẩm bỏ qua trạm.
- Test của đồ án là **tập giữ lại lịch sử của tuần 2**, không phải một lô sản xuất mới hoàn toàn độc lập.

### 3.4. Điều khoản sử dụng

Dữ liệu thuộc cuộc thi Kaggle. Người dùng cần chấp nhận điều khoản của cuộc thi trước khi tải và không phân phối lại CSV thô. Repository chỉ chứa hướng dẫn tải, mã xử lý và kết quả tổng hợp; dữ liệu gốc nằm ngoài Git.

## 4. Quy trình M1–M7

### 4.1. Bản đồ công đoạn

| Mốc | Nội dung | Mã chính | Bằng chứng |
| --- | --- | --- | --- |
| M1 | Đọc CSV, chia phân tầng, kiểm tra `Id`/nhãn, xuất Parquet | `src/week1.py`, `src/download.py` | `results/study/audit/audit.json` |
| M2 | Lọc cột, điền trung vị, tạo 60 đặc trưng tuyến | `src/study_data.py`, `src/feature_engineering.py` | `results/study/prepare/schema.csv`, `features.csv` |
| M3 | Huấn luyện và chọn cấu hình IF/LOF trên Validation | `src/isolation_forest.py`, `src/lof.py`, `src/study_models.py` | `results/study/models/trials.csv`, `lock.json` |
| M4 | Huấn luyện Random Forest theo bốn mức nhãn | `src/study_models.py` | `results/study/models/trials.csv`, `lock.json` |
| M5 | So sánh bốn phương án tại 0,5%, 1%, 2%; chấm Test | `src/study_models.py` | `results/study/models/validation.csv`, `final/budgets.csv` |
| M6 | Độ nhạy với cách chọn nhãn lỗi, chỉ trên Validation | `src/label_sensitivity.py` | `results/study/sensitivity/validation_seeds.csv` |
| M7 | Chọn 20 hồ sơ TP/FP/FN/TN và đọc bằng chứng | `src/study_mining.py` | `results/study/final/cases.csv` |
| Mở rộng | Apriori 1–3 trạm, ba ngưỡng support, đối chiếu Validation | `src/study_mining.py` | `results/study/mining/rules.csv` |

### 4.2. Luồng chạy

```text
train_numeric.csv
  └─ M1  week1.py
        ├─ chia 60/20/20 trước lấy mẫu
        ├─ train.parquet / validation.parquet / test.parquet
        └─ audit.json, summary.json
              └─ M2  study_data.py + feature_engineering.py
                    ├─ lọc cột, điền trung vị trên Train đạt
                    ├─ 536 đặc trưng dùng chung
                    └─ train.npy, validation.npy, processor.joblib
                          ├─ M3  IF / LOF
                          ├─ M4  RF10 / RF25 / RF50 / RF100
                          └─ M5  Validation → lock.json → Test
                                ├─ M6  sensitivity
                                ├─ M7  cases
                                └─ Apriori rules
                                      └─ figures → notebooks → báo cáo
```

### 4.3. Cơ chế khóa và tái sử dụng

Mỗi công đoạn chạy trong thư mục tạm và ghi một `manifest.json` gồm SHA-256 của các tệp đầu vào, SHA-256 của từng tệp đầu ra, thời gian chạy và đỉnh RSS. Nếu manifest đã tồn tại và mọi dấu vân tay khớp, công đoạn được dùng lại; nếu lệch, chương trình dừng thay vì ghi đè kết quả cũ. Cấu hình được lưu vào `lock.json` và mô hình được lưu thành các tệp `.joblib` **trước khi** Test được mở. Đây là cơ chế chính để tránh tuning trên Test.

## 5. Tiền xử lý và đặc trưng

### 5.1. Nguyên tắc

1. **Chia tập trước, lấy mẫu sau.** Toàn bộ phép chia được quyết định trên CSV gốc; không dùng thống kê của Validation/Test để xử lý Train.
2. **Chỉ học bộ xử lý trên Train đạt.** Trung vị từng cột, danh sách cột giữ lại và tần suất tuyến đều tính từ 70.612 sản phẩm đạt của Train. Nhãn lỗi không tham gia bước này.
3. **Lọc cột theo độ phủ.** Giữ cột có ít nhất 5% số dòng quan sát trên Train đạt; loại cột thiếu hơn 95%. Kết quả: 492 cột bị loại, 476 cột đo được giữ lại.
4. **Điền trung vị theo từng cột.** Trung vị được tính chính xác theo nhóm 32 cột để giới hạn RAM, sau đó điền cho mọi tập. Giá trị thiếu của sản phẩm lỗi cũng dùng trung vị của Train đạt, không dùng trung vị của chính nhóm lỗi.
5. **Tạo mặt nạ quan sát trước khi điền.** Nếu điền trước rồi mới đếm, mọi ô đều có giá trị và mất thông tin trạm nào thực sự có phép đo.
6. **Không dùng `Id`, không target encoding, không thống kê Test.**

### 5.2. Thành phần ma trận đầu vào

| Nhóm | Số lượng | Nội dung |
| --- | ---: | --- |
| Cột đo giữ lại | 476 | Các cột `Lx_Sy_Fz` có độ phủ ít nhất 5% |
| Cờ trạm | 50 | Mỗi trạm một cờ nhị phân: có ít nhất một phép đo hay không |
| Cờ dây chuyền | 4 | Mỗi dây chuyền một cờ: có ít nhất một trạm được quan sát hay không |
| Tổng hợp | 6 | `station_count`, `line_count`, `measurement_count`, `missing_count`, `missing_fraction`, `route_frequency` |
| **Tổng** | **536** | Ma trận `float32` dùng chung cho IF, LOF và RF |

`route_frequency` là tần suất của **tập trạm quan sát được** (không phải thứ tự đi qua) trong 2.289 mẫu tuyến học từ Train đạt. Mẫu tuyến chưa gặp nhận tần suất 0. Cờ trạm và cờ dây chuyền được tạo từ toàn bộ 968 cột gốc, trước khi lọc và điền, nên không bị mất thông tin bởi bước lọc cột.

### 5.3. Vì sao không chuẩn hóa cho mọi mô hình?

Isolation Forest và Random Forest chia từng trục nên không cần chuẩn hóa để cân bằng khoảng cách. LOF dựa trên khoảng cách, nên pipeline của LOF có `StandardScaler` và `PCA(n_components=8)`; cả hai chỉ được học trên mẫu sản phẩm đạt. Việc chuẩn hóa/PCA nằm trong pipeline đã lưu, không áp dụng riêng lẻ bên ngoài.

## 6. Mô hình

### 6.1. Bốn phương án

| Mô hình | Dữ liệu huấn luyện | Cấu hình được chọn | Cách chọn |
| --- | --- | --- | --- |
| Random | Không học | Hoán vị seed 42 | Mốc xác suất, kỳ vọng lift = 1 |
| Isolation Forest (IF) | 16.384 sản phẩm đạt | 64 cây, `max_samples=512` | Nhiều lỗi nhất tại 1% trên Validation, hòa thì AP |
| LOF | 2.048 sản phẩm đạt | 35 láng giềng, PCA 8 chiều | Cùng tiêu chí với IF |
| Random Forest (RF) | 70.612 đạt + 412/1.031/2.063/4.127 lỗi | 48 cây, depth 10, leaf 6, `balanced` | Precision tại 1% ở mức 10% nhãn, hòa thì AP; sau đó cố định |

### 6.2. Isolation Forest

IF dùng mẫu tham chiếu 16.384 sản phẩm đạt; mỗi cây lấy ngẫu nhiên tối đa 512 mẫu rồi phân hoạch. Mỗi nút chọn ngẫu nhiên một đặc trưng và một ngưỡng chia; sản phẩm bị cô lập sau ít phép chia có điểm bất thường cao. Điểm lý thuyết là `s = 2^(−E[h]/c(n))`, với `E[h]` là độ dài đường đi trung bình và `c(n)` là chuẩn độ dài. Trong mã, `score_samples` được đổi dấu để điểm cao hơn ứng với bất thường hơn.

Hai cấu hình `max_samples` 128 và 512 được thử trên cùng Validation; cấu hình 512 được chọn. IF không dùng nhãn lỗi khi học; nhãn Validation chỉ dùng để chọn cấu hình.

### 6.3. LOF

LOF so sánh mật độ cục bộ của một điểm với mật độ của các láng giềng. Với mỗi điểm, khoảng cách tiếp cận (reachability distance) là giá trị lớn hơn giữa khoảng cách thật tới hàng xóm và khoảng cách k của chính hàng xóm đó; nghịch đảo trung bình của các khoảng cách này là mật độ cục bộ. Tỷ số mật độ láng giềng trên mật độ điểm đang xét là điểm ngoại lệ.

Để vừa máy RAM 8 GB, LOF dùng mẫu 2.048 sản phẩm đạt, chuẩn hóa rồi chiếu PCA xuống 8 chiều, và đặt `novelty=True` để chấm sản phẩm mới. Hai cấu hình 15 và 35 láng giềng được thử; 35 được chọn.

### 6.4. Random Forest có trọng số

RF dùng 70.612 sản phẩm đạt và một tập con nhãn lỗi. Trọng số lớp `N/(2N_c)` giúp cây không bị chi phối bởi lớp đạt. Hai cấu hình được thử ở mức 10% nhãn:

- 48 cây, depth 10, `min_samples_leaf=6`, `class_weight="balanced"`.
- 72 cây, depth 16, `min_samples_leaf=3`, `class_weight="balanced_subsample"`.

Cấu hình sâu cho thấy dấu hiệu quá khớp rõ: AP Train 0,973 nhưng AP Validation chỉ 0,035. Cấu hình 48 cây đạt AP Train 0,689 và AP Validation 0,060, nên được chọn. Cấu hình này được **cố định** cho cả bốn mức nhãn để đo đúng giá trị tăng thêm của nhãn, không chọn lại theo từng mức.

Bốn mức nhãn là các tập lồng nhau: 412 lỗi (10%), 1.031 (25%), 2.063 (50%) và 4.127 (100%). Các lỗi không được chọn bị **loại khỏi mẫu huấn luyện**, không bị gán lại thành lớp đạt. Nhờ vậy, mức 10% thực sự chỉ có 412 nhãn lỗi.

### 6.5. Vì sao không dùng SMOTE?

Đồ án không sinh mẫu lỗi tổng hợp. Lớp lỗi rất hiếm và các phép đo có cấu trúc tuyến phức tạp; sinh mẫu theo kiểu nội suy dễ tạo ra hồ sơ không tồn tại trên dây chuyền. Trọng số lớp và ngân sách nhãn là cách kiểm soát mất cân bằng minh bạch hơn cho phạm vi đồ án.

## 7. Giao thức đánh giá

### 7.1. Cách tính

Sắp xếp điểm giảm dần; nếu bằng điểm, giữ thứ tự dòng gốc của Parquet. Với ngân sách `b` và `N` sản phẩm:

- `k = floor(N × b)`.
- TP là lỗi nằm trong top-k; FP là sản phẩm đạt bị gọi kiểm tra; FN là lỗi ngoài top-k; TN là sản phẩm đạt được bỏ qua.
- `precision = TP / k`.
- `recall = TP / (TP + FN)`.
- `MCC = (TP·TN − FP·FN) / sqrt((TP+FP)(TP+FN)(TN+FP)(TN+FN))`.
- `lift = precision / tỷ lệ lỗi nền`.
- `expected_hits = k × tỷ lệ lỗi nền`.

AP cộng precision theo từng bước tăng recall; PR-AUC dùng nội suy hình thang; ROC-AUC đánh giá khả năng xếp lỗi lên trên sản phẩm đạt trên toàn dải điểm. Báo cáo hiển thị cả AP và PR-AUC để tránh nhầm hai cách tính.

### 7.2. Ba ngân sách

| Ngân sách | Test (N = 236.749) | Validation (N = 236.750) |
| --- | ---: | ---: |
| 0,5% | 1.183 | 1.183 |
| 1% | 2.367 | 2.367 |
| 2% | 4.734 | 4.735 |

Ngân sách 1% là mốc vận hành chính. Hai ngân sách còn lại dùng để đo **chi phí biên** của việc tăng hoặc giảm số lượt kiểm tra. Không có ngân sách nào được chọn dựa trên kết quả Test.

### 7.3. Tách Validation và Test

- **Validation:** dùng nhãn để chọn cấu hình IF/LOF, chọn cấu hình RF và chạy phân tích độ nhãn. Có 1.376 lỗi, nằm ngoài ngân sách nhãn Train.
- **Test:** chỉ chấm sau khi `lock.json` đã được ghi. Không dùng Test để chọn mô hình, chọn ngưỡng hay chọn ngân sách.
- **Sensitivity:** chỉ chạy lại trên Validation với ba seed chọn nhãn 42, 43, 44; không chấm lại Test.
- **Notebook:** đọc điểm và bảng đã lưu; không huấn luyện lại, không mở lại quyết định.

Test của đồ án từng được dùng trong nghiên cứu tuần 2, nên đây là **cùng một tập kiểm tra lịch sử**, không phải một đợt sản xuất mới hoàn toàn độc lập. Điều này được ghi rõ trong báo cáo và phần giới hạn.

## 8. Kết quả

### 8.1. Chọn cấu hình trên Validation tại 1%

| Mô hình | Lỗi/2.367 | Precision | Recall | MCC | PR-AUC |
| --- | ---: | ---: | ---: | ---: | ---: |
| Random | 14 | 0,59% | 1,02% | 0,0001 | 0,0060 |
| IF | 14 | 0,59% | 1,02% | 0,0001 | 0,0062 |
| LOF | 16 | 0,68% | 1,16% | 0,0013 | 0,0075 |
| RF10 (412 nhãn) | 205 | 8,66% | 14,90% | 0,1068 | 0,0595 |
| RF25 (1.031 nhãn) | 267 | 11,28% | 19,40% | 0,1414 | 0,0687 |
| RF50 (2.063 nhãn) | 288 | 12,17% | 20,93% | 0,1532 | 0,0727 |
| RF100 (4.127 nhãn) | 291 | 12,29% | 21,15% | 0,1548 | 0,0762 |

Trên Validation, IF và LOF chỉ hơn mốc ngẫu nhiên vài sản phẩm; MCC gần 0. RF10 đã vượt rõ rệt cả hai bộ phát hiện bất thường. Đây là bằng chứng cho Q1 và Q2 ở mức ngân sách 1%.

### 8.2. Kết quả Test tại 1%

| Mô hình | Lỗi/2.367 | Precision | Recall | MCC | Lift | PR-AUC | ROC-AUC |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Random | 15 | 0,63% | 1,09% | 0,0007 | 1,09 | 0,0060 | 0,5070 |
| IF | 20 | 0,85% | 1,45% | 0,0035 | 1,45 | 0,0064 | 0,5387 |
| LOF | 12 | 0,51% | 0,87% | −0,0010 | 0,87 | 0,0078 | 0,5850 |
| RF10 | 238 | 10,05% | 17,30% | 0,1252 | 17,30 | 0,0604 | 0,6763 |
| RF25 | 299 | 12,63% | 21,73% | 0,1593 | 21,73 | 0,0765 | 0,6947 |
| RF50 | 314 | 13,27% | 22,82% | 0,1677 | 22,82 | 0,0800 | 0,7033 |
| RF100 | 320 | 13,52% | 23,26% | 0,1710 | 23,26 | 0,0821 | 0,7202 |

Kỳ vọng của xếp hạng ngẫu nhiên tại 1% là 13,76 lỗi; lần chạy seed 42 thu được 15. Chênh lệch vài sản phẩm giữa Random, IF và LOF nằm trong dao động của một lần xếp hạng, nên không thể coi IF/LOF là “tốt hơn ngẫu nhiên” một cách chắc chắn. RF100 tìm 320 lỗi, tương đương 23,26% tổng số lỗi Test, nhưng vẫn bỏ sót 1.056 lỗi. Precision 13,52% nghĩa là khoảng 6/7 sản phẩm bị gọi kiểm tra vẫn là sản phẩm đạt.

### 8.3. Ba ngân sách kiểm tra

| Mô hình | 0,5% (1.183) | 1% (2.367) | 2% (4.734) |
| --- | ---: | ---: | ---: |
| Random | 6 | 15 | 29 |
| IF | 6 | 20 | 28 |
| LOF | 4 | 12 | 28 |
| RF10 | 203 | 238 | 275 |
| RF25 | **258** | 299 | 339 |
| RF50 | 253 | 314 | 350 |
| RF100 | 252 | 320 | **353** |

Ở 0,5%, RF25 đạt precision 21,81%, recall 18,75%, MCC 0,1979 — mức MCC cao nhất trong toàn bộ 21 dòng kết quả. Ở 2%, RF100 đạt 353 lỗi nhưng precision giảm còn 7,46%. Đây là đánh đổi quen thuộc: kiểm tra nhiều hơn thì thu hồi nhiều lỗi hơn nhưng tỷ lệ lỗi trong danh sách giảm.

Với RF100, mở rộng từ 0,5% lên 1% thêm 1.184 lượt kiểm tra và tìm thêm 68 lỗi (tỷ lệ thu hồi biên khoảng 5,74%). Mở rộng từ 1% lên 2% thêm 2.367 lượt nhưng chỉ thêm 33 lỗi (khoảng 1,39%). Lợi suất biên giảm rõ trong lần chia này.

### 8.4. Giá trị tăng thêm của nhãn lỗi

| Mô hình | Nhãn lỗi Train | Lỗi/2.367 | Precision | Recall | PR-AUC |
| --- | ---: | ---: | ---: | ---: | ---: |
| RF10 | 412 | 238 | 10,05% | 17,30% | 0,0604 |
| RF25 | 1.031 | 299 | 12,63% | 21,73% | 0,0765 |
| RF50 | 2.063 | 314 | 13,27% | 22,82% | 0,0800 |
| RF100 | 4.127 | 320 | 13,52% | 23,26% | 0,0821 |

Từ 10% lên 25% nhãn thêm 61 lỗi; từ 25% lên 50% thêm 15; từ 50% lên 100% chỉ thêm 6. Hiệu quả biên của việc gán thêm nhãn giảm mạnh. Tuy nhiên, 412 là **mức nhỏ nhất đã thử**, không phải mức tối thiểu tuyệt đối; chưa có thí nghiệm với ít nhãn hơn.

### 8.5. Độ nhạy với cách chọn nhãn

Phân tích này giữ nguyên cấu hình RF, chỉ đổi hoán vị chọn nhãn Train (seed 42, 43, 44) và chấm trên Validation với cùng 2.367 lượt kiểm tra. Kết quả không tham gia chọn cấu hình hay chấm lại Test.

| Mức nhãn | Số nhãn | Lỗi tìm được | Trung bình | PR-AUC | MCC |
| --- | ---: | ---: | ---: | ---: | ---: |
| 10% | 412 | 190–223 | 206,0 | 0,0472–0,0595 | 0,0984–0,1169 |
| 25% | 1.031 | 267–282 | 274,3 | 0,0668–0,0702 | 0,1414–0,1498 |
| 50% | 2.063 | 283–295 | 288,7 | 0,0681–0,0727 | 0,1504–0,1571 |
| 100% | 4.127 | 291 | 291,0 | 0,0762 | 0,1548 |

Ở mức 10%, kết quả dao động 190–223 lỗi, tức khoảng ±8% quanh giá trị 205 của seed 42. Mức 100% chỉ có một kết quả vì mọi hoán vị đều chọn đủ 4.127 lỗi. Ba seed mô tả biến thiên do **chọn nhãn** trên một lần chia cố định, không đo biến thiên do lô sản xuất mới.

### 8.6. Tầm quan trọng của biến

Mười biến đứng đầu theo độ quan trọng Gini của RF100:

| Hạng | Biến | Độ quan trọng |
| ---: | --- | ---: |
| 1 | `L3_S32_observed` | 0,0732 |
| 2 | `L3_S33_observed` | 0,0598 |
| 3 | `route_frequency` | 0,0470 |
| 4 | `L3_S34_observed` | 0,0309 |
| 5 | `L3_S29_F3407` | 0,0269 |
| 6 | `L3_S29_F3351` | 0,0192 |
| 7 | `L3_S29_F3412` | 0,0187 |
| 8 | `station_count` | 0,0180 |
| 9 | `L1_S24_F1844` | 0,0177 |
| 10 | `L3_S29_F3339` | 0,0159 |

Trạm `L3_S32` chỉ có một phép đo và khoảng 97,2% ô bị thiếu, nhưng khi trạm này xuất hiện, tỷ lệ lỗi trên Train lấy mẫu là **31,05%** so với tỷ lệ nền 5,522%; trên Validation là 4,65% so với 0,581%. Đây là tín hiệu mạnh, nhưng vẫn chỉ là **tương quan**: sản phẩm đi qua trạm hiếm có thể thuộc một loại hoặc một tuyến đặc biệt. Độ quan trọng Gini còn chia sẻ giữa các biến tương quan, không chứng minh nguyên nhân.

### 8.7. Luật kết hợp giữa tập trạm và lỗi

Apriori xét tiền đề là tập con 1–3 trạm có phép đo, hậu đề là lỗi. Support là xác suất đồng thời có tiền đề và lỗi; confidence là tỷ lệ lỗi trong các sản phẩm có tiền đề; lift là confidence chia tỷ lệ lỗi nền. Ba ngưỡng support 0,1%, 0,2%, 0,5% cho 2.701, 1.973 và 995 tập đủ ngưỡng trước lọc; sau khi yêu cầu tiền đề ít nhất 100 sản phẩm, lift > 1 và confidence cải thiện so với mọi tiền đề con, còn 57, 21 và 6 luật. Đồ án chọn tối đa 15 luật theo lift Train rồi đánh giá nguyên bộ trên Validation.

| Tiền đề | Support Train | Confidence Train | Lift Train | Validation (lỗi/n) | Confidence Validation | Lift Validation |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `L1_S24 + L3_S32 + L3_S36` | 0,1164% | 49,43% | 8,95 | 27/346 | 7,80% | 13,43 |
| `L1_S24 + L2_S26 + L3_S32` | 0,1632% | 45,35% | 8,21 | 50/518 | 9,65% | 16,61 |
| `L2_S26 + L3_S32 + L3_S36` | 0,1512% | 44,49% | 8,06 | 34/484 | 7,02% | 12,09 |
| `L1_S24 + L3_S32` | 0,2007% | 43,60% | 7,90 | 60/694 | 8,65% | 14,88 |
| `L2_S26 + L3_S32` | 0,2770% | 43,22% | 7,83 | 75/996 | 7,53% | 12,96 |

Luật đứng đầu theo lift Train có support rất thấp: 87 lỗi trên 74.739 sản phẩm Train. Trên Validation, luật này chỉ gặp 27 lỗi trong 346 sản phẩm. Luật thứ hai có nhiều lỗi Validation hơn (50/518), nhưng vẫn chỉ bao phủ một phần nhỏ tổng số lỗi. Vì vậy luật hữu ích để **đặt câu hỏi cho kỹ sư công nghệ**, không phải để kết luận trạm gây lỗi.

### 8.8. 20 hồ sơ sản phẩm

20 hồ sơ được chọn từ Test sau khi khóa IF: 5 vị trí cách đều theo hạng trong mỗi nhóm TP, FP, FN, TN. Đây là mẫu minh họa, không dùng để ước lượng tỷ lệ lỗi.

| Nhóm | Số hồ sơ | Khoảng hạng IF | Ví dụ |
| --- | ---: | ---: | --- |
| TP | 5 | 555–2.367 | `Id 601871`, hạng 555, 165/968 phép đo, hai phép đo S30 lệch mạnh |
| FP | 5 | 1–2.366 | `Id 2169985`, hạng 1, 175/968 phép đo, có dấu vết cả bốn dây chuyền, nhưng đạt |
| FN | 5 | 2.537–236.740 | `Id 608285`, hạng 236.740, 161/968 phép đo, lỗi nhưng gần cuối bảng |
| TN | 5 | 2.368–236.749 | `Id 1064847`, hạng 236.749, 160/968 phép đo, đạt và bị bỏ qua |

`Id 2169985` cho thấy một giới hạn điển hình: sản phẩm rất khác mẫu đạt, đi qua nhiều dây chuyền và có ít phép đo, nhưng vẫn đạt. `Id 601871` là lỗi nhưng chỉ đứng hạng 555; hai phép đo ở S30 lệch khoảng 246 IQR so với trung vị Train, nhưng IQR rất nhỏ cũng có thể làm tỷ số này lớn. `Id 608285` là lỗi ở hạng 236.740, cho thấy tín hiệu lỗi có thể không được phân tách trong không gian số đã quan sát. Muốn phân biệt lỗi do quá trình, do phép đo hay do biến thiên cho phép, cần phiếu kiểm tra cuối, mã lô và thông tin vận hành — những thứ dữ liệu ẩn danh không có.

## 9. Notebook

Bộ chính thức tại `notebooks/` gồm cả mã, bảng, hình và nhận xét đã thực thi. Mỗi notebook có **15 câu hỏi kèm đáp án** và một phần trình bày **1–2 phút**. Tổng cộng 180 câu trong notebook. [Bộ ôn tập cuối kỳ](reports/final/VAN_DAP.md) là tài liệu riêng gồm 60 câu.

**Ôn tuần 2.** Xem [báo cáo và kịch bản 5 phút](reports/week2/BAO_CAO_VAN_DAP_TUAN_2.md), sau đó mở các notebook 02–07. Bảng 4 trong notebook 07 tách kết quả tuần 2 ban đầu (532 biến) và cuối kỳ (536 biến). Trong quy trình tính toán, các cờ tuyến luôn được tạo từ mặt nạ gốc trước khi điền thiếu.

| Thứ tự | Notebook | Nội dung | Ô | Bảng | Hình | Nhận xét |
| ---: | --- | --- | ---: | ---: | ---: | ---: |
| 1 | [01_load_data.ipynb](notebooks/01_load_data.ipynb) | Đọc dữ liệu Bosch, xác định đơn vị phân tích | 18 | 2 | 1 | 3 |
| 2 | `01_week1_bosch.ipynb` (chưa có trên `main`) | Phân tầng, lấy mẫu và khám phá dữ liệu | 39 | 3 | 7 | 10 |
| 3 | [02_preprocessing.ipynb](notebooks/02_preprocessing.ipynb) | Lọc cột, điền trung vị, kiểm tra bộ biến đổi | 21 | 3 | 1 | 4 |
| 4 | [03_feature_engineering.ipynb](notebooks/03_feature_engineering.ipynb) | Từ mặt nạ quan sát đến mẫu tuyến | 21 | 3 | 1 | 4 |
| 5 | [04_baseline.ipynb](notebooks/04_baseline.ipynb) | Xếp hạng ngẫu nhiên và kỳ vọng kiểm tra | 15 | 1 | 1 | 2 |
| 6 | [05_isolation_forest.ipynb](notebooks/05_isolation_forest.ipynb) | Isolation Forest | 22 | 3 | 1 | 4 |
| 7 | [06_lof.ipynb](notebooks/06_lof.ipynb) | Local Outlier Factor | 25 | 4 | 1 | 5 |
| 8 | [08_random_forest.ipynb](notebooks/08_random_forest.ipynb) | Random Forest có trọng số | 22 | 3 | 1 | 4 |
| 9 | [09_label_budget.ipynb](notebooks/09_label_budget.ipynb) | Giá trị tăng thêm của nhãn lỗi | 19 | 2 | 1 | 3 |
| 10 | [07_evaluation.ipynb](notebooks/07_evaluation.ipynb) | Đánh giá bốn phương án theo ngân sách | 27 | 4 | 2 | 6 |
| 11 | [10_cases.ipynb](notebooks/10_cases.ipynb) | Đọc 20 hồ sơ TP/FP/FN/TN | 24 | 4 | 1 | 5 |
| 12 | [11_rules.ipynb](notebooks/11_rules.ipynb) | Apriori và liên hệ tập trạm – lỗi | 18 | 2 | 1 | 3 |
| **Tổng** | **12 notebook** |  | **271** | **34** | **19** | **53** |

Khi chạy trọn bộ, notebook 07 đi sau 08 và 09 để tổng hợp cả kết quả phân lớp. Tất cả đọc kết quả đã khóa. Từ thư mục dự án, chạy lần lượt các lệnh sau.

```powershell
conda activate dm12
python -m src.notebook_review
```

Lệnh này kiểm tra dữ liệu trước và sau khi chạy, khởi động nhân mới cho từng notebook, kiểm tra hình, bảng và lời bình rồi lưu đầu ra vào `notebooks/`. Xem [biên bản nghiệm thu](NOTEBOOK_ACCEPTANCE.md) và [dấu vân tay đầu ra](results/study/notebooks_manifest.json).

Trong JupyterLab, chọn nhân `dm12` và **Restart Kernel and Run All Cells** (khởi động lại nhân và chạy mọi ô). Lời bình trong đầu ra sẽ cập nhật theo biến vừa tính. Khi xuất bản, chạy lại lệnh nghiệm thu để đồng bộ phần **Tính đối chiếu** trong từng ô Markdown với đầu ra, cập nhật biên bản và dấu vân tay.

## 10. Cấu trúc repository

| Đường dẫn | Chức năng |
| --- | --- |
| `data/raw/` | CSV, ZIP gốc tải từ Kaggle (không đưa lên Git) |
| `data/processed/week1/` | Ba Parquet phân tầng, `summary.json`, thống kê và biểu đồ EDA |
| `notebooks/` | 12 notebook chính thức đã thực thi |
| `src/week1.py`, `src/download.py` | Đọc CSV hai lượt, chia tập, tải dữ liệu |
| `src/study_data.py`, `src/feature_engineering.py` | Bộ xử lý trung vị, mặt nạ trạm và đặc trưng tuyến |
| `src/preprocessing.py` | Mã tuần 2 cũ: điền trung bình, 532 cột; giữ để đối chiếu lịch sử |
| `src/isolation_forest.py`, `src/lof.py`, `src/baseline.py` | Ba phương án phát hiện/xếp hạng |
| `src/study_models.py` | Chọn cấu hình, ngân sách nhãn, khóa và chấm Test |
| `src/evaluation.py` | Hàm lấy mẫu tham chiếu dùng chung; mã đánh giá tuần 2 cũ |
| `src/study_mining.py`, `src/label_sensitivity.py` | Apriori, 20 hồ sơ, độ nhạy theo seed |
| `src/experiment.py`, `src/study_stage.py` | Điều phối công đoạn và manifest |
| `src/notebook_review.py` | Chạy và nghiệm thu notebook |
| `src/study_visuals.py`, `src/report_content.py`, `src/publication.py` | Biểu đồ, nội dung, Word/PDF/PPTX |
| `src/notebook_display.py` | Hiển thị bảng/hình trong notebook |
| `results/study/` | Bằng chứng khóa: `audit`, `prepare`, `models`, `mining`, `sensitivity`, `final`, `figures` |
| `results/study/notebooks_manifest.json` | Dấu vân tay lần chạy notebook hiện tại |
| `results/study/notebooks_at_publication.json` | Bản chụp notebook lúc xuất báo cáo cuối |
| `results/figures/`, `tables/`, `metrics/`, `models/` | Kết quả tuần 1–2 cũ, giữ để đối chiếu lịch sử |
| `results/logs/` | Nhật ký từng lần chạy (không đưa lên Git) |
| `reports/final/ban_nop/` | Gói nộp cuối: DOCX, PDF, PPTX và manifest |
| `reports/final/VAN_DAP.md` | 60 câu vấn đáp theo 12 notebook |
| `reports/week1/EDA.md`, `reports/week2/EXPERIMENT.md` | Báo cáo tuần lịch sử |
| `tests/` | 16 bài kiểm thử pytest |
| `run_all.py` | Điều phối toàn bộ pipeline |
| `requirements.txt`, `environment.yml` | Khai báo môi trường Python 3.11 |
| `CHECKLIST.md`, `WEEK1_ACCEPTANCE.md`–`WEEK4_ACCEPTANCE.md`, `NOTEBOOK_ACCEPTANCE.md` | Hồ sơ nghiệm thu |

Git chỉ chứa mã, notebook, bảng/hình nhỏ, báo cáo và hồ sơ nghiệm thu. CSV thô, Parquet, ma trận `.npy`, mô hình `.joblib`, log và phần lớn CSV sinh ra bị loại bởi `.gitignore`. Khi clone thiếu `processor.joblib` (cùng các ma trận lớn bị Git bỏ qua), `run_all.py` tự chuyển sang tên lần chạy có hậu tố `_local` để tái tạo, không ghi đè kết quả `study` đã khóa.

## 11. Cài đặt và chạy

### 11.1. Yêu cầu

- Python 3.11 (đã nghiệm thu với 3.11.18 trong Conda `dm12`).
- RAM tối thiểu 8 GB; 16 GB thoải mái hơn cho bước tạo ma trận và notebook.
- Khoảng 10 GB trống cho CSV, Parquet, ma trận, mô hình và thư mục tạm.
- Windows có Times New Roman để xuất PDF. Trên hệ khác, đặt biến `BOSCH_FONTS` trỏ tới thư mục chứa `times.ttf` và `timesbd.ttf` có quyền sử dụng.
- Tài khoản Kaggle đã chấp nhận điều khoản cuộc thi; thông tin xác thực đặt ngoài repository.

### 11.2. Tạo môi trường

```powershell
conda env create -f environment.yml
conda activate dm12
python -m pip install -r requirements.txt
```

`environment.yml` tạo môi trường tên `dm12` với Python 3.11 và cài các gói trong `requirements.txt`. Nếu đã có môi trường, chỉ cần cài lại requirements khi thay đổi phụ thuộc.

### 11.3. Chuẩn bị dữ liệu

Tải `train_numeric.csv` từ trang dữ liệu Kaggle sau khi chấp nhận quy tắc, rồi đặt một trong các tệp sau vào `data/raw`:

- `train_numeric.csv` (khuyến nghị), hoặc
- `train_numeric.csv.zip`, hoặc
- `bosch-production-line-performance.zip` (gói cuộc thi).

Sau đó chạy:

```powershell
python -m src.download
```

Mã ưu tiên dùng tệp cục bộ; nếu không có, gọi Kaggle CLI. Tệp được giải nén trong thư mục tạm và chỉ đổi tên khi hoàn tất, tránh để lại CSV dở dang.

### 11.4. Các chế độ chạy

```powershell
# Kiểm tra tích hợp trên dữ liệu nhân tạo, không cần dữ liệu Bosch
python run_all.py --smoke

# Chạy pytest, audit, chia tập (nếu cần), tiền xử lý, mô hình, khai phá, độ nhạy
# Lần chạy mới sẽ dừng trước Test
python run_all.py

# Mở Test sau khi cấu hình đã khóa, tạo biểu đồ, notebook và gói báo cáo
python run_all.py --final
```

| Lệnh | Phạm vi | Ghi chú |
| --- | --- | --- |
| `--smoke` | 10.500 dòng nhân tạo trong thư mục tạm | Không dùng số liệu Bosch; kiểm tra tích hợp |
| Mặc định | pytest → audit → split (nếu cần) → prepare → models → mining → sensitivity | Lần chạy mới dừng trước Test |
| `--final` | Thêm chấm Test, cases, figures, notebook, báo cáo | Chỉ dùng sau khi đã khóa cấu hình |
| `--run <tên>` | Tạo lần chạy độc lập trong `results/<tên>/` | Notebook nằm trong `results/<tên>/notebooks/` |
| `python -m src.notebook_review` | Chỉ chạy lại 12 notebook | Cập nhật `notebooks/` và manifest |
| `python -m pytest -q` | 16 bài kiểm thử | Không cần dữ liệu Bosch cho phần lớn bài |

Với lần chạy đã có `results/study/final/`, lệnh mặc định và `--final` đều xác minh dấu vân tay rồi dùng lại kết quả; không huấn luyện lại nếu đầu vào không đổi. Không đổi tên lần chạy để thử nhiều cấu hình trên Test: mỗi tên là một không gian kết quả riêng và phá vỡ ý nghĩa của Test khóa.

### 11.5. Thời gian chạy tham khảo

| Công đoạn | Thời gian |
| --- | ---: |
| Tạo Parquet tuần 1 từ CSV | 329,5 giây |
| Audit | 41,8 giây |
| Prepare (lọc, trung vị, 536 đặc trưng) | 45,5 giây |
| Models (9 lần thử + khóa) | 135,5 giây |
| Mining/EDA | 65,4 giây |
| Sensitivity (3 seed) | 109,1 giây |
| Final (Test + 20 hồ sơ) | 46,1 giây |
| Figures | 6,8 giây |
| 12 notebook | Xem thời gian thực thi tại [biên bản](NOTEBOOK_ACCEPTANCE.md) |

Lần chạy mới từ CSV có thể mất khoảng **12–20 phút**, tùy tốc độ đĩa, RAM và việc dữ liệu đã có sẵn hay chưa. Chế độ dùng lại vẫn đọc tệp để xác minh SHA-256, nên không “bỏ qua” kiểm tra. Đỉnh RSS quan sát ở bước Test là khoảng 1.211 MiB.

## 12. Tái lập và kiểm chứng

### 12.1. Bằng chứng đã nghiệm thu

- **16/16 bài kiểm thử pytest** đạt, gồm chia tập, nhãn không hợp lệ, ghi Parquet theo khối, `Id` trùng, tải dữ liệu, tiền xử lý chỉ học trên Train, ngân sách và seed, fit/score của mô hình, đếm Apriori và cơ chế dùng lại kết quả.
- **12/12 notebook** đã chạy bằng nhân mới với 271 ô, gồm 194 ô Markdown, 34 bảng, 19 hình, 53 nhận xét động và 0 lỗi.
- **Smoke test** trên 10.500 dòng nhân tạo đạt trong 21,8 giây.
- **`run_all.py --final`** ở chế độ dùng lại đạt trong 82,6 giây, mọi công đoạn được xác minh và dùng lại.
- **54 tệp đầu ra của bảy công đoạn**, 12 đầu ra notebook, cùng 4 đầu vào và 3 tệp của gói báo cáo đã được đối chiếu; 0 liên kết cục bộ hỏng.
- **Gói bàn giao:** PDF 20 trang (16 trang nội dung chính), DOCX 7 bảng, PPTX 12 slide có ghi chú, 60 câu Q&A, 15 luật Apriori, 9 lần thử mô hình, 21 dòng ngân sách và 20 hồ sơ.

### 12.2. Manifest và khóa kết quả

Mỗi công đoạn ghi `manifest.json` với:

- SHA-256 của từng đầu vào (CSV, Parquet, mã nguồn, manifest trước).
- SHA-256 của từng tệp đầu ra.
- Thời gian chạy và đỉnh RSS.

Nếu đầu vào thay đổi, chương trình dừng thay vì trộn kết quả cũ và mới. `results/study/models/lock.json` lưu cấu hình và điểm Validation của từng mô hình trước khi Test được mở. `results/study/final/manifest.json` lưu dấu vân tay của ma trận Test, điểm, bảng ngân sách và hồ sơ.

`results/study/notebooks_manifest.json` là lần chạy notebook hiện tại. `results/study/notebooks_at_publication.json` là bản chụp đã dùng khi xuất báo cáo cuối; `reports/final/ban_nop/manifest.json` trỏ tới bản chụp này. Vì vậy, sau khi sửa notebook, cần chạy lại `python -m src.notebook_review`. Muốn tái tạo báo cáo theo phiên bản notebook mới, phải xóa gói báo cáo cũ để lần chạy kế tiếp dùng `notebooks_manifest.json`, rồi cập nhật `notebooks_at_publication.json` bằng manifest hiện tại sau khi xuất xong.

### 12.3. Kiểm tra nhanh

```powershell
conda activate dm12
python -m pytest -q
python run_all.py --smoke
python run_all.py --final
python -m src.notebook_review
```

Kết quả mong đợi: pytest đạt toàn bộ; smoke in `PASS`; `run_all.py --final` in `PASS` và dùng lại kết quả đã khóa nếu đầu vào không đổi; notebook chạy không lỗi và cập nhật manifest.

## 13. Giới hạn và lưu ý

1. **Chia ngẫu nhiên, không chia theo thời gian hay theo dây chuyền.** Kết quả có thể lạc quan nếu các hồ sơ gần giống nhau nằm ở cả Train và Test. Đồ án mới kiểm tra `Id` trùng, chưa chứng minh không có rò rỉ gần trùng.
2. **Test là tập lịch sử của tuần 2**, không phải lô sản xuất mới. Chưa có kiểm chứng độc lập trên dữ liệu tương lai hoặc dữ liệu từ nhà máy khác.
3. **Dữ liệu ẩn danh** không cho biết đơn vị đo, thứ tự trạm, loại sản phẩm, lô hay nguyên nhân hỏng. Mọi diễn giải vật lý chỉ là giả thuyết.
4. **Recall tuyệt đối còn thấp.** Tại 1%, mô hình tốt nhất tìm 23,26% lỗi và bỏ sót 1.056 lỗi. Kết quả phù hợp để hỗ trợ phân loại ưu tiên, không thay thế kiểm tra.
5. **Không có chi phí thực.** Đồ án không có chi phí một lượt kiểm tra, chi phí bỏ sót hay mức độ nặng của lỗi, nên không thể kết luận 1% là tối ưu kinh tế.
6. **412 nhãn là mức nhỏ nhất đã thử**, không phải mức tối thiểu. Độ nhạy chỉ chạy trên Validation với ba seed, chưa đo trên lô mới.
7. **Apriori chỉ là tương quan.** Luật có lift cao nhưng support thấp, có thể do loại sản phẩm hoặc tuyến đi qua trạm. Không dùng luật để kết luận nguyên nhân.
8. **20 hồ sơ là mẫu minh họa**, chọn theo hạng trong bốn nhóm, không đại diện cho tỷ lệ lỗi.
9. **IF/LOF gần mốc ngẫu nhiên tại 1%.** Chúng vẫn hữu ích để mô tả tuyến hiếm hoặc khác biệt mới, nhưng không nên dùng một mình để quyết định kiểm tra.
10. **Chưa đo độ trễ, thông lượng, chi phí triển khai** hay ảnh hưởng đến dây chuyền thật. Đây là nghiên cứu học thuật, chưa phải hệ thống sản xuất.

## 14. Bàn giao học thuật và lịch sử tuần 1–2

### 14.1. Gói báo cáo cuối

- [Báo cáo PDF](reports/final/ban_nop/Bao_cao.pdf): 20 trang A4, 16 trang nội dung chính từ trang 4 đến 19.
- [Báo cáo Word](reports/final/ban_nop/Bao_cao.docx): 7 bảng, dùng Times New Roman 13, giãn dòng 1,3.
- [Bộ trình chiếu](reports/final/ban_nop/Thuyet_trinh.pptx): 12 slide, mỗi slide có ghi chú.
- [60 câu vấn đáp](reports/final/VAN_DAP.md): 12 nhóm, mỗi nhóm 5 câu.
- [Manifest gói nộp](reports/final/ban_nop/manifest.json): khóa SHA-256 của báo cáo, slide và các đầu vào.

Báo cáo có 7 chương: bài toán, dữ liệu, phương pháp, tiền xử lý, giao thức đánh giá, kết quả và kết luận; phần sau đi vào ngân sách nhãn, chi phí biên, luật trạm và hồ sơ sản phẩm.

### 14.2. Tuần 1–2 lịch sử

Hai tuần đầu đã nghiệm thu trong Conda `dm12` trên dữ liệu Bosch thật: 1.183.747 sản phẩm, 6.879 lỗi (0,581%), 8 notebook và 12 bài kiểm thử. Khi kiểm tra 2.367 sản phẩm Test, xếp hạng ngẫu nhiên tìm 15 lỗi, Isolation Forest 12 và LOF 11. Bộ xử lý tuần 2 dùng trung bình và 532 cột; bộ cuối kỳ dùng trung vị, chỉ học trên sản phẩm đạt và thêm bốn cờ dây chuyền thành 536 cột. Vì vậy, số của tuần 2 **không dùng để so sánh trực tiếp** với bảng cuối kỳ.

Mã tuần 2 cũ và các bảng `results/tables/test.csv`, `results/metrics/test.json` được giữ để đối chiếu lịch sử. Chi tiết ở [báo cáo EDA tuần 1](reports/week1/EDA.md), [báo cáo thực nghiệm tuần 2](reports/week2/EXPERIMENT.md) và [nghiệm thu tuần 2](WEEK2_ACCEPTANCE.md).

## 15. Trích dẫn, dữ liệu và giấy phép

### 15.1. Dữ liệu

- Bosch Production Line Performance, Kaggle: [trang dữ liệu](https://www.kaggle.com/competitions/bosch-production-line-performance/data) · [quy tắc cuộc thi](https://www.kaggle.com/competitions/bosch-production-line-performance/rules).
- Dữ liệu đã ẩn danh, không phân phối lại CSV thô trong repository. Người dùng phải tự chấp nhận điều khoản Kaggle trước khi tải.

### 15.2. Tài liệu tham khảo

1. Liu, F. T., Ting, K. M., & Zhou, Z.-H. (2008). *Isolation Forest*. IEEE ICDM 2008, 413–422.
2. Breunig, M. M., Kriegel, H.-P., Ng, R. T., & Sander, J. (2000). *LOF: Identifying Density-Based Local Outliers*. ACM SIGMOD 2000, 93–104.
3. Breiman, L. (2001). *Random Forests*. Machine Learning, 45(1), 5–32.
4. Agrawal, R., & Srikant, R. (1994). *Fast Algorithms for Mining Association Rules*. VLDB 1994, 487–499.
5. Bosch Production Line Performance, Kaggle competition dataset.

### 15.3. Giấy phép

Mã nguồn phục vụ mục đích học thuật của đồ án DM26-12. Repository không kèm giấy phép tái phân phối dữ liệu; quyền sử dụng dữ liệu theo điều khoản của Kaggle. Trước khi dùng lại hình ảnh, bảng hoặc kết quả, cần ghi nguồn đồ án và nguồn dữ liệu.

## 16. Thuật ngữ

| Thuật ngữ | Nghĩa trong đồ án |
| --- | --- |
| Ngân sách kiểm tra | Tỷ lệ sản phẩm đứng đầu được gọi kiểm tra; 0,5%, 1% hoặc 2% |
| Top-k | `k` sản phẩm có điểm cao nhất; `k = floor(N × ngân sách)` |
| Precision@k | Tỷ lệ lỗi thật trong `k` sản phẩm được gọi kiểm tra |
| Recall@k | Tỷ lệ lỗi thật được tìm thấy trong toàn bộ lỗi |
| MCC | Hệ số tương quan Matthews cho quyết định nhị phân tại top-k |
| Lift | Precision@k chia tỷ lệ lỗi nền; lift 1 tương đương ngẫu nhiên |
| AP | Average Precision, tổng precision theo bước tăng recall |
| PR-AUC | Diện tích dưới đường precision–recall, nội suy hình thang |
| ROC-AUC | Xác suất một lỗi được xếp trên một sản phẩm đạt |
| Mẫu tuyến | Tập trạm có ít nhất một phép đo; không bao gồm thứ tự đi qua |
| `route_frequency` | Tần suất mẫu tuyến xuất hiện trong Train đạt |
| Rừng cô lập | Isolation Forest, đo độ dễ cô lập của một điểm bằng các phép chia ngẫu nhiên |
| LOF | Local Outlier Factor, so sánh mật độ cục bộ với láng giềng |
| Apriori | Thuật toán khai phá tập phổ biến và luật kết hợp |
| Support | Xác suất đồng thời có tiền đề và lỗi |
| Confidence | Xác suất lỗi khi đã có tiền đề |
| Leverage | Chênh lệch giữa xác suất đồng thời và tích hai xác suất biên |
