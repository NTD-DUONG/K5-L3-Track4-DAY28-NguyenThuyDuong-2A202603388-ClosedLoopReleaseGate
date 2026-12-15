"""ST1. Chạy từ gốc repo bằng python -m stretch.cluster_bootstrap."""
from pathlib import Path
import json

import numpy as np
from matplotlib.figure import Figure

from lib import sim
from lib.io import load_pack
from starter.diagnosis import scene_cluster_bootstrap_ci

OUT = Path(__file__).resolve().parent
N_BOOT, SEED = 10000, 13


def episode_bootstrap_ci(success):
    rng = np.random.default_rng(SEED)
    rates = rng.choice(success, size=(N_BOOT, len(success)), replace=True).mean(axis=1)
    return np.quantile(rates, [0.025, 0.975])


def compare(data):
    ids = data["cluster_id"]
    scenes, counts = np.unique(ids, return_counts=True)
    if len(scenes) != 15 or not np.all(counts == 4):
        raise ValueError("ST1 cần 15 cảnh, mỗi cảnh 4 lượt")
    scenarios = [
        {key: float(data[key][i]) for key in ("v_init", "t_cut", "gap_cut", "v_lead", "gap_rear")}
        for i in range(len(ids))
    ]
    results = {}
    for name, planner, detector in [
        ("v1", "SafeRule", "v1"),
        ("v2_monolith", "PercMLP", "v2"),
        ("v2_staged_patch", "PercMLP_plus", "v2_patched"),
    ]:
        success = np.array([
            sim.run_episode(planner, sc, follower_mode="reactive",
                            det_detect_delay_s=float(data[detector + "_delay"][i]),
                            det_missed=bool(data[detector + "_missed"][i]))["success"]
            for i, sc in enumerate(scenarios)
        ], dtype=float)
        episode = episode_bootstrap_ci(success)
        cluster = scene_cluster_bootstrap_ci(success, ids, n_boot=N_BOOT, seed=SEED)
        results[name] = {
            "successes_by_scene": [int(success[ids == cid].sum()) for cid in scenes],
            "rate": float(success.mean()),
            "episode": episode.tolist(), "cluster": list(cluster),
            "width_pp": [round(100 * (hi - lo), 4) for lo, hi in (episode, cluster)],
        }
    return results


def plot(results):
    fig = Figure(figsize=(8, 3.5), layout="constrained")
    ax = fig.subplots()
    y = np.arange(len(results))
    for i, (label, color) in enumerate([("Từng lượt", "#345680"), ("Cụm cảnh", "#008477")]):
        widths = [r["width_pp"][i] for r in results.values()]
        bars = ax.barh(y + (i - .5) * .35, widths, .31, color=color, label=label)
        ax.bar_label(bars, fmt="%.2f", padding=4)
    ax.set_yticks(y, list(results))
    ax.invert_yaxis()
    ax.margins(x=.18)
    ax.set_xlabel("Độ rộng khoảng tin cậy 95% (điểm phần trăm)")
    ax.legend(loc="lower right", frameon=False)
    fig.savefig(OUT / "bootstrap.png", dpi=160)


if __name__ == "__main__":
    pack = load_pack(OUT.parent / "data" / "my_data")
    results = compare(pack.scenarios)
    report = dict(mshv=pack.meta["mshv"], n_boot=N_BOOT, seed=SEED, results=results)
    (OUT / "bootstrap.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(results)
    plot(results)
