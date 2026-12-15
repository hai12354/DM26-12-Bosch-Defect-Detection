# Đối chiếu đề cương DM26-12

| Mục | Trạng thái | Bằng chứng quan sát được |
| --- | --- | --- |
| M1 | PASS | Chia phân tầng 60/20/20 trước lấy mẫu. Train giữ toàn bộ 4.127 lỗi và 70.612 sản phẩm đạt. Đối chiếu Id và nhãn CSV–Parquet. [Nghiệm thu](WEEK1_ACCEPTANCE.md) |
| M2 | PASS | Lọc >95% và điền trung vị trên 70.612 Train đạt. 476 cột đo + 60 biến tuyến từ mặt nạ gốc. [Lược đồ](results/study/prepare/schema.csv) |
| M3 | PASS | IF và LOF học trên hàng đạt; chuẩn hóa/PCA của LOF cũng chỉ học mẫu đạt. Chọn cấu hình bằng nhãn Validation. [Thử nghiệm](results/study/models/trials.csv) |
| M4 | PASS | RF có trọng số trên cùng đầu vào 536 cột. Đối chiếu hai cấu hình và AP Train/Validation. [Báo cáo](WEEK3_ACCEPTANCE.md) |
| M5 | PASS | So bốn phương án tại 0,5%, 1%, 2%; có AP, PR-AUC hình thang, MCC theo ngân sách, ROC-AUC và lift. [Bảng Test](results/study/final/budgets.csv) |
| M6 | PASS | Bốn tập nhãn lồng nhau, giữ nguyên Train đạt và các tập đánh giá, cấu hình cố định từ mức nhỏ nhất; thử thêm seed 43 và 44 riêng trên Validation. [Đường hiệu năng](results/study/figures/labels.png) |
| M7 | PASS | 20 Id sau chấm Test, chia 4 nhóm, mô tả bằng chứng và giả thuyết. [Hồ sơ](results/study/final/cases.csv) |
| Mở rộng | PASS | Apriori 3 ngưỡng, lọc dư thừa, kiểm chứng Validation. [Bảng ngưỡng](results/study/mining/support_grid.csv) · [Luật](results/study/mining/rules.csv) |
| Hồ sơ bàn giao | Xem nghiệm thu tuần 4 | Báo cáo 7 chương, slide, vấn đáp và khai báo AI. [Nghiệm thu](WEEK4_ACCEPTANCE.md) |

## Rubric TC1–TC8

| Tiêu chí do giảng viên đánh số | Trạng thái |
| --- | --- |
| TC1, TC2, TC3, TC4 | NOT VERIFIED · thiếu nội dung và trọng số chính thức từng tiêu chí |
| TC5, TC6, TC7, TC8 | NOT VERIFIED · thiếu nội dung và trọng số chính thức từng tiêu chí |

Bằng chứng M1–M7 trong bảng trên có thể dùng để ánh xạ khi nhận rubric gốc. Phần thông tin thành viên và xác nhận đóng góp đang chờ người dùng. Dữ liệu, mô hình lớn và thông tin Kaggle giữ ngoài Git.