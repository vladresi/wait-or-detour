"""Webots against the 2-D study. uv run python webots/compare.py"""
import csv
import sys
from pathlib import Path

import numpy as np
from scipy.stats import wilcoxon

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments"))
from analyze import CONDITIONS, holm, ratio_ci  # noqa: E402

METHODS = ("JPS-DWA adaptive", "JPS-DWA replanning", "Proposed")


def read(name):
    return list(csv.DictReader(open(ROOT / "results" / name, encoding="utf-8")))


def main():
    webots = {(r["method"], int(r["nominal"]), round(1000 * float(r["latency"])), int(r["seed"])): r for r in read("webots_trips.csv")}
    flat = {(r["method"], int(r["blocking_s"]), int(r["latency_ms"]), int(r["seed"])): r for r in read("trips.csv") if r["share_long"] == "0.5"}
    seeds = sorted({k[3] for k in webots})
    get = lambda data, m, c, col: np.array([float(data[(m, *c, s)][col]) for s in seeds])
    out = ["# Webots", "", f"The same {len(seeds)} routes and the same decision code as in the 2-D study, now with wheels, contact and friction. Carts are found by a lidar with 1 cm of noise.", "",
           "| Blocking, latency | Method | Median time (s) | in 2-D | Route changes / km | in 2-D | Violations / km | in 2-D | Smallest gap (cm) |", "|---|---|---|---|---|---|---|---|---|"]
    for c in CONDITIONS:
        for m in METHODS:
            cells = [f"{np.median(get(d, m, c, 'time_s')):.1f}" for d in (webots, flat)]
            for col in ("changes", "violations"):
                cells += [f"{get(d, m, c, col).sum() / get(d, m, c, 'driven_m').sum() * 1000:.0f}" for d in (webots, flat)]
            out.append(f"| {c[0]} s, {c[1]} ms | {m} | {' | '.join(cells)} | {get(webots, m, c, 'min_gap_cm').min():.1f} |")
    every = list(webots.values())
    gap = np.array([abs(float(r["time_s"]) - float(flat[k]["time_s"])) for k, r in webots.items()])
    out += ["", f"{sum(r['reached'] == 'True' for r in every)} of {len(every)} trips arrived, {sum(int(r['crashes']) for r in every)} physical contacts. "
            f"Trip time differs from the 2-D study by {np.median(gap):.1f} s (median), {np.percentile(gap, 95):.1f} s (95th percentile), {gap.max():.1f} s at most.",
            f"Lidar error of the cart position: {np.mean([float(r['sighting_error_cm']) for r in every]):.2f} cm on average, {max(float(r['worst_error_cm']) for r in every):.1f} cm at worst.", "",
            "## Hypotheses", "", "Ratio = proposed / comparison, paired bootstrap over routes. p: Wilcoxon, Holm-adjusted over the four conditions.", "",
            "| Comparison | Condition | Webots | 95% interval | p | 2-D |", "|---|---|---|---|---|---|"]
    for label, other, col, stat in [("H2 median time vs JPS-DWA adaptive", "JPS-DWA adaptive", "time_s", np.median),
                                    ("Median time vs JPS-DWA replanning", "JPS-DWA replanning", "time_s", np.median),
                                    ("Violations vs JPS-DWA adaptive", "JPS-DWA adaptive", "violations", np.sum),
                                    ("Violations vs JPS-DWA replanning", "JPS-DWA replanning", "violations", np.sum)]:
        p = holm(np.array([1.0 if np.allclose(a := get(webots, "Proposed", c, col), b := get(webots, other, c, col)) else wilcoxon(a, b).pvalue for c in CONDITIONS]))
        for group, conds in [(f"{c[0]} s, {c[1]} ms", [c]) for c in CONDITIONS] + [("2 s, both", CONDITIONS[:2]), ("15 s, both", CONDITIONS[2:]), ("all", CONDITIONS)]:
            pair = [[np.column_stack([get(d, m, c, col) for c in conds]) for m in ("Proposed", other)] for d in (webots, flat)]
            r, lo, hi = ratio_ci(*pair[0], stat)
            out.append(f"| {label} | {group} | {r:.2f} | {lo:.2f} to {hi:.2f} | {f'{p[CONDITIONS.index(conds[0])]:.2g}' if len(conds) == 1 else ''} | {ratio_ci(*pair[1], stat, 10)[0]:.2f} |")
    out += ["", "## Braking from 0.35 m/s", "", "The driving program slows the wheels by 0.8 m/s² and its safety check relies on that. Stopping distance at exactly 0.8 m/s²: 7.7 cm.", "",
            "| Wheel friction | Load | Normal braking: distance (cm) | Mean deceleration (m/s²) | Wheels stopped at once: distance (cm) | Mean deceleration (m/s²) |", "|---|---|---|---|---|---|"]
    rows = read("webots_brake.csv")
    for a, b in zip(rows[::2], rows[1::2]):
        out.append(f"| {a['friction']} | {a['load']} | {float(a['distance_cm']):.1f} | {float(a['deceleration']):.2f} | {float(b['distance_cm']):.1f} | {float(b['deceleration']):.2f} |")
    (ROOT / "results/webots.md").write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
