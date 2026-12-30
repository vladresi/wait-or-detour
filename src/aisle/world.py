"""A small warehouse with carts that come out of a niche, block the aisle and go back."""
import math
from dataclasses import dataclass, field

import numpy as np
from scipy.ndimage import distance_transform_edt

from .plan import astar

CELL = 0.25
ROWS, COLS = 26, 36
AISLES = [0, 6, 12, 18, 24]      # first row of each horizontal aisle, two cells wide
FINE = 10                        # distance-field samples per cell
ROBOT_R, CART_R = 0.08, 0.15     # m
CART_V = 0.3                     # m/s, also the speed bound known to the robot
SPREAD = 0.25                    # log-normal spread of the blocking time


def segment_distance(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    d2 = dx * dx + dy * dy
    t = min(1.0, max(0.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / d2)) if d2 else 0.0
    return math.hypot(a[0] + t * dx - p[0], a[1] + t * dy - p[1])


def centre(cell):
    return (cell[1] + 0.5) * CELL, (cell[0] + 0.5) * CELL


def cell_at(x, y):
    return min(ROWS - 1, max(0, int(y / CELL))), min(COLS - 1, max(0, int(x / CELL)))


@dataclass
class Cart:
    x: float
    home: float          # y inside the niche
    stop: float          # y where it blocks the aisle
    aisle: float         # y of the aisle centre line
    trigger: float       # it starts when the robot is this close to the stopping point
    duration: float
    y: float = 0.0
    phase: str = "home"
    left: float = 0.0
    held: float = 0.0
    blocked: bool = False   # it did reach its stopping point

    def blocks(self, y=None):
        return abs((self.y if y is None else y) - self.aisle) < 0.13

    def remaining(self):
        """True time until the aisle is free again (only the oracle may ask)."""
        back = max(0.0, 0.13 - abs(self.stop - self.aisle)) / CART_V
        if self.phase == "out":
            return abs(self.stop - self.y) / CART_V + self.duration + back
        if self.phase == "stay":
            return self.left + back
        return max(0.0, 0.13 - abs(self.y - self.aisle)) / CART_V if self.blocks() else 0.0

    def step(self, dt, robot):
        if self.phase == "home" and self.left == 0 and math.dist(robot, (self.x, self.stop)) < self.trigger:
            self.phase = "out"
        if self.phase in ("out", "back"):
            target = self.stop if self.phase == "out" else self.home
            y = self.y + max(-CART_V * dt, min(CART_V * dt, target - self.y))
            # whoever pushes the cart stops in front of a robot, so low distances come from the robot
            gap = math.dist(robot, (self.x, y)) - ROBOT_R - CART_R
            if gap < (0.06 if self.phase == "out" else 0.0) and gap < math.dist(robot, (self.x, self.y)) - ROBOT_R - CART_R:
                self.held += dt
                if self.held > 1.0:      # after a second it gives way and goes back
                    self.phase = "back"
                return
            self.y = y
            if abs(y - target) < 1e-9:
                self.blocked |= self.phase == "out"
                self.phase, self.left = ("stay", self.duration) if self.phase == "out" else ("done", 1.0)
        elif self.phase == "stay":
            self.left -= dt
            if self.left <= 0:
                self.phase = "back"


@dataclass
class World:
    free: np.ndarray
    start: tuple
    goal: tuple
    carts: list
    cells: list = field(init=False)
    clear: np.ndarray = field(init=False)
    lines: dict = field(default_factory=dict)
    paths: dict = field(default_factory=dict)

    def __post_init__(self):
        self.cells = self.free.tolist()
        fine = np.pad(np.kron(self.free, np.ones((FINE, FINE), bool)), 1)
        # the transform measures to the centre of the nearest occupied sample, half a sample too far
        self.clear = np.maximum(distance_transform_edt(fine) - 0.5, 0) * CELL / FINE

    def clearance(self, x, y):
        """Distance to the nearest rack or wall."""
        r = np.minimum(np.maximum(np.asarray(y) * (FINE / CELL) + 0.5, 0), ROWS * FINE)
        c = np.minimum(np.maximum(np.asarray(x) * (FINE / CELL) + 0.5, 0), COLS * FINE)
        i, j = r.astype(int), c.astype(int)
        a, b, f = r - i, c - j, self.clear
        return (1 - a) * ((1 - b) * f[i, j] + b * f[i, j + 1]) + a * ((1 - b) * f[i + 1, j] + b * f[i + 1, j + 1])

    def open_line(self, a, b, room):
        """Does a disc of radius `room` fit all along the segment? Racks never move, so answers are kept."""
        key = (a, b, room)
        if key not in self.lines:
            t = np.linspace(0, 1, max(2, int(math.dist(a, b) / 0.03)))
            self.lines[key] = bool((self.clearance(a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])) > room).all())
        return self.lines[key]

    def sees(self, a, b, reach=3.0):
        d = math.dist(a, b)
        if d > reach:
            return False
        t = np.linspace(0, 1, max(2, int(d / 0.04)))
        return bool((self.clearance(a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])) > 0.03).all())


def blocking_time(rng, nominal):
    return float(nominal * rng.lognormal(0, SPREAD))


def make_world(seed, nominal):
    """Layout, trip and carts depend only on the seed; `nominal` only scales the blocking times."""
    rng = np.random.default_rng([75, seed])
    crossings = [0, int(rng.integers(9, 14)), int(rng.integers(21, 26)), 34]
    free = np.zeros((ROWS, COLS), bool)
    for r in AISLES:
        free[r:r + 2] = True
    for c in crossings:
        free[:, c:c + 2] = True
    start = (int(rng.integers(ROWS)), int(rng.integers(2)))
    goal = (int(rng.integers(ROWS)), 34 + int(rng.integers(2)))
    path = astar(free.tolist(), start, goal)[0]
    segments = [(a, k) for a in range(5) for k in range(3)]
    inside = lambda a, k: sum(r // 6 == a and r % 6 < 2 and crossings[k] + 2 <= c < crossings[k + 1] for r, c in path)
    on_path = [s for s in segments if inside(*s) >= 5]
    others = [s for s in segments if s not in on_path]
    chosen = on_path + [others[i] for i in rng.choice(len(others), 4, replace=False)]
    carts, used = [], np.zeros_like(free)
    for a, k in chosen:
        for _ in range(50):
            c = int(rng.integers(crossings[k] + 4, crossings[k + 1] - 3))
            up = bool(rng.integers(2)) if 0 < a < 4 else a == 0
            rows = slice(AISLES[a] + 2, AISLES[a] + 5) if up else slice(AISLES[a] - 3, AISLES[a])
            rack = slice(AISLES[a] + 2, AISLES[a] + 6) if up else slice(AISLES[a] - 4, AISLES[a])
            if not used[rack, c - 1:c + 3].any():
                break
        else:
            continue
        free[rows, c:c + 2] = used[rows, c:c + 2] = True
        middle = (AISLES[a] + 1) * CELL
        home = middle + (0.75 if up else -0.75)
        carts.append(Cart((c + 1) * CELL, home, middle + float(rng.uniform(-0.04, 0.04)), middle,
                          float(rng.uniform(0.5, 2.0)), blocking_time(rng, nominal), home))
    return World(free, start, goal, carts)


def history(seed, share_long=0.5, n=200, censored=0.25):
    """Past blockages the robot has on record. Some were not watched until the end."""
    rng = np.random.default_rng([7500, seed])
    total = np.array([blocking_time(rng, 15 if rng.random() < share_long else 2) for _ in range(n)]) + 2 * 0.13 / CART_V
    cut = np.where(rng.random(n) < censored, rng.uniform(0, 1, n) * total, np.inf)
    return np.minimum(total, cut), cut > total
