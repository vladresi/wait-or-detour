"""Two methods on the same route, side by side. uv run python experiments/animate.py

The route is the one whose time difference is closest to the median difference, not a hand-picked one.
"""
import csv
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from aisle.robot import METHODS, Trip
from aisle.world import CART_R, CELL, COLS, ROBOT_R, ROWS, history, make_world

RESULTS = Path(__file__).resolve().parents[1] / "results"
PX, TOP, GAP, SPEED, FPS = 16, 46, 24, 4, 15
NAMES = ("JPS-DWA adaptive", "Proposed")
LABEL = {"JPS-DWA adaptive": "Always the route that is free now", "Proposed": "Wait or detour, by expected time"}


def typical_route(nominal):
    t = {(r["method"], int(r["seed"])): float(r["time_s"]) for r in csv.DictReader(open(RESULTS / "trips.csv", encoding="utf-8"))
         if r["blocking_s"] == str(nominal) and r["latency_ms"] == "50" and r["share_long"] == "0.5"}
    seeds = sorted({s for _, s in t})
    diff = np.array([t[NAMES[0], s] - t[NAMES[1], s] for s in seeds])
    return seeds[int(np.abs(diff - np.median(diff)).argmin())]


def record(job):
    seed, nominal, name = job
    trip, frames, every = Trip(make_world(seed, nominal), METHODS[name], 0.05, history(seed)), [], round(SPEED / FPS / 0.05)

    def keep(t):
        if round(t.t / 0.05) % every == 1:
            frames.append((t.t, t.x, t.y, t.v, t.route.rest()[::2].tolist(), [(c.x, c.y) for c in t.w.carts], t.changes))
    trip.run(keep)
    return trip.w, frames


def panel(world, frames, i, name):
    s = 2
    im = Image.new("RGB", (COLS * PX * s, (ROWS * PX + TOP) * s), "white")
    d = ImageDraw.Draw(im)
    pt = lambda x, y: (x / CELL * PX * s, (TOP + ROWS * PX - y / CELL * PX) * s)

    def disc(x, y, r, color):
        (a, b), q = pt(x, y), r / CELL * PX * s
        d.ellipse((a - q, b - q, a + q, b + q), fill=color)
    for r in range(ROWS):
        for c in range(COLS):
            a, b = pt(c * CELL, (r + 1) * CELL)
            d.rectangle((a, b, a + PX * s, b + PX * s), fill="#f4f5f7" if world.free[r, c] else "#b9bec6")
    t, x, y, v, route, carts, changes = frames[min(i, len(frames) - 1)]
    trail = [pt(f[1], f[2]) for f in frames[:i + 1]]
    if len(trail) > 1:
        d.line(trail, fill="#9cc3f2", width=5 * s, joint="curve")
    if len(route) > 1:
        d.line([pt(*p) for p in route], fill="#257de0", width=2 * s)
    gx, gy = (world.goal[1] + 0.5) * CELL, (world.goal[0] + 0.5) * CELL
    disc(gx, gy, 0.13, "#008a17")
    for cx, cy in carts:
        disc(cx, cy, CART_R, "#f47230")
    disc(x, y, ROBOT_R * 1.3, "#191919")
    font = lambda size: ImageFont.truetype("segoeui.ttf", size * s)
    d.text((2 * s, 0), LABEL[name], font=font(17), fill="#191919")
    state = "arrived" if i >= len(frames) - 1 else "waiting" if v < 0.02 else "driving"
    d.text((2 * s, 23 * s), f"{t:.0f} s   route changes: {changes}   {state}", font=font(13), fill="#666666")
    return im.resize((COLS * PX, ROWS * PX + TOP), Image.LANCZOS)


def movie(nominal):
    seed = typical_route(nominal)
    runs = [record((seed, nominal, n)) for n in NAMES]
    n = max(len(f) for _, f in runs) + 2 * FPS
    w, h = 2 * COLS * PX + GAP, ROWS * PX + TOP
    mp4 = RESULTS / f"trip_{nominal}s.mp4"
    out = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-",
                            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", str(mp4)], stdin=subprocess.PIPE)
    for i in range(n):
        frame = Image.new("RGB", (w, h), "white")
        for k, (name, (world, frames)) in enumerate(zip(NAMES, runs)):
            frame.paste(panel(world, frames, i, name), (k * (COLS * PX + GAP), 0))
        out.stdin.write(frame.tobytes())
    out.stdin.close()
    if out.wait():
        sys.exit("ffmpeg failed")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mp4), "-vf", "fps=10,scale=900:-1,split[a][b];[a]palettegen=max_colors=48[p];[b][p]paletteuse=dither=none", str(mp4.with_suffix(".gif"))], check=True)
    return f"{nominal} s: route {seed}, " + ", ".join(f"{n} {f[-1][0]:.0f} s" for n, (_, f) in zip(NAMES, runs))


if __name__ == "__main__":
    with ProcessPoolExecutor(2) as pool:
        print("\n".join(pool.map(movie, (2, 15))))
