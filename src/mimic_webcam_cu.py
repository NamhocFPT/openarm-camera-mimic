"""Tay người trước webcam điều khiển tay phải OpenArm trong MuJoCo."""
import faulthandler
import os
import pathlib
import sys
import time

os.environ.setdefault("MUJOCO_GL", "egl")
import cv2
import mediapipe as mp
import mujoco
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).parent / "sim"))
import auto_pick as sim

faulthandler.enable()

FOCAL = 600.0                                  # tiêu cự webcam ước lượng (pixel)
SCALE = np.array([1.0, 1.2, 1.2])              # hệ số: tới/lui, trái/phải, lên/xuống
SMOOTH = np.array([0.15, 0.35, 0.35])          # nhỏ hơn = mượt hơn nhưng trễ hơn
LOW, HIGH = np.array([0.20, -0.34, 0.435]), np.array([0.46, -0.03, 0.52])   # vùng tay phải với tới
READY = np.array([0.21, -0.18, 0.51])
PALM = [0, 5, 9, 13, 17]
BONES = [(0, 1), (1, 2), (2, 3), (3, 4), (0, 5), (5, 6), (6, 7), (7, 8), (5, 9), (9, 10), (10, 11),
         (11, 12), (9, 13), (13, 14), (14, 15), (15, 16), (13, 17), (0, 17), (17, 18), (18, 19), (19, 20)]
GREEN, RED, ORANGE = (0, 200, 0), (0, 0, 255), (0, 140, 255)
vision = mp.tasks.vision


def hand_position(result, width, height):
    """Vị trí lòng bàn tay (mét): tới trước, sang trái, lên trên. Chiều sâu chỉ là ước lượng."""
    if not result.hand_landmarks:
        return None
    image = np.array([[p.x * width, p.y * height] for p in result.hand_landmarks[0]])[PALM]
    world = np.array([[p.x, p.y] for p in result.hand_world_landmarks[0]])[PALM]
    center = image.mean(0)
    image, world = image - center, world - world.mean(0)
    pixels_per_meter = np.sqrt((image**2).sum() / max((world**2).sum(), 1e-9))
    depth = FOCAL / max(pixels_per_meter, 1e-6)
    right = (center[0] - width / 2) * depth / FOCAL
    down = (center[1] - height / 2) * depth / FOCAL
    return np.array([-depth, -right, -down])


def new_scene(rng):
    model, data = sim.model, sim.data
    mujoco.mj_resetDataKeyframe(model, data, 0)
    mujoco.mj_resetDataKeyframe(model, sim.plan, 0)
    mujoco.mj_forward(model, data)
    table = 0.40 + sim.HALF
    goal = np.array([*data.site_xpos[sim.goal_id][:2], table])
    while True:
        cube = np.array([rng.uniform(0.28, 0.42), rng.uniform(-0.28, -0.08), table])
        if np.linalg.norm(cube - goal) > 0.12:
            break
    home = data.qpos[sim.qadr].copy()
    q = home.copy()
    for _ in range(60):                        # đặt tay ở tư thế sẵn sàng, phía trên hộp
        q = sim.solve_ik(q, READY, home)
    data.qpos[sim.qadr], data.ctrl[sim.arm] = q, q
    data.ctrl[sim.finger] = sim.OPEN
    data.qpos[sim.box:sim.box + 7] = [*cube, 1, 0, 0, 0]
    mujoco.mj_forward(model, data)
    return goal, home, q


def draw_hand(frame, result):
    height, width = frame.shape[:2]
    points = [(int(p.x * width), int(p.y * height)) for p in result.hand_landmarks[0]]
    for a, b in BONES:
        palm = a in PALM and b in PALM         # khung lòng bàn tay: phần dùng để điều khiển
        cv2.line(frame, points[a], points[b], ORANGE if palm else GREEN, 4 if palm else 2)
    for i, p in enumerate(points):
        cv2.circle(frame, p, 5, ORANGE if i in PALM else GREEN, -1)


class Screen:
    """Ghép webcam, góc nhìn từ trên và góc nhìn chính vào một cửa sổ."""

    def __init__(self, model):
        model.vis.global_.offwidth, model.vis.global_.offheight = 720, 720
        self.main, self.top = mujoco.Renderer(model, 720, 720), mujoco.Renderer(model, 360, 480)
        self.main_cam, self.top_cam = mujoco.MjvCamera(), mujoco.MjvCamera()
        for cam, azimuth, elevation, distance in [(self.main_cam, 35, -40, 0.95), (self.top_cam, 0, -89, 0.75)]:
            cam.lookat[:] = [0.33, -0.17, 0.45]
            cam.azimuth, cam.elevation, cam.distance = azimuth, elevation, distance

    def view(self, renderer, camera, data, target, color):
        renderer.update_scene(data, camera)
        scene = renderer.scene                 # chấm tròn: điểm tay bạn đang chỉ tới
        mujoco.mjv_initGeom(scene.geoms[scene.ngeom], mujoco.mjtGeom.mjGEOM_SPHERE,
                            np.full(3, 0.008), target, np.eye(3).ravel(), np.array(color, np.float32))
        scene.ngeom += 1
        return cv2.cvtColor(renderer.render(), cv2.COLOR_RGB2BGR)

    def compose(self, frame, data, target, limited):
        color = (1, 0, 0, 0.8) if limited else (0, 0.8, 0, 0.8)
        left = np.vstack([cv2.resize(frame, (480, 360)), self.view(self.top, self.top_cam, data, target, color)])
        return np.hstack([left, self.view(self.main, self.main_cam, data, target, color)])


def main():
    options = vision.HandLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path="models/hand_landmarker.task"),
        running_mode=vision.RunningMode.VIDEO, num_hands=1, min_hand_detection_confidence=0.4,
        min_hand_presence_confidence=0.3, min_tracking_confidence=0.3)
    camera = cv2.VideoCapture(0)
    if not camera.isOpened():
        raise SystemExit("Không mở được webcam")
    model, data, rng = sim.model, sim.data, np.random.default_rng()
    goal, home, q = new_scene(rng)
    screen = Screen(model)
    target, grip, closed, follow, limited = READY.copy(), sim.OPEN, False, False, False
    hand = anchor = base = lost = placed = None
    tries, wins, misses, frames, seen_frames, last_ms = 1, 0, 0, 0, 0, -1
    begin = previous = started = time.monotonic()
    with vision.HandLandmarker.create_from_options(options) as tracker:
        while True:
            ok, frame = camera.read()
            if not ok:                         # webcam hụt vài khung thì bỏ qua
                misses += 1
                if misses > 30:
                    raise SystemExit("Webcam ngừng gửi hình")
                time.sleep(0.03)
                continue
            misses = 0
            now = time.monotonic()
            dt, previous = min(now - previous, 0.1), now
            frame = cv2.flip(frame, 1)
            height, width = frame.shape[:2]
            last_ms = max(last_ms + 1, int((now - begin) * 1000))
            result = tracker.detect_for_video(mp.Image(
                image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)), last_ms)
            seen = hand_position(result, width, height)
            frames += 1
            if seen is None:                   # mất tay: robot đứng yên, giữ kẹp
                lost = lost or now
                if now - lost > 2:
                    follow = False
            else:
                seen_frames += 1
                if hand is None or lost:       # thấy lại tay: nối tiếp từ chỗ robot đang đứng
                    hand, anchor, base, lost = seen.copy(), seen.copy(), target.copy(), None
                hand = hand + SMOOTH * (seen - hand)
                draw_hand(frame, result)

            if follow and seen is not None:
                raw = base + SCALE * (hand - anchor)
                wish = np.clip(raw, LOW, HIGH)
                limited = bool(np.abs(raw - wish).max() > 0.002)
                base = base + wish - raw       # chạm giới hạn: quay tay lại là robot theo ngay
                move = wish - target
                target = target + move * min(1, 0.8 * dt / max(np.linalg.norm(move), 1e-9))
            else:
                limited = False
            q = q + np.clip(sim.solve_ik(q, target, home) - q, -3 * dt, 3 * dt)
            grip += np.clip((sim.CLOSED if closed else sim.OPEN) - grip, -1.6 * dt, 1.6 * dt)
            data.ctrl[sim.arm], data.ctrl[sim.finger] = q, grip
            for _ in range(round(dt / model.opt.timestep)):
                data.qfrc_applied[sim.vadr] = data.qfrc_bias[sim.vadr]
                mujoco.mj_step(model, data)

            box = data.qpos[sim.box:sim.box + 3]
            inside = np.linalg.norm(box[:2] - goal[:2]) < 0.05 and abs(box[2] - goal[2]) < 0.01
            placed = (placed or now) if inside and not closed and grip < sim.OPEN + 0.2 else None
            success = placed is not None and now - placed > 0.5

            image = screen.compose(frame, data, target, limited)
            state, color = ("MAT TAY", RED) if seen is None else ("DANG THEO", GREEN) if follow \
                else ("DANG DUNG - bam C de theo", ORANGE)
            if limited:
                state, color = "HET TAM VOI - dua tay nguoc lai", RED
            cv2.rectangle(image, (0, 0), (479, 359), color, 6)
            cv2.putText(image, state, (14, 32), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
            cv2.putText(image, f"{frames / max(now - begin, 1e-3):.0f} khung/giay", (14, 348),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
            cv2.putText(image, "NHIN TU TREN", (14, 385), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)
            for i, line in enumerate([f"Kep: {'DONG' if closed else 'MO'}   Thanh cong {wins}/{tries - 1}",
                                      "C theo/dung | CACH kep | R lam lai | Q thoat"]):
                cv2.putText(image, line, (495, 30 + 28 * i), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 0, 0), 4)
                cv2.putText(image, line, (495, 30 + 28 * i), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255, 255, 255), 2)
            cv2.imshow("Dieu khien bang tay", image)

            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                break
            if key == ord(" "):
                closed = not closed
            if key == ord("c") and seen is not None:
                follow, anchor, base = not follow, hand.copy(), target.copy()
            if success or key == ord("r"):
                wins += success
                print(f"Lần {tries}: {'thành công' if success else 'hỏng'} sau {now - started:.0f} giây"
                      f"  ({wins}/{tries})", flush=True)
                goal, home, q = new_scene(rng)
                target, grip, closed, follow, placed = READY.copy(), sim.OPEN, False, False, None
                tries, started = tries + 1, now
    camera.release()
    cv2.destroyAllWindows()
    print(f"Kết thúc: {wins} thành công trên {tries - 1} lần, {frames / (time.monotonic() - begin):.0f} khung/giây, "
          f"thấy tay {100 * seen_frames / max(frames, 1):.0f}%")


if __name__ == "__main__":
    main()
