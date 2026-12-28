# NAM-001: Thêm README và LICENSES

Ngày: 2026-12-28 · Người đề xuất: NamhocFPT

## Vấn đề và lý do

- Repo chưa có `README.md`. Mentor yêu cầu repo Git chung có README chạy lại được.
- Repo chưa có `LICENSES.md`. Mentor yêu cầu ghi rõ nguồn và giấy phép của code, model bên ngoài.
- Repo đang Public nên thiếu nguồn và giấy phép càng cần bổ sung sớm.
- Model `hand_landmarker.task` không nằm trong repo (`models/` bị bỏ qua). Người khác tải repo về sẽ không chạy được nếu không có hướng dẫn tải.

## Cách làm

1. Tra giấy phép và link nguồn của 7 gói trong `requirements.txt` và model `hand_landmarker.task` tại trang gốc.
2. Viết `LICENSES.md`: một bảng gồm tên, phiên bản, giấy phép, link nguồn, dùng để làm gì.
3. Viết `README.md`, gồm: mục tiêu, máy đã chạy thử, cài đặt, tải model, cách chạy từng bước, phím điều khiển, cấu trúc thư mục, giới hạn đã biết, quy trình làm việc.
4. Tải repo vào thư mục mới, làm đúng theo README từ đầu.

## Phương án khác đã cân nhắc

- Đưa thẳng model vào repo để khỏi phải tải. Không chọn vì làm repo nặng và phải xét thêm điều kiện phân phối lại model.
- Để tới tuần 4 mới viết. Không chọn vì repo đang công khai và thành viên khác cần chạy được để so sánh.

## File được tạo hoặc sửa

Mỗi file một dòng, đường dẫn đầy đủ. Commit chạm file khác sẽ bị chặn.

- `README.md`
- `LICENSES.md`

## File được xóa

Không có.

## Kết quả đầu ra yêu cầu

| Tiêu chí | Ngưỡng đạt | Cách đo |
|---|---|---|
| Cài lại từ đầu theo README | 1/1 lần, không cần bước nào ngoài README | Tải repo vào thư mục mới, chạy từng lệnh |
| Kiểm tra gói | `kiem_tra.py` không có dòng `[LỖI]` | Dán đầu ra gốc |
| Đủ nguồn và giấy phép | 8/8 mục (7 gói, 1 model) có giấy phép và link mở được | Đếm trong bảng, bấm từng link |
| Số liệu trong README | 100% có nguồn trong `experiments/` hoặc ghi "CHƯA ĐO" | Đối chiếu từng số |

## Cách test thực tế

- Máy: Zenbook UX3402ZA, Ubuntu 24.04, webcam của máy.
- Người thao tác: Nam. Số lần: 1.
- Lệnh: `git clone` vào `~/thu-readme`, làm theo README, chạy `python kiem_tra.py`, rồi mở `python src/mimic_webcam.py` xem cửa sổ có hiện không.

## Rủi ro và cách quay lại

- Không tra được giấy phép của một mục: ghi "CHƯA XÁC ĐỊNH" và hỏi mentor, không đoán.
- Cài lại bị lỗi do `requirements.txt` thiếu gói: dừng, ghi lỗi vào kết quả, đề xuất plan riêng để sửa.
- Quay lại: hai file đều mới, không ảnh hưởng code. Muốn bỏ thì dùng `git revert`.
