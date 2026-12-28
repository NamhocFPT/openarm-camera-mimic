# NAM-002: Đo sai số và lập bảng thống kê

Ngày: 2026-12-28 · Người đề xuất: NamhocFPT

## Vấn đề và lý do

- Báo cáo cuối phải nêu số lần thử, tỉ lệ thành công, độ chính xác, độ trễ và lỗi thường gặp. Hiện chưa có số đo độ chính xác và độ trễ.
- Webcam chỉ đoán khoảng cách xa/gần từ cỡ bàn tay. Chưa biết lệch bao nhiêu nên chưa trả lời được câu hỏi 1 và câu hỏi 3 của đề.
- Khuỷu tay người không được đo. Chương trình chỉ lấy vị trí lòng bàn tay, khuỷu robot do IK tự chọn. Đây là giới hạn cần nêu, không phải sai số để đo.

## Cách làm

1. `do_sai_so.py vitri`: đặt tay vào 7 điểm đo bằng thước, 3 vòng, so với số chương trình tính ra.
2. `do_sai_so.py tre`: màn hình chớp sáng 20 lần, đo bao lâu webcam thấy; đo thêm thời gian theo dõi tay và vẽ hình.
3. `thong_ke.py`: đọc demo trong `data/raw` và hai kết quả trên, tạo `docs/bao_cao/bang_so_lieu.md`.
4. Chỉ đo. Không sửa chương trình điều khiển trong plan này.

## Phương án khác đã cân nhắc

- Dùng D415 làm chuẩn so sánh: chính xác hơn nhưng chưa có camera.
- Quay video chậm bằng điện thoại để đếm độ trễ: đo được toàn bộ một lần nhưng phải đếm tay. Giữ làm cách kiểm tra chéo.

## File được tạo hoặc sửa

Mỗi file một dòng, đường dẫn đầy đủ. Commit chạm file khác sẽ bị chặn.

- `src/eval/do_sai_so.py`
- `src/eval/thong_ke.py`

## File được xóa

Không có.

## Kết quả đầu ra yêu cầu

| Tiêu chí | Ngưỡng đạt | Cách đo |
|---|---|---|
| Sai số vị trí tay | Có số cho cả 3 trục, 7 điểm × 3 vòng | `do_sai_so.py vitri` |
| Độ trễ | Webcam thấy ít nhất 10/20 lần chớp, có số từng khâu | `do_sai_so.py tre` |
| Bảng thống kê | Đủ 5 mục đề yêu cầu, chỗ chưa có ghi CHƯA ĐO | `thong_ke.py` |
| Độ lặp lại | Sai số xa/gần của 2 lần đo lệch nhau dưới 10 mm | Chạy `vitri` 2 lần |

Đây là plan đo, nên sai số lớn hay nhỏ đều là kết quả hợp lệ. Không có ngưỡng "sai số phải nhỏ".

## Cách test thực tế

- Máy Zenbook UX3402ZA, webcam của máy, Nam thao tác.
- Thước dây hoặc thước 1 m, đo từ ống kính webcam tới lòng bàn tay.
- Chạy `vitri` 2 lần, `tre` 1 lần, rồi `thong_ke.py`.

## Rủi ro và cách quay lại

- Đặt tay không đúng thước: bản thân cách đo có sai số khoảng 5–10 mm, phải ghi vào báo cáo.
- Webcam tự chỉnh sáng làm sai phép đo chớp: tắt bớt đèn, dùng giấy trắng.
- Tổng độ trễ là cộng từng khâu, chỉ là ước tính.
- Quay lại: hai file mới, không ảnh hưởng chương trình đang chạy.
