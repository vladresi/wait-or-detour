"""One trip: sensing with delay, route choice, dynamic window, braking check."""
import math
from collections import deque
from dataclasses import dataclass

import numpy as np

from . import article, survival
from .plan import astar, jps
from .world import CART_R, CART_V, CELL, COLS, ROBOT_R, ROWS, cell_at, centre, segment_distance

DT = 0.05
V_MAX, W_MAX = 0.35, 3.0          # m/s, rad/s (same robot as in the Webots model)
ACC, W_ACC, BRAKE = 0.5, 8.0, 0.8  # assumed; BRAKE is the deceleration the check relies on
MARGIN = 0.05                     # m, distance every method tries to keep
LOOK = 1.0                        # s, fixed horizon of the ordinary check
DECIDE = 4                        # control cycles between two route decisions
TIME_LIMIT = 240.0
TOUCH = CART_R + ROBOT_R


@dataclass(frozen=True)
class Method:
    planner: str = "jps"           # astar | jps | article
    adaptive: bool = True          # local weights follow the obstacle density
    rule: str = "now"              # stay | now | survival | timeout | oracle
    hysteresis: bool = False
    braking: bool = False          # check the whole stopping arc instead of a fixed horizon


METHODS = {
    "A*-DWA": Method("astar", False),
    "JPS-DWA adaptive": Method("article", rule="stay"),   # Gao et al.: one global route, never planned again
    "JPS-DWA replanning": Method(),
    "Proposed": Method(rule="survival", hysteresis=True, braking=True),
    "no hysteresis": Method(rule="survival", braking=True),
    "no duration estimate": Method(hysteresis=True, braking=True),
    "fixed-horizon check": Method(rule="survival", hysteresis=True),
    "Timeout rule": Method(rule="timeout", hysteresis=True, braking=True),
    "Oracle": Method(rule="oracle", hysteresis=True, braking=True),
}
GAIN, REPEATS = 1.0, 3            # hysteresis: a route change is charged 1 s and must win three times in a row


class Route:
    def __init__(self, points):
        points = np.asarray(points, float)
        step = np.hypot(*np.diff(points, axis=0).T)
        keep = np.concatenate(([True], step > 1e-9))
        points = points[keep]
        self.nodes = points
        self.s = np.concatenate(([0.0], np.cumsum(step[step > 1e-9])))
        self.at = np.arange(0, self.s[-1] + 0.05, 0.05).clip(max=self.s[-1])
        self.xy = np.column_stack([np.interp(self.at, self.s, points[:, i]) for i in (0, 1)])
        self.i = 0

    def follow(self, x, y):
        """Advance to the closest sample a short way ahead."""
        ahead = self.xy[self.i:self.i + 12]
        self.i += int(np.hypot(ahead[:, 0] - x, ahead[:, 1] - y).argmin())

    def rest(self):
        return self.xy[self.i:]

    def left(self):
        return self.at[-1] - self.at[self.i]

    def first_hit(self, spots):
        """(distance along the route, spot index) of the first blocked sample."""
        best = None
        for k, spot in spots:
            hit = np.flatnonzero(np.hypot(*(self.rest() - spot).T) < 0.19)
            if len(hit) and (best is None or hit[0] < best[0]):
                best = (int(hit[0]), k)
        return best and (self.at[self.i + best[0]] - self.at[self.i], best[1])


def cells(path):
    """Fill in the cells between two jump points."""
    out = [path[0]]
    for a, b in zip(path, path[1:]):
        n = max(abs(b[0] - a[0]), abs(b[1] - a[1]))
        out += [(a[0] + (b[0] - a[0]) * i // n, a[1] + (b[1] - a[1]) * i // n) for i in range(1, n + 1)]
    return out


def travel_time(points, yaw):
    """Driving time at 95% of top speed plus the turns on the spot at the start."""
    d = points[min(6, len(points) - 1)] - points[0]
    turn = abs(math.remainder(math.atan2(d[1], d[0]) - yaw, 2 * math.pi)) if len(points) > 1 else 0
    return (len(points) - 1) * 0.05 / (0.95 * V_MAX) + max(0, turn - 0.5) / 2.0


def shorten(world, path, here, spots, pull=True):
    """String pulling. Every shortened segment is checked against the full footprint.

    Without `pull` only the first cell centre may be skipped.
    """
    points = [here] + [centre(c) for c in path]
    # already on the way to the second cell: going back to the first centre would lead past the robot again
    if len(points) > 2 and segment_distance(here, points[1], points[2]) < 0.02:
        del points[1]

    def open_line(a, b):
        return world.open_line(a, b, ROBOT_R + 0.06) and all(segment_distance(s, a, b) > 0.21 for _, s in spots)
    out, i = [points[0]], 0
    while i < len(points) - 1:
        reach = 30 if pull else 2 if i == 0 else 1
        j = next((j for j in range(min(len(points) - 1, i + reach), i + 1, -1) if open_line(points[i], points[j])), i + 1)
        out.append(points[j])
        i = j
    return out


class Trip:
    def __init__(self, world, method, latency, past, trace=None):
        self.w, self.m, self.delay, self.trace = world, method, int(round(latency / DT)), trace
        self.km = survival.kaplan_meier(*past)
        self.x, self.y = centre(world.start)
        self.v = self.om = 0.0
        self.t = 0.0
        self.seen = {}              # cart -> [position, time of the scan, blocking since]
        self.scans = deque()
        self.wins, self.candidate = 0, None
        self.expanded = 0
        self.route = self.plan((self.x, self.y), [])
        d = self.route.xy[5] - self.route.xy[0]
        self.yaw = math.atan2(d[1], d[0])
        self.changes = 0

    # --- sensing -----------------------------------------------------------
    def observe(self):
        """Carts in view and their positions. The Webots robot replaces this with its lidar."""
        return {k: (c.x, c.y) for k, c in enumerate(self.w.carts) if self.w.sees((self.x, self.y), (c.x, c.y))}

    def vacant(self, k):
        """Is the place where cart k was last seen in plain view?"""
        return self.w.sees((self.x, self.y), self.seen[k][0])

    def scan(self):
        visible = self.observe()
        empty = [k for k in self.seen if k not in visible and self.vacant(k)]
        self.scans.append((self.t, visible, empty))
        if len(self.scans) <= self.delay:
            return
        stamp, visible, empty = self.scans.popleft()
        for k in empty:
            self.seen.pop(k, None)
        for k, pos in visible.items():
            blocks = self.w.carts[k].blocks(pos[1])
            old = self.seen.get(k)
            since = (old[2] if old and old[2] is not None else stamp) if blocks else None
            self.seen[k] = [pos, stamp, since]

    def spots(self):
        return [(k, s[0]) for k, s in self.seen.items()]

    # --- routes ------------------------------------------------------------
    def plan(self, here, spots):
        blocked = set()
        for _, (sx, sy) in spots:
            r0, c0 = cell_at(sx, sy)
            for r in range(r0 - 2, r0 + 3):
                for c in range(c0 - 2, c0 + 3):
                    if math.dist(centre((r, c)), (sx, sy)) < CART_R + ROBOT_R + 0.02:
                        blocked.add((r, c))
        start = cell_at(*here)
        blocked.discard(start)
        key = (self.m.planner, start, frozenset(blocked))
        if key not in self.w.paths:      # same question, same answer; the nodes still count
            h = article.heuristic(start, self.w.goal) if self.m.planner == "article" else None
            self.w.paths[key] = (astar if self.m.planner == "astar" else jps)(self.w.cells, start, self.w.goal, blocked, h)
        path, _, n = self.w.paths[key]
        self.expanded += n
        if path is None:
            return None
        if self.m.planner == "article":
            return Route(article.prune([centre(c) for c in path], lambda a, b: self.w.open_line(a, b, ROBOT_R + 0.06)))
        return Route(shorten(self.w, cells(path), here, spots, self.m.planner == "jps"))

    def cost(self, route, spots, detour):
        """Estimated time to the goal on `route`, by the rule of this method."""
        through = travel_time(route.rest(), self.yaw)
        hit = route.first_hit(spots)
        if hit is None:
            return through
        if self.m.rule == "now":
            return math.inf
        if detour is None:
            return through
        distance, k = hit
        reach = max(0.0, distance - 0.35) / (0.95 * V_MAX)
        now = travel_time(detour.rest(), self.yaw)
        if self.m.rule == "oracle":
            return through + max(0.0, self.w.carts[k].remaining() - reach)
        stamp, since = self.seen[k][1:3]
        elapsed = 0.0 if since is None else stamp - since
        if self.m.rule == "timeout":
            return through if elapsed < now - through else math.inf
        i = min(len(route.xy) - 1, route.i + int(max(0.0, distance - 0.35) / 0.05))
        there = self.plan(tuple(route.xy[i]), spots)
        yaw = self.yaw if i == route.i else math.atan2(*(route.xy[i] - route.xy[max(0, i - 3)])[::-1])
        later = travel_time(there.xy, yaw) if there else math.inf
        # The charge belongs inside the stopping problem. Waiting includes the option to leave
        # later, so it never looks more than one step worse than leaving now.
        change = GAIN if self.m.hysteresis else 0.0
        return survival.cost_of_waiting(self.km, elapsed, through, reach, now + change, min(later, now + 2 * reach + 3) + change)

    def decide(self):
        if self.m.rule == "stay":
            return
        spots = self.spots()
        here = (self.x, self.y)
        ahead = self.route.first_hit(spots)
        detour = self.plan(here, spots) if spots else None
        options = [detour, self.plan(here, [])]
        options = [r for r in options if r is not None]
        current = self.cost(self.route, spots, detour)
        costs = [self.cost(r, spots, detour) for r in options]
        best = int(np.argmin(costs))
        gain = current - costs[best] - (GAIN if self.m.hysteresis else 0.0) if math.isfinite(costs[best]) else 0.0
        if self.trace is not None and ahead:
            self.trace.append((self.t, current, costs[0]))
        if gain > 0.05:
            self.wins += 1
        else:
            self.wins = 0
        if self.wins >= (REPEATS if self.m.hysteresis else 1):
            self.wins = 0
            new, old = options[best].xy, self.route.rest()
            away = np.hypot(new[:, None, 0] - old[None, :, 0], new[:, None, 1] - old[None, :, 1]).min(axis=1).max()
            self.changes += bool(away > 0.6)
            self.route = options[best]

    # --- local control -----------------------------------------------------
    def target(self, now):
        """The furthest route sample within 25 cm that can be reached straight ahead, not behind a corner."""
        last = len(self.route.xy) - 1
        t = np.linspace(0, 1, 8)
        for i in range(min(self.route.i + 5, last), self.route.i, -1):
            px, py = self.route.xy[i]
            room = self.w.clearance(self.x + t * (px - self.x), self.y + t * (py - self.y)).min() - ROBOT_R
            if room >= min(now + 0.002, 0.03):   # close to a rack, only points that lead away from it
                return px, py
        i = self.route.i
        return self.route.xy[i if math.dist(self.route.xy[i], (self.x, self.y)) > 0.03 else min(i + 1, last)]

    def control(self):
        self.route.follow(self.x, self.y)
        now = float(self.w.clearance(self.x, self.y)) - ROBOT_R
        tx, ty = self.target(now)
        vs = np.unique(np.linspace(max(0, self.v - BRAKE * DT), min(V_MAX, self.v + ACC * DT), 5))
        ws = np.linspace(max(-W_MAX, self.om - W_ACC * DT), min(W_MAX, self.om + W_ACC * DT), 13)
        ws = np.append(ws, 0.0) if ws[0] < 0 < ws[-1] else ws
        v, w = (a.ravel() for a in np.meshgrid(vs, ws))
        t = np.linspace(0.1, LOOK, 10)[:, None]
        px, py = self.arc(v, w, v * t, t)
        rooms = self.w.clearance(px, py) - ROBOT_R
        walls = np.where(t <= v / BRAKE + 0.2, rooms, np.inf).min(axis=0)    # racks do not move: room to stop is enough
        ok = (walls > 0.02) | (v < 1e-9) | ((now > 0) & (rooms.min(axis=0) >= now - 1e-6))
        carts = [(k, s) for k, s in self.seen.items() if self.t - s[1] < 1.0]
        near = np.full(len(v), 1.0)
        for _, (pos, stamp, _) in carts:
            if self.m.braking:
                # drive on for one cycle, then brake at BRAKE along the same curve
                stop = DT + v / BRAKE
                u = np.linspace(0, 1, 8)[:, None] * stop
                b = np.maximum(0, u - DT)
                travelled = v * u - BRAKE * b * b / 2
                gap = np.hypot(*np.subtract(self.arc(v, w, travelled, u), np.array(pos)[:, None, None])) - TOUCH
                safe = (gap > MARGIN + CART_V * (u + self.t - stamp)).all(axis=0)
            else:
                gap = np.hypot(px - pos[0], py - pos[1]) - TOUCH
                safe = (gap > MARGIN).all(axis=0)
            safe |= (np.diff(gap, axis=0) >= -1e-9).all(axis=0) & (gap[0] > 0)   # moving away is always allowed
            gap = gap.min(axis=0)
            ok &= safe | (v < 1e-9)
            near = np.minimum(near, gap)
        if self.m.planner == "article":
            room = np.maximum(0, np.minimum(rooms.min(axis=0), near))     # eq. 20, racks and carts alike
            left = math.dist((self.x, self.y), centre(self.w.goal))       # it slows down near the goal (Figs. 9 and 10)
            ok &= (v <= max(0.1, left)) | (v <= vs[0])
            ok &= (v <= np.sqrt(2 * room * BRAKE)) & (np.abs(w) <= np.sqrt(2 * room * W_ACC)) | (v < 1e-9)
        if not ok.any():
            self.v, self.om = max(0.0, self.v - BRAKE * DT), self.om
            return
        ex, ey = self.arc(v, w, v * 0.5, np.full_like(v, 0.5))
        heading = np.abs(np.remainder(np.arctan2(ty - ey, tx - ex) - self.yaw - w * 0.5 + math.pi, 2 * math.pi) - math.pi)
        if self.m.planner == "article":
            a, b, c = article.weights(*self.surroundings(ok))
            score = a * (1 - heading / math.pi) + b * np.minimum(room / (article.RADIUS * CELL), 1) + c * v / V_MAX
            best = int(np.where(ok, score, -np.inf).argmax())
            self.v, self.om = float(v[best]), float(w[best])
            return
        a, b, c = 1.0, 0.35, 0.15
        if self.m.adaptive:        # dense surroundings: clearance counts more, speed less
            r, q = cell_at(self.x, self.y)
            dense = 1 - self.w.free[max(0, r - 3):r + 4, max(0, q - 3):q + 4].mean()
            b, c = 0.45 - 0.2 * dense, 0.05 + 0.2 * dense
        tight = np.maximum(0, 0.10 - np.minimum(walls, near)) / 0.10
        slow = (heading / math.pi) * a + b * (1 - v / V_MAX) + c * tight + 0.8 * v / V_MAX * (heading > 0.9)
        best = int(np.where(ok, slow, np.inf).argmin())
        self.v, self.om = float(v[best]), float(w[best])

    def surroundings(self, ok):
        """Path curvature, obstacle density and share of admissible commands (eqs. 23 to 25)."""
        k = int(np.searchsorted(self.route.s, self.route.at[self.route.i]))
        half = article.WINDOW // 2
        nodes = self.route.nodes[max(0, k - half):k + half + 1] / CELL
        n = int(article.RADIUS)
        r, c = cell_at(self.x, self.y)
        dr, dc = np.mgrid[-n:n + 1, -n:n + 1]
        inside = np.hypot(dr, dc) <= article.RADIUS
        rr, cc = r + dr[inside], c + dc[inside]
        on_map = (rr >= 0) & (rr < ROWS) & (cc >= 0) & (cc < COLS)
        taken = (~self.w.free[rr[on_map], cc[on_map]]).sum()
        return article.curvature(nodes), min(1.0, taken / (math.pi * article.RADIUS ** 2)), ok.mean()

    def arc(self, v, w, travelled, t):
        """Positions after `travelled` metres on the circle given by v and w (w scales with v while braking)."""
        turn = np.where(v > 1e-6, w / np.maximum(v, 1e-6), 0) * travelled
        chord = travelled * np.sinc(turn / 2 / math.pi)
        return self.x + chord * np.cos(self.yaw + turn / 2), self.y + chord * np.sin(self.yaw + turn / 2)

    # --- the trip ----------------------------------------------------------
    def move(self):
        """Drive for one cycle, let the carts move, return the distance driven. Webots replaces this with physics."""
        mid = self.yaw + self.om * DT / 2
        self.x += self.v * DT * math.cos(mid)
        self.y += self.v * DT * math.sin(mid)
        self.yaw = math.remainder(self.yaw + self.om * DT, 2 * math.pi)
        for c in self.w.carts:
            c.step(DT, (self.x, self.y))
        return self.v * DT

    def run(self, on_step=None):
        goal, driven, close, violations, collisions = centre(self.w.goal), 0.0, math.inf, 0, 0
        inside = touching = False
        wall, n = math.inf, 0
        while self.t < TIME_LIMIT and math.dist((self.x, self.y), goal) > 0.12:
            self.scan()
            if n % DECIDE == 0:
                self.decide()
            self.control()
            driven += self.move()
            gap = min(math.dist((self.x, self.y), (c.x, c.y)) for c in self.w.carts) - TOUCH
            wall = min(wall, float(self.w.clearance(self.x, self.y)) - ROBOT_R)
            close = min(close, gap)
            low = gap < MARGIN - 0.005 and self.v > 0.02
            violations += low and not inside
            inside = low or (inside and gap < MARGIN + 0.02)
            collisions += gap < 0 and not touching
            touching = gap < 0
            self.t += DT
            n += 1
            if on_step:
                on_step(self)
        return dict(reached=self.t < TIME_LIMIT, time_s=round(self.t, 2), driven_m=round(driven, 3), changes=self.changes,
                    violations=violations, collisions=collisions, min_gap_cm=round(100 * close, 2),
                    wall_gap_cm=round(100 * wall, 2), encounters=sum(c.blocked for c in self.w.carts),
                    expanded=self.expanded)
