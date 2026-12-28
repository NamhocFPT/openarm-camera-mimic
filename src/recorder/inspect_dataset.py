"""Xem nhanh một dataset LeRobot v3.0: python inspect_dataset.py <thư mục>"""
import json
import pathlib
import sys
import numpy as np
import pandas as pd

root = pathlib.Path(sys.argv[1])
info = json.loads((root / "meta/info.json").read_text())
print(f"Phiên bản {info['codebase_version']}, {info['total_episodes']} demo, {info['fps']} khung/giây")
for name, f in info["features"].items():
    print(f"  {name}: {f['dtype']} {f['shape']}")
print("\nThứ tự số trong action:", info["features"]["action"].get("names"))
data = pd.read_parquet(sorted((root / "data").rglob("*.parquet"))[0])
part = data[data.episode_index == data.episode_index.min()].sort_values("frame_index")
frame = part.iloc[len(part) // 2]
print(f"\nDemo đầu tiên: {len(part)} khung, {part.timestamp.iloc[-1]:.1f} giây. Khung giữa, t = {frame.timestamp:.2f} s")
for name in ("observation.state", "action"):
    if name in part:
        print(f"  {name}: {np.round(np.asarray(frame[name], dtype=float), 2)}")
tasks = root / "meta/tasks.parquet"
print("\nCâu lệnh:")
print(pd.read_parquet(tasks).reset_index().to_string() if tasks.exists() else (root / "meta/tasks.jsonl").read_text()[:500])
