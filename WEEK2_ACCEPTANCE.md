# Nghiệm thu tuần 2 · PASS ngày 14/12/2026

[Báo cáo vấn đáp tuần 2 và kịch bản 5 phút](reports/week2/BAO_CAO_VAN_DAP_TUAN_2.md) · [Nghiệm thu notebook hiện tại](NOTEBOOK_ACCEPTANCE.md)

## Đối chiếu với thí nghiệm cuối kỳ

Bản đầu dùng trung bình và 532 cột. Bản cuối dùng trung vị, chỉ học bộ xử lý trên sản phẩm đạt và thêm bốn cờ dây chuyền thành 536 cột. Trong cùng 2.367 lượt kiểm tra Test, IF tìm được 20 lỗi, LOF 12 và ngẫu nhiên 15. Việc chọn cấu hình IF/LOF có dùng nhãn Validation. [Cấu hình đã khóa](results/study/models/lock.json) · [Bảng kết quả cuối kỳ](results/study/final/budgets.csv).

## Lần nghiệm thu ban đầu

Đã thực thi sáu notebook tuần 2 trên ba tập Parquet Bosch sau khi nghiệm thu tuần 1. Bộ kiểm thử chung đạt 12/12 trong 10,96 giây. PASS xác nhận quy trình và các đầu ra đã được kiểm tra. Ở ngân sách 1%, hai mô hình phát hiện bất thường đều tìm được ít lỗi trên Test hơn lần chạy ngẫu nhiên.

| Hạng mục | Bằng chứng |
| --- | --- |
| Tạo đặc trưng từ giá trị gốc trước khi điền | 50 cờ trạm, số trạm, số dây chuyền, số đo, số thiếu, tỷ lệ thiếu, tần suất mẫu tuyến. Học được 2.482 mẫu tuyến trên Train. |
| Tiền xử lý | Loại 492 cột thiếu trên 95% theo Train. Ghi bộ xử lý vào `results/models/preprocessing.joblib`. Kiểm thử ngưỡng đúng 95%, tuyến chưa gặp, tính độc lập với Id và Response, lưu và nạp lại. |
| Huấn luyện | Seed 42. Chỉ dùng sản phẩm đạt của Train cho hai bộ phát hiện. Bộ chuẩn hóa và PCA nằm trong mô hình LOF đã lưu. |
| Lựa chọn | Hai cấu hình mỗi thuật toán, so sánh trên Validation. Tham số chọn được lưu riêng trước khi mở Test cho tuần 2. |
| Đánh giá | Precision và Recall tại ngân sách 1%, AP, MCC, thời gian học và suy luận. Lưu năm biểu đồ, bảng CSV và chỉ số JSON. |

Xem [báo cáo thực nghiệm và hạn chế triển khai](reports/week2/EXPERIMENT.md), [chỉ số Test](results/metrics/test.json) và [thống kê tiền xử lý](results/metrics/preprocessing.json).
