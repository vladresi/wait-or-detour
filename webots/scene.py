"""Write the Webots worlds. Robot dimensions come from cad/robot.json."""
import json
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation

from aisle.world import CART_R, CELL, COLS, ROWS

ROOT = Path(__file__).resolve().parents[1]
WORLDS = ROOT / "webots/worlds"
CAD = {s["name"]: s["value"] for s in json.loads((ROOT / "cad/robot.json").read_text(encoding="utf-8")) if s["cmd"] == "add_parameter"}
WHEEL_R, TRACK = CAD["wheel_d"] / 2000, CAD["track"] / 1000
STEP = 10                                  # ms, physics
MASS, LOAD = 0.9, 1.0                      # kg, estimates: body without wheels, load on the deck
LIDAR_RANGE, LIDAR_NOISE = 3.5, 0.01       # m, m (standard deviation)
WIDTH, DEPTH = COLS * CELL, ROWS * CELL
BLUE, LIGHT, DARK, ORANGE = "0.12 0.35 0.75", "0.8 0.82 0.85", "0.1 0.11 0.13", "0.93 0.42 0.12"


def shape(geometry, color):
    return f"Shape {{ appearance PBRAppearance {{ baseColor {color} roughness 0.6 metalness 0 }} geometry {geometry} }}"


def mesh(name, color, offset="0 0 0"):
    """MitCad exports millimetres, Webots uses metres."""
    return f'Transform {{ translation {offset} scale 0.001 0.001 0.001 children [ {shape(f"""Mesh {{ url [ "../../cad/export/{name}.stl" ] }}""", color)} ] }}'


def block(name, x, y, a, b, h, color):
    return f'Solid {{ translation {x:.4f} {y:.4f} {h / 2} name "{name}" children [ DEF {name} {shape(f"Box {{ size {a:.4f} {b:.4f} {h} }}", color)} ] boundingObject USE {name} }}'


def racks(free):
    """Cover the occupied cells with as few boxes as a simple sweep finds."""
    left, out = ~free, []
    for r in range(ROWS):
        for c in range(COLS):
            if not left[r, c]:
                continue
            c2 = c
            while c2 < COLS and left[r, c2]:
                c2 += 1
            r2 = r
            while r2 < ROWS and left[r2, c:c2].all():
                r2 += 1
            left[r:r2, c:c2] = False
            out.append(block(f"R{r}_{c}", (c + c2) / 2 * CELL, (r + r2) / 2 * CELL, (c2 - c) * CELL, (r2 - r) * CELL, 0.2, "0.62 0.65 0.7"))
    for i, (x, y, a, b) in enumerate([(-0.025, DEPTH / 2, 0.05, DEPTH + 0.1), (WIDTH + 0.025, DEPTH / 2, 0.05, DEPTH + 0.1),
                                      (WIDTH / 2, -0.025, WIDTH, 0.05), (WIDTH / 2, DEPTH + 0.025, WIDTH, 0.05)]):
        out.append(block(f"W{i}", x, y, a, b, 0.12, "0.35 0.37 0.4"))
    return "\n".join(out)


def wheel(side, y, turn):
    return f"""HingeJoint {{ jointParameters HingeJointParameters {{ axis 0 1 0 anchor 0 {y} 0 }}
  device [ RotationalMotor {{ name "{side} motor" maxVelocity 20 maxTorque 0.5 }} ]
  endPoint Solid {{ translation 0 {y} 0 name "{side} wheel" contactMaterial "wheel"
    children [ Pose {{ rotation 0 0 1 {turn} children [ {mesh("wheel", DARK, f"0 {-TRACK / 2} 0")} ] }} ]
    boundingObject Pose {{ rotation 1 0 0 1.5707963 children [ Cylinder {{ radius {WHEEL_R} height {CAD["wheel_w"] / 1000} }} ] }}
    physics Physics {{ density -1 mass 0.06 }} }} }}"""


def robot(controller, x, y, load=None):
    """`load` is the forward offset in metres of a 1 kg load on the deck, or None."""
    ball = CAD["caster_d"] / 2000
    spots = [f'translation {s * CAD["caster_x"] / 1000} 0 {ball - WHEEL_R}' for s in (1, -1)]
    casters = " ".join(f"Pose {{ {t} children [ Sphere {{ radius {ball} subdivision 2 }} ] }}" for t in spots)
    caster_shapes = " ".join(f'Pose {{ {t} children [ {shape(f"Sphere {{ radius {ball} subdivision 2 }}", LIGHT)} ] }}' for t in spots)
    low, high = CAD["plate_z"] / 1000, (CAD["plate_z"] + 2 * CAD["plate_t"] + CAD["bay_h"] + CAD["mount_h"]) / 1000
    mass, com = MASS, (0, 0)
    if load is not None:                   # centre of mass of the body (at the axle) and a load 5 cm above the deck
        mass = MASS + LOAD
        com = (LOAD * load / mass, LOAD * (high + 0.05) / mass)
    return f"""DEF CAR Robot {{ translation {x} {y} {WHEEL_R} name "car" supervisor TRUE controller "{controller}" contactMaterial "caster"
  children [
    {mesh("base_plate", BLUE)} {mesh("electronics_bay", LIGHT)} {mesh("top_deck", BLUE)} {mesh("lidar", DARK)} {caster_shapes}
    GPS {{ }} InertialUnit {{ }}
    Lidar {{ translation 0 0 {high + CAD["lidar_h"] / 2000} horizontalResolution 360 fieldOfView 6.2831853 verticalFieldOfView 0.02 numberOfLayers 1 near 0.05 minRange 0.1 maxRange {LIDAR_RANGE} noise {LIDAR_NOISE / LIDAR_RANGE:.6f} }}
    {wheel("left", TRACK / 2, 0)}
    {wheel("right", -TRACK / 2, 3.14159265)}
  ]
  boundingObject Group {{ children [ Pose {{ translation 0 0 {(low + high) / 2} children [ Cylinder {{ radius {CAD["body_d"] / 2000} height {high - low:.4f} }} ] }} {casters} ] }}
  physics Physics {{ density -1 mass {mass} centerOfMass [ {com[0]:.5f} 0 {com[1]:.5f} ] }} }}"""


def base(friction, camera, target):
    d = np.subtract(target, camera)
    turn = Rotation.from_euler("ZY", [np.arctan2(d[1], d[0]), np.arctan2(-d[2], np.hypot(d[0], d[1]))]).as_rotvec()
    angle = np.linalg.norm(turn)
    return f"""#VRML_SIM R2025a utf8
WorldInfo {{ title "Wait or detour" basicTimeStep {STEP}
  contactProperties [ ContactProperties {{ material1 "caster" coulombFriction [ 0.01 ] }} ContactProperties {{ material1 "wheel" coulombFriction [ {friction} ] }} ] }}
Viewpoint {{ orientation {" ".join(f"{v:.6f}" for v in (*(turn / angle), angle))} position {" ".join(map(str, camera))} }}
Background {{ skyColor [ 0.9 0.92 0.95 ] luminosity 0.8 }}
DirectionalLight {{ direction 0.3 0.4 -1 intensity 1.6 castShadows TRUE }}
Solid {{ translation {WIDTH / 2} {DEPTH / 2} -0.05 name "ground" children [ DEF G {shape(f"Box {{ size {WIDTH + 1} {DEPTH + 1} 0.1 }}", "0.86 0.87 0.89")} ] boundingObject USE G }}
"""


def cart(k, c):
    return f'DEF CART{k} Solid {{ translation {c.x} {c.y} 0.125 name "cart {k}" children [ DEF C{k} {shape(f"Cylinder {{ radius {CART_R} height 0.25 }}", ORANGE)} ] boundingObject USE C{k} }}'


def warehouse(world, path, friction=1.2):
    carts = "\n".join(cart(k, c) for k, c in enumerate(world.carts))
    text = base(friction, (WIDTH / 2, 1.6, 11.6), (WIDTH / 2, DEPTH / 2, 0)) + racks(world.free) + "\n" + carts + "\n"
    path.write_text(text + robot("drive", 1, 0.25) + "\n", encoding="utf-8", newline="\n")


def track(path, friction, load):
    text = base(friction, (3, -3, 3), (3, 1, 0)) + robot("brake", 1, 1, load)
    path.write_text(text + "\n", encoding="utf-8", newline="\n")
