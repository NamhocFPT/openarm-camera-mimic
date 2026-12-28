"""Robot tự gắp-đặt trong MuJoCo.  Thêm --headless để chạy không cửa sổ."""
import sys
import time
import mujoco
import mujoco.viewer
import numpy as np
import openarm_mujoco.v2 as openarm

HEADLESS = "--headless" in sys.argv
HALF, HZ, TIP = 0.03, 30, 0.145      # nửa cạnh hộp (m), tần số lệnh, cổ tay -> đầu kẹp
OPEN, CLOSED = -0.70, 0.10           # lệnh kẹp (rad)
PITCH = np.radians(20)               # kẹp chúc xuống 20 độ

spec = mujoco.MjSpec.from_file(str(openarm.asset_path("pedestal/task_scenes/move_puck_scene.xml")))
next(g for g in spec.geoms if g.name == "puck_geom").size = [HALF] * 3
model = spec.compile()
data, plan = mujoco.MjData(model), mujoco.MjData(model)

joints = [model.joint(f"openarm_right_joint{i}").id for i in range(1, 8)]
qadr, vadr = model.jnt_qposadr[joints], model.jnt_dofadr[joints]
low, high = model.jnt_range[joints].T
arm = [model.actuator(f"right_joint{i}_ctrl").id for i in range(1, 8)]
finger = model.actuator("right_finger1_ctrl").id
site = model.site("right_ee_control_point").id
box = model.jnt_qposadr[model.body("puck").jntadr[0]]
goal_id = model.site("goal_a_site").id

z_axis = np.array([-np.cos(PITCH), 0, np.sin(PITCH)])
ROT = np.column_stack([np.cross([0, 1, 0], z_axis), [0, 1, 0], z_axis])
JP, JR = np.zeros((3, model.nv)), np.zeros((3, model.nv))


def tip(d):
    return d.site_xpos[site] - TIP * d.site_xmat[site].reshape(3, 3)[:, 2]


def solve_ik(q, target, home):
    q = q.copy()
    for _ in range(6):
        plan.qpos[qadr] = q
        mujoco.mj_kinematics(model, plan)
        mujoco.mj_comPos(model, plan)
        rot, here = plan.site_xmat[site].reshape(3, 3), tip(plan)
        mujoco.mj_jac(model, plan, JP, JR, here, model.site_bodyid[site])
        e = ROT @ rot.T
        turn = 0.5 * np.array([e[2, 1] - e[1, 2], e[0, 2] - e[2, 0], e[1, 0] - e[0, 1]])
        jac = np.vstack([JP[:, vadr], 0.35 * JR[:, vadr]])
        err = np.r_[np.clip(target - here, -0.05, 0.05), 0.35 * np.clip(turn, -0.3, 0.3)]
        inv = jac.T @ np.linalg.inv(jac @ jac.T + 0.03**2 * np.eye(6))
        q += inv @ err + (np.eye(7) - inv @ jac) @ (0.05 * (home - q))
        q = np.clip(q, low + 0.02, high - 0.02)
    return q


def run(rng, viewer=None):
    mujoco.mj_resetDataKeyframe(model, data, 0)
    mujoco.mj_resetDataKeyframe(model, plan, 0)
    mujoco.mj_forward(model, data)
    goal = np.array([data.site_xpos[goal_id][0], data.site_xpos[goal_id][1], 0.40 + HALF])
    while True:
        cube = np.array([rng.uniform(0.28, 0.42), rng.uniform(-0.28, -0.08), 0.40 + HALF])
        if np.linalg.norm(cube - goal) > 0.12:
            break
    data.qpos[box:box + 7] = [*cube, 1, 0, 0, 0]
    mujoco.mj_forward(model, data)

    start, home = tip(data), data.qpos[qadr].copy()
    back, up, lift = np.array([-0.10, 0, 0.04]), np.array([0, 0, 0.10]), np.array([0, 0, 0.008])
    steps = [(0.0, start, 0), (0.6, start + [-0.10, 0, 0.10], 0),      # nhấc tay, lùi lại
             (2.0, cube + back + up, OPEN), (2.8, cube + back + lift, OPEN),
             (3.8, cube + lift, OPEN), (4.4, cube + lift, CLOSED),     # tới hộp, kẹp
             (5.2, cube + lift + up, CLOSED), (6.4, goal + lift + up, CLOSED),
             (7.2, goal + lift, CLOSED), (7.7, goal + lift, OPEN),     # đặt, nhả
             (8.5, goal + back + up, OPEN), (9.0, goal + back + up, OPEN)]
    when = [s[0] for s in steps]
    path, grip = np.array([s[1] for s in steps]), [s[2] for s in steps]
    q = home.copy()
    for i in range(int(when[-1] * HZ)):
        tick, t = time.perf_counter(), i / HZ
        target = np.array([np.interp(t, when, path[:, k]) for k in range(3)])
        q += np.clip(solve_ik(q, target, home) - q, -3 / HZ, 3 / HZ)
        data.ctrl[arm], data.ctrl[finger] = q, np.interp(t, when, grip)
        for _ in range(round(1 / HZ / model.opt.timestep)):
            data.qfrc_applied[vadr] = data.qfrc_bias[vadr]             # bù trọng lực
            mujoco.mj_step(model, data)
        if viewer:
            if not viewer.is_running():
                return None
            viewer.sync()
            time.sleep(max(0, 1 / HZ - (time.perf_counter() - tick)))
    end = data.qpos[box:box + 3]
    return np.linalg.norm(end[:2] - goal[:2]) < 0.05 and abs(end[2] - goal[2]) < 0.01


def main(viewer=None):
    rng, wins = np.random.default_rng(0), 0
    for n in range(1, 11):
        ok = run(rng, viewer)
        if ok is None:
            break
        wins += ok
        print(f"Lần {n}: {'thành công' if ok else 'hỏng'}  ({wins}/{n})", flush=True)


if __name__ != "__main__":
    pass
elif HEADLESS:
    main()
else:
    with mujoco.viewer.launch_passive(model, data) as window:
        window.cam.lookat[:], window.cam.distance = [0.35, -0.1, 0.45], 1.5
        window.cam.azimuth, window.cam.elevation = 150, -25
        main(window)
