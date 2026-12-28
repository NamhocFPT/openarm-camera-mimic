"""Kiểm tra gói đã cài đủ chưa: python kiem_tra.py"""
import os
import pathlib
import subprocess
import sys

os.environ.setdefault("MUJOCO_GL", "egl")
os.chdir(pathlib.Path(__file__).resolve().parent)
sys.path.insert(0, "src")
bad = 0


def report(name, check):
    global bad
    try:
        check()
        print(f"[OK]  {name}")
    except Exception as error:
        bad += 1
        print(f"[LỖI] {name}: {error}")


def files():
    need = ["src/mimic_webcam.py", "src/sim/auto_pick.py", "src/tracking/gripper.py", "src/recorder/record.py",
            "src/recorder/build_dataset.py", "src/recorder/inspect_dataset.py", "models/hand_landmarker.task"]
    missing = [f for f in need if not pathlib.Path(f).exists()]
    if missing:
        raise RuntimeError("thiếu " + ", ".join(missing))


def render():
    import mimic_webcam as m
    import numpy as np
    m.new_scene(np.random.default_rng(0))
    screen = m.Screen(m.sim.model)
    screen.compose(np.zeros((480, 640, 3), np.uint8), m.sim.data, m.READY, False)


def webcam():
    import cv2
    camera = cv2.VideoCapture(0)
    ok = camera.isOpened() and camera.read()[0]
    camera.release()
    if not ok:
        raise RuntimeError("không lấy được hình, đóng ứng dụng khác đang dùng webcam")


def tools():
    folder = pathlib.Path(sys.executable).parent
    for name in ("openarm-dataset-validate", "openarm-dataset-convert"):
        subprocess.run([str(folder / name), "--help"], check=True, capture_output=True)


report("Đủ file", files)
report("Robot và hình mô phỏng", render)
report("Webcam", webcam)
report("Công cụ dataset", tools)
print("\nSẵn sàng thu demo." if not bad else f"\nCòn {bad} mục cần sửa.")
