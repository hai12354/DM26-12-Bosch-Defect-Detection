# Nghiệm thu tuần 4 · Phân tích sau đánh giá và hồ sơ nộp

| Nội dung | Bằng chứng |
| --- | --- |
| M7 · 20 trường hợp | Năm hàng mỗi nhóm TP, FP, FN và TN theo IF ở 1%. Chọn các vị trí cách đều theo hạng trong nhóm, kèm Id, nhãn, điểm, hạng, quyết định, tuyến, độ thiếu, phép đo lệch và giới hạn diễn giải. [Hồ sơ đầy đủ](results/study/final/cases.csv) |
| Apriori | Xét một đến ba trạm. Ba ngưỡng support 0,1%, 0,2%, 0,5% cho 2.701, 1.973, 995 tập trước lọc. Chọn theo Train và đối chiếu Validation tự nhiên. [Danh sách luật](results/study/mining/rules.csv) |
| Q1–Q2 | IF bắt 20 lỗi, LOF 12; RF với 412 nhãn bắt 238 lỗi. Đây là mức thấp nhất đã thử. [Bảng đối chứng](results/study/final/budgets.csv) |
| Q3–Q4 | Tổ hợp L1_S24 + L2_S26 + L3_S32 có 50/518 lỗi trên Validation. Id 2169985 đạt dù đứng đầu IF; Id 608285 lỗi ở hạng 236.740. Cần dữ liệu lô và nguyên nhân thực để kiểm tra giả thuyết. |
| Hồ sơ học thuật | [DOCX](reports/final/ban_nop/Bao_cao.docx), [PDF](reports/final/ban_nop/Bao_cao.pdf), [slide](reports/final/ban_nop/Thuyet_trinh.pptx), [60 câu vấn đáp](reports/final/VAN_DAP.md). |
| Xác nhận của người dùng | **BLOCKED** cho tên thành viên, chữ ký, đóng góp, nhật ký cá nhân và giảng viên. Các ô tương ứng để trống theo yêu cầu. |
| TC1–TC8 | **NOT VERIFIED** về điểm hoặc mức xếp loại chính thức. Chưa có mô tả từng TC hoặc thang điểm của giảng viên trong workspace. |

Bảng Test chính dùng một lần chia, một seed lấy nhãn và cùng tập Test lịch sử của tuần 2. Phép kiểm tra bổ sung trên Validation dùng ba seed lấy nhãn. Dữ liệu ẩn danh không cho phép kết luận quan hệ nhân quả. Độ trễ thực địa, chi phí kiểm tra và lợi ích tài chính chưa được đo.
## Bằng chứng thực thi

Bộ kiểm thử có 16 bài đạt. Đã chạy tuần tự 12 notebook, mỗi cuốn hiện có 15 câu hỏi kèm đáp án và phần trình bày 1–2 phút. [Biên bản thực thi hiện tại](NOTEBOOK_ACCEPTANCE.md) tách riêng với bộ 60 câu khi xuất báo cáo. Tệp PDF có 20 trang, gồm 16 trang nội dung chính từ trang 4 đến 19. Tệp Word dùng A4, phông nội dung Times New Roman cỡ 13, giãn dòng 1,3. Bộ trình chiếu có 12 slide. [Nhật ký công đoạn notebook](results/study/notebooks_manifest.json) · [Nhật ký kiểm tra đầu vào](results/study/audit/manifest.json).

Đã chạy lại run_all.py trong dm12. Chương trình xác minh dấu vân tay, dùng lại điểm Test, tạo gói ban_nop và hoàn tất trong 105,3 giây. Đã mở bản DOCX bằng Microsoft Word và đếm được 20 trang. Bản PDF có cùng 20 trang, trong đó trang 15 chứa kết quả kiểm tra ba seed. Cả 12 slide đều có ghi chú. Smoke test cuối dùng riêng 10.500 dòng nhân tạo, bộ pytest đạt 16/16 và toàn bộ smoke hoàn tất trong 32,0 giây. Đỉnh RSS quan sát ở bước Test thực là 1.211 MiB.
