# OpenArm Camera Mimic

Dùng webcam theo dõi tay người để điều khiển tay phải OpenArm 2.0 trong mô phỏng MuJoCo, ghi lại demo gắp-đặt và chuyển sang định dạng LeRobot v3.0.

**Chỉ chạy trong mô phỏng. Repo này không có lệnh điều khiển động cơ robot thật.**

## Cách hoạt động

```text
Webcam → MediaPipe (21 điểm tay) → vị trí lòng bàn tay → động học ngược → OpenArm trong MuJoCo
                                                                               ↓
                              LeRobot v3.0 ← OpenArm Dataset ← ghi demo 250 Hz
```

## Yêu cầu

- Ubuntu 24.04, Python 3.12, một webcam. Không cần GPU NVIDIA.
- Máy đã chạy thử: Zenbook UX3402ZA. Máy khác: CHƯA ĐO.

## Cài đặt

```bash
sudo apt install -y git curl python3-venv
git clone https://github.com/NamhocFPT/openarm-camera-mimic.git
cd openarm-camera-mimic
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Tải model nhận diện tay (không kèm trong repo):

```bash
mkdir -p models
curl -L -o models/hand_landmarker.task https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task
```

Kiểm tra:

```bash
python kiem_tra.py
```

Đủ 4 dòng `[OK]` và `Sẵn sàng thu demo.` là cài xong. Mỗi lần mở Terminal mới, chạy lại `source .venv/bin/activate` trong thư mục repo.

## Chạy

| Việc | Lệnh |
|---|---|
| Robot tự gắp, kiểm tra mô phỏng | `python src/sim/auto_pick.py` |
| Xem theo dõi tay | `python src/tracking/hand_webcam.py` |
| Đo theo dõi tay, 4 lượt | `python src/tracking/measure_hand.py` |
| Điều khiển bằng tay, không ghi | `python src/mimic_webcam.py` |
| Điều khiển và ghi demo | `python src/mimic_webcam.py --ghi` |
| Kiểm tra dữ liệu, chuyển LeRobot, phát lại | `python src/recorder/build_dataset.py` |

Bấm chuột vào cửa sổ mô phỏng trước khi dùng phím:

| Phím | Tác dụng |
|---|---|
| `C` | Bắt đầu hoặc dừng theo tay |
| Phím cách, `Enter` hoặc `G` | Đóng hoặc mở kẹp |
| `F` | Bật/tắt điều khiển kẹp bằng nắm tay |
| `A` | Bật/tắt tự động kẹp. Demo có dùng được đánh dấu riêng |
| `R` | Làm lại. Khi đang ghi, máy hỏi lý do hỏng |
| `Q` | Thoát |

**Một lần được tính thành công khi** hộp được nhấc ít nhất 5 cm, nằm cách tâm đích dưới 5 cm, kẹp đã nhả và hộp nằm yên 2 giây.

## Dữ liệu

- `data/raw/`: demo thô, gồm trạng thái và lệnh ở 250 Hz, kết quả và lý do hỏng.
- `data/ghi_chu.csv`: danh sách demo, có dùng tự động kẹp không, phát lại đúng không.
- `data/`, `models/` và video không được đưa lên Git. Chỉ quay người khi họ đồng ý, không đăng công khai.

## Kết quả đo

Theo dõi tay bằng MediaPipe, webcam, chạy CPU, mỗi lượt 20 giây, đo 1 lần. Nguồn: [`experiments/nhat_ky.md`](experiments/nhat_ky.md).

| Mục | Kết quả |
|---|---|
| Tốc độ | 30 khung/giây, 11 ms mỗi khung |
| Thấy tay | 97–100% số khung |
| Kẹp đóng nhầm khi ngón bị che | 10 lần chưa lọc, 3 lần sau khi lọc |
| Tỉ lệ gắp-đặt thành công (ít nhất 20 lần) | CHƯA ĐO |
| Độ trễ từ tay tới robot | CHƯA ĐO |

## Giới hạn đã biết

- Webcam không đo chiều sâu. Khoảng cách tới camera chỉ ước lượng từ kích thước bàn tay.
- Đóng/mở kẹp bằng ngón tay chưa đủ tin khi ngón bị che, nên mặc định dùng phím cách.
- Chỉ điều khiển vị trí tay phải. Hướng kẹp cố định, chúc xuống 20 độ.
- Camera chiều sâu D415 và AprilTag: chưa thử.

## Cấu trúc

```text
src/mimic_webcam.py   điều khiển robot bằng tay
src/tracking/         theo dõi tay và lọc tín hiệu kẹp
src/sim/              cảnh mô phỏng, động học ngược, robot tự gắp
src/recorder/         ghi demo, đóng gói, kiểm tra, phát lại
experiments/          kết quả đo gốc
docs/                 quy trình, plan, kết quả test, nhật ký ngày
```

## Đóng góp

Mọi thay đổi code cần plan đã được duyệt. Sau khi cài, chạy một lần `python scripts/quy_trinh.py caidat <tên>` rồi đọc [`docs/quy_trinh.md`](docs/quy_trinh.md). AI agent phải theo [`AGENTS.md`](AGENTS.md).

Nguồn và giấy phép của thư viện, model: [`LICENSES.md`](LICENSES.md).
