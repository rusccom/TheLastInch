"""Graded stone lanes in the west field of the TestGround: five lanes running north, one stone
size each, from gravel the buggy rolls over to boulders it has to steer around."""
import numpy as np
from relief_placement import line

# lane centre east (m), stone max dimension (m), count
LANES = [(-150.0, 0.3, 80), (-132.0, 0.6, 40), (-114.0, 1.0, 22), (-96.0, 1.6, 12), (-78.0, 2.5, 7)]
NORTH = (-38.0, 12.0)
HALF_WIDTH = 4.5
SHAPES = {"FlatPebble": 0.228, "Cobble": 0.449, "Granite": 0.395, "Boulder": 0.548}   # height at 1 m max dimension
SINK = 0.2                      # share of a stone's height below the soil


def lanes(rng, h, grid):
    """Placement lines of every lane."""
    return [placed for lane in LANES for placed in lane_stones(rng, h, grid, lane)]


def lane_stones(rng, h, grid, lane):
    east, size, count = lane
    spacing = (NORTH[1] - NORTH[0]) / count
    out = []
    for k in range(count):
        north = NORTH[0] + spacing * (k + rng.uniform(0.2, 0.8))
        spot = (east + rng.uniform(-HALF_WIDTH, HALF_WIDTH), north)
        out.append(stone(rng, h, grid, spot, size * rng.uniform(0.85, 1.15)))
    return out


def stone(rng, h, grid, spot, size):
    x, z = spot
    shape = list(SHAPES)[rng.integers(len(SHAPES))]
    up = ground(h, grid, spot, 0.4 * size) - SINK * SHAPES[shape] * size
    pose = (rng.uniform(-8, 8), rng.uniform(0, 360), rng.uniform(-8, 8))
    return line(shape, (x, up, z), pose, (size, size, size))


def ground(h, grid, spot, r):
    """Low-percentile soil height under a footprint so stones never float on bumps."""
    r = max(r, grid.step * 2)
    sl, d = grid.window(*spot, r)
    return float(np.percentile(h[sl][d <= r], 35))
