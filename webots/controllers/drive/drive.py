"""The same decisions as in the 2-D study, with wheels on a floor and carts found by the lidar.

This program also moves the carts, but the driving part only learns about them from the lidar.
Position and heading come from ideal simulated sensors.
"""
import json
import math
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import numpy as np
from aisle.robot import DT, METHODS, Trip
from aisle.world import CART_R, history, make_world
from controller import Supervisor
from scene import LIDAR_NOISE, TRACK, WHEEL_R

job = json.loads(os.environ.get("AISLE_JOB", '{"seed": 1, "nominal": 15, "latency": 0.05, "method": "Proposed"}'))
robot = Supervisor()
step = int(robot.getBasicTimeStep())
SUB = round(DT * 1000 / step)
motors = [robot.getDevice(f"{s} motor") for s in ("left", "right")]
for m in motors:
    m.setPosition(math.inf)
    m.setVelocity(0)
gps, imu, lidar = (robot.getDevice(n) for n in ("gps", "inertial unit", "lidar"))
for d in (gps, imu):
    d.enable(step)
lidar.enable(SUB * step)
me = robot.getSelf()


def fit(points, guess, lane):
    """Centre of a circle of known radius through the points (least squares).

    Carts roll straight out of their niche, so the centre lies within about 3 cm of x = `lane`.
    Without this, a glimpse of the rim fits many circles.
    """
    c, pull = np.array(guess, float), LIDAR_NOISE / 0.03
    for _ in range(8):
        d = c - points
        r = np.hypot(*d.T)
        rows, miss = np.vstack((d / r[:, None], (pull, 0))), np.append(r - CART_R, pull * (c[0] - lane))
        c -= np.linalg.lstsq(rows, miss, rcond=None)[0]
    return c


class Robot(Trip):
    crashes, touching, error, worst, sightings = 0, False, 0.0, 0.0, 0

    def place(self):
        me.getField("translation").setSFVec3f([self.x, self.y, WHEEL_R])
        me.getField("rotation").setSFRotation([0, 0, 1, self.yaw])
        me.resetPhysics()
        self.nodes = [robot.getFromDef(f"CART{k}").getField("translation") for k in range(len(self.w.carts))]
        for _ in range(3 * SUB):
            robot.step(step)
        self.sense()

    def sense(self):
        self.x, self.y = gps.getValues()[:2]
        self.yaw = imu.getRollPitchYaw()[2]

    def observe(self):
        r = np.array(lidar.getRangeImage())
        a = self.yaw + math.pi - (np.arange(len(r)) + 0.5) * 2 * math.pi / len(r)
        ok = np.isfinite(r) & (r > 0.1) & (r < 3.0)
        self.ranges = np.where(np.isfinite(r), r, 9.0), a
        r, a = r[ok], a[ok]
        ray = np.column_stack((np.cos(a), np.sin(a)))
        points = np.array([self.x, self.y]) + r[:, None] * ray
        new = self.w.clearance(points[:, 0], points[:, 1]) > 0.045      # not explained by the map
        points, ray, found = points[new], ray[new], {}
        for k, c in enumerate(self.w.carts):         # the map shows the niches, one cart belongs to each
            low, high = min(c.home, c.aisle) - 0.25, max(c.home, c.aisle) + 0.25     # its niche and the aisle in front
            mine = (np.abs(points[:, 0] - c.x) < 0.22) & (points[:, 1] > low) & (points[:, 1] < high)
            if mine.sum() < 3:
                continue
            near = points[mine]
            i = np.hypot(*(near - (self.x, self.y)).T).argmin()
            guess = near[i] + CART_R * ray[mine][i]
            x, y = fit(near, guess, c.x)
            miss = np.abs(np.hypot(*(near - (x, y)).T) - CART_R).max()
            # keep only circles that the rays could have hit from this side
            if abs(x - c.x) < 0.1 and low < y < high and miss < 0.05 and math.dist((x, y), guess) < 0.12:
                found[k] = (float(x), float(y))
                off = math.dist(found[k], (c.x, c.y))      # for the report only
                self.error, self.worst = self.error + off, max(self.worst, off)
                self.sightings += 1
        return found

    def vacant(self, k):
        """Do the rays go through the middle of the place where cart k was last seen?"""
        dx, dy = self.seen[k][0][0] - self.x, self.seen[k][0][1] - self.y
        r, a = self.ranges
        ray = np.abs(np.remainder(a - math.atan2(dy, dx) + math.pi, 2 * math.pi) - math.pi).argmin()
        return math.hypot(dx, dy) < 3.0 and bool(r[ray] > math.hypot(dx, dy) + 0.05)

    def move(self):
        for m, sign in zip(motors, (-1, 1)):
            m.setVelocity(max(-20, min(20, (self.v + sign * self.om * TRACK / 2) / WHEEL_R)))
        before = gps.getValues()[:2]
        for _ in range(SUB):
            robot.step(step)
            for node, c in zip(self.nodes, self.w.carts):
                y = c.y
                c.step(step / 1000, gps.getValues()[:2])
                if c.y != y:
                    node.setSFVec3f([c.x, c.y, 0.125])
            # the floor touches wheels and casters below 1 cm; anything higher is a crash
            hit = any(p.point[2] > 0.012 for p in me.getContactPoints(True))
            self.crashes += hit and not self.touching
            self.touching = hit
        self.sense()
        return math.dist(before, gps.getValues()[:2])


def draw(trip):
    """The current route as a line on the floor, for the film."""
    if getattr(trip, "drawn", None) is trip.route:
        return
    trip.drawn = trip.route
    old = robot.getFromDef("PLAN")
    if old:
        old.remove()
    p = trip.route.xy[::3]
    bars = "".join(f"Pose {{ translation {x:.3f} {y:.3f} 0.01 children [ Shape {{ appearance PBRAppearance {{ baseColor 0.15 0.49 0.88 roughness 1 metalness 0 }} geometry Cylinder {{ radius 0.025 height 0.004 }} castShadows FALSE }} ] }} " for x, y in p)
    robot.getRoot().getField("children").importMFNodeFromString(-1, f"DEF PLAN Group {{ children [ {bars} ] }}")


trip = Robot(make_world(job["seed"], job["nominal"]), METHODS[job["method"]], job["latency"], history(job["seed"]))
trip.place()
movie = os.environ.get("AISLE_MOVIE")
if movie:
    draw(trip)
    robot.movieStartRecording(movie, 960, 720, 0, 90, 4, False)
result = dict(**job, **trip.run(draw if movie else None))
for m in motors:
    m.setVelocity(0)
result.update(crashes=trip.crashes, sighting_error_cm=round(100 * trip.error / max(1, trip.sightings), 2),
              worst_error_cm=round(100 * trip.worst, 2))
if movie:
    for _ in range(400):
        robot.step(step)
    robot.movieStopRecording()
    while not robot.movieIsReady():
        robot.step(step)
if "AISLE_RESULT" in os.environ:
    Path(os.environ["AISLE_RESULT"]).write_text(json.dumps(result), encoding="utf-8")
    robot.simulationQuit(0)
