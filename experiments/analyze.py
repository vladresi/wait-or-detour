"""Tables, tests and figures from results/trips.csv. uv run python experiments/analyze.py"""
import collections
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import friedmanchisquare, wilcoxon

from aisle.robot import BRAKE, DT, MARGIN, V_MAX
from aisle.world import CART_V

RESULTS = Path(__file__).resolve().parents[1] / "results"
INK, SOFT, GRID, BLUE, ORANGE, GREY = "#191919", "#666666", "#e4e4e4", "#257de0", "#f47230", "#a9adb3"
CONDITIONS = [(2, 50), (2, 250), (15, 50), (15, 250)]
MAIN = ["A*-DWA", "JPS-DWA adaptive", "Proposed"]
ORDER = MAIN + ["JPS-DWA replanning", "no hysteresis", "no duration estimate", "fixed-horizon check", "Timeout rule", "Oracle"]
rng = np.random.default_rng(0)


def load():
    data = collections.defaultdict(dict)
    for r in csv.DictReader(open(RESULTS / "trips.csv", encoding="utf-8")):
        fits = (r["share_long"] == "0.9") == (r["blocking_s"] == "15")
        name = r["method"] if r["share_long"] == "0.5" else "Proposed, right records" if fits else "Proposed, wrong records"
        data[name, int(r["blocking_s"]), int(r["latency_ms"])][int(r["seed"])] = r
    seeds = sorted(next(iter(data.values())))
    return lambda name, cond, col: np.array([float(data[(name, *cond)][s][col] == "True" if col == "reached" else data[(name, *cond)][s][col]) for s in seeds])


def ratio_ci(top, bottom, stat, n=4000):
    """Paired bootstrap over routes; `top` and `bottom` have one row per route."""
    pick = rng.integers(0, len(top), (n, len(top)))
    a, b = stat(top[pick], (1, 2)), stat(bottom[pick], (1, 2))
    with np.errstate(divide="ignore", invalid="ignore"):
        r = a / b
    return stat(top, (0, 1)) / max(stat(bottom, (0, 1)), 1e-9), *np.nanpercentile(r, [2.5, 97.5])


def holm(p):
    order, out, worst = np.argsort(p), np.empty(len(p)), 0
    for rank, i in enumerate(order):
        worst = max(worst, min(1, p[i] * (len(p) - rank)))
        out[i] = worst
    return out


def paired(get, a, b, col):
    """Two-sided Wilcoxon for each condition, Holm-adjusted over the four."""
    p = [1.0 if np.allclose(get(a, c, col), get(b, c, col)) else wilcoxon(get(a, c, col), get(b, c, col)).pvalue for c in CONDITIONS]
    return holm(np.array(p))


def oldest_observation(gap):
    """Largest age (s) of a cart sighting that still leaves room to stop, driving head-on at top speed."""
    stop = V_MAX / BRAKE
    return (gap - MARGIN - V_MAX * stop / 2 - CART_V * stop) / (V_MAX + CART_V) - DT


def main():
    get = load()
    names = ORDER + ["Proposed, right records", "Proposed, wrong records"]
    out = ["# Results", "", "30 paired routes per condition. Route changes and violations are totals per km driven.", ""]
    for c in CONDITIONS:
        out += [f"## Blocking about {c[0]} s, latency {c[1]} ms", "",
                "| Method | Arrived | Median time (s) | Mean time (s) | Route changes / km | Violations / km | Smallest gap (cm) |", "|---|---|---|---|---|---|---|"]
        for n in names:
            km = get(n, c, "driven_m").sum() / 1000
            t = get(n, c, "time_s")
            out.append(f"| {n} | {get(n, c, 'reached').sum():.0f}/30 | {np.median(t):.1f} | {t.mean():.1f} | {get(n, c, 'changes').sum() / km:.0f} | {get(n, c, 'violations').sum() / km:.0f} | {get(n, c, 'min_gap_cm').min():.1f} |")
        f = [friedmanchisquare(*[get(n, c, col) for n in MAIN]).pvalue for col in ("time_s", "changes")]
        out += ["", f"Friedman over the three main methods: time p = {f[0]:.2g}, route changes p = {f[1]:.2g}.", ""]

    out += ["## Hypotheses of the report", "", "Ratio = proposed / comparison, 95% interval from a paired bootstrap over routes. p: Wilcoxon, Holm-adjusted over the four conditions.", "",
            "| Hypothesis | Condition | Ratio | 95% interval | p |", "|---|---|---|---|---|"]
    tests = [("H1 route changes vs no hysteresis (target 0.50)", "no hysteresis", "changes", np.sum),
             ("H1 route changes vs JPS-DWA replanning (target 0.50)", "JPS-DWA replanning", "changes", np.sum),
             ("H2 median time vs JPS-DWA adaptive (target 0.85)", "JPS-DWA adaptive", "time_s", np.median),
             ("H2 median time vs JPS-DWA replanning", "JPS-DWA replanning", "time_s", np.median),
             ("H2 median time vs no duration estimate", "no duration estimate", "time_s", np.median),
             ("H3 violations vs fixed-horizon check (target 0.20)", "fixed-horizon check", "violations", np.sum),
             ("H3 violations vs JPS-DWA adaptive (target 0.20)", "JPS-DWA adaptive", "violations", np.sum),
             ("H3 violations vs JPS-DWA replanning", "JPS-DWA replanning", "violations", np.sum),
             ("Time vs timeout rule", "Timeout rule", "time_s", np.median),
             ("Time: braking check vs fixed-horizon check", "fixed-horizon check", "time_s", np.median)]
    for label, other, col, stat in tests:
        p = paired(get, "Proposed", other, col)
        for group, conds in [(f"{c[0]} s, {c[1]} ms", [c]) for c in CONDITIONS] + [("2 s, both", CONDITIONS[:2]), ("15 s, both", CONDITIONS[2:]), ("all", CONDITIONS)]:
            a, b = (np.column_stack([get(n, c, col) for c in conds]) for n in ("Proposed", other))
            r, lo, hi = ratio_ci(a, b, stat)
            out.append(f"| {label} | {group} | {r:.2f} | {lo:.2f} to {hi:.2f} | {f'{p[CONDITIONS.index(conds[0])]:.2g}' if len(conds) == 1 else ''} |")
    for other in ("JPS-DWA adaptive", "JPS-DWA replanning", "no duration estimate"):
        p = paired(get, "Proposed, right records", other, "time_s")
        for i, c in enumerate(CONDITIONS):
            r, lo, hi = ratio_ci(get("Proposed, right records", c, "time_s")[:, None], get(other, c, "time_s")[:, None], np.median)
            out.append(f"| H2 with records from the right site, vs {other} | {c[0]} s, {c[1]} ms | {r:.2f} | {lo:.2f} to {hi:.2f} | {p[i]:.2g} |")
    out += ["", "## Mean time when both kinds of blockage are equally common", "", "| Method | Mean time (s) |", "|---|---|"]
    out += [f"| {n} | {np.mean([get(n, c, 'time_s').mean() for c in CONDITIONS]):.1f} |" for n in names]
    out += ["", "## Search effort", "", "Expanded nodes per trip, all conditions: " + ", ".join(
        f"{n} {np.mean([get(n, c, 'expanded').mean() for c in CONDITIONS]):.0f}" for n in ("A*-DWA", "JPS-DWA replanning", "JPS-DWA adaptive")) + "."]
    out += ["", "## How old may a sighting be?", "", f"Robot at {V_MAX} m/s, braking at {BRAKE} m/s², cart approaching head-on at up to {CART_V} m/s, {100 * MARGIN:.0f} cm left at the end.", "",
            "| Free distance to the cart (m) | Oldest usable sighting (s) |", "|---|---|"]
    out += [f"| {g:g} | {f'{a:.2f}' if (a := oldest_observation(g)) > 0 else 'none, slow down first'} |" for g in (0.2, 0.3, 0.4, 0.5, 0.75, 1.0, 1.5)]
    (RESULTS / "summary.md").write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(out))

    plt.rcParams.update({"font.family": "Segoe UI", "font.size": 10, "text.color": INK, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": INK})
    fig, axes = plt.subplots(1, 2, figsize=(11, 5.0), sharey=True, sharex=True)
    for ax, d in zip(axes, (2, 15)):
        for y, n in enumerate(ORDER[::-1]):
            t = np.concatenate([get(n, (d, l), "time_s") for l in (50, 250)])
            color = BLUE if n == "Proposed" else ORANGE if n == "JPS-DWA adaptive" else GREY
            ax.scatter(t, y + rng.uniform(-0.16, 0.16, len(t)), s=9, color=color, alpha=0.35, linewidths=0)
            ax.plot([np.median(t)] * 2, [y - 0.3, y + 0.3], color=color, lw=3, solid_capstyle="round")
            ax.text(np.median(t), y + 0.33, f"{np.median(t):.0f}", ha="center", va="bottom", fontsize=9, color=INK)
        ax.set_title(f"Aisle blocked for about {d} s", loc="left", fontsize=11, color=INK)
        ax.set_yticks(range(len(ORDER)), ORDER[::-1])
        ax.set_xlabel("Time to the goal (s)")
        ax.grid(axis="x", color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0)
        ax.set_ylim(-0.5, len(ORDER) - 0.2)
    fig.text(0.01, 0.01, "Dots: single trips, both latencies. Bars and numbers: medians.", fontsize=9, color=SOFT)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(RESULTS / "time.png", dpi=150, facecolor="white")


if __name__ == "__main__":
    main()
