# Tiến độ tuần 1

## Đã viết mã và tài liệu

- [x] Khai báo môi trường và cấu trúc thư mục.
- [x] Viết script tải tệp số qua Kaggle.
- [x] Đọc theo khối (chunk reading), thống kê kích thước, kiểu dữ liệu và nhãn.
- [x] Thống kê giá trị thiếu và phân tích dây chuyền, trạm.
- [x] Viết notebook và biểu đồ khám phá dữ liệu (EDA).
- [x] Chia phân tầng (stratified split) 60:20:20 trước khi lấy mẫu giảm (undersampling) tập Train.
- [x] Viết mã xuất báo cáo và tập dữ liệu Parquet.
- [x] Viết kiểm thử tự động (automated tests).

## Chờ thực hiện trên máy chính

- [x] Tạo môi trường Conda `bosch` và cài các thư viện.
- [ ] Xác thực Kaggle hoặc đặt tệp tải từ cuộc thi vào thư mục dữ liệu.
- [x] Chạy kiểm thử trên dữ liệu giả lập và lưu kết quả thực thi notebook.
- [ ] Tải và xử lý `train_numeric.csv`.
- [ ] Chạy notebook, xem biểu đồ và đối chiếu phân bố nhãn với `summary.json`.
- [ ] Đối chiếu ba tệp Parquet với CSV Bosch, kiểm tra trùng ID và đo RAM đỉnh.

Xem [báo cáo nghiệm thu](WEEK1_ACCEPTANCE.md) để theo dõi kết quả trên máy chính.
