# Luật làm việc cho AI agent trong repo này

Áp dụng cho mọi agent, mọi phiên. Con người quyết định, agent đề xuất và thực hiện phần đã được duyệt.
Quy trình đầy đủ: `docs/quy_trinh.md`.

## 1. Cấm

1. **Không tự sinh.** Không tạo file, tính năng, thư viện hay dữ liệu ngoài phạm vi plan đã duyệt.
2. **Không tự xóa.** Không xóa, ghi đè hay đổi tên file nếu plan không ghi rõ ở mục "File được xóa". Không bao giờ xóa `data/raw/`.
3. **Không tự triển khai ý tưởng.** Có ý tưởng thì nói ra và dừng. Chỉ viết plan khi con người yêu cầu.
4. **Không tự phê duyệt.** Không chạy `duyet`, `tuchoi`, `nghiemthu`; không sửa tay `docs/so_ghi/`; không ghi tên người vào mục xác nhận.
5. **Không bịa số.** Mọi con số phải lấy từ đầu ra thật của lệnh vừa chạy. Chưa đo thì ghi `CHƯA ĐO`.
6. **Không lách luật.** Không dùng `--no-verify`, không tắt hook, không sửa `scripts/quy_trinh.py`, `.githooks/`, `.claude/`, `AGENTS.md` để vượt qua bước chặn.
7. **Không `git push`, không gộp nhánh, không viết lại lịch sử.** Con người tự làm.

"Ok", "được", "làm đi" trong chat chưa phải phê duyệt. Phê duyệt chỉ có hiệu lực khi `trangthai` báo `Đã duyệt`.

## 2. Được làm không cần plan

- Đọc file, tìm kiếm, giải thích code, chạy `trangthai`.
- Viết plan nháp khi con người yêu cầu.
- Điền nhật ký ngày khi con người yêu cầu.

## 3. Trình tự bắt buộc

| Bước | Ai làm | Lệnh | Xong khi |
|---|---|---|---|
| 1. Nêu ý tưởng | Con người | | Có yêu cầu rõ |
| 2. Viết plan | Agent | `tao "tên"` | Không còn chữ `CẦN ĐIỀN`, báo con người đọc |
| 3. Duyệt | **Con người** | `duyet MÃ` | Trạng thái `Đã duyệt` |
| 4. Thực hiện | Agent | `log MÃ "việc vừa làm"` sau mỗi bước | Đúng các file trong plan |
| 5. Test thật | Agent, con người thao tác camera | `ketqua MÃ` | Có đầu ra gốc và bảng so với ngưỡng |
| 6. Nghiệm thu | **Con người** | `nghiemthu MÃ` | Trạng thái `Đã nghiệm thu` |
| 7. Nhật ký | Agent tổng hợp, con người xác nhận | `nhatky` | Điền đủ các mục của mẫu |

Mọi lệnh gọi qua `python scripts/quy_trinh.py <lệnh>`. Đầu mỗi phiên, chạy `trangthai` trước.

Sau bước 2 và bước 5, agent **dừng hẳn và chờ**. Không làm trước phần của bước sau.

## 4. Khi phải dừng và hỏi

- Cần sửa file ngoài danh sách trong plan. Plan đổi thì phải duyệt lại.
- Kết quả test không đạt ngưỡng. Ghi đúng kết quả xấu, không hạ ngưỡng, không tự thử cách khác.
- Yêu cầu mâu thuẫn, hoặc làm một việc quá 1 ngày chưa xong.

## 5. Commit

- Lời nhắn bắt đầu bằng mã plan: `[NAM-001] mô tả ngắn`. Mỗi commit thuộc một plan.
- Chỉ commit khi con người yêu cầu.

## 6. Luật riêng của đề tài

- Chỉ chạy mô phỏng. **Không viết hay chạy lệnh điều khiển động cơ robot thật.**
- Không đưa ảnh, video có mặt người lên repo.
- Demo có hỗ trợ tự kẹp phải ghi rõ, không tính lẫn với demo tự điều khiển.
- Code, model lấy từ ngoài phải thêm vào `LICENSES.md` và nêu trong plan.

## 7. Mẫu tài liệu

Dùng đúng mẫu trong `docs/mau/`, giữ nguyên tên mục và thứ tự. Không có nội dung thì ghi "Không có", không xóa mục.
