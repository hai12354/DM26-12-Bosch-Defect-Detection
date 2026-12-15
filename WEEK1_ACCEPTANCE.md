# Nghiệm thu tuần 1 · PASS ngày 14/12/2026

Trong lần chạy toàn kỳ, run_all.py đã đối chiếu lại từng Id và Response với CSV và seed 42. EDA phục vụ quyết định mô hình dùng Train, gồm thống kê các phép đo, ngoại lệ theo IQR, độ thiếu theo trạm, phân phối theo nhãn và tương quan trên các dòng đồng quan sát. [Đối chiếu](results/study/audit/audit.json) · [Notebook EDA](notebooks/01_week1_bosch.ipynb).

Đã chạy trên CSV Bosch 2.139.901.506 byte bằng Python 3.11.18 trong Conda dm12. Hai notebook 01 đã thực thi. Bộ kiểm thử tuần 1 đạt 8/8 trong 5,08 giây.

| Tập | Đạt | Lỗi |
| --- | ---: | ---: |
| CSV gốc | 1.176.868 | 6.879 |
| Train trước lấy mẫu | 706.121 | 4.127 |
| Train sau lấy mẫu | 70.612 | 4.127 |
| Validation | 235.374 | 1.376 |
| Test | 235.373 | 1.376 |

Id nằm trong [4, 2367495]. Response là nhãn kiểm tra cuối. Trong 970 cột có 968 phép đo float32 của 50 trạm thuộc 4 dây chuyền. Đã đọc lại từng Id và Response trên cả ba Parquet, đối chiếu phép chia seed 42 và kiểm tra lược đồ Arrow. Không gặp Id trùng hoặc giao giữa các tập. Dữ liệu số chỉ cho biết trạm có phép đo. Dữ liệu thiếu tại toàn bộ trạm chưa chứng minh sản phẩm bỏ qua trạm đó.

Hai lượt quét cùng bước ghi và đối chiếu mất 329,50 giây. Lượt đầu mất 46,69 giây. Khối lớn nhất chiếm 18,51 MiB trong pandas. Đỉnh bộ nhớ vật lý của tiến trình Windows quan sát được trong lúc chạy ít nhất 490 MiB. Xem [năm biểu đồ, phân tích lặp hồ sơ đo và nhận xét](reports/week1/EDA.md).
