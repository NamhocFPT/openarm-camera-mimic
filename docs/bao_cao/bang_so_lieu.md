# Bảng số liệu

Tạo tự động lúc 2026-12-29 10:07 bằng `src/eval/thong_ke.py`. Không sửa tay.

## 1. Số lần thử và tỉ lệ thành công

| Cách điều khiển | Số lần thử | Thành công | Tỉ lệ | Khoảng tin cậy 95% |
|---|---|---|---|---|
| Tự điều khiển hoàn toàn | 29 | 22 | 76% | 58–88% |
| Có dùng tự động kẹp | 3 | 3 | 100% | 44–100% |

Chỉ tính các lần được ghi vào `data/raw`. Lần tập (phím 0) và lần dưới 2 giây không có trong bảng.

## 2. Độ chính xác

**Từ tay người tới số đo** (đo bằng thước, so độ dời với điểm gốc)

CHƯA ĐO. Chạy `python src/eval/do_sai_so.py vitri`.

**Từ lệnh tới robot** (tính từ demo đã ghi)

| Đại lượng | Trung vị |
|---|---|
| Đầu kẹp lệch so với lệnh, lúc đang chạy | 2 mm (32 lần) |
| Như trên, mức 95% | 9 mm (32 lần) |
| Đầu kẹp lệch tâm hộp lúc bắt đầu kẹp (mặt bàn) | 17 mm (31 lần) |
| Hộp lệch tâm đích khi xong (chỉ lần thành công) | 15 mm (25 lần) |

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

| Lý do hỏng | Số lần | Tỉ lệ trong các lần hỏng |
|---|---|---|
| mất dấu tay | 3 | 43% |
| rơi giữa đường | 2 | 29% |
| kẹp hụt | 1 | 14% |
| khác | 1 | 14% |

## 5. Từng lần thử

| # | File | Kết quả | Tự kẹp | Giây | Kẹp lệch hộp (mm) | Đặt lệch đích (mm) | Lý do hỏng |
|---|---|---|---|---|---|---|---|
| 1 | 20261228_093246_ok | Đạt | Có | 41 | 6 | 29 | - |
| 2 | 20261228_093442_ok | Đạt | Có | 20 | 7 | 18 | - |
| 3 | 20261228_093612_ok | Đạt | Có | 81 | 23 | 21 | - |
| 4 | 20261228_093652_ok | Đạt | Không | 32 | 15 | 23 | - |
| 5 | 20261228_093737_ok | Đạt | Không | 37 | 22 | 6 | - |
| 6 | 20261229_094329_ok | Đạt | Không | 49 | 12 | 3 | - |
| 7 | 20261229_094400_ok | Đạt | Không | 27 | 25 | 15 | - |
| 8 | 20261229_094446_ok | Đạt | Không | 42 | 13 | 17 | - |
| 9 | 20261229_094508_hong | Hỏng | Không | 13 | 30 | - | kẹp hụt |
| 10 | 20261229_094537_ok | Đạt | Không | 25 | 21 | 15 | - |
| 11 | 20261229_094622_hong | Hỏng | Không | 33 | 22 | - | khác |
| 12 | 20261229_094824_ok | Đạt | Không | 29 | 19 | 22 | - |
| 13 | 20261229_094849_ok | Đạt | Không | 18 | 32 | 16 | - |
| 14 | 20261229_094952_ok | Đạt | Không | 59 | 17 | 14 | - |
| 15 | 20261229_095042_ok | Đạt | Không | 46 | 19 | 8 | - |
| 16 | 20261229_095112_ok | Đạt | Không | 25 | 6 | 7 | - |
| 17 | 20261229_095140_ok | Đạt | Không | 26 | 17 | 25 | - |
| 18 | 20261229_095218_ok | Đạt | Không | 31 | 10 | 17 | - |
| 19 | 20261229_095248_ok | Đạt | Không | 23 | 31 | 10 | - |
| 20 | 20261229_095322_hong | Hỏng | Không | 28 | 26 | - | rơi giữa đường |
| 21 | 20261229_095344_ok | Đạt | Không | 19 | 12 | 3 | - |
| 22 | 20261229_095441_ok | Đạt | Không | 54 | 42 | 5 | - |
| 23 | 20261229_100110_ok | Đạt | Không | 64 | 7 | 13 | - |
| 24 | 20261229_100149_ok | Đạt | Không | 34 | 12 | 11 | - |
| 25 | 20261229_100235_hong | Hỏng | Không | 40 | 19 | - | rơi giữa đường |
| 26 | 20261229_100305_ok | Đạt | Không | 28 | 16 | 12 | - |
| 27 | 20261229_100409_hong | Hỏng | Không | 50 | 12 | - | mất dấu tay |
| 28 | 20261229_100450_hong | Hỏng | Không | 34 | 37 | - | mất dấu tay |
| 29 | 20261229_100515_hong | Hỏng | Không | 22 | - | - | mất dấu tay |
| 30 | 20261229_100550_ok | Đạt | Không | 27 | 11 | 17 | - |
| 31 | 20261229_100620_ok | Đạt | Không | 23 | 14 | 8 | - |
| 32 | 20261229_100654_ok | Đạt | Không | 27 | 19 | 16 | - |
