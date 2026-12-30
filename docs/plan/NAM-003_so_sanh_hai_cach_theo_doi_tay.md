# NAM-003: So sánh hai cách theo dõi tay

Ngày: 2026-12-29 · Người đề xuất: NamhocFPT

## Vấn đề và lý do

- Mentor yêu cầu so sánh ít nhất 2 cách theo dõi tay. Hiện mới có MediaPipe Hands.
- Trong 29 lần tự điều khiển có 7 lần hỏng, 3 lần do mất dấu tay. Cần biết cách khác có ít mất dấu hơn không.
- Cách hiện tại không biết khuỷu tay người. MediaPipe Pose có vai, khuỷu và cổ tay.

## Cách làm

1. Viết `so_sanh.py`: đưa cùng một khung hình webcam cho cả hai mô hình, để so công bằng.
2. Làm 4 động tác, mỗi động tác 20 giây: giữ yên, đưa tay trái/phải và lên/xuống, đưa tay tới/lui, xoay tay và che ngón.
3. Tính số cho từng cách và ghi vào `experiments/`. Chỉ lưu số, không lưu ảnh.
4. Tra giấy phép của mô hình Pose tại trang gốc, thêm vào `LICENSES.md`.
5. Chỉ đo và so sánh. Không sửa chương trình điều khiển trong plan này.

## Phương án khác đã cân nhắc

- AprilTag gắn trên tay: có thể đo xa/gần tốt hơn, nhưng phải in và đeo thẻ. Để sau.
- Camera D415: đo được chiều sâu thật, nhưng chưa có camera.
- WiLoR: mô hình nặng, máy hiện tại không có GPU.

## File được tạo hoặc sửa

Mỗi file một dòng, đường dẫn đầy đủ. Commit chạm file khác sẽ bị chặn.

- `src/tracking/so_sanh.py`
- `LICENSES.md`

## File được xóa

Không có.

## Kết quả đầu ra yêu cầu

| Tiêu chí | Ngưỡng đạt | Cách đo |
|---|---|---|
| Đủ số liệu | 2 cách × 4 động tác × 2 lần đo | Bảng do chương trình tạo |
| Có đủ 4 chỉ số | Thời gian xử lý, tỉ lệ thấy tay, độ rung khi giữ yên, tỉ lệ mất dấu khi che | Bảng do chương trình tạo |
| So công bằng | Hai cách nhận cùng khung hình | Đọc code và số khung trong bảng |
| Có kết luận | Nêu rõ cách nào hợp hơn cho gắp-đặt và vì sao | Đọc file kết quả |

Pose kém hơn Hands cũng là kết quả hợp lệ. Mục đích là so sánh, không phải chứng minh Pose tốt hơn.

## Cách test thực tế

- Máy Zenbook UX3402ZA, webcam của máy, Nam thao tác, không cần dụng cụ.
- Ngồi sao cho webcam thấy vai, khuỷu và bàn tay phải.
- Chạy 2 lần, mỗi lần khoảng 2 phút.

## Rủi ro và cách quay lại

- Ngồi gần, webcam không thấy đủ vai và khuỷu: lùi ghế, ghi rõ khoảng cách ngồi.
- Chạy hai mô hình cùng lúc làm khung hình chậm: đo thời gian riêng từng mô hình, không so tốc độ khung hình chung.
- Pose không cho biết đóng/mở ngón nên không thay được phần điều khiển kẹp. Hiện kẹp dùng phím, nên không ảnh hưởng.
- Quay lại: một file mới, không ảnh hưởng chương trình đang chạy.
