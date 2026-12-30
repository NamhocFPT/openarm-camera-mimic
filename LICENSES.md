# Nguồn và giấy phép của thành phần bên ngoài

Tra ngày 28/12/2026. Giấy phép các gói đọc từ file LICENSE đi kèm đúng phiên bản đã cài.
Repo này không chép mã nguồn hay model của các thành phần dưới đây, chỉ hướng dẫn cài và tải.

| Thành phần | Phiên bản | Giấy phép | Nguồn | Dùng để |
|---|---|---|---|---|
| MuJoCo | 4.2.0 | Apache-2.0 | https://github.com/google-deepmind/mujoco | Mô phỏng vật lý |
| openarm-mujoco | 3.1.0 | Apache-2.0 | https://github.com/enactic/openarm_mujoco | Mô hình robot và cảnh gắp-đặt |
| openarm-control | 0.6.0 | Apache-2.0 | https://github.com/enactic/openarm_control | Đã cài, code hiện chưa dùng |
| openarm-dataset | 0.4.0 | Apache-2.0 | https://github.com/enactic/openarm_dataset | Kiểm tra dữ liệu, chuyển LeRobot |
| MediaPipe | 1.5.0 | Apache-2.0 | https://github.com/google/mediapipe | Theo dõi tay |
| pyrealsense2 | 2.59.2.11152 | Apache-2.0 | https://github.com/realsenseai/librealsense | Đọc camera D415, chưa dùng |
| pupil-apriltags | 1.0.4.post11 | MIT, phần AprilTag gốc BSD-2-Clause | https://github.com/pupil-labs/apriltags | Theo dõi AprilTag, chưa dùng |
| Model `hand_landmarker.task` | float16, latest | Apache-2.0 ([model card](https://storage.googleapis.com/mediapipe-assets/Model%20Card%20Hand%20Tracking%20%28Lite_Full%29%20with%20Fairness%20Oct%202021.pdf)) | https://developers.google.com/edge/mediapipe/solutions/vision/hand_landmarker | Nhận diện 21 điểm tay |
| Model `pose_landmarker_full.task` | float16, latest | Apache-2.0 ([model card](https://storage.googleapis.com/mediapipe-assets/Model%20Card%20BlazePose%20GHUM%203D.pdf)) | https://developers.google.com/edge/mediapipe/solutions/vision/pose_landmarker | So sánh cách theo dõi tay thứ hai |

## Lưu ý

- **Quyền riêng tư của MediaPipe:** theo file NOTICE đi kèm bản 1.5.0, hình ảnh được xử lý trên máy và không gửi cho Google, nhưng MediaPipe Tasks có gửi số liệu về hiệu năng và mức sử dụng cho Google. Cần báo cho người được quay biết.
- **Giới hạn của model tay:** model card ghi bàn tay bị che hoặc đang cầm đồ vật nằm ngoài phạm vi sử dụng dự kiến.
- **Giới hạn của model Pose:** model card ghi chiều sâu không theo mét thật, và không dùng khi không thấy đầu.
- Các gói trên còn kéo theo thư viện phụ (NumPy, pandas, OpenCV, PyYAML...) có giấy phép riêng, chưa liệt kê ở đây.
- Nếu sau này đóng gói hoặc phân phối lại các thành phần này, phải kèm file giấy phép gốc của chúng.

## Giấy phép của chính repo này

CHƯA CHỌN. Cần hỏi mentor hoặc công ty. Khi chưa có file `LICENSE`, người khác xem được code nhưng không mặc nhiên được phép dùng lại.
