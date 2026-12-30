# NAM-001: Thêm README và LICENSES (kết quả)

Ngày test: 2026-12-29 · Người test: NamhocFPT

## Điều kiện test

Zenbook UX3402ZA, Ubuntu 24.04, webcam của máy. Repo tải mới từ GitHub vào `~/thu-readme`, README ở commit d8dfcb4.

## Lệnh đã chạy và đầu ra gốc

Làm theo mục "Cài đặt" của README, rồi chạy `python kiem_tra.py`:

    [OK]  Robot và hình mô phỏng
    [OK]  Webcam
    [OK]  Công cụ dataset

    Sẵn sàng thu demo.

Dòng `[OK]  Đủ file` không nằm trong phần chép lại. Chương trình chỉ in "Sẵn sàng thu demo." khi cả 4 mục đều đạt.
Sau đó chạy `python src/mimic_webcam.py` trong `~/thu-readme`: cửa sổ mở được.

## So với yêu cầu trong plan

| Tiêu chí | Ngưỡng đạt | Đo được | Số lần thử | Đạt? |
|---|---|---|---|---|
| Cài lại từ đầu theo README | 1/1 lần | 1/1 | 1 | Đạt |
| Kiểm tra gói | Không có dòng `[LỖI]` | 4/4 mục đạt | 1 | Đạt |
| Đủ nguồn và giấy phép | 8/8 mục, link mở được | 8/8 | 1 | Đạt |
| Số liệu trong README | 100% có nguồn hoặc ghi CHƯA ĐO | 100% | 1 | Đạt |

## Kết quả xấu và lỗi gặp phải

Có cảnh báo "Attaching a spec with an empty prefix" của MuJoCo, không ảnh hưởng kết quả.
Mới thử trên một máy, chưa thử trên máy của người khác.

## Kết luận và đề xuất

Đạt. README còn ghi tỉ lệ thành công là "CHƯA ĐO" trong khi đã có số 22/29. Đề xuất cập nhật bằng plan riêng.
