"""Reach top speed, brake, measure. First the ramp the driving program uses, then with the wheels stopped at once."""
import json
import math
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from aisle.robot import ACC, BRAKE, DT, V_MAX
from controller import Supervisor
from scene import WHEEL_R

robot = Supervisor()
step = int(robot.getBasicTimeStep())
motors = [robot.getDevice(f"{s} motor") for s in ("left", "right")]
for m in motors:
    m.setPosition(math.inf)
    m.setVelocity(0)
me = robot.getSelf()
hold = round(DT * 1000 / step)


def speed():
    return math.hypot(*me.getVelocity()[:2])


def cycle(v):
    for m in motors:
        m.setVelocity(v / WHEEL_R)
    for _ in range(hold):
        robot.step(step)


def brake(ramp):
    v = 0.0
    while v < V_MAX:
        v = min(V_MAX, v + ACC * DT)
        cycle(v)
    for _ in range(20):
        cycle(V_MAX)
    begin, v0, t0, tilt = me.getPosition(), speed(), robot.getTime(), 0.0
    while True:
        v = max(0.0, v - BRAKE * DT) if ramp else 0.0
        for m in motors:
            m.setVelocity(v / WHEEL_R)
        for _ in range(hold):
            robot.step(step)
            tilt = max(tilt, math.degrees(math.acos(min(1, me.getOrientation()[8]))))
            if speed() < 0.005 and v == 0:
                d = math.dist(begin[:2], me.getPosition()[:2])
                return dict(speed=v0, distance_cm=100 * d, time_s=robot.getTime() - t0, deceleration=v0 ** 2 / (2 * d), tilt_deg=tilt)


for _ in range(50):
    robot.step(step)
result = dict(ramp=brake(True), locked=brake(False))
Path(os.environ["AISLE_RESULT"]).write_text(json.dumps(result), encoding="utf-8")
robot.simulationQuit(0)
