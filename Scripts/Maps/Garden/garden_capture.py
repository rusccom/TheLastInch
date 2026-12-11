"""Look-dev stills of the compact reference Garden diorama."""
from Features.Editor import stills
from Maps.Garden import garden_paths as paths
from Maps.Garden.garden_level import height_at

VIEWS = [
    ("ref_hero", (-9.6, 0.2, 1.15), (4.2, 0.3, 2.35), 54),
    ("micro_props", (-6.2, -1.2, 1.45), (3.5, 0.2, 1.35), 52),
    ("soldier_buggy", (-4.2, -2.2, 1.45), (-8.2, 0.1, 1.05), 46),
    ("offroad_hills", (16.5, 16.0, 2.2), (1.0, 21.0, 1.0), 54),
    ("overview", (-36.0, -34.0, 34.0), (0.0, 0.0, 1.0), 56),
]


def steps():
    return stills.steps(VIEWS, paths.CAPTURES, height_at)
