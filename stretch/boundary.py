"""Đối chứng bổ sung ST2. Chạy bằng python -m stretch.boundary."""
import csv
from itertools import product

import numpy as np

from stretch.cem_hunter import OUT, BUDGET, evaluate, risk

# Cùng 120 điểm cho hai cách tìm kiếm. Chỉ thay thứ tự truy vấn.
SHAPE = (3, 10, 4)
INDEX = np.array(list(product(*(range(n) for n in SHAPE))))
POINTS = np.array(list(product(np.linspace(1.5, 2.5, 3), np.linspace(1.6, 4.3, 10),
                               np.linspace(0, .8, 4))))
assert len(POINTS) == BUDGET
METHODS = ("CEM+neighbor", "CEM", "Grid shuffled", "Grid+neighbor", "Grid ordered")


def search(method, seed, log):
    rng = np.random.default_rng(seed)
    remaining = list(range(BUDGET))
    if method == "Grid shuffled":
        rng.shuffle(remaining)
    seen = {}
    adaptive = method.startswith("CEM")
    first_crash = None

    def probe(i):
        nonlocal first_crash
        remaining.remove(i)
        row = evaluate(POINTS[i])
        seen[i] = row
        if row["crash"] and first_crash is None:
            first_crash = len(seen)
        log.writerow([method, seed, len(seen), *POINTS[i], int(row["crash"]), row["min_ttc"]])
        # Hai ô kề nhau theo khoảng hở, cùng tốc độ và độ trễ.
        for j in (i - SHAPE[2], i + SHAPE[2]):
            if j in seen and INDEX[j, 0] == INDEX[i, 0]:
                left, right = sorted((i, j))
                if seen[left]["crash"] and not seen[right]["crash"]:
                    return (len(seen), first_crash, *POINTS[left], POINTS[right, 1])
        return None

    center = None
    while remaining:
        if method in ("Grid shuffled", "Grid ordered"):
            result = probe(remaining[0])
            if result:
                return result
            continue
        weights = None
        if adaptive and center is not None:
            distance = (INDEX[remaining] - center) / spread
            weights = np.exp(-.5 * np.sum(distance**2, axis=1))
            weights = .9 * weights / weights.sum() + .1 / len(remaining)
        batch = rng.choice(remaining, size=min(8, len(remaining)), replace=False, p=weights)
        for i in batch:
            result = probe(i)
            if result:
                return result
        elite = sorted(batch, key=lambda i: risk(seen[i]), reverse=True)[:2]
        center = INDEX[elite].mean(axis=0)
        spread = np.maximum(INDEX[elite].std(axis=0), .75)
        if not method.endswith("+neighbor"):
            continue
        # Sau va chạm, dò tăng khoảng hở. Mọi lần dò đều tính vào ngân sách.
        for i in elite:
            while seen[i]["crash"] and INDEX[i, 1] < SHAPE[1] - 1:
                i += SHAPE[2]
                if i in remaining:
                    result = probe(i)
                    if result:
                        return result
    return (None, first_crash, None, None, None, None)


def main():
    with (OUT / "boundary_trials.csv").open("w", newline="") as stream, (
        OUT / "boundary.csv"
    ).open("w", newline="") as summary:
        log = csv.writer(stream)
        log.writerow(["method", "seed", "call", "v_init", "gap_cut", "extra_delay_s", "crash", "min_ttc"])
        writer = csv.writer(summary)
        writer.writerow(["method", "seed", "calls", "first_crash", "v_init", "gap_crash", "delay", "gap_clear"])
        for method in METHODS:
            calls = []
            for seed in ([0] if method == "Grid ordered" else range(20)):
                result = search(method, seed, log)
                writer.writerow([method, seed, *result])
                calls.append(result[0])
            print(method, calls, "median", np.median(calls) if all(calls) else "incomplete")


if __name__ == "__main__":
    main()
