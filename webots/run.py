"""Webots runs. uv run python webots/run.py brake | trips [--seeds 10] | film"""
import argparse
import csv
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from aisle.world import make_world
from scene import ROOT, WORLDS, track, warehouse

WEBOTS = os.environ.get("WEBOTS") or shutil.which("webots") or r"C:\Program Files\Webots\msys64\mingw64\bin\webots.exe"
METHODS = ("JPS-DWA adaptive", "JPS-DWA replanning", "Proposed")


def start(world, port, **env):
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "result.json"
        run = subprocess.run([WEBOTS, "--batch", "--mode=fast", "--minimize", "--stdout", "--stderr", f"--port={port}", str(world)],
                             env=dict(os.environ, AISLE_RESULT=str(out), OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", **env),
                             capture_output=True, text=True, timeout=400)
        if not out.exists():
            raise RuntimeError(f"{world.name}: no result\n{run.stdout}\n{run.stderr}")
        return json.loads(out.read_text(encoding="utf-8"))


def save(name, rows):
    with open(ROOT / "results" / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, rows[0].keys())
        w.writeheader()
        w.writerows(rows)


def brake(job):
    port, friction, load = job
    world = WORLDS / f"brake_{port}.wbt"
    track(world, friction, load)
    name = "none" if load is None else f"1 kg, {100 * load:.0f} cm forward"
    return [dict(friction=friction, load=name, braking=k, **{a: round(b, 3) for a, b in v.items()}) for k, v in start(world, port).items()]


def trip(job):
    port, seed, nominal, latency, method, movie = job
    args = dict(seed=seed, nominal=nominal, latency=latency, method=method)
    return start(WORLDS / f"route{seed}.wbt", port, AISLE_JOB=json.dumps(args), **({"AISLE_MOVIE": str(movie)} if movie else {}))


def film(pool):
    """The published and the proposed method on the route of results/trip_15s.mp4, side by side, four times faster."""
    sys.path.insert(0, str(ROOT / "experiments"))
    from animate import typical_route
    seed, results = typical_route(15), ROOT / "results"
    warehouse(make_world(seed, 15), WORLDS / f"route{seed}.wbt")
    with tempfile.TemporaryDirectory() as tmp:
        parts = [Path(tmp) / f"{i}.mp4" for i in range(2)]
        rows = list(pool.map(trip, [(1650 + i, seed, 15, 0.05, m, parts[i]) for i, m in enumerate((METHODS[0], METHODS[2]))]))
        label = lambda i, text: f"[{i}]crop=960:680:0:20,pad=960:730:0:50:white,drawtext=fontfile='C\\:/Windows/Fonts/segoeui.ttf':text='{text}':x=12:y=10:fontsize=28:fontcolor=0x191919,tpad=stop_mode=clone:stop_duration=30[v{i}]"
        longest = max(r["time_s"] for r in rows) / 4 + 1.5
        graph = ";".join([label(0, "Never plans again (Gao et al.)"), label(1, "Wait or detour, by expected time"), "[v0][v1]hstack"])
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", parts[0], "-i", parts[1], "-filter_complex", graph, "-t", f"{longest:.1f}",
                        "-r", "25", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "23", results / "webots_15s.mp4"], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", results / "webots_15s.mp4", "-vf",
                    "fps=8,scale=900:-1,split[a][b];[a]palettegen=max_colors=64[p];[b][p]paletteuse=dither=none", results / "webots_15s.gif"], check=True)
    return rows


def main():
    p = argparse.ArgumentParser()
    p.add_argument("what", choices=("brake", "trips", "film"))
    p.add_argument("--seeds", type=int, default=10)
    p.add_argument("--jobs", type=int, default=6)
    args = p.parse_args()
    WORLDS.mkdir(exist_ok=True)
    begin = time.time()
    with ThreadPoolExecutor(args.jobs) as pool:
        if args.what == "brake":
            jobs = [(f, l) for f in (1.2, 0.6, 0.3, 0.15, 0.1, 0.05) for l in (None, 0.0, 0.04)]
            rows = sum(pool.map(brake, [(1600 + i, *j) for i, j in enumerate(jobs)]), [])
            save("webots_brake.csv", rows)
        elif args.what == "film":
            rows = film(pool)
        else:
            seeds = range(args.seeds)
            for s in seeds:
                warehouse(make_world(s, 2), WORLDS / f"route{s}.wbt")
            jobs = [(s, d, l, m, None) for s in seeds for d in (2, 15) for l in (0.05, 0.25) for m in METHODS]
            rows = list(pool.map(trip, [(1700 + i, *j) for i, j in enumerate(jobs)]))
            save("webots_trips.csv", rows)
    print(f"{len(rows)} rows in {time.time() - begin:.0f} s")


if __name__ == "__main__":
    main()
