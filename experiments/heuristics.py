"""What the direction factor of the paper does to the search. uv run python experiments/heuristics.py

500 random 30 x 30 maps with 25% obstacles, from corner to corner, like the first map of the paper.
"""
from pathlib import Path

import numpy as np

from aisle.article import deviation, heuristic, k_dir, manhattan
from aisle.plan import astar, jps

RESULTS = Path(__file__).resolve().parents[1] / "results"
N, GOAL = 30, (29, 29)


def main():
    factors = {k_dir(deviation((r, c), (0, 0))) for r in range(-200, 201) for c in range(-200, 201) if r or c}
    rng, rows = np.random.default_rng(0), []
    searches = {
        "Shortest path (JPS, octile distance)": lambda f: jps(f, (0, 0), GOAL),
        "JPS, Manhattan distance (eq. 2)": lambda f: jps(f, (0, 0), GOAL, h=lambda n, _: manhattan(n, GOAL)),
        "JPS, Manhattan distance times 0.85": lambda f: jps(f, (0, 0), GOAL, h=lambda n, _: 0.85 * manhattan(n, GOAL)),
        "JPS, eqs. 3 to 9 as printed": lambda f: jps(f, (0, 0), GOAL, h=heuristic((0, 0), GOAL)),
        "JPS, deviation from the search direction": lambda f: jps(f, (0, 0), GOAL, h=heuristic((0, 0), GOAL, True)),
        "A*, octile distance": lambda f: astar(f, (0, 0), GOAL),
    }
    while len(rows) < 500:
        free = rng.random((N, N)) > 0.25
        free[0, 0] = free[GOAL] = True
        found = [s(free.tolist()) for s in searches.values()]
        if found[0][0]:
            rows.append([f[1:] for f in found])
    data = np.array(rows)
    length, nodes = data[..., 0], data[..., 1]
    out = ["# The direction factor of the paper", "",
           f"Values that eq. 6 takes over all {401 ** 2 - 1:,} offsets between a node and the goal: {', '.join(f'{k:.2f}' for k in sorted(factors))}.", "",
           "500 random 30 x 30 maps, 25% obstacles, corner to corner, before nodes are removed.", "",
           "| Search | Mean extra length over the shortest path | Longest extra | Mean expanded nodes |", "|---|---|---|---|"]
    for i, name in enumerate(searches):
        extra = length[:, i] / length[:, 0] - 1
        out.append(f"| {name} | {100 * extra.mean():.1f}% | {100 * extra.max():.1f}% | {nodes[:, i].mean():.0f} |")
    (RESULTS / "heuristics.md").write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
