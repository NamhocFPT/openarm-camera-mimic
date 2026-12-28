import time
import cv2
import mediapipe as mp
import numpy as np

CLOSE, OPEN = 0.35, 0.55   # đóng khi dưới 0.35, mở khi trên 0.55
vision = mp.tasks.vision
options = vision.HandLandmarkerOptions(
    base_options=mp.tasks.BaseOptions(model_asset_path="models/hand_landmarker.task"),
    running_mode=vision.RunningMode.VIDEO, num_hands=1)

camera = cv2.VideoCapture(0)
if not camera.isOpened():
    raise SystemExit("Không mở được webcam")

closed, seen, total, times = False, 0, 0, []
start = time.monotonic()
last_ms = -1
with vision.HandLandmarker.create_from_options(options) as tracker:
    while True:
        ok, frame = camera.read()
        if not ok:
            break
        frame = cv2.flip(frame, 1)
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        last_ms = max(last_ms + 1, int((time.monotonic() - start) * 1000))
        t0 = time.perf_counter()
        result = tracker.detect_for_video(
            mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb), last_ms)
        times.append((time.perf_counter() - t0) * 1000)
        total += 1
        text = "KHONG THAY TAY"
        if result.hand_landmarks:
            seen += 1
            h, w = frame.shape[:2]
            for p in result.hand_landmarks[0]:
                cv2.circle(frame, (int(p.x * w), int(p.y * h)), 4, (0, 255, 0), -1)
            q = np.array([[p.x, p.y, p.z] for p in result.hand_world_landmarks[0]])
            # khoảng cách ngón cái - ngón trỏ, chia cho cỡ bàn tay
            ratio = np.linalg.norm(q[4] - q[8]) / np.linalg.norm(q[0] - q[9])
            closed = ratio < (OPEN if closed else CLOSE)
            text = f"{'DONG' if closed else 'MO'}  ti le {ratio:.2f}"
        cv2.putText(frame, text, (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
        cv2.imshow("Theo doi tay - bam q de thoat", frame)
        if cv2.waitKey(1) & 0xFF == ord("q") or time.monotonic() - start > 30:
            break

camera.release()
cv2.destroyAllWindows()
if total:
    print(f"{total} khung, {total / (time.monotonic() - start):.0f} khung/giây")
    print(f"MediaPipe: trung vị {np.median(times):.0f} ms mỗi khung")
    print(f"Thấy tay: {100 * seen / total:.0f}% số khung")
