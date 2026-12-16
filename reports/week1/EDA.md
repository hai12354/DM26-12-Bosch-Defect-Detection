# Phân tích dữ liệu Bosch

![Phân bố nhãn](../../results/figures/labels.png)

Trong 1,183,747 sản phẩm có 6,879 lỗi (0.581%). Một mô hình luôn báo đạt vẫn có độ chính xác cao, nhưng bỏ sót toàn bộ lỗi.

![Cột thiếu](../../results/figures/missing.png)

Cột L1_S25_F2181 trống 99.89%. Có 492 cột trống trên 95%. Một ô trống có thể phản ánh tuyến sản xuất hoặc cảm biến thiếu bản ghi.

![Độ phủ trạm](../../results/figures/stations.png)

Trạm S37 có độ phủ cao nhất (94.65%). Độ phủ là tỷ lệ sản phẩm có ít nhất một phép đo tại trạm, nên cộng tỷ lệ giữa các trạm sẽ đếm lại sản phẩm.

![Dây chuyền](../../results/figures/lines.png)

Dây chuyền L1 có 513 trong 968 cột đo. Con số này phản ánh mức chi tiết của dữ liệu, không cho biết sản lượng.

![Tỷ lệ lỗi](../../results/figures/split_rates.png)

Tỷ lệ lỗi tăng từ 0.581% lên 5.522% khi lấy mẫu Train. Validation (0.581%) và Test (0.581%) giữ tỷ lệ gần với sản xuất.

CSV có 1,183,747 dòng và 968 đặc trưng đo. Tỷ lệ lỗi toàn bộ là 0.581%.

Tỷ lệ lỗi của Validation (0.581%) và Test (0.581%) gần với tỷ lệ toàn bộ. Train giữ 10.00% sản phẩm đạt và 4,127 sản phẩm lỗi, đưa tỷ lệ lỗi từ 0.581% lên 5.522%.

Tỷ lệ thiếu trung vị của cột cảm biến là 95.33%. Có 0 cột cảm biến thiếu toàn bộ. Tệp số ghi nhận 50 trạm thuộc 4 dây chuyền.

Đối chiếu ba tệp Parquet với ID và nhãn gốc cho thấy 0 ID trùng và 0 ID giao giữa các tập.

Lượt đọc đầy đủ gồm 237 khối. Khối lớn nhất có 5,000 dòng và DataFrame chiếm 18.51 MiB.

Có 25,458 dòng lặp dấu vân tay 64 bit của vectơ cảm biến (ước lượng). Hai sản phẩm khác Id có thể có cùng hồ sơ đo.