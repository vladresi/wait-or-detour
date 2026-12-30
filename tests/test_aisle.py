import math

import numpy as np
import pytest

from aisle import article, survival
from aisle.plan import DIRS, astar, jps, octile
from aisle.robot import METHODS, Trip
from aisle.world import COLS, ROWS, history, make_world


@pytest.mark.parametrize("seed", range(40))
def test_jps_matches_astar(seed):
    rng = np.random.default_rng(seed)
    free = (rng.random((20, 24)) > 0.1 + 0.3 * rng.random()).tolist()
    free[0][0] = free[19][23] = True
    a, b = astar(free, (0, 0), (19, 23)), jps(free, (0, 0), (19, 23))
    assert (a[0] is None) == (b[0] is None)
    if a[0]:
        assert a[1] == pytest.approx(b[1])
        assert b[1] == pytest.approx(sum(octile(p, q) for p, q in zip(b[0], b[0][1:])))


def test_kaplan_meier_textbook():
    # 1, 2+, 3, 4+, 5: S = 4/5, 4/5*2/3, 0
    times, s = survival.kaplan_meier([1, 2, 3, 4, 5], [1, 0, 1, 0, 1])
    assert times.tolist() == [1, 3, 5]
    assert s == pytest.approx([0.8, 0.8 * 2 / 3, 0])
    assert survival.survival((times, s), np.array([0.5, 1, 4.9, 9])) == pytest.approx([1, 0.8, 0.8 * 2 / 3, 0])


def test_waiting_cost_with_known_duration():
    km = survival.kaplan_meier([4.0] * 5, [True] * 5)
    # aisle clears in 4 s, detour is expensive: wait 4 s, then 10 s of driving
    assert survival.cost_of_waiting(km, 0, 10, 0, 50, 50) == pytest.approx(14, abs=0.3)
    # already 3 s old: one more second
    assert survival.cost_of_waiting(km, 3, 10, 0, 50, 50) == pytest.approx(11, abs=0.3)
    # reaching the cart takes longer than the blockage: no loss at all
    assert survival.cost_of_waiting(km, 0, 10, 6, 50, 60) == pytest.approx(10, abs=0.3)


def test_waiting_is_never_better_than_free_or_worse_than_giving_up():
    rng = np.random.default_rng(0)
    for _ in range(50):
        km = survival.kaplan_meier(rng.exponential(5, 30), rng.random(30) > 0.3)
        through, extra = rng.uniform(5, 30), rng.uniform(0, 20)
        v = survival.cost_of_waiting(km, rng.uniform(0, 8), through, 0, through + extra, through + extra)
        assert through - 1e-9 <= v <= through + extra + survival.DT + 1e-9


def test_hopeless_blockage_makes_the_robot_leave():
    # nobody ever saw a blockage longer than 20 s end, so waiting must lose to a detour
    km = survival.kaplan_meier([20.0] * 5, [False] * 5)
    assert survival.cost_of_waiting(km, 0, 10, 0, 18, 18) > 18
    trip = Trip(make_world(0, 60), METHODS["Proposed"], 0.05, ([1.0] * 20 + [90.0] * 180, [True] * 20 + [False] * 180))
    assert trip.run()["changes"] >= 1


def test_same_seed_gives_the_same_world():
    a, b = make_world(3, 2), make_world(3, 15)
    assert (a.free == b.free).all() and a.start == b.start
    assert [c.x for c in a.carts] == [c.x for c in b.carts]
    assert [c.duration * 7.5 for c in a.carts] == pytest.approx([c.duration for c in b.carts])


@pytest.mark.parametrize("name", METHODS)
def test_every_method_arrives_without_touching_walls(name):
    r = Trip(make_world(1, 2), METHODS[name], 0.05, history(1)).run()
    assert r["reached"] and r["wall_gap_cm"] > 0


def test_clearance_is_the_distance_to_the_rack():
    w = make_world(1, 2)
    x = 0.05                                    # first crossing: free from top to bottom, wall at x = 0
    assert float(w.clearance(x, 3.0)) == pytest.approx(x, abs=0.004)
    assert float(w.clearance(0.25, 0.9)) == pytest.approx(0.25, abs=0.013)  # on the ridge, slightly low


def test_oracle_is_told_the_truth():
    w = make_world(1, 15)
    c = w.carts[0]
    robot, t, told, blocked_until = (c.x, c.stop - 0.0), 0.0, None, None
    robot = (c.x + c.trigger - 0.01, c.stop)
    while c.phase != "done":
        c.step(0.05, robot)
        t += 0.05
        if c.phase == "stay" and told is None:
            told = t + c.remaining()
        if c.blocks():
            blocked_until = t
    assert told == pytest.approx(blocked_until, abs=0.15)


@pytest.mark.parametrize("gap", [0.4, 0.75, 1.5])
def test_oldest_sighting_leaves_the_margin(gap):
    import importlib.util
    from pathlib import Path
    from aisle.robot import BRAKE, DT, MARGIN, V_MAX
    from aisle.world import CART_V
    path = Path(__file__).resolve().parents[1] / "experiments/analyze.py"
    spec = importlib.util.spec_from_file_location("analyze", path)
    analyze = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(analyze)
    # both drive towards each other during the age of the sighting and one cycle, then the robot brakes
    v, dt, t = V_MAX, 1e-4, 0.0
    age = analyze.oldest_observation(gap) + DT
    while v > 0:
        gap -= (v + CART_V) * dt
        t += dt
        if t > age:
            v -= BRAKE * dt
    assert gap == pytest.approx(MARGIN, abs=0.001)


def test_new_route_does_not_turn_back():
    # the robot stopped here, 12 cm past a cell centre and too close to a rack for a shortcut
    trip = Trip(make_world(14, 15), METHODS["Proposed"], 0.25, history(14))
    for x in (6.96, 6.9998):
        xy = trip.plan((x, 4.8748), []).xy
        assert (np.diff(xy[:20, 0]) >= -1e-9).all()


def test_article_direction_factor():
    # Eq. 6 at the middle of each interval
    assert [article.k_dir((i + 0.5) * math.pi / 16) for i in range(8)] == pytest.approx([0.85 + 0.05 * i for i in range(8)])
    assert article.k_dir(math.pi / 16) == pytest.approx(0.85) and article.k_dir(math.pi) == pytest.approx(1.2)
    # 16 directions lie pi/8 apart, so the nearest one is never more than pi/16 away
    assert max(article.deviation((r, c), (0, 0)) for r in range(-60, 61) for c in range(-60, 61)) <= math.pi / 16 + 1e-12


def test_article_heuristic_fades_near_the_goal():
    h = article.heuristic((0, 0), (0, 100))
    assert h((0, 0), None) == pytest.approx(100 * (1 - 0.15 * (1 - math.exp(-5))))
    assert h((0, 99), None) == pytest.approx(1 - 0.15 * (1 - math.exp(-0.05)))


def test_article_weights():
    # open space: all factors at their lowest or highest, then clipped (Table 1)
    assert article.weights(0, 0, 1) == pytest.approx(np.array([0.25, 0.35, 0.32]) / 0.92)
    assert article.weights(1, 1, 0) == pytest.approx(np.array([0.585, 0.65, 0.10]) / 1.335)


def test_article_curvature():
    assert article.curvature([(0, 0), (1, 0), (2, 0)]) == 0
    assert article.curvature([(0, 0), (2, 0), (2, 2)]) == pytest.approx(math.pi / 2 / 4)


def test_article_pruning_repeats_its_figure_1():
    # x, y in cells, y upwards; the black rectangles of Fig. 1
    racks = [(2, 5, 0, 1), (2, 5, 2, 3), (6, 7, 3, 5)]
    s, p1, p2, p3, p4, p5, g = (0.5, 0.5), (1.5, 1.5), (4.5, 1.5), (5.5, 2.5), (6.5, 2.5), (7.5, 3.5), (8.5, 4.5)

    def open_line(a, b):
        t = np.linspace(0, 1, 2001)
        x, y = a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])
        return not any(((x > l) & (x < r) & (y > d) & (y < u)).any() for l, r, d, u in racks)
    assert article.prune([s, p1, p2, p3, p4, p5, g], open_line) == [s, p1, p2, p4, g]


def test_article_robot_keeps_its_route():
    assert Trip(make_world(1, 15), METHODS["JPS-DWA adaptive"], 0.05, history(1)).run()["changes"] == 0


@pytest.mark.parametrize("name", ["written", "intended"])
def test_article_search_finds_a_valid_path(name):
    rng = np.random.default_rng(1)
    for _ in range(40):
        free = (rng.random((20, 20)) > 0.25).tolist()
        free[0][0] = free[19][19] = True
        best = astar(free, (0, 0), (19, 19))
        path, length, _ = jps(free, (0, 0), (19, 19), h=article.heuristic((0, 0), (19, 19), name == "intended"))
        assert (path is None) == (best[0] is None)
        if path:
            assert length >= best[1] - 1e-9
            for a, b in zip(path, path[1:]):
                n = max(abs(b[0] - a[0]), abs(b[1] - a[1]))
                assert (abs(b[0] - a[0]) in (0, n)) and (abs(b[1] - a[1]) in (0, n))
                assert all(free[a[0] + (b[0] - a[0]) * i // n][a[1] + (b[1] - a[1]) * i // n] for i in range(n + 1))
