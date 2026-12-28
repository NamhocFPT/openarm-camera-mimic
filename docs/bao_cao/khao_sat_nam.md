# Khảo sát: ba hướng để robot học từ người qua camera

28/12/2026 · Nguyễn Hoài Nam · Bản nháp có AI hỗ trợ tóm tắt, số liệu cần đối chiếu lại với paper gốc

**Chọn hướng A cho 4 tuần này**, vì không cần train và cho ra demo ngay. Hướng B là dự phòng khi A không đủ chính xác. Hướng C chỉ nêu trong phần đề xuất.

```mermaid
flowchart TD
    V["Người làm mẫu trước camera"] --> A["A. Chép chuyển động tay<br/>ngay lúc đó"]
    V --> B["B. Hiểu vật cần tới đâu<br/>rồi tự tìm đường"]
    A --> D["Demo gắp-đặt"]
    B --> D
    D --> P["Train chính sách<br/>ACT, robomimic"]
    P --> C["C. Cải thiện dần<br/>qua thử và sửa"]
    C --> P
    classDef chon fill:#cce3fd,stroke:#257de0,color:#191919
    class A,D chon
```

Ô xanh: phần nhóm làm trong 4 tuần.

## 1. Hướng A: chép chuyển động

| Paper | Đầu vào | Cách đổi sang robot | Kết quả chính | Rút ra cho đề tài |
|---|---|---|---|---|
| [H2O](https://arxiv.org/abs/2403.04436) | Webcam 1080p | Ước lượng dáng 3D, chính sách RL bám 8 điểm | 72,5% trong mô phỏng | Webcam dùng được, nhưng độ trễ và sai số dáng làm giảm độ chính xác |
| [OmniH2O](https://arxiv.org/abs/2406.08858) | Kính VR (đầu, hai tay), hoặc camera RGB | Chính sách RL; IK cho bàn tay | 94,1% trong mô phỏng; sai số 47,9 mm trên robot thật | Sai số của cả hệ thống vẫn ở mức vài cm |
| [HumanPlus](https://arxiv.org/abs/2406.10454) | Một camera RGB | Ước lượng thân và bàn tay rồi đổi góc khớp | 60–100% với tối đa 40 demo | Ước lượng dáng kém khi bị che, đúng lỗi nhóm gặp |
| [Open-TeleVision](https://arxiv.org/abs/2407.01512) | Kính VR | IK vòng kín, có làm mượt, 60 Hz | Gắp lon 92%, đặt 88% (H1) | Cùng cách IK với nhóm; vòng điều khiển nhanh hơn 17 khung/giây hiện tại |

H2O, OmniH2O và HumanPlus cần train bằng RL vì điều khiển robot hình người đứng thăng bằng. OpenArm gắn cố định trên trụ nên chỉ cần IK.

## 2. Hướng B: chép kết quả thao tác

| Paper | Đầu vào | Cách làm | Kết quả chính | Rút ra cho đề tài |
|---|---|---|---|---|
| [OKAMI](https://arxiv.org/abs/2410.11792) | Một video RGB-D | Nhận diện vật, dời quỹ đạo tay theo vị trí vật mới | Trung bình 71,7% trên 6 việc | Có thể gắp khi vật đổi chỗ mà không cần người điều khiển lại |
| [DITTO](https://arxiv.org/abs/2403.15203) | Một video RGB-D | Theo dõi đường đi của vật rồi áp sang cảnh mới | Đổi quỹ đạo đúng 79% trong hơn 150 lần | Gần nhất với phương án B; hay hỏng khi vật xoay nhiều |
| [Human2Sim2Robot](https://arxiv.org/abs/2504.12609) | Một video RGB-D và mô hình 3D của vật | RL trong mô phỏng, thưởng theo đường đi của vật | Hơn phát lại thường khoảng 67% | Cần GPU A100 chạy 5–24 giờ, ngoài khả năng máy hiện có |
| [ARMimic](https://arxiv.org/abs/2509.22914) | Kính XR và camera RGB-D | IK trên robot ảo, báo tư thế không với tới | Thu nhanh gấp khoảng 2 lần; thành công 70% | Nên báo ngay khi tay ra ngoài tầm với, nhóm đã có |
| [MimicGen](https://arxiv.org/abs/2310.17596) | Khoảng 200 demo gốc | Cắt demo theo vật, ghép vào cảnh mới | Tạo hơn 50.000 demo, 18 việc | Có thể nhân 20 demo lên nhiều lần trong mô phỏng |

OKAMI, DITTO và Human2Sim2Robot đều cần ảnh độ sâu. Muốn làm hướng B phải có D415.

## 3. Hướng C: cải thiện dần

| Paper | Ý chính | Rút ra cho đề tài |
|---|---|---|
| [DAgger](https://arxiv.org/abs/1011.0686) | Chỉ học từ demo thì lỗi nhỏ cộng dồn. Cho robot chạy, người sửa ở chỗ robot gặp, rồi train lại | Mimic có thể dùng để người sửa trực tiếp sau này |
| [RLPD](https://arxiv.org/abs/2302.02948) | Học tăng cường, mỗi lượt trộn 50% dữ liệu cũ và 50% dữ liệu mới | 20 demo có thể làm dữ liệu khởi đầu, không bị bỏ phí |

## 4. Một demo cần ghi gì

| Paper | Cách ghi và bài học | Nhóm áp dụng |
|---|---|---|
| [ACT / ALOHA](https://arxiv.org/abs/2304.13705) | Ghi góc khớp robot, 4 camera, 50 Hz. Lệnh là khớp của tay leader, không phải tay robot. 50 demo cho phần lớn các việc | Ghi riêng trạng thái và lệnh, ở 250 Hz |
| [robomimic](https://arxiv.org/abs/2108.03298) | Demo của người ít kinh nghiệm làm kết quả kém đi. Việc đơn giản cần ít dữ liệu hơn. Camera ở cổ tay có ích | Đánh dấu demo có hỗ trợ tự kẹp, lưu lý do hỏng |

## 5. Các cách theo dõi tay

| Cách | Ưu điểm | Nhược điểm | Tình trạng |
|---|---|---|---|
| MediaPipe, webcam | Chạy CPU, 30 khung/giây | Chiều sâu chỉ ước lượng, sai khi ngón bị che | Đã đo |
| MediaPipe và D415 | Có chiều sâu thật | Vẫn sai khi ngón bị che | Chưa có camera |
| AprilTag gắn trên tay | Cho cả vị trí và hướng | Phải đeo thẻ, không thấy ngón | Chưa thử |
| Kính VR | Ổn định, có hướng cổ tay | Nhóm không có | Không làm |

## 6. Vì sao chọn A, và khi nào chuyển sang B

- **Chọn A:** không cần train, chạy được trên máy không có GPU, và chính là thứ đề bài cần: người điều khiển, robot làm theo, ghi lại thành demo.
- **Rủi ro chính:** sai số camera đi thẳng vào robot, và ngón bị che khi gắp.
- **Chuyển sang B khi:** đã thử ít nhất 20 lần mà thành công dưới 30%, và nguyên nhân chính là sai số theo dõi tay.

## 7. Còn phải đọc kỹ

- [ ] DITTO: phần chuyển quỹ đạo vật, để ước lượng công sức nếu phải đổi sang B
- [ ] Open-TeleVision: phần IK và làm mượt, để giảm trễ
- [ ] ACT / ALOHA: phần cách ghi lệnh
- [ ] Đối chiếu số liệu trong các bảng trên với paper gốc
