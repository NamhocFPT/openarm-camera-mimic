"""Đo sai số vị trí tay và độ trễ, dùng đúng hàm mà chương trình điều khiển đang dùng.

python src/eval/do_sai_so.py vitri    đặt tay vào 7 điểm đo bằng thước, 3 vòng
python src/eval/do_sai_so.py tre      màn hình chớp sáng, webcam đo bao lâu thì thấy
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

OUT = ROOT / "experiments"
ROUNDS, SECONDS, FLASHES = 3, 2.0, 20
# Tên điểm, độ dời thật so với điểm gốc (mét): tới camera, sang trái, lên trên
POINTS = [("GOC: long ban tay cach camera 60 cm", (0, 0, 0)), ("GAN: cach camera 50 cm", (0.10, 0, 0)),
          ("RAT GAN: cach camera 40 cm", (0.20, 0, 0)), ("XA: cach camera 70 cm", (-0.10, 0, 0)),
          ("TRAI 10 cm, cach camera 60 cm", (0, 0.10, 0)), ("PHAI 10 cm, cach camera 60 cm", (0, -0.10, 0)),
          ("CAO 10 cm, cach camera 60 cm", (0, 0, 0.10))]
AXES = ["xa_gan", "trai_phai", "len_xuong"]


def analyse(means, stds):
    """means, stds: [vòng, điểm, trục] tính bằng mét. Trả về sai số tính bằng mm."""
    truth = np.array([p[1] for p in POINTS])
    moved = means - means[:, :1]                               # điều khiển theo độ dời nên so với điểm gốc
    factor = np.array([(moved[0, :, k] @ truth[:, k]) / (moved[0, :, k] @ moved[0, :, k]) for k in range(3)])
    result = {"so_vong": len(means), "he_so_hieu_chinh": dict(zip(AXES, factor.round(3).tolist())), "truc": {}}
    for k, name in enumerate(AXES):
        rows = truth[:, k] != 0
        error = 1000 * (moved[:, rows, k] - truth[rows, k])
        fixed = 1000 * (moved[1:, rows, k] * factor[k] - truth[rows, k])      # chỉ tính trên các vòng chưa dùng để chỉnh
        result["truc"][name] = {"sai_so_tb_mm": round(float(np.abs(error).mean()), 1),
                                "sai_so_lon_nhat_mm": round(float(np.abs(error).max()), 1),
                                "sau_hieu_chinh_tb_mm": round(float(np.abs(fixed).mean()), 1),
                                "rung_khi_giu_yen_mm": round(float(1000 * np.median(stds[:, :, k])), 1)}
    total = 1000 * np.linalg.norm(moved[:, 1:] - truth[1:], axis=2)
    after = 1000 * np.linalg.norm(moved[1:, 1:] * factor - truth[1:], axis=2)
    result["tong_3_chieu_tb_mm"], result["tong_sau_hieu_chinh_tb_mm"] = round(float(total.mean()), 1), round(float(after.mean()), 1)
    return result


def save(name, result):
    OUT.mkdir(exist_ok=True)
    now = datetime.datetime.now()
    result = {"thoi_gian": f"{now:%Y-%m-%d %H:%M}", **result}
    for path in (OUT / f"{name}_{now:%Y%m%d_%H%M%S}.json", OUT / f"{name}_moi_nhat.json"):
        path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    print(f"\nĐã lưu experiments/{name}_moi_nhat.json (chỉ có số, không có ảnh)")


def camera_and_tracker():
    camera = cv2.VideoCapture(0)
    if not camera.isOpened():
        raise SystemExit("Không mở được webcam")
    options = m.vision.HandLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=str(ROOT / "models/hand_landmarker.task")),
        running_mode=m.vision.RunningMode.VIDEO, num_hands=1, min_hand_detection_confidence=0.4,
        min_hand_presence_confidence=0.3, min_tracking_confidence=0.3)
    return camera, m.vision.HandLandmarker.create_from_options(options)


def measure_position():
    camera, tracker = camera_and_tracker()
    means, stds = np.zeros((ROUNDS, len(POINTS), 3)), np.zeros((ROUNDS, len(POINTS), 3))
    begin, last = time.monotonic(), -1
    for r in range(ROUNDS):
        for p, (name, _) in enumerate(POINTS):
            samples, since = [], None
            while since is None or time.monotonic() - since < SECONDS or len(samples) < 20:
                ok, frame = camera.read()
                if not ok:
                    raise SystemExit("Webcam ngừng gửi hình")
                frame = cv2.flip(frame, 1)
                last = max(last + 1, int((time.monotonic() - begin) * 1000))
                found = tracker.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB,
                                                          data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)), last)
                hand = m.hand_position(found, frame.shape[1], frame.shape[0])
                if hand is not None:
                    m.draw_hand(frame, found)
                    if since:
                        samples.append(hand)
                state = "KHONG THAY TAY" if hand is None else "DANG DO, GIU YEN" if since else "Dat dung cho roi bam CACH"
                for i, line in enumerate([f"Vong {r + 1}/{ROUNDS}, diem {p + 1}/{len(POINTS)}", name, state, "Q: thoat, khong luu"]):
                    cv2.putText(frame, line, (12, 30 + 30 * i), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 5)
                    cv2.putText(frame, line, (12, 30 + 30 * i), cv2.FONT_HERSHEY_SIMPLEX, 0.7,
                                (0, 0, 255) if hand is None else (255, 255, 255), 2)
                cv2.imshow("Do sai so", frame)
                key = cv2.waitKey(1) & 0xFF
                if key in (ord("q"), ord("Q")):
                    raise SystemExit("Đã thoát, chưa lưu gì")
                if key == 32 and hand is not None and since is None:
                    since = time.monotonic()
            means[r, p], stds[r, p] = np.mean(samples, 0), np.std(samples, 0)
            print(f"Vòng {r + 1}, {name}: đo được {-100 * means[r, p, 0]:.1f} cm tới camera", flush=True)
    camera.release()
    cv2.destroyAllWindows()
    save("sai_so_vi_tri", {**analyse(means, stds), "do_goc_m": means.round(4).tolist()})


def measure_latency():
    camera, tracker = camera_and_tracker()
    cv2.namedWindow("Do tre", cv2.WINDOW_NORMAL)
    cv2.setWindowProperty("Do tre", cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)
    black, white = np.zeros((400, 640, 3), np.uint8), np.full((400, 640, 3), 255, np.uint8)
    rng, delays = np.random.default_rng(0), []

    def look(image, seconds, level=None):
        """Hiện ảnh rồi đọc webcam. Có level: trả về số ms tới khi hình đủ sáng."""
        cv2.imshow("Do tre", image)
        cv2.waitKey(1)
        start, seen = time.monotonic(), []
        while time.monotonic() - start < seconds:
            ok, frame = camera.read()
            if ok:
                seen.append(float(frame.mean()))
                if level is not None and seen[-1] > level:
                    return 1000 * (time.monotonic() - start)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                raise SystemExit("Đã thoát, chưa lưu gì")
        return None if level is not None else float(np.median(seen[len(seen) // 2:]))

    look(black, 2)
    dark, light = look(black, 1.5), look(white, 1.5)
    if light - dark < 8:
        raise SystemExit(f"Hình chỉ sáng thêm {light - dark:.0f} mức. Tắt đèn, tăng sáng màn hình, đưa tờ giấy trắng gần màn hình.")
    for _ in range(FLASHES):
        base = look(black, 1.0 + rng.uniform(0, 0.4))
        delays.append(look(white, 1.0, base + 0.4 * (light - dark)))
    good = [d for d in delays if d is not None]
    if len(good) < FLASHES // 2:
        raise SystemExit(f"Chỉ thấy {len(good)}/{FLASHES} lần chớp, chưa đủ tin để lưu")
    cv2.destroyAllWindows()

    m.new_scene(rng)                                           # thời gian xử lý mỗi khung, giống lúc điều khiển
    screen, cost = m.Screen(m.sim.model), {"theo_doi_tay_ms": [], "ve_hinh_ms": []}
    for i in range(60):
        ok, frame = camera.read()
        if not ok:
            continue
        t0 = time.monotonic()
        tracker.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)), 33 * i)
        t1 = time.monotonic()
        screen.compose(frame, m.sim.data, m.READY, False)
        cost["theo_doi_tay_ms"].append(1000 * (t1 - t0))
        cost["ve_hinh_ms"].append(1000 * (time.monotonic() - t1))
    camera.release()
    save("do_tre", {"so_lan_chop": FLASHES, "so_lan_thay": len(good), "camera_va_man_hinh_ms": round(float(np.median(good)), 0),
                    "camera_va_man_hinh_p95_ms": round(float(np.percentile(good, 95)), 0),
                    **{k: round(float(np.median(v[10:])), 0) for k, v in cost.items()}})


if __name__ == "__main__":
    mode = {"vitri": measure_position, "tre": measure_latency}.get(sys.argv[1] if len(sys.argv) == 2 else "")
    if mode is None:
        raise SystemExit(__doc__)
    mode()
