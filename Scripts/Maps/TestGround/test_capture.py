"""Stills of the TestGround: name, eye and target (X north m, Y east m, m above soil), fov."""
from Features.Editor import stills
from Maps.TestGround import test_paths as paths
from Maps.TestGround.test_level import RELIEF

VIEWS = [
    ("buggy_front", (-14, 4, 1.3), (-20, 0, 0.7), 50),
    ("buggy_side", (-20.5, 6.5, 1.1), (-20.3, 0, 0.6), 50),
    ("buggy_rear", (-27, -3.5, 2.4), (-20, 0, 0.6), 50),
    ("pad_north", (-30, 0, 2.0), (70, 0, 3), 60),
    ("ramps_side", (100, -100, 3), (100, 20, 2), 60),
    ("bumps", (5, 60, 1.6), (50, 115, 0), 60),
    ("cracks_low", (-50, 10, 0.7), (-100, 0, 0), 60),
    ("bank", (-100, -50, 2.5), (-110, -85, 4), 60),
    ("stones", (-50, -70, 3.0), (0, -125, 0), 60),
    ("stones_low", (-42, -111, 0.9), (-25, -114, 0.3), 55),
    ("props", (-14, 4, 2.2), (6, 22, 0.6), 60),
    ("overview", (-280, 0, 110), (0, 0, 0), 55),
]


def steps():
    return stills.steps(VIEWS, paths.CAPTURES, RELIEF.height_at)
