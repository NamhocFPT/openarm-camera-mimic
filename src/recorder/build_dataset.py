"""data/raw -> OpenArm Dataset -> kiểm tra -> LeRobot v3.0 -> phát lại trong MuJoCo."""
import csv
import os
import pathlib
import shutil
import subprocess
import sys

os.environ.setdefault("MUJOCO_GL", "egl")
import cv2
import mujoco
import numpy as np
import pandas as pd
import yaml

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src/sim"))
import auto_pick as sim

RAW, OUT, LEROBOT = ROOT / "data/raw", ROOT / "data/openarm", ROOT / "data/lerobot"
CAMERAS = {"front": "frontcam", "wrist_right": "camera_wrist_right"}
PROMPT = "Pick up the box and place it in the green target area."
model, data = sim.model, sim.data
JOINTS, MOTORS, SPEEDS = {}, {}, {}
for side in ("right", "left"):
    names = [f"openarm_{side}_joint{i}" for i in range(1, 8)] + [f"openarm_{side}_finger_joint1"]
    JOINTS[side] = [model.joint(n).qposadr[0] for n in names]
    SPEEDS[side] = [model.joint(n).dofadr[0] for n in names]
    MOTORS[side] = [model.actuator(f"{side}_joint{i}_ctrl").id for i in range(1, 8)] \
        + [model.actuator(f"{side}_finger1_ctrl").id]


def place_goal(goal):
    model.body_pos[model.site_bodyid[sim.goal_id]][:2] = goal[:2]


def write_episode(folder, raw, start_ns, renderer):
    ns = start_ns + np.round((raw["t"] - raw["t"][0]) * 1e9).astype(np.int64)
    stamp = pd.to_datetime(ns)
    for side in ("right", "left"):
        for kind, columns in {
                "obs": {"qpos": raw["qpos"][:, JOINTS[side]], "qvel": raw["qvel"][:, SPEEDS[side]]},
                "action": {"qpos": raw["ctrl"][:, MOTORS[side]]}}.items():
            path = folder / kind / "arms" / side
            path.mkdir(parents=True)
            table = {k: list(v.astype(np.float32)) for k, v in columns.items()}
            pd.DataFrame({"timestamp": stamp, **table}).to_parquet(path / "state.parquet")
    place_goal(raw["goal"])
    frames = np.searchsorted(ns, np.arange(ns[0], ns[-1], 1_000_000_000 // 30))
    for name, camera in CAMERAS.items():
        path = folder / "cameras" / name
        path.mkdir(parents=True)
        for i in frames:
            data.qpos[:] = raw["qpos"][i]
            mujoco.mj_forward(model, data)
            renderer.update_scene(data, camera)
            cv2.imwrite(str(path / f"{ns[i]}.jpeg"), cv2.cvtColor(renderer.render(), cv2.COLOR_RGB2BGR))


def replay(actions, raw):
    """Chạy lại chuỗi lệnh 30 Hz từ trạng thái đầu, trả về hộp có tới đích không."""
    place_goal(raw["goal"])
    mujoco.mj_resetData(model, data)
    data.qpos[:], data.ctrl[:] = raw["qpos"][0], raw["ctrl"][0]
    mujoco.mj_forward(model, data)
    done = 0
    for i, action in enumerate(actions):
        data.ctrl[MOTORS["right"]] = action
        while done < (i + 1) / 30 / model.opt.timestep:
            data.qfrc_applied[sim.vadr] = data.qfrc_bias[sim.vadr]
            mujoco.mj_step(model, data)
            done += 1
    box = data.qpos[sim.box:sim.box + 3]
    return np.linalg.norm(box[:2] - raw["goal"][:2]) < 0.05 and abs(box[2] - raw["goal"][2]) < 0.01


def tool(name, *args):
    path = pathlib.Path(sys.executable).parent / name
    result = subprocess.run([str(path), *map(str, args)], capture_output=True, text=True)
    if result.returncode:
        raise SystemExit(f"{name} báo lỗi:\n{result.stdout[-1500:]}{result.stderr[-1500:]}")


files = sorted(RAW.glob("*.npz"))
if not files:
    raise SystemExit("Chưa có demo nào trong data/raw")
for folder in (OUT, LEROBOT):                  # hai thư mục này luôn được tạo lại từ data/raw
    shutil.rmtree(folder, ignore_errors=True)
OUT.mkdir(parents=True)
model.vis.global_.offwidth, model.vis.global_.offheight = 640, 480
renderer, raws, episodes, notes = mujoco.Renderer(model, 480, 640), [], [], []
for i, file in enumerate(files):
    raw = dict(np.load(file))
    raws.append(raw)
    start = pd.Timestamp("-".join([file.name[:4], file.name[4:6], file.name[6:8]])
                         + f" {file.name[9:11]}:{file.name[11:13]}:{file.name[13:15]}").value
    print(f"[{i + 1}/{len(files)}] {file.name}", flush=True)
    write_episode(OUT / "episodes" / str(i), raw, start, renderer)
    episodes.append({"id": str(i), "success": bool(raw["success"]), "task_index": 0})
    notes.append([i, file.name, bool(raw["success"]), str(raw["reason"]), bool(raw["helped"]),
                  round(raw["t"][-1] - raw["t"][0], 1), *np.round(raw["qpos"][0][sim.box:sim.box + 2], 3),
                  *np.round(raw["goal"][:2], 3)])
rate = {"arms": {"right": 250.0, "left": 250.0}}
yaml.safe_dump({
    "version": "0.4.0", "operator": "nhom", "operation_type": "teleop", "location": "mujoco",
    "tasks": [{"prompt": PROMPT, "description": "Webcam hand teleoperation in simulation"}],
    "episodes": episodes, "frequencies": {"action": rate, "obs": rate, "cameras": dict.fromkeys(CAMERAS, 30.0)},
    "equipment": {"id": "mujoco", "version": "1.0", "embodiments": {"arms": {"id": "OpenArm", "version": "2.0"}},
                  "perceptions": {"cameras": {c: {} for c in CAMERAS}}},
}, (OUT / "metadata.yaml").open("w"), sort_keys=False)
tool("openarm-dataset-validate", OUT)
print("Kiểm tra OpenArm Dataset: ĐẠT")

good = [i for i, raw in enumerate(raws) if raw["success"]]
replayed = {}
if good:
    tool("openarm-dataset-convert", OUT, LEROBOT, "--format", "lerobot_v3.0", "--success-only",
         "--train-split", "1.0", "--smoothing-cutoff", "10")
    print("Chuyển sang LeRobot v3.0: ĐẠT")
    table = pd.concat(map(pd.read_parquet, sorted((LEROBOT / "data").rglob("*.parquet"))))
    for new, old in enumerate(good):
        part = table[table.episode_index == new].sort_values("frame_index")
        replayed[old] = bool(replay(np.stack(part.action.to_numpy())[:, :8], raws[old]))
        print(f"Phát lại demo {old}: {'đúng' if replayed[old] else 'HỎNG'}")
with (ROOT / "data/ghi_chu.csv").open("w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["id", "file", "thanh_cong", "ly_do_hong", "tu_dong_kep", "giay",
                     "hop_x", "hop_y", "dich_x", "dich_y", "phat_lai_dung"])
    writer.writerows([*n, replayed.get(n[0], "")] for n in notes)
print(f"\n{len(files)} lần ghi, {len(good)} thành công, {sum(replayed.values())} phát lại đúng")
