# Độ nhạy với mẫu nhãn lỗi trên Validation

Phân tích bổ sung sau thí nghiệm chính. Giữ seed của rừng bằng 42 và chỉ thay đổi hoán vị nhãn Train. Dùng cùng 2.367 lượt kiểm tra. Các kết quả này không tham gia lựa chọn cấu hình hoặc chấm lại Test.

| Mức nhãn | Lỗi ít nhất | Lỗi nhiều nhất | Trung bình |
| --- | ---: | ---: | ---: |
| 10% | 190 | 223 | 206.0 |
| 25% | 267 | 282 | 274.3 |
| 50% | 283 | 295 | 288.7 |
| 100% | 291 | 291 | 291.0 |

Mức 100% có một kết quả vì tất cả các hoán vị cho cùng tập lỗi. Ba seed mô tả biến thiên do chọn nhãn trên lần chia đã cố định. Độ bất định trên lô sản xuất mới cần một tập xác nhận độc lập.