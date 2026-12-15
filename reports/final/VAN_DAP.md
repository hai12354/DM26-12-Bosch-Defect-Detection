# Ôn tập vấn đáp · Bosch Defect Detection

## Đọc dữ liệu và phạm vi sử dụng

1. **Vì sao dùng CSV có nhãn?** Để tạo Test nội bộ có kết quả đối chiếu.

2. **CSV lớn bao nhiêu?** 2.139.901.506 byte.

3. **Dùng Id làm đầu vào được không?** Loại Id để tránh mô hình học mã sản phẩm.

4. **NaN có phải hỏng cảm biến?** Chỉ chứng minh thiếu bản ghi ở ô đó.

5. **Nguồn và quyền chia sẻ?** Kaggle Bosch Production Line Performance; cần kiểm tra quy tắc cuộc thi trước khi phân phối.

## Phân tầng, lấy mẫu và phân tích khám phá

1. **Tại sao chia trước lấy mẫu?** Giữ tỷ lệ lỗi tự nhiên trên hai tập đánh giá.

2. **Có bao nhiêu Train đạt?** 70.612 sau lấy mẫu, 706.121 trước lấy mẫu.

3. **Trùng hồ sơ có phải trùng Id?** Không. Có 25.458 dòng lặp dấu vân tay 64 bit, Id vẫn duy nhất.

4. **Tại sao không xóa ngoại lệ?** Chúng có thể mang tín hiệu lỗi hoặc tuyến hợp lệ hiếm.

5. **Đọc heatmap (bản đồ nhiệt) thế nào?** r gần ±1 là liên hệ tuyến tính mạnh trong các dòng cùng có giá trị.

## Lọc cột và điền trung vị

1. **Cột trống đúng 95%?** Giữ, vì chỉ loại trên 95%.

2. **Tại sao học trên Train đạt?** Tránh đưa thông tin nhóm lỗi vào phát hiện bất thường.

3. **Trung vị có cần chuẩn hóa trước?** Không, tính riêng trong từng cột gốc.

4. **PCA học ở đâu?** Trong pipeline LOF trên mẫu Train đạt.

5. **Bộ xử lý được lưu ở đâu?** prepare/processor.joblib trong thư mục lần chạy.

## Mặt nạ quan sát và mẫu tuyến

1. **Tuyến là một chuỗi thời gian?** Là tập trạm quan sát được, chưa biết thứ tự.

2. **Mẫu tuyến mới nhận gì?** Tần suất bằng 0.

3. **Vì sao tạo cờ trước điền?** Điền trước sẽ biến ô trống thành ô có giá trị.

4. **Hiện diện dây chuyền khác số dây chuyền thế nào?** Cờ lưu danh tính, tổng cờ lưu số lượng.

5. **Bao nhiêu đặc trưng bổ sung?** 60, gồm 50 cờ trạm, 4 cờ dây chuyền và 6 đại lượng tổng hợp.

## Mốc xếp hạng ngẫu nhiên

1. **Ngẫu nhiên có học không?** Không có thời gian huấn luyện.

2. **Seed dùng để làm gì?** Tái tạo thứ tự trên cùng thứ tự dòng.

3. **Precision nền là bao nhiêu?** Khoảng 0,581% ở Validation và Test.

4. **Tại sao không dùng accuracy?** Luôn báo đạt vẫn đúng khoảng 99,4% mà bỏ sót toàn bộ lỗi.

5. **Lift kỳ vọng của ngẫu nhiên?** Bằng 1.

## Rừng cô lập

1. **Cây học từ ai?** Mẫu 16.384 sản phẩm đạt của Train.

2. **Đường đi ngắn gợi ý gì?** Ít phép chia đã tách được quan sát khỏi các mẫu khác.

3. **Vì sao có 64 cây?** Lấy trung bình nhiều phép cắt, giữ chi phí tính toán có giới hạn.

4. **Chuẩn hóa bắt buộc không?** Không đối với phép cắt từng trục ở đây.

5. **Đỉnh RAM có phải kích thước cây?** Không, RSS gồm cả dữ liệu và thư viện của tiến trình.

## Mật độ ngoại lệ cục bộ

1. **novelty=True nghĩa là gì?** Chấm điểm sản phẩm mới so với mẫu tham chiếu Train.

2. **Vì sao giới hạn 2.048 mẫu?** Kiềm chế chi phí tìm hàng xóm trên CPU.

3. **LOF gần 1 nói gì?** Mật độ địa phương tương tự láng giềng.

4. **Vì sao PCA có thể mất tín hiệu?** Chiều phương sai thấp vẫn có thể chứa tín hiệu lỗi.

5. **Tại sao lấy max trong reach?** Giảm biến thiên khoảng cách giữa các điểm ở rất gần nhau.

## Đánh giá theo ngân sách đã khóa

1. **MCC được tính tại đâu?** Tại top-k của từng ngân sách đã định.

2. **Số lượt ở 0,5%?** 1.183 trên Test.

3. **Khi điểm hòa?** Giữ thứ tự dòng Parquet gốc.

4. **PR-AUC khác AP thế nào?** Nội suy hình thang so với tổng precision theo bước nhảy recall.

5. **Đổi dấu điểm nào?** Điểm bình thường của IF và LOF; RF dùng xác suất lớp 1.

## Rừng cây phân lớp có trọng số

1. **Tại sao lấy mẫu bootstrap?** Giúp các cây nhìn thấy các mẫu khác nhau.

2. **Vì sao giới hạn độ sâu?** Kiểm soát quá khớp với nhãn hiếm.

3. **Biến quan trọng nhất?** Cờ L3_S32 có trọng số khoảng 0,073.

4. **Quan trọng có đồng nghĩa nguyên nhân?** Không, các biến tương quan có thể chia sẻ tín hiệu.

5. **So sánh có dùng cùng dữ liệu đầu vào?** Cả ba mô hình nhận cùng 536 đặc trưng, LOF chuẩn hóa và chiếu PCA riêng.

## Ngân sách nhãn lỗi

1. **10% là bao nhiêu?** 412 lỗi Train.

2. **RF25 dùng bao nhiêu?** 1.031 lỗi.

3. **Nhãn chưa dùng thành lớp đạt?** Không, bỏ khỏi mẫu huấn luyện.

4. **Chi phí nhãn Validation?** 1.376 nhãn lỗi Validation dùng để chấm, tách khỏi ngân sách huấn luyện.

5. **Có thể kết luận phải có đúng 412 nhãn?** Không, chưa thử các mức nhỏ hơn.

## Đọc 20 hồ sơ sản phẩm

1. **20 hồ sơ chọn từ đâu?** Test sau khi khóa IF.

2. **Có bao nhiêu mẫu mỗi nhóm?** Năm ở mỗi nhóm TP, FP, FN, TN.

3. **Hạng 2.367 quyết định thế nào?** Vẫn thuộc nhóm kiểm tra 1%.

4. **Có suy ra thứ tự trạm không?** Không có dấu thời gian trong dữ liệu số.

5. **Vì sao bỏ cột có IQR bằng 0 trong độ lệch?** Mẫu số bằng 0 nên độ lệch chuẩn hóa này không xác định.

## Luật kết hợp giữa tập trạm và lỗi

1. **Tiền đề là gì?** Tập trạm có phép đo, có thể còn trạm khác.

2. **Luật khác mẫu tuyến đầy đủ thế nào?** Luật chỉ yêu cầu tập con hiện diện.

3. **Support đo gì?** Tỷ lệ tất cả sản phẩm đồng thời có tiền đề và lỗi.

4. **Tại sao kiểm tra trên Validation?** Khôi phục tỷ lệ lỗi tự nhiên và dùng dữ liệu ngoài tập khai phá.

5. **Lift cao có chứng minh lỗi do trạm?** Không, có thể do loại sản phẩm hoặc tuyến đi qua trạm.

