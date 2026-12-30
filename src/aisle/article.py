"""The method of Gao et al. (Mechatronics 118, 103540), written from the equations in the paper.

Lengths are in grid cells, as in the paper (Table 1: resolution 1, perception radius 5).
"""
import math

import numpy as np

MU, RADIUS = 5.0, 5.0                      # Table 1
BASE = np.array([0.45, 0.65, 0.20])        # azimuth, safety distance, velocity
LOW, HIGH = np.array([0.25, 0.35, 0.10]), np.array([0.75, 1.00, 0.55])
WINDOW = 5                                 # path nodes used for the curvature; the paper gives no number


def manhattan(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def k_dir(deviation):
    """Eq. 6: 0.85 up to pi/16, then 0.05 more for every further pi/16, at most 1.20."""
    return 0.85 + 0.05 * min(7, max(0, math.ceil(deviation / (math.pi / 16) - 1e-9) - 1))


def deviation(node, goal):
    """Eqs. 3 to 5: angle between the direction to the goal and the nearest of 16 reference directions."""
    angle = math.atan2(goal[0] - node[0], goal[1] - node[1])
    return min(abs(math.remainder(angle - i * math.pi / 8, 2 * math.pi)) for i in range(16))


def turn(node, goal, parent):
    """Not in the paper: angle between the step just made and the direction to the goal."""
    step = math.atan2(node[0] - parent[0], node[1] - parent[1])
    return abs(math.remainder(math.atan2(goal[0] - node[0], goal[1] - node[1]) - step, 2 * math.pi))


def heuristic(start, goal, intended=False):
    """Eqs. 7 to 9. `intended` measures the deviation from the search direction instead (see README)."""
    whole = manhattan(start, goal) + 1e-9

    def h(node, parent):
        base = manhattan(node, goal)
        fade = 1 - math.exp(-MU * base / whole)
        k = k_dir(turn(node, goal, parent) if intended and parent else deviation(node, goal))
        return base * (1 + fade * (k - 1))
    return h


def prune(points, open_line):
    """Section 2.2.3: skip nodes while the straight line from the last kept node stays free."""
    out, i = [points[0]], 0
    while i < len(points) - 1:
        j = i + 1
        while j + 1 < len(points) and open_line(points[i], points[j + 1]):
            j += 1
        out.append(points[j])
        i = j
    return out


def curvature(nodes):
    """Eq. 23, for path nodes in cells."""
    step = np.diff(np.asarray(nodes, float), axis=0)
    size = np.hypot(*step.T)
    if len(step) < 2:
        return 0.0
    cos = (step[:-1] * step[1:]).sum(axis=1) / (size[:-1] * size[1:])
    return min(1.0, float((np.arccos(np.clip(cos, -1, 1)) / (size[:-1] + size[1:])).mean()))


def weights(kappa, sigma, share):
    """Eqs. 26 to 31: azimuth, safety distance and velocity weight; they add up to 1."""
    w = np.clip(BASE * [0.5 + 0.8 * kappa, 0.3 + 0.7 * sigma, 0.4 + 1.2 * share], LOW, HIGH)
    return w / w.sum()
