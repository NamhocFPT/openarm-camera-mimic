"""Đo theo dõi tay: 4 lượt liên tiếp trong một lần chạy, tự ghi nhật ký."""
import datetime
import pathlib
import time
import cv2
import mediapipe as mp
import numpy as np
from gripper import GripperFilter

SECONDS = 20
ROUNDS = [("Xoe tay, giu yen", "0"),
          ("Chum roi mo ngon 10 lan", "10"),
          ("Gia gap hop roi dat, 3 lan", "3"),
          ("Van xoe tay: che ngon, xoay, chia ngon", "0")]
vision = mp.tasks.vision
options = vision.HandLandmarkerOptions(
    base_options=mp.tasks.BaseOptions(model_asset_path="models/hand_landmarker.task"),
    running_mode=vision.RunningMode.VIDEO, num_hands=1)
camera = cv2.VideoCapture(0)
if not camera.isOpened():
    raise SystemExit("Không mở được webcam")
begin, last_ms = time.monotonic(), -1


def step(tracker):
    """Đọc một khung. Trả về ảnh, tỉ lệ chụm (None nếu mất tay), điểm, tay chạm mép, ms."""
    global last_ms
    ok, frame = camera.read()
    if not ok:
        raise SystemExit("Webcam ngừng gửi hình")
    frame = cv2.flip(frame, 1)
    image = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
    last_ms = max(last_ms + 1, int((time.monotonic() - begin) * 1000))
    t0 = time.perf_counter()
    result = tracker.detect_for_video(image, last_ms)
    ms = (time.perf_counter() - t0) * 1000
    if not result.hand_landmarks:
        return frame, None, 0.0, False, ms
    h, w = frame.shape[:2]
    points = result.hand_landmarks[0]
    for p in points:
        cv2.circle(frame, (int(p.x * w), int(p.y * h)), 4, (0, 255, 0), -1)
    edge = any(not (0.02 < p.x < 0.98 and 0.02 < p.y < 0.98) for p in points)
    q = np.array([[p.x, p.y, p.z] for p in result.hand_world_landmarks[0]])
    ratio = np.linalg.norm(q[4] - q[8]) / np.linalg.norm(q[0] - q[9])
    return frame, ratio, result.handedness[0][0].score, edge, ms


def show(frame, lines, seen):
    h, w = frame.shape[:2]
    cv2.rectangle(frame, (0, 0), (w - 1, h - 1), (0, 200, 0) if seen else (0, 0, 255), 12)
    for i, line in enumerate(lines):
        cv2.putText(frame, line, (24, 45 + 35 * i), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
    cv2.imshow("Do theo doi tay", frame)
    key = cv2.waitKey(1) & 0xFF
    if key == ord("q"):
        raise KeyboardInterrupt
    return key


def wait_ready(tracker, title):
    """Bắt đầu khi thấy tay liền 2 giây, hoặc khi bấm phím cách."""
    since = None
    while True:
        frame, ratio, *_ = step(tracker)
        since = None if ratio is None else since or time.monotonic()
        if show(frame, [title, "Dua tay vao khung de bat dau"], ratio is not None) == ord(" "):
            return
        if since and time.monotonic() - since > 2:
            return


def measure(tracker, title):
    raw, raw_count, grip, grip_count, was = False, 0, GripperFilter(), 0, False
    seen, edges, times = 0, 0, []
    start = time.monotonic()
    while (left := SECONDS - (time.monotonic() - start)) > 0:
        frame, ratio, score, edge, ms = step(tracker)
        times.append(ms)
        if ratio is not None:
            seen += 1
            edges += edge
            now_raw = ratio < (0.55 if raw else 0.35)
            raw_count += now_raw and not raw
            raw = now_raw
        closed, _ = grip.update(time.monotonic(), ratio, score)
        grip_count += closed and not was
        was = closed
        show(frame, [f"{title}  {left:.0f}s", "DONG" if closed else "MO",
                     "RA MEP KHUNG" if edge else ""], ratio is not None)
    n = len(times)
    return [f"{n / SECONDS:.0f}", f"{np.median(times):.0f}", f"{100 * seen / n:.0f}",
            f"{100 * edges / n:.0f}", str(raw_count), str(grip_count)]


rows = []
try:
    with vision.HandLandmarker.create_from_options(options) as tracker:
        for i, (name, expected) in enumerate(ROUNDS, 1):
            title = f"{i}/4 {name}"
            wait_ready(tracker, title)
            rows.append([title, *measure(tracker, title), expected])
except KeyboardInterrupt:
    print("Dừng sớm, chỉ ghi các lượt đã xong.")
camera.release()
cv2.destroyAllWindows()

if rows:
    head = ["Lượt", "Khung/giây", "ms/khung", "Thấy tay %", "Chạm mép %",
            "Số lần đóng (chưa lọc)", "Số lần đóng (có lọc)", "Số lần đóng đúng ra"]
    text = "\n".join("| " + " | ".join(r) + " |" for r in [head, ["---"] * len(head), *rows])
    log = pathlib.Path("experiments/nhat_ky.md")
    with log.open("a", encoding="utf-8") as f:
        f.write(f"\n## {datetime.datetime.now():%d/%m/%Y %H:%M}: MediaPipe, webcam, "
                f"{SECONDS} giây mỗi lượt\n\n{text}\n")
    print(text, f"\nĐã ghi vào {log}")
