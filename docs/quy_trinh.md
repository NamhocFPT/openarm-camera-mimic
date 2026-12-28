# Quy trình làm việc với AI agent

```text
Ý tưởng (người) → Plan (agent) → DUYỆT (người) → Làm + ghi log (agent)
      ↑                                                   ↓
Nhật ký ngày ← NGHIỆM THU (người) ← Kết quả test thật (agent + người)
```

Hai cổng **DUYỆT** và **NGHIỆM THU** chỉ con người mở được.

## Cài một lần trên mỗi máy

    python scripts/quy_trinh.py caidat nam

## Con người làm gì

1. Nói ý tưởng với agent: "Đọc AGENTS.md, viết plan cho ý tưởng ...".
2. Đọc file trong `docs/plan/`. Sửa hoặc yêu cầu sửa tới khi ưng.
3. Duyệt trong Terminal của mình: `python scripts/quy_trinh.py duyet NAM-001`, hoặc `tuchoi`.
4. Cùng agent test thật. Đọc file trong `docs/ket_qua/`, đối chiếu đầu ra gốc.
5. Nghiệm thu: `python scripts/quy_trinh.py nghiemthu NAM-001`.
6. Cuối ngày bảo agent: "Tổng hợp nhật ký hôm nay". Đọc, ghi tên vào mục "Người xác nhận", commit và push.

## Thư mục

| Nơi | Chứa gì | Ai ghi |
|---|---|---|
| `docs/plan/` | Plan từng ý tưởng | Agent viết, người duyệt |
| `docs/ket_qua/` | Kết quả test của từng plan | Agent điền từ đầu ra thật |
| `docs/so_ghi/` | Sổ phê duyệt và log công việc | Chỉ script ghi |
| `docs/nhat_ky/` | Nhật ký mỗi ngày | Script tổng hợp, người xác nhận |
| `docs/mau/` | Mẫu tài liệu | Chỉ đổi khi có plan |

## Cái gì được chặn tự động

- Sửa plan sau khi duyệt: plan mất hiệu lực, phải duyệt lại.
- Commit đổi code mà không có plan đã duyệt, hoặc chạm file ngoài plan: bị từ chối.
- Commit xóa file không có trong plan: bị từ chối.
- Agent chạy lệnh duyệt: bị từ chối, vì lệnh cần người gõ trong Terminal.

Giới hạn: các chốt này chặn việc làm nhầm, không chống được người hoặc agent cố tình lách. Con người vẫn phải đọc `git diff` trước khi push.
