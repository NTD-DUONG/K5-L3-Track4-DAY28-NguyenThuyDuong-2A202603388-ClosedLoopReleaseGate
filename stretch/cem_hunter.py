"""ST2. Chạy bằng python -m stretch.cem_hunter."""
from itertools import product
from pathlib import Path
import csv

import numpy as np
from matplotlib.figure import Figure

from lib import sim
from starter.scenarios import min_ttc

OUT = Path(__file__).resolve().parent
LOW = np.array([1.5, 1.0, 0.0])
HIGH = np.array([2.5, 3.5, 0.8])
SEED = 28
BATCH, ROUNDS, ELITE = 20, 6, 4
BUDGET = BATCH * ROUNDS


def evaluate(point):
    speed, gap, delay = map(float, point)
    sc = dict(v_init=speed, gap_cut=gap, t_cut=2.0, v_lead=0.05, gap_rear=2.6)
    ep = sim.run_episode("PercMLP_plus", sc, follower_mode="reactive", extra_delay_s=delay)
    ttc = min_ttc(ep["gaps_m"], ep["ego_speeds"], ep["lead_speeds"])
    crash = bool(ep["collided"])
    # Tốc độ áp sát lúc chạm giúp phân biệt các ca cùng TTC = 0.
    impact = float(ep["ego_speeds"][-1] - ep["lead_speeds"][-1]) if ep["front_collision"] else 0.0
    return dict(v_init=speed, gap_cut=gap, extra_delay_s=delay, min_ttc=ttc,
                crash=crash, failure=crash or ttc < .4, impact=impact)


def risk(row):
    return row["crash"], row["impact"], -row["min_ttc"]


def cem():
    rng = np.random.default_rng(SEED)
    rows = []
    for iteration in range(ROUNDS):
        if iteration == 0:
            points = rng.uniform(LOW, HIGH, (BATCH, 3))
        else:
            points = np.clip(rng.normal(center, spread, (BATCH, 3)), LOW, HIGH)
        batch = [evaluate(point) for point in points]
        rows.extend(batch)
        order = sorted(range(BATCH), key=lambda i: risk(batch[i]), reverse=True)
        elite = points[order[:ELITE]]
        center = elite.mean(axis=0)
        # Duy trì thăm dò ngay cả khi các điểm tốt nhất nằm sát biên.
        spread = np.maximum(elite.std(axis=0), .05 * (HIGH - LOW))
    return rows


def compare():
    # Cùng seed cho 20 điểm khởi đầu trùng nhau, sau đó hai cách lấy mẫu tách ra.
    rng = np.random.default_rng(SEED)
    uniform = rng.uniform(LOW, HIGH, (BUDGET, 3))
    axes = [np.linspace(lo, hi, n) for lo, hi, n in zip(LOW, HIGH, (5, 6, 4))]
    grid = np.array(list(product(*axes)))
    rng.shuffle(grid)
    return {"CEM": cem(), "Monte Carlo": [evaluate(p) for p in uniform],
            "Grid": [evaluate(p) for p in grid]}


def save(trials):
    fig = Figure(figsize=(8, 3.8), layout="constrained")
    ax = fig.subplots()
    with (OUT / "trials.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=["method", "call", *trials["CEM"][0]])
        writer.writeheader()
        for (name, rows), color in zip(trials.items(), ("#008477", "#345680", "#bd5529")):
            assert len(rows) == BUDGET
            for i, row in enumerate(rows, 1):
                writer.writerow(dict(method=name, call=i, **row))
            hits = np.array([r["failure"] for r in rows])
            first = int(hits.argmax()) + 1 if hits.any() else None
            print(name, "first", first, "hits", hits.sum(), "crashes", sum(r["crash"] for r in rows),
                  "batches", hits.reshape(ROUNDS, BATCH).sum(axis=1), "worst", max(rows, key=risk))
            ax.step(range(BUDGET + 1), np.r_[0, hits.cumsum()], where="post",
                    color=color, label=name, linewidth=2)
    ax.set(xlabel="Số lượt mô phỏng", ylabel="Số lượt nguy hiểm tích lũy", xlim=(0, BUDGET))
    ax.set_ylim(bottom=0)
    ax.grid(axis="y", alpha=.2)
    ax.legend(frameon=False)
    fig.savefig(OUT / "cem.png", dpi=160)


if __name__ == "__main__":
    save(compare())
