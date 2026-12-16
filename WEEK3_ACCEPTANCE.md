# Nghiệm thu tuần 3 · Phân lớp, ngân sách và tri thức

**PASS về thực nghiệm M4–M6.** Bộ trung vị và tất cả biến được dùng chung với nhánh bất thường. RF dùng 70.612 sản phẩm đạt và các tập nhãn lỗi lồng nhau với seed 42. Tập lỗi ngoài ngân sách bị loại khỏi huấn luyện. Cấu hình chỉ được chọn bằng Validation ở mức 10% rồi cố định cho các mức còn lại. Validation có 1.376 nhãn lỗi ngoài ngân sách huấn luyện.

| Nhãn Train | Số lỗi Train | TP/2.367 | Precision@1% | Recall@1% | PR-AUC hình thang | MCC | Học (giây) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 10% | 412 | 238 | 10,05% | 17,30% | 0,0604 | 0,1252 | 10,17 |
| 25% | 1.031 | 299 | 12,63% | 21,73% | 0,0765 | 0,1593 | 13,30 |
| 50% | 2.063 | 314 | 13,27% | 22,82% | 0,0800 | 0,1677 | 20,22 |
| 100% | 4.127 | 320 | 13,52% | 23,26% | 0,0821 | 0,1710 | 12,24 |

Ngân sách 0,5%, 1%, 2% ứng với 1.183, 2.367, 4.734 lượt Test; RF100 thu hồi 252, 320, 353 lỗi. Số lỗi thu hồi biên giảm trong lần chia này. Bảng Test dùng seed 42. Phân tích độ nhạy riêng trên Validation giữ nguyên cấu hình và thử ba seed chọn nhãn 42, 43, 44. Mức 10% tìm 190–223 lỗi, mức 25% tìm 267–282, mức 50% tìm 283–295; mức 100% giữ nguyên 291 lỗi vì các tập huấn luyện trùng nhau. [Bảng theo seed](results/study/sensitivity/validation_seeds.csv). Các tệp trong `results/study/models` xác định cấu hình trước Test. Kết quả gốc đầy đủ có ROC-AUC, lift theo tỷ lệ nền, số bỏ sót, số hàng đạt bị kiểm và thời gian.

[Bảng đủ 21 dòng](results/study/final/budgets.csv) · [Các lần thử Validation](results/study/models/trials.csv) · [Khóa cấu hình](results/study/models/lock.json) · [Tầm quan trọng của biến](results/study/models/importance.csv).