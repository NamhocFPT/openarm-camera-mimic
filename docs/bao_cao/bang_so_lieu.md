# Bảng số liệu

Tạo tự động lúc 2026-12-28 11:26 bằng `src/eval/thong_ke.py`. Không sửa tay.

## 1. Số lần thử và tỉ lệ thành công

| Cách điều khiển | Số lần thử | Thành công | Tỉ lệ | Khoảng tin cậy 95% |
|---|---|---|---|---|
| Tự điều khiển hoàn toàn | 2 | 2 | 100% | 34–100% |
| Có dùng tự động kẹp | 3 | 3 | 100% | 44–100% |

Mới có 2 lần tự điều khiển, đề bài cần ít nhất 20. Tỉ lệ trên **chưa phải kết quả chính thức**.

Chỉ tính các lần được ghi vào `data/raw`. Lần tập (phím 0) và lần dưới 2 giây không có trong bảng.

## 2. Độ chính xác

**Từ tay người tới số đo** (đo bằng thước, so độ dời với điểm gốc)

CHƯA ĐO. Chạy `python src/eval/do_sai_so.py vitri`.

**Từ lệnh tới robot** (tính từ demo đã ghi)

| Đại lượng | Trung vị |
|---|---|
| Đầu kẹp lệch so với lệnh, lúc đang chạy | 3 mm (5 lần) |
| Như trên, mức 95% | 19 mm (5 lần) |
| Đầu kẹp lệch tâm hộp lúc bắt đầu kẹp (mặt bàn) | 15 mm (5 lần) |
| Hộp lệch tâm đích khi xong (chỉ lần thành công) | 21 mm (5 lần) |

## 3. Độ trễ

| Khâu | Độ trễ | Cách có số này |
|---|---|---|
| Camera và màn hình | CHƯA ĐO | Chớp sáng màn hình |
| Theo dõi tay | CHƯA ĐO | Đo trực tiếp |
| Vẽ hình mô phỏng | CHƯA ĐO | Đo trực tiếp |
| Lọc rung, trái/phải và lên/xuống | 104 ms | Tính từ hệ số lọc, 18 khung/giây |
| Lọc rung, xa/gần | 317 ms | Như trên, lọc mạnh hơn |
| Robot theo lệnh | 40 ms | So lệnh với trạng thái trong demo |

## 4. Lỗi thường gặp

Chưa ghi lần hỏng nào.

## 5. Từng lần thử

| # | File | Kết quả | Tự kẹp | Giây | Kẹp lệch hộp (mm) | Đặt lệch đích (mm) | Lý do hỏng |
|---|---|---|---|---|---|---|---|
| 1 | 20261228_093246_ok | Đạt | Có | 41 | 6 | 29 | - |
| 2 | 20261228_093442_ok | Đạt | Có | 20 | 7 | 18 | - |
| 3 | 20261228_093612_ok | Đạt | Có | 81 | 23 | 21 | - |
| 4 | 20261228_093652_ok | Đạt | Không | 32 | 15 | 23 | - |
| 5 | 20261228_093737_ok | Đạt | Không | 37 | 22 | 6 | - |
