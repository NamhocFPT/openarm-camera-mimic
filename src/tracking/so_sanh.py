"""So sánh MediaPipe Hands và MediaPipe Pose trên cùng khung hình webcam: python src/tracking/so_sanh.py

Ngồi cách webcam khoảng 1 mét, thấy đủ đầu, vai, khuỷu và bàn tay phải. Chỉ lưu số, không lưu ảnh.
"""
import datetime
import json
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
import mimic_webcam as m
import cv2
import mediapipe as mp
import numpy as np

SECONDS, WAIT = 20, 6
STEPS = [("yen", "GIU YEN TAY PHAI, xoe ban tay"), ("ngang_doc", "DUA TAY trai-phai, len-xuong, cham"),
         ("toi_lui", "DUA TAY toi gan camera roi lui ra, cham"), ("che", "XOAY TAY, chia ngon vao camera, che ngon")]
NAMES = {"hands": "MediaPipe Hands", "pose": "MediaPipe Pose"}
SHOULDER, ELBOW, WRIST = 12, 14, 16                            # tay phải; ảnh đưa vào mô hình không lật gương
MODELS = {"hands": ROOT / "models/hand_landmarker.task", "pose": ROOT / "models/pose_landmarker_full.task"}
OUT = ROOT / "experiments"


def pose_position(result):
    """Vị trí cổ tay so với vai (mét): tới trước, sang trái ảnh, lên trên; kèm góc khuỷu (độ)."""
    if not result.pose_world_landmarks or result.pose_landmarks[0][WRIST].visibility < 0.5:
        return None, None
    s, e, w = (np.array([p.x, p.y, p.z]) for p in (result.pose_world_landmarks[0][i] for i in (SHOULDER, ELBOW, WRIST)))
    a, b, move = s - e, w - e, w - s
    cos = a @ b / max(np.linalg.norm(a) * np.linalg.norm(b), 1e-9)
    return np.array([-move[2], -move[0], -move[1]]), float(np.degrees(np.arccos(np.clip(cos, -1, 1))))


def shake(t, p):
    """Độ rung (mm): phần dao động nhanh còn lại sau khi bỏ chuyển động chậm trong 0,5 giây."""
    rest = [p[i] - p[np.abs(t - t[i]) <= 0.25].mean(0) for i in range(len(t))]
    return 1000 * np.sqrt(np.mean(np.square(rest), axis=0))


def longest_gap(t, seen):
    """Thời gian mất dấu liên tục dài nhất (giây)."""
    worst, last = 0.0, t[0]
    for now, ok in zip(t, seen):
        worst = max(worst, now - last)
        last = now if ok else last
    return worst


def summary(t, positions, cost, elbows):
    seen = np.array([p is not None for p in positions])
    row = {"so_khung": len(t), "xu_ly_ms": round(float(np.median(cost)), 1), "thay_tay_pct": round(100 * float(seen.mean()), 1),
           "mat_dau_lau_nhat_s": round(float(longest_gap(t, seen)), 2)}
    if seen.sum() > 30:
        p = np.array([x for x in positions if x is not None])
        span = 100 * (np.percentile(p, 95, axis=0) - np.percentile(p, 5, axis=0))
        row["rung_mm"] = [round(float(x), 1) for x in shake(t[seen], p)]
        row["khoang_di_cm"] = [round(float(x), 1) for x in span]
    angles = [a for a in elbows if a is not None]
    if angles:
        row["goc_khuyu_do"] = [round(float(np.percentile(angles, q))) for q in (5, 95)]
    return row


def write(result, stamp):
    OUT.mkdir(exist_ok=True)
    (OUT / f"so_sanh_{stamp:%Y%m%d_%H%M%S}.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    xyz = lambda row, key: " / ".join(f"{x:.1f}" for x in row[key]) if key in row else "không đủ số liệu"
    text = [f"## {stamp:%d/%m/%Y %H:%M}: MediaPipe Hands và MediaPipe Pose, mỗi động tác {SECONDS} giây", "",
            "| Động tác | Cách | Số khung | Xử lý (ms) | Thấy tay (%) | Mất dấu lâu nhất (giây) | Rung (mm) | Khoảng đi (cm) | Góc khuỷu (độ) |",
            "|---|---|---|---|---|---|---|---|---|"]
    label = {"yen": "Giữ yên", "ngang_doc": "Ngang và dọc", "toi_lui": "Tới và lui", "che": "Xoay, che ngón"}
    for step, both in result.items():
        for who, row in both.items():
            elbow = "–".join(map(str, row["goc_khuyu_do"])) if "goc_khuyu_do" in row else "không có"
            text.append(f"| {label[step]} | {NAMES[who]} | {row['so_khung']} | {row['xu_ly_ms']} | {row['thay_tay_pct']} | "
                        f"{row['mat_dau_lau_nhat_s']} | {xyz(row, 'rung_mm')} | {xyz(row, 'khoang_di_cm')} | {elbow} |")
    text += ["", "Rung và khoảng đi ghi theo thứ tự xa-gần / trái-phải / lên-xuống. Hai cách nhận cùng khung hình.",
             "Hands đo lòng bàn tay so với camera, Pose đo cổ tay so với vai, nên khoảng đi chỉ so tương đối. Chiều sâu của Pose không theo mét thật (model card).", ""]
    path = OUT / "so_sanh_theo_doi_tay.md"
    old = path.read_text(encoding="utf-8") if path.exists() else "# So sánh hai cách theo dõi tay\n\n"
    path.write_text(old + "\n".join(text) + "\n", encoding="utf-8")
    print("\n".join(text), "\nĐã ghi experiments/so_sanh_theo_doi_tay.md (chỉ có số, không có ảnh)")


def main():
    missing = [p.name for p in MODELS.values() if not p.exists()]
    if missing:
        raise SystemExit(f"Thiếu mô hình trong models/: {', '.join(missing)}")
    camera = cv2.VideoCapture(0)
    if not camera.isOpened():
        raise SystemExit("Không mở được webcam")
    base = lambda who: mp.tasks.BaseOptions(model_asset_path=str(MODELS[who]))
    video = m.vision.RunningMode.VIDEO
    hands = m.vision.HandLandmarker.create_from_options(m.vision.HandLandmarkerOptions(
        base_options=base("hands"), running_mode=video, num_hands=1, min_hand_detection_confidence=0.4,
        min_hand_presence_confidence=0.3, min_tracking_confidence=0.3))        # giống lúc điều khiển robot
    pose = m.vision.PoseLandmarker.create_from_options(m.vision.PoseLandmarkerOptions(base_options=base("pose"), running_mode=video))
    begin, last, result = time.monotonic(), -1, {}

    def grab():
        nonlocal last
        ok, frame = camera.read()
        if not ok:
            raise SystemExit("Webcam ngừng gửi hình")
        now = time.monotonic()
        last = max(last + 1, int((now - begin) * 1000))
        image = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        t0 = time.perf_counter()
        a = hands.detect_for_video(image, last)
        t1 = time.perf_counter()
        b = pose.detect_for_video(image, last)
        t2 = time.perf_counter()
        position, elbow = pose_position(b)
        return frame, now, m.hand_position(a, frame.shape[1], frame.shape[0]), position, elbow, 1000 * (t1 - t0), 1000 * (t2 - t1)

    def show(frame, lines, hand, wrist):
        view = cv2.flip(frame, 1)                              # chỉ lật khi hiện, để dễ nhìn
        lines = [*lines, f"Hands: {'thay' if hand is not None else 'MAT'}   Pose: {'thay' if wrist is not None else 'MAT'}", "Q: thoat, khong luu"]
        for i, line in enumerate(lines):
            for color, width in (((0, 0, 0), 5), ((255, 255, 255), 2)):
                cv2.putText(view, line, (12, 32 + 34 * i), cv2.FONT_HERSHEY_SIMPLEX, 0.75, color, width)
        cv2.imshow("So sanh", view)
        key = cv2.waitKey(1) & 0xFF
        if key in (ord("q"), ord("Q")):
            raise SystemExit("Đã thoát, chưa lưu gì")
        return key

    while True:                                                # chờ ngồi đúng chỗ, bấm phím cách một lần
        frame, _, hand, wrist, *_ = grab()
        if show(frame, ["Ngoi cach 1 met, thay du dau, vai, khuyu, tay phai", "Bam CACH de bat dau, sau do tu chay"], hand, wrist) == 32:
            break
    for number, (step, guide) in enumerate(STEPS, 1):
        start = time.monotonic()
        while time.monotonic() - start < WAIT:
            frame, _, hand, wrist, *_ = grab()
            show(frame, [f"{number}/{len(STEPS)} SAP TOI: {guide}", f"Bat dau sau {WAIT - (time.monotonic() - start):.0f} giay"], hand, wrist)
        rows, start = [], time.monotonic()
        while time.monotonic() - start < SECONDS:
            frame, *row = grab()
            rows.append(row)
            show(frame, [f"{number}/{len(STEPS)} DANG DO: {guide}", f"Con {SECONDS - (time.monotonic() - start):.0f} giay"], row[1], row[2])
        t, hand, wrist, elbow, cost_a, cost_b = zip(*rows)
        t = np.array(t)
        result[step] = {"hands": summary(t, hand, cost_a, []), "pose": summary(t, wrist, cost_b, elbow)}
        print(f"Xong {number}/{len(STEPS)}", flush=True)
    camera.release()
    cv2.destroyAllWindows()
    write(result, datetime.datetime.now())


if __name__ == "__main__":
    main()
