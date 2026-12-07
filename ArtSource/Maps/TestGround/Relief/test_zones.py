"""Height features of the TestGround, each added onto a [z, x] height grid (metres).
x runs east, z north; the spawn pad sits at the centre."""
import math
import numpy as np
from relief_noise import smoothstep

# ramp centre x, slope (deg) up to a 5 m deck
RAMPS = [(-55.0, 10.0), (0.0, 20.0), (55.0, 30.0)]
DITCHES = [(-90.0, 0.5), (-110.0, 1.0), (-130.0, 1.5)]     # x, depth


def box(x, z, xs, zs, soft):
    """Soft 0..1 mask of the rectangle xs = (x0, x1), zs = (z0, z1)."""
    inside_x = smoothstep(xs[0] - soft, xs[0], x) * (1 - smoothstep(xs[1], xs[1] + soft, x))
    inside_z = smoothstep(zs[0] - soft, zs[0], z) * (1 - smoothstep(zs[1], zs[1] + soft, z))
    return inside_x * inside_z


def profile(z, start, rise, slopes, deck):
    """Up-slope, flat deck, down-slope along z; slopes are (up, down) in degrees."""
    up = rise / math.tan(math.radians(slopes[0]))
    down = rise / math.tan(math.radians(slopes[1]))
    climb = (z - start) / up
    fall = (start + up + deck + down - z) / down
    return rise * np.clip(np.minimum(climb, fall), 0, 1)


def ramps(x, z):
    """Three 16 m wide earth ramps north of the pad and a kicker that ends in a drop."""
    h = np.zeros(np.broadcast(x, z).shape, np.float32)
    for centre, slope in RAMPS:
        side = 1 - smoothstep(8.0, 11.0, np.abs(x - centre))
        h += profile(z, 70.0, 5.0, (slope, 12.0), 14.0) * side
    side = 1 - smoothstep(6.0, 8.0, np.abs(x - 115.0))
    h += profile(z, 70.0, 2.0, (15.0, 70.0), 1.0) * side
    return h


def hill(x, z):
    """Round climbing hill, steepest flank about 25 degrees."""
    return 12.0 * np.exp(-((x + 120.0) ** 2 + (z - 110.0) ** 2) / 22.0 ** 2)


def bumps(rng, x, z, grid):
    """Field of random soft bumps 0.25-1 m high east of the pad."""
    h = np.zeros(np.broadcast(x, z).shape, np.float32)
    for _ in range(140):
        cx, cz = rng.uniform(65, 165), rng.uniform(12, 88)
        r, top = rng.uniform(1.2, 3.5), rng.uniform(0.25, 1.0)
        sl, d = grid.window(cx, cz, r * 2.5)
        h[sl] += top * np.exp(-(d / r) ** 2)
    return h


def ripples(x, z):
    """Washboard (6 cm, 1.2 m wavelength) and an egg-crate of 0.35 m moguls."""
    board = 0.06 * np.sin(2 * np.pi * x / 1.2) * box(x, z, (60, 170), (-40, -20), 1.0)
    moguls = 0.35 * np.sin(2 * np.pi * x / 6.0) * np.sin(2 * np.pi * z / 6.0)
    return board + moguls * box(x, z, (60, 170), (-90, -55), 2.0)


def bank(x, z):
    """Side slope west of the cracks: 20 m wide, from 10 degrees (north end) to 35 (south)."""
    t = np.clip((-70.0 - z) / 90.0, 0, 1)
    slope = np.tan(np.radians(10.0 + 25.0 * t))
    lift = slope * np.clip(-75.0 - x, 0, 20.0)
    return lift * box(x, z, (-200, -60), (-160, -70), 6.0)


def ditches(x, z):
    """Three 3 m wide ditches across the west run, 0.5, 1 and 1.5 m deep."""
    h = np.zeros(np.broadcast(x, z).shape, np.float32)
    for centre, depth in DITCHES:
        dip = np.cos(np.clip((x - centre) / 1.5, -1, 1) * np.pi / 2) ** 2
        h -= depth * dip * box(x, z, (-200, 0), (20, 60), 4.0)
    return h
