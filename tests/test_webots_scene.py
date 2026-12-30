import re
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "webots"))
import scene  # noqa: E402
from aisle.robot import W_MAX, V_MAX  # noqa: E402
from aisle.world import CELL, COLS, ROBOT_R, ROWS, make_world  # noqa: E402


@pytest.mark.parametrize("seed", range(5))
def test_boxes_cover_exactly_the_occupied_cells(seed):
    free = make_world(seed, 2).free
    count = np.zeros((ROWS, COLS), int)
    boxes = re.findall(r'translation (\S+) (\S+) \S+ name "R\d+_\d+".*?size (\S+) (\S+) ', scene.racks(free))
    for x, y, a, b in np.array(boxes, float):
        count[round((y - b / 2) / CELL):round((y + b / 2) / CELL), round((x - a / 2) / CELL):round((x + a / 2) / CELL)] += 1
    assert (count == ~free).all()


def test_robot_model_matches_the_study():
    assert scene.CAD["body_d"] / 2000 == ROBOT_R
    assert (V_MAX + W_MAX * scene.TRACK / 2) / scene.WHEEL_R < 20      # the motors can turn that fast
