# Báo cáo tìm hiểu đề tài: thu data cho OpenArm bằng mimic qua camera

28/12/2026 · Nguyễn Hoài Nam

**Từ 24/12 đến nay: đã hiểu bài toán, chọn hướng A (robot làm theo tay người trực tiếp), dựng xong bản chạy thử bằng webcam và thu được 5 demo gắp-đặt trong mô phỏng, phát lại đúng 4/5.** Chưa làm: chạy camera D415, đo sai số và so sánh cách theo dõi tay thứ hai.

```mermaid
flowchart LR
    A["1. Webcam"] --> B["2. MediaPipe<br/>21 khớp tay"] --> C["3. Lọc rung"] --> D["4. IK<br/>7 góc khớp"]
    D --> E["5. MuJoCo<br/>gắp-đặt hộp"] --> F["6. Bộ ghi"] --> G["7. OpenArm Dataset<br/>5 demo thử đạt"] --> H["8. LeRobot<br/>và phát lại 4/5"]
    A2["Camera D415"] -.-> B
    B2["Cách theo dõi tay thứ hai"] -.-> C
    classDef xong fill:#cce3fd,stroke:#257de0,color:#191919
    classDef thieu fill:#ffffff,stroke:#666666,stroke-dasharray:5 4,color:#191919
    class A,B,C,D,E,F,G,H xong
    class A2,B2 thieu
```

Ô xanh nét liền: đã chạy. Ô trắng nét đứt: đang làm hoặc còn thiếu.

## 1. Kiến thức đã tìm hiểu

| Chủ đề | Nắm được gì |
| --- | --- |
| Ba hướng học từ người | A chép chuyển động tay ngay lúc đó. B hiểu vật cần tới đâu rồi tự tìm đường. C tốt dần qua nhiều lần thử. Chọn A trước vì không cần train; B là phương án thay thế |
| Theo dõi tay | MediaPipe tìm 21 khớp tay từ ảnh màu, chạy được trên CPU. Dễ sai khi ngón bị che hoặc chĩa về camera |
| Độ sâu | Webcam chỉ đoán được chiều gần/xa theo cỡ bàn tay. D415 đo trực tiếp nên cần cho phần đo chính thức |
| Đổi sang robot | Lấy độ dịch của bàn tay làm đích cho kẹp, rồi dùng động học nghịch (IK) tính 7 góc khớp. Lọc mạnh thì bớt rung nhưng robot theo trễ hơn |
| Định dạng dữ liệu | OpenArm Dataset là bản để nộp, LeRobot là bản để train. Qua công cụ kiểm tra chưa đủ, còn phải phát lại đúng |

Paper gần đề tài nhất là [hand-shadowing với RealSense](https://arxiv.org/pdf/2603.11383): gắp được 130/150 lần trong lab nhưng chỉ 7/75 ở cửa hàng, vì tay bị che. Khảo sát ba hướng: [khao_sat_nam.md](khao_sat_nam.md).

## 2. Việc đã làm và kết quả

| Ngày | Việc | Kết quả |
| --- | --- | --- |
| 24/12 | Đọc đề, lập kế hoạch, cài môi trường trên Ubuntu | Mở được OpenArm và cảnh gắp-đặt trong MuJoCo |
| 25/12 | Đo MediaPipe bằng webcam, 4 lượt × 20 giây | 30 khung/giây, thấy tay 97–100% |
| 25/12 | Thử đóng/mở kẹp bằng cách chụm ngón | Chưa đủ tin: khi ngón bị che, đóng nhầm 10 lần, lọc xong còn 3. Chuyển sang dùng phím |
| 25/12 | Cho robot tự gắp-đặt theo kịch bản | Chạy được, xác nhận cảnh và IK hoạt động |
| 28/12 | Điều khiển robot bằng tay qua webcam | Tự điều khiển hoàn toàn: 2/2 thành công. Có hỗ trợ tự kẹp: 3/3. Tốc độ 17 khung/giây, hộp và đích đổi chỗ mỗi lần |
| 28/12 | Ghi, chuyển định dạng và phát lại 5 demo | Qua công cụ kiểm tra của OpenArm, chuyển được sang LeRobot v3.0, phát lại đúng 4/5 |

![Số lần kẹp đóng khi điều khiển bằng chụm ngón](hinh/dong_kep.png)

![Thời gian và kết quả phát lại của từng demo](hinh/phat_lai.png)

| Demo | Hỗ trợ tự kẹp | Kẹp lệch tâm hộp | Hộp lệch tâm đích | Phát lại |
| --- | --- | --- | --- | --- |
| 1 | Có | 6 mm | 29 mm | Đúng |
| 2 | Có | 7 mm | 18 mm | Đúng |
| 3 | Có | 23 mm | 21 mm | **Hỏng** |
| 4 | Không | 15 mm | 23 mm | Đúng |
| 5 | Không | 22 mm | 6 mm | Đúng |

Demo 3 dài nhất và kẹp lệch nhất, nhưng 5 lần chưa đủ để kết luận nguyên nhân. Đây là kết quả chạy thử, chưa phải tỉ lệ chính thức.

**Độ trễ:** robot chậm hơn lệnh khoảng 40 ms. Lọc rung làm chậm khoảng 104 ms ở chiều trái/phải, lên/xuống và 317 ms ở chiều xa/gần (tính từ hệ số lọc). Độ trễ của camera và sai số vị trí tay: CHƯA ĐO. Bảng đầy đủ: [bang_so_lieu.md](bang_so_lieu.md).

## 3. Vướng mắc và việc tiếp theo

**Vướng mắc:** chưa có D415; chiều xa/gần chỉ ước lượng từ cỡ bàn tay và bị trễ nhiều nhất; hệ thống còn chậm (17 khung/giây); chưa nhận đóng/mở kẹp bằng tay đủ tin cậy.

**Việc tiếp theo:**

- [ ] Tìm nguyên nhân demo 3 phát lại hỏng
- [ ] Đọc kỹ bài hand-shadowing, OKAMI và DITTO
- [ ] Đo sai số vị trí tay bằng thước và độ trễ bằng webcam; đo lại khi có D415
- [ ] Thử AprilTag làm cách theo dõi tay thứ hai để so sánh

**Cần mentor cho ý kiến:** khi nào nhận được D415, và AprilTag có được tính là cách theo dõi tay thứ hai không?
