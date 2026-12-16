# Thử nghiệm xếp hạng sản phẩm Bosch

## Quyết định trên Validation

Ngân sách kiểm tra bằng phần nguyên của 1% số sản phẩm. Các phương án cạnh tranh cùng một số lượt kiểm tra. Chọn cấu hình có nhiều lỗi thật nhất trong nhóm này, khi hòa chọn AP cao hơn. AP là độ chính xác trung bình qua các ngưỡng điểm theo phương pháp tổng có trọng số của scikit-learn.

| Mô hình | Cấu hình | Lỗi trong 2.367 lượt kiểm tra | AP |
| --- | --- | ---: | ---: |
| Ngẫu nhiên | Hạt giống 42 | 14 | 0,006065 |
| Rừng cô lập | 128 mẫu/cây | 14 | 0,006404 |
| Rừng cô lập | 512 mẫu/cây | 14 | 0,006873 |
| LOF | 15 láng giềng | 11 | 0,007801 |
| LOF | 35 láng giềng | 18 | 0,007418 |

Chọn 512 mẫu/cây cho rừng cô lập và 35 láng giềng cho LOF. Phương án LOF 35 có AP thấp hơn LOF 15 nhưng đáp ứng tốt hơn mục tiêu kiểm tra 1%. Tần suất lộ trình, danh sách cột và phép điền thiếu được học trên 74.739 sản phẩm Train. Có 476 cột đo được giữ và 56 đặc trưng bổ sung, tạo ma trận 532 cột. Mẫu tham chiếu rừng cô lập có 16.384 sản phẩm đạt. LOF dùng 2.048 sản phẩm đạt, chuẩn hóa và chiếu xuống 8 thành phần chính trước khi tìm hàng xóm. Hai cỡ mẫu là lựa chọn tính toán cho máy RAM 8 GB.

## Kết quả cuối trên Test

| Phương án | Lỗi tìm thấy | Precision@1% | Recall@1% | AP | MCC | Học (giây) | Chấm điểm (giây) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Ngẫu nhiên | 15 | 0,634% | 1,090% | 0,005982 | 0,000694 | 0 | 0,002 |
| Rừng cô lập | 12 | 0,507% | 0,872% | 0,007228 | −0,000981 | 0,130 | 3,181 |
| LOF | 11 | 0,465% | 0,799% | 0,007535 | −0,001540 | 0,104 | 14,971 |

Trong 236.749 sản phẩm Test có 1.376 lỗi. Kiểm tra 2.367 sản phẩm theo LOF tìm được 11 lỗi, gọi kiểm tra 2.356 sản phẩm đạt và bỏ sót 1.365 lỗi. Rừng cô lập chấm điểm nhanh hơn LOF và tìm thêm một lỗi. Cả hai có MCC gần 0. Mốc ngẫu nhiên có kỳ vọng khoảng 13,76 lỗi theo tỷ lệ nền, lần chạy seed 42 thu được 15 lỗi. Chênh lệch vài lỗi trên một lần chia chưa đủ kết luận phương án ngẫu nhiên luôn thắng.

LOF dẫn về AP nhưng lợi ích xếp hạng qua nhiều ngưỡng chưa chuyển thành hiệu quả trong 1% đầu bảng. Một giải thích khả dĩ là trạm ít gặp, cảm biến thiếu hoặc một tuyến sản xuất hợp lệ vẫn có thể tạo điểm ngoại lệ cao. Ngược lại, sản phẩm lỗi có thể có hồ sơ số gần với sản phẩm đạt. PCA ưu tiên phương sai chung, nên tín hiệu lỗi hiếm có thể bị suy giảm. Đây là các giả thuyết diễn giải, cần dữ liệu nguyên nhân lỗi để kiểm chứng.

Khâu tạo ma trận Test mất riêng 14,245 giây. Các thời gian trong bảng là thời gian huấn luyện cấu hình đã chọn và chấm điểm toàn bộ Test đã tạo đặc trưng. Thời gian học LOF bao gồm chuẩn hóa và PCA. Phép chia ngẫu nhiên phân tầng chưa đo được sự thay đổi theo lô và thời gian. Lộ trình là tập trạm có số đo, không xác định thứ tự thực tế. Ở ngân sách 1%, bằng chứng hiện có chưa đủ để giao quyết định loại hàng hoặc thay thế kiểm tra chất lượng cho hai mô hình này.

[Đường chính xác – bao phủ](../../results/figures/pr_curve.png) · [Phân phối điểm](../../results/figures/scores.png) · [Precision](../../results/figures/precision.png) · [Recall](../../results/figures/recall.png) · [AP và MCC](../../results/figures/overall.png) · [Bảng chỉ số đầy đủ](../../results/tables/test.csv)
