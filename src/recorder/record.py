"""Ghi thô từng demo: trạng thái và lệnh 250 Hz, khớp tay người, kết quả."""
import datetime
import pathlib
import numpy as np

RAW = pathlib.Path("data/raw")
REASONS = {"1": "đẩy trượt hộp", "2": "kẹp hụt", "3": "rơi giữa đường", "4": "mất dấu tay", "5": "khác"}


class Recorder:
    def __init__(self, enabled):
        self.enabled, self.rows, self.hands = enabled, [], []
        RAW.mkdir(parents=True, exist_ok=True)
        self.done = len(list(RAW.glob("*_ok.npz")))

    def clear(self):
        self.rows, self.hands = [], []

    def step(self, data, index):
        """Gọi sau mỗi bước mô phỏng 1 ms; cứ 4 bước ghi một mẫu."""
        if self.enabled and index % 4 == 0:
            self.rows.append((data.time, data.qpos.copy(), data.qvel.copy(), data.ctrl.copy()))

    def hand(self, time, result):
        if self.enabled and result.hand_landmarks:
            image = [[p.x, p.y, p.z] for p in result.hand_landmarks[0]]
            world = [[p.x, p.y, p.z] for p in result.hand_world_landmarks[0]]
            self.hands.append((time, np.array(image), np.array(world)))

    def save(self, success, reason, goal, helped):
        if not self.enabled or len(self.rows) < 500:      # ngắn hơn 2 giây thì bỏ
            return
        t, qpos, qvel, ctrl = (np.array(x) for x in zip(*self.rows))
        hand_t, image, world = (np.array(x) for x in zip(*self.hands)) if self.hands else ([], [], [])
        name = f"{datetime.datetime.now():%Y%m%d_%H%M%S}_{'ok' if success else 'hong'}.npz"
        np.savez_compressed(RAW / name, t=t, qpos=qpos, qvel=qvel, ctrl=ctrl, goal=goal, success=success,
                            reason=reason, helped=helped, hand_t=hand_t, hand_image=image, hand_world=world)
        self.done += success
        print(f"  Đã ghi {name}, {t[-1] - t[0]:.0f} giây. Tổng {self.done} demo thành công.", flush=True)
