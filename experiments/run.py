"""Paired trips for every method, blocking time and latency. uv run python experiments/run.py [--quick]"""
import argparse
import csv
import os
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

from aisle.robot import METHODS, Trip  # noqa: E402
from aisle.world import history, make_world  # noqa: E402

RESULTS = Path(__file__).resolve().parents[1] / "results"


def trip(job):
    seed, nominal, latency, name, share = job
    result = Trip(make_world(seed, nominal), METHODS[name], latency, history(seed, share)).run()
    return dict(seed=seed, blocking_s=nominal, latency_ms=int(latency * 1000), method=name, share_long=share, **result)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--quick", action="store_true")
    p.add_argument("--seeds", type=int, default=30)
    args = p.parse_args()
    seeds = range(4 if args.quick else args.seeds)
    jobs = [(s, d, l, m, 0.5) for s in seeds for d in (2, 15) for l in (0.05, 0.25) for m in METHODS]
    # records from the right site (90% of the same kind) and from the wrong one (90% of the other kind)
    jobs += [(s, d, l, "Proposed", share) for s in seeds for d in (2, 15) for l in (0.05, 0.25) for share in (0.1, 0.9)]
    out = RESULTS / ("quick" if args.quick else "") / "trips.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    begin = time.time()
    with ProcessPoolExecutor(max(1, min(14, (os.cpu_count() or 2) - 4))) as pool:
        rows = list(pool.map(trip, jobs, chunksize=2))
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} trips in {time.time() - begin:.0f} s -> {out}")


if __name__ == "__main__":
    main()
