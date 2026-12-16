# DM26-12 · Báo cáo thực hành và vấn đáp tuần 2

**Câu hỏi chính.** Nếu bàn kiểm chỉ nhận 1% sản phẩm, việc học hình dạng của hàng đạt có giúp đưa nhiều lỗi thật vào danh sách hơn xếp ngẫu nhiên không?

**Trả lời theo đúng đợt nghiệm thu.** Ở tuần 2 ban đầu, hai bộ phát hiện đều thu được ít lỗi hơn lần xếp ngẫu nhiên. Ở bản cuối kỳ, rừng cô lập thu thêm 5 lỗi so với lần xếp ngẫu nhiên, còn hệ số ngoại lệ cục bộ thu ít hơn 3 lỗi. Cả hai vẫn bỏ lọt hơn 98% số lỗi. Kết quả chỉ hỗ trợ xếp ưu tiên, chưa đủ để tự động loại hàng.

## 1. Đi theo sáu notebook

| Mở theo thứ tự | Điều cần chỉ ra khi thuyết trình |
| --- | --- |
| [02 · Tiền xử lý](../../notebooks/02_preprocessing.ipynb) | Phân biệt phép đo được giữ, bị loại và biến mới. So giá trị trước và sau điền trên cùng sản phẩm. |
| [03 · Tạo đặc trưng](../../notebooks/03_feature_engineering.ipynb) | Mặt nạ ghi nơi có dữ liệu. Hai sản phẩm có cùng số trạm vẫn có thể khác tuyến. |
| [04 · Mốc ngẫu nhiên](../../notebooks/04_baseline.ipynb) | Phân biệt số lỗi kỳ vọng với số đếm của một lượt rút. |
| [05 · Rừng cô lập](../../notebooks/05_isolation_forest.ipynb) | Giải thích đường đi ngắn, phá hòa bằng AP và số báo giả. |
| [06 · Hệ số ngoại lệ cục bộ](../../notebooks/06_lof.ipynb) | Giải thích mật độ lân cận, lý do nén dữ liệu và đánh đổi khi chọn số hàng xóm. |
| [07 · Đánh giá](../../notebooks/07_evaluation.ipynb) | Đọc bảng 4 để phân biệt hai phiên bản. Các bảng 1–3 và hai biểu đồ trình bày bản cuối kỳ. |

Số thứ tự 02 và 03 là thứ tự trình bày. Trong xử lý thực tế, **trích mặt nạ từ dữ liệu gốc trước khi điền**. Nếu thay tất cả ô thiếu rồi mới kiểm tra hiện diện, một trạm vắng số đo cũng có thể bị nhận nhầm là đã quan sát.

## 2. Thiết kế và kiểm soát rò rỉ

Tệp số có 1.183.747 sản phẩm, 6.879 lỗi và 968 phép đo ẩn danh ngoài Id (mã sản phẩm) và Response (nhãn cuối chuyền). Tỷ lệ lỗi 0,581% nghĩa là cứ khoảng 171 sản phẩm đạt mới có một lỗi. Luôn dự đoán đạt sẽ đúng khoảng 99,42% nhưng không phát hiện lỗi nào. Đó là lý do cần đo hiệu quả trong hàng chờ.

Chia phân tầng theo nhãn với hạt giống 42 trước khi lấy mẫu. Train (tập huấn luyện) ban đầu có 706.121 sản phẩm đạt và 4.127 lỗi. Giữ 70.612 hàng đạt và toàn bộ lỗi, được 74.739 sản phẩm. Tỷ lệ lỗi tăng lên 5,522%. Validation (tập xác thực) có 236.750 sản phẩm, Test (tập kiểm tra cuối) có 236.749 sản phẩm. Mỗi tập có 1.376 lỗi và giữ tỷ lệ tự nhiên. [Đối chiếu phép chia](../../notebooks/01_week1_bosch.ipynb) ghi nhận 0 mã giao tập.

Data leakage (rò rỉ dữ liệu) có thể xảy ra khi dùng nhãn cuối chuyền làm biến, học trung vị từ cả Test hoặc thử nhiều cấu hình sau khi xem kết quả cuối. Loại Id và Response khỏi đầu vào, học thống kê trên tập huấn luyện phù hợp và chốt cấu hình bằng xác thực. Hai mô hình chỉ học từ hàng đạt nhưng khâu nhận diện hàng đạt và lựa chọn tham số có dùng nhãn. Cần công khai điều này khi trình bày.

## 3. Hai phiên bản của bộ biến đổi

| Thành phần | Tuần 2 ban đầu | Cuối kỳ |
| --- | ---: | ---: |
| Sản phẩm dùng để học bộ tiền xử lý | 74.739, gồm hai lớp | 70.612, chỉ hàng đạt |
| Cột đo giữ lại sau lọc | 476 | 476 |
| Cờ trạm + biến tổng hợp | 50 + 6 | 50 + 6 |
| Cờ hiện diện từng dây chuyền | 0 | 4 |
| Số biến đầu vào | **532** | **536** |
| Điền ô trống | Trung bình | Trung vị |
| Mẫu tuyến tham chiếu | 2.482 | 2.289 |

Quy tắc loại cột là thiếu **trên** 95%. Nếu có 5 số đo trong 100 sản phẩm thì giữ. Nếu chỉ có 4 thì loại cột khỏi nhóm giá trị đo. Việc tính cờ trạm vẫn dùng toàn bộ mặt nạ gốc. Sáu biến tổng hợp gồm số trạm, số chuyền, số phép đo, số ô thiếu, tỷ lệ thiếu và tần suất tập trạm trên quần thể tham chiếu. Dữ liệu chỉ xác nhận sự hiện diện của số đo, chưa xác nhận thứ tự đi qua các trạm.

Ví dụ dãy 1, 2, 900 có trung bình 301 và trung vị 2. Trung vị bền hơn trước giá trị cực đoan, nhưng việc điền chung một giá trị có thể kéo khoảng cách giữa các sản phẩm lại gần nhau. Lát cắt tại notebook 02 cho thấy 25 ô thiếu trong 40 ô của năm cột được điền hết và các ô có số đo vẫn khớp. Đây là kiểm tra biến đổi trên ví dụ, chưa chứng minh hiệu quả phát hiện lỗi.

Nguồn đối chiếu gồm [nghiệm thu tuần 2](../../WEEK2_ACCEPTANCE.md), [thống kê ban đầu](../../results/metrics/preprocessing.json), [kích thước đầu vào cũ](../../results/metrics/test.json) và [lược đồ cuối kỳ](../../results/study/prepare/schema.csv).

## 4. Chọn phương án trước khi xem Test

- **Random Ranking (xếp hạng ngẫu nhiên)** sinh điểm với hạt giống 42. Xếp điểm giảm dần và giữ thứ tự dòng khi hòa. Với ngân sách $b$, quy mô $N$ và số lỗi $D$, kiểm $k=\lfloor bN\rfloor$ sản phẩm. Kỳ vọng $kD/N$ trên Test bằng $2367\times1376/236749\approx13{,}76$ lỗi. Kỳ vọng là trung bình qua nhiều lần, 15 là số đếm lần này.
- **Isolation Forest (IF, rừng cô lập)** chia ngẫu nhiên theo biến và điểm cắt. Điểm lý thuyết $2^{-E[h]/c(n)}$ tăng khi đường đi trung bình $E[h]$ ngắn so với chiều dài chuẩn $c(n)$ của mẫu cỡ $n$. Nếu đường đi bằng nửa chuẩn, điểm gần 0,707. Dùng 16.384 hàng đạt, 64 cây, thử 128 và 512 hàng mỗi cây. Không cần khoảng cách giữa mọi cặp sản phẩm.
- **Local Outlier Factor (LOF, hệ số ngoại lệ cục bộ)** so mật độ lân cận trung bình với mật độ của chính sản phẩm. Mật độ tương ứng 4 và 2 cho điểm 2. Khoảng cách tiếp cận lấy giá trị lớn hơn giữa khoảng cách hai điểm và bán kính lân cận của hàng xóm để hạn chế ảnh hưởng của cặp quá sát. Chuẩn hóa rồi dùng PCA (phân tích thành phần chính) giữ 8 trục nhằm giảm chi phí trên máy 8 GB. Dùng 2.048 hàng đạt, bật chế độ chấm mẫu mới và thử 15 hoặc 35 láng giềng. Cả IF và LOF đảo dấu điểm thư viện để điểm lớn được ưu tiên trước.

| Cấu hình | Tuần 2 · lỗi xác thực | Tuần 2 · AP | Cuối kỳ · lỗi xác thực | Cuối kỳ · AP |
| --- | ---: | ---: | ---: | ---: |
| IF 128 | 14 | 0,006404 | 14 | 0,006166 |
| IF 512 | 14 | 0,006873 | 14 | 0,006224 |
| LOF 15 | 11 | 0,007801 | 13 | 0,008113 |
| LOF 35 | 18 | 0,007418 | 16 | 0,007562 |

Mỗi cột số lỗi dùng 2.367 lượt xác thực. Cả hai đợt đều chọn **IF 512** do hòa số lỗi và thắng về AP (độ chính xác trung bình qua các ngưỡng). **LOF 35** thắng nhờ số lỗi trong hàng chờ mặc dù AP thấp hơn LOF 15. Nếu chọn theo AP trước, mục tiêu đã chuyển sang toàn thứ hạng. Bảng lấy từ [IF ban đầu](../../results/tables/IF_validation.csv), [LOF ban đầu](../../results/tables/LOF_validation.csv) và [các lần thử cuối kỳ](../../results/study/models/trials.csv).

## 5. Đọc kết quả cuối theo từng phiên bản

### 5.1. Tuần 2 ban đầu, 532 biến

| Phương án | Lỗi bắt được | Tỷ lệ đúng | Độ bao phủ | AP | MCC | Học / chấm (giây) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Ngẫu nhiên | 15 | 0,634% | 1,090% | 0,005982 | 0,000694 | 0 / 0,002 |
| IF | 12 | 0,507% | 0,872% | 0,007228 | −0,000981 | 0,130 / 3,181 |
| LOF | 11 | 0,465% | 0,799% | 0,007535 | −0,001540 | 0,104 / 14,971 |

Ở cùng 2.367 lượt, IF và LOF lần lượt kém lần xếp ngẫu nhiên 3 và 4 lỗi. LOF có AP cao nhất nhưng thu ít lỗi nhất ở đầu bảng. Chưa có bằng chứng để thay cách chọn ngẫu nhiên bằng một trong hai mô hình ở đợt này. [Bảng Test gốc](../../results/tables/test.csv) và [báo cáo ban đầu](EXPERIMENT.md) lưu kết quả lịch sử.

### 5.2. Cuối kỳ, 536 biến

| Phương án | Lỗi bắt được | Tỷ lệ đúng | Độ bao phủ | AP | MCC | Học / chấm (giây) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Ngẫu nhiên | 15 | 0,634% | 1,090% | 0,005982 | 0,000694 | 0 / 0,002 |
| IF | 20 | 0,845% | 1,453% | 0,006451 | 0,003487 | 0,171 / 3,735 |
| LOF | 12 | 0,507% | 0,872% | 0,007815 | −0,000981 | 0,120 / 7,409 |

Precision (tỷ lệ đúng) của IF bằng $20/2367$, Recall (độ bao phủ lỗi) bằng $20/1376$. Ma trận có 20 lỗi được gọi kiểm, 2.347 hàng đạt bị gọi kiểm, 1.356 lỗi bỏ sót và 233.026 hàng đạt bỏ qua. Trung bình cần 118,35 lượt để tìm một lỗi. Độ nâng 1,454 lần lấy mốc kỳ vọng 13,76, khác tỷ số 20/15 so với lần chạy thực tế.

MCC (hệ số tương quan Matthews) gần 0 cho thấy liên hệ yếu ở mức kiểm này. Diện tích đường chính xác – bao phủ tính bằng hình thang của LOF là 0,007797 và IF là 0,006434. AP dùng tổng mức tăng độ bao phủ nhân tỷ lệ đúng tại từng bậc. Cả hai xét nhiều ngưỡng nên thứ tự có thể khác số lỗi trong 1% đầu. Diện tích dưới đường tỷ lệ dương thật theo tỷ lệ dương giả (ROC-AUC) lần lượt là 0,5850 và 0,5387. Mốc ngẫu nhiên lý thuyết của chỉ số này là 0,5.

Ở 0,5%, IF, LOF và ngẫu nhiên tìm 6, 4 và 6 lỗi. Ở 2%, ba con số là 28, 28 và 29. Lợi thế của IF ở 1% không xuất hiện đồng đều ở cả ba ngân sách. Thời gian chấm chỉ đo trên ma trận đã tạo. Phân lớp bằng rừng ngẫu nhiên đủ nhãn tìm 320 lỗi ở 1% và thuộc phần mở rộng cuối kỳ. [Bảng ngân sách đã khóa](../../results/study/final/budgets.csv) ghi từng phương án và mức kiểm.

## 6. Hạn chế và hướng phát triển

1. Một tuyến ít gặp nhưng hợp lệ có thể tạo báo giả. Kiểm chứng bằng cách ghép hồ sơ báo giả với hàng đạt cùng loại, cùng tuyến và cùng lô. Đo tỷ lệ báo giả theo tuyến trước khi thay đổi cách lấy mẫu tham chiếu.
2. Tám trục PCA giữ khoảng 17,96% phương sai trên mẫu tham chiếu cuối kỳ. Đây là tỷ lệ biến thiên, không phải tỷ lệ lỗi giữ được. Thử tăng số trục trên xác thực trong khi cố định mẫu, rồi thay cỡ mẫu khi giữ số trục.
3. Cùng lúc thay quần thể học, cách điền và cờ dây chuyền nên chưa thể quy 8 lỗi IF tăng thêm cho riêng một yếu tố. Hai phiên bản cùng dùng một tập cuối, không phải hai lần xác nhận độc lập. Thí nghiệm tiếp theo cần thay từng yếu tố và xác nhận trên lô mới.
4. Duy trì một phần kiểm tra ngẫu nhiên ngoài hàng chờ để ước lượng lỗi lọt. Ghi thời gian xác minh, mức độ nghiêm trọng và số lỗi trên giờ công trước khi đề xuất tăng nhân lực.

## 7. Kịch bản trình bày 5 phút

**0:00–0:40 · Câu hỏi.** “Nếu bàn kiểm chỉ có thể kiểm 1% sản phẩm, chúng ta nên gửi những sản phẩm nào? Trong dữ liệu Bosch, tỷ lệ lỗi thấp hơn 1%. Chỉ dự đoán mọi sản phẩm đều đạt sẽ cho tỷ lệ đúng rất cao nhưng không tìm được lỗi. Vì vậy em cố định số lượt rồi so số lỗi thực sự phát hiện, đồng thời báo số lỗi còn lọt.”

**0:40–1:30 · Dữ liệu.** “Em chia theo từng lớp trước khi giảm số hàng đạt. Em giữ tất cả lỗi của tập huấn luyện và khoảng một phần mười hàng đạt. Hai tập đánh giá giữ tỷ lệ tự nhiên. Em chỉ vào bảng chia dữ liệu để giải thích vì sao không được dùng tỷ lệ lỗi trong mẫu học để dự toán ở nhà máy. Mã sản phẩm giúp tra cứu, nhãn dùng để đánh giá. Cả hai đều nằm ngoài đầu vào.”

**1:30–2:15 · Biến đầu vào.** “Ô trống có thể cho biết nơi thiếu dấu vết đo. Em tạo cờ trạm trước khi điền. Nếu làm ngược, một trạm vắng toàn bộ số đo cũng có thể bị coi là có mặt. Em loại cột thiếu hơn 95%. Bản tuần 2 có 532 biến và điền trung bình. Bản cuối có 536 biến vì thêm bốn cờ chuyền, dùng trung vị học trên hàng đạt. Em tách riêng hai kết quả khi báo cáo.”

**2:15–3:15 · Mô hình.** “Rừng cô lập hỏi sản phẩm có dễ được tách khỏi mẫu đạt hay không. LOF hỏi mật độ quanh sản phẩm có thấp hơn quanh hàng xóm hay không. Với LOF, em chuẩn hóa, giảm chiều rồi tìm láng giềng để giới hạn thời gian và bộ nhớ. Hai bộ phát hiện chỉ học trên hàng đạt. Khi chọn tham số em có dùng nhãn xác thực. Hai cỡ mẫu của rừng hòa về số lỗi nên dùng AP phá hòa. LOF chọn 35 láng giềng vì ở mức 1% bắt nhiều lỗi hơn dù AP thấp hơn.”

**3:15–4:20 · Bằng chứng.** “Em mở bảng 4 của notebook 07. Cùng 2.367 lượt, kỳ vọng ngẫu nhiên là 13,76 lỗi và lần này được 15. Ở tuần 2, IF tìm 12 và LOF tìm 11. Ở bản cuối, IF tìm 20, LOF tìm 12. Chuyển sang ma trận IF, chỉ 20 trong 2.367 lượt là lỗi và 1.356 lỗi vẫn ở ngoài hàng chờ. Như vậy IF có thêm 5 lỗi so với mốc thực nghiệm, nhưng độ bao phủ chỉ khoảng 1,45%. Chênh lệch đó chưa đủ để kết luận có lợi ở mọi lô.”

**4:20–5:00 · Khuyến nghị.** “Sản phẩm lạ có thể vẫn đạt và lỗi thật có thể trông bình thường. Em đề nghị dùng danh sách như gợi ý điều tra, giữ kiểm tra ngẫu nhiên để đo bỏ lọt. Tiếp theo em sẽ kiểm tra báo giả theo tuyến, đo riêng tác động của từng thay đổi và xác nhận trên lô mới. Khi có chi phí thực tế, em sẽ báo số lỗi nghiêm trọng ngăn được trên mỗi giờ kiểm.”

## 8. Ba câu dễ nhầm

- **IF tìm 12 hay 20 lỗi?** Cả hai đúng theo phiên bản. Chỉ rõ 532 hay 536 biến và dùng đúng bảng của lần đó.
- **Vì sao 1% ngân sách không tương ứng 1% độ bao phủ?** Ngân sách chia cho mọi sản phẩm. Độ bao phủ chia cho số sản phẩm lỗi.
- **Có nên chọn lại LOF 15 sau khi thấy Test?** Không. Việc đó biến tập kiểm tra thành tập chọn tham số. Mọi giả thuyết mới cần một quy trình xác nhận độc lập.
