import pathlib

def packages():
    import mediapipe, openarm_control, openarm_dataset, pupil_apriltags, pyrealsense2
    return "import được hết"

def simulation():
    import mujoco, openarm_mujoco.v2 as arm
    path = arm.asset_path("pedestal/task_scenes/move_puck_scene.xml")
    model = mujoco.MjModel.from_xml_path(str(path))
    mujoco.mj_step(model, mujoco.MjData(model))
    return "chạy được cảnh gắp-đặt"

def hand_model():
    import mediapipe as mp
    path = pathlib.Path("models/hand_landmarker.task")
    if not path.exists():
        raise RuntimeError(f"chưa có {path}")
    options = mp.tasks.vision.HandLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=str(path)))
    mp.tasks.vision.HandLandmarker.create_from_options(options).close()
    return "nạp được"

for name, check in [("Gói Python", packages), ("Mô phỏng", simulation), ("Model tay", hand_model)]:
    try:
        print(f"[OK]  {name}: {check()}")
    except Exception as error:
        print(f"[LỖI] {name}: {error}")
