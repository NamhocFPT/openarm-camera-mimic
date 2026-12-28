"""Lập bảng thống kê cho báo cáo: python src/eval/thong_ke.py

Đọc data/raw và experiments/*_moi_nhat.json, ghi docs/bao_cao/bang_so_lieu.md. Thiếu số nào thì ghi CHƯA ĐO.
"""
import collections
import datetime
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
import mimic_webcam as m
import mujoco
import numpy as np

sim, NONE = m.sim, "CHƯA ĐO"


def tips(q):
    """Vị trí đầu kẹp (mét) với từng bộ 7 góc khớp."""
    out = np.zeros((len(q), 3))
    for i, angles in enumerate(q):
        sim.plan.qpos[sim.qadr] = angles
        mujoco.mj_kinematics(sim.model, sim.plan)
        out[i] = sim.tip(sim.plan)
    return out


def study(raw):
    step = 5                                                   # 250 Hz -> 50 Hz
    t, real = raw["t"][::step], tips(raw["qpos"][::step][:, sim.qadr])
    want = tips(raw["ctrl"][::step][:, sim.arm])
    speed_want, speed_real = np.gradient(want, axis=0), np.gradient(real, axis=0)
    lags = range(0, 26)                                        # robot chậm hơn lệnh bao nhiêu mẫu
    score = [np.sum(speed_want[:len(t) - k] * speed_real[k:]) / max(len(t) - k, 1) for k in lags]
    error = 1000 * np.linalg.norm(want - real, axis=1)
    closed = raw["ctrl"][:, sim.finger] > (sim.OPEN + sim.CLOSED) / 2
    box = raw["qpos"][:, sim.box:sim.box + 3]
    result = {"robot_lech_lenh": np.median(error), "robot_lech_lenh_p95": np.percentile(error, 95),
              "robot_tre": 1000 * (t[1] - t[0]) * int(np.argmax(score)), "giay": raw["t"][-1] - raw["t"][0]}
    if closed.any():
        i = int(np.argmax(closed))                             # lúc bắt đầu kẹp
        result["kep_lech_hop"] = 1000 * np.linalg.norm((tips(raw["qpos"][i:i + 1][:, sim.qadr])[0] - box[i])[:2])
    if raw["success"]:
        result["dat_lech_dich"] = 1000 * np.linalg.norm(box[-1][:2] - raw["goal"][:2])
    return result


def interval(k, n):
    """Khoảng tin cậy 95% (Wilson) của tỉ lệ k/n."""
    z, p = 1.96, k / n
    mid, half = p + z * z / (2 * n), z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return f"{100 * max(mid - half, 0) / (1 + z * z / n):.0f}–{100 * min(mid + half, 1 + z * z / n) / (1 + z * z / n):.0f}%"


def rate(group):
    n, k = len(group), sum(bool(r["success"]) for r in group)
    return [n, k, f"{100 * k / n:.0f}%" if n else NONE, interval(k, n) if n else NONE]


def table(head, rows):
    return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head),
                      *("| " + " | ".join(map(str, r)) + " |" for r in rows)])


def load(name):
    path = ROOT / f"experiments/{name}_moi_nhat.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def main():
    files = sorted((ROOT / "data/raw").glob("*.npz"))
    if not files:
        raise SystemExit("Chưa có demo nào trong data/raw")
    raws = [dict(np.load(f)) for f in files]
    stats = [study(r) for r in raws]

    def middle(key, unit="mm"):
        values = [s[key] for s in stats if key in s]
        return f"{np.median(values):.0f} {unit} ({len(values)} lần)" if values else NONE

    own, helped = [r for r in raws if not r["helped"]], [r for r in raws if r["helped"]]
    place, delay = load("sai_so_vi_tri"), load("do_tre")
    text = [f"# Bảng số liệu\n\nTạo tự động lúc {datetime.datetime.now():%Y-%m-%d %H:%M} bằng `src/eval/thong_ke.py`. Không sửa tay.",
            "## 1. Số lần thử và tỉ lệ thành công",
            table(["Cách điều khiển", "Số lần thử", "Thành công", "Tỉ lệ", "Khoảng tin cậy 95%"],
                  [["Tự điều khiển hoàn toàn", *rate(own)], ["Có dùng tự động kẹp", *rate(helped)]])]
    if len(own) < 20:
        text.append(f"Mới có {len(own)} lần tự điều khiển, đề bài cần ít nhất 20. Tỉ lệ trên **chưa phải kết quả chính thức**.")
    text += ["Chỉ tính các lần được ghi vào `data/raw`. Lần tập (phím 0) và lần dưới 2 giây không có trong bảng.",
             "## 2. Độ chính xác", "**Từ tay người tới số đo** (đo bằng thước, so độ dời với điểm gốc)"]
    names = {"xa_gan": "Xa/gần", "trai_phai": "Trái/phải", "len_xuong": "Lên/xuống"}
    if place:
        text += [table(["Trục", "Sai số trung bình", "Lớn nhất", "Sau hiệu chỉnh", "Rung khi giữ yên"],
                       [[names[k], *(f"{v[c]} mm" for c in ("sai_so_tb_mm", "sai_so_lon_nhat_mm", "sau_hieu_chinh_tb_mm",
                                                            "rung_khi_giu_yen_mm"))] for k, v in place["truc"].items()]),
                 f"Gộp 3 chiều: {place['tong_3_chieu_tb_mm']} mm, sau hiệu chỉnh {place['tong_sau_hieu_chinh_tb_mm']} mm. "
                 f"Hiệu chỉnh tính từ vòng 1, sai số tính trên các vòng còn lại. Đo ngày {place['thoi_gian']}."]
    else:
        text.append(f"{NONE}. Chạy `python src/eval/do_sai_so.py vitri`.")
    text += ["**Từ lệnh tới robot** (tính từ demo đã ghi)",
             table(["Đại lượng", "Trung vị"],
                   [["Đầu kẹp lệch so với lệnh, lúc đang chạy", middle("robot_lech_lenh")],
                    ["Như trên, mức 95%", middle("robot_lech_lenh_p95")],
                    ["Đầu kẹp lệch tâm hộp lúc bắt đầu kẹp (mặt bàn)", middle("kep_lech_hop")],
                    ["Hộp lệch tâm đích khi xong (chỉ lần thành công)", middle("dat_lech_dich")]]),
             "## 3. Độ trễ"]
    robot = float(np.median([s["robot_tre"] for s in stats]))
    fps = float(np.median([1 / np.median(np.diff(r["hand_t"])) for r in raws if len(r["hand_t"]) > 10] or [np.nan]))
    smooth = {k: 1000 * (1 - a) / a / fps for k, a in zip(names, m.SMOOTH)}
    ms = lambda key: f"{delay[key]:.0f} ms" if delay else NONE
    rows = [["Camera và màn hình", ms("camera_va_man_hinh_ms"), "Chớp sáng màn hình"],
            ["Theo dõi tay", ms("theo_doi_tay_ms"), "Đo trực tiếp"], ["Vẽ hình mô phỏng", ms("ve_hinh_ms"), "Đo trực tiếp"],
            ["Lọc rung, trái/phải và lên/xuống", f"{smooth['trai_phai']:.0f} ms", f"Tính từ hệ số lọc, {fps:.0f} khung/giây"],
            ["Lọc rung, xa/gần", f"{smooth['xa_gan']:.0f} ms", "Như trên, lọc mạnh hơn"],
            ["Robot theo lệnh", f"{robot:.0f} ms", "So lệnh với trạng thái trong demo"]]
    if delay:
        base = delay["camera_va_man_hinh_ms"] + delay["theo_doi_tay_ms"] + delay["ve_hinh_ms"] + robot
        rows += [["**Tổng ước tính, trái/phải**", f"**{base + smooth['trai_phai']:.0f} ms**", "Cộng các dòng trên"],
                 ["**Tổng ước tính, xa/gần**", f"**{base + smooth['xa_gan']:.0f} ms**", "Cộng các dòng trên"]]
    text += [table(["Khâu", "Độ trễ", "Cách có số này"], rows), "## 4. Lỗi thường gặp"]
    reasons = collections.Counter(str(r["reason"]) for r in raws if not r["success"])
    total = sum(reasons.values())
    text.append(table(["Lý do hỏng", "Số lần", "Tỉ lệ trong các lần hỏng"],
                      [[k or "không ghi", v, f"{100 * v / total:.0f}%"] for k, v in reasons.most_common()])
                if total else "Chưa ghi lần hỏng nào.")
    text += ["## 5. Từng lần thử",
             table(["#", "File", "Kết quả", "Tự kẹp", "Giây", "Kẹp lệch hộp (mm)", "Đặt lệch đích (mm)", "Lý do hỏng"],
                   [[i + 1, f.stem, "Đạt" if r["success"] else "Hỏng", "Có" if r["helped"] else "Không", f"{s['giay']:.0f}",
                     *(f"{s[k]:.0f}" if k in s else "-" for k in ("kep_lech_hop", "dat_lech_dich")), str(r["reason"]) or "-"]
                    for i, (f, r, s) in enumerate(zip(files, raws, stats))])]
    out = ROOT / "docs/bao_cao/bang_so_lieu.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n\n".join(text) + "\n", encoding="utf-8")
    print("\n\n".join(text), f"\n\nĐã ghi {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
