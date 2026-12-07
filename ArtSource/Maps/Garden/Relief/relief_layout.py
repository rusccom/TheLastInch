"""Plant beds, rock scatter and the placement list for the Garden map."""
import math
import numpy as np
import garden_spec as spec
from relief_placement import line
from relief_stamps import at, flatten, ground, mound, ring, skirt

# count, smallest and largest max-dimension (m), shapes, max tilt (deg), sunk share of height
CLASSES = [
    (30, 3.0, 6.5, ("Granite", "Boulder", "Cobble"), 12, (0.30, 0.45)),
    (520, 1.0, 3.0, ("Granite", "Boulder", "Cobble", "FlatPebble"), 22, (0.25, 0.45)),
    (3200, 0.45, 1.0, ("FlatPebble", "Cobble", "Boulder"), 38, (0.15, 0.40)),
]
REACH = 372.0


def melon_fruits():
    mx, mz, yaw = spec.MELON
    a = math.radians(yaw)
    for lx, lz, r in spec.MELON_FRUITS:
        yield mx + lx * math.cos(a) + lz * math.sin(a), mz - lx * math.sin(a) + lz * math.cos(a), r


def keepouts():
    """(x, z, radius) discs where stones would clash with plants or the spawn pad."""
    out = [(spec.SPAWN[0], spec.SPAWN[1], 15.0), (spec.MELON[0], spec.MELON[1], 10.0)]
    out += [(x, z, 17.0) for x, z, _ in spec.CARROTS]
    out += [(x, z, 18.0) for x, z, _ in spec.ONIONS]
    out += [(x, z, 9.0) for _, x, z, _ in spec.POPPIES]
    out += [(x, z, r + 5.0) for x, z, r in melon_fruits()]
    return np.array(out, np.float32)


def beds(h, moist):
    """Shape soil around plant bases before any stone is placed."""
    flatten(h, spec.SPAWN[0], spec.SPAWN[1], 16.0, 0.08)
    flatten(h, spec.MELON[0], spec.MELON[1], spec.MELON_REACH + 20, 0.3)
    mound(h, spec.MELON[0], spec.MELON[1], 7.0, 0.7)
    for x, z, r in melon_fruits():
        mound(h, x, z, r * 0.9, -0.9)
        mound(moist, x, z, r * 1.2, 0.6)
    for x, z, _ in spec.CARROTS:
        mound(h, x, z, 13.0, 1.3)
        ring(h, x, z, 8.5, 0.9, 0.55)
        mound(moist, x, z, 22.0, 1.0)
    for x, z, _ in spec.ONIONS:
        mound(h, x, z, 16.0, 1.1)
        ring(h, x, z, 12.8, 1.0, 0.45)
        mound(moist, x, z, 22.0, 0.85)
    for _, x, z, _ in spec.POPPIES:
        mound(h, x, z, 6.0, 0.45)
        mound(moist, x, z, 12.0, 0.7)


def fits(x, z, s, taken, blocked):
    """taken: (x, z, size) rows of stones already placed."""
    if np.any(np.hypot(blocked[:, 0] - x, blocked[:, 1] - z) < blocked[:, 2] + s * 0.5):
        return False
    return not np.any(np.hypot(taken[:, 0] - x, taken[:, 1] - z) < (taken[:, 2] + s) * 0.6)


def draw(rng, cls):
    count, lo, hi, shapes, tilt, sink = cls
    s = lo * (hi / lo) ** (rng.random() ** 1.7)
    shape = shapes[rng.integers(len(shapes))]
    pose = (rng.uniform(0, 360), rng.uniform(-tilt, tilt), rng.uniform(-tilt, tilt))
    stretch = (rng.uniform(0.85, 1.15), rng.uniform(0.85, 1.1), rng.uniform(0.85, 1.15))
    return shape, s, pose, stretch, rng.uniform(*sink)


def scatter(rng, density, blocked):
    """Dart-throw stones class by class, biggest first, following `density`."""
    stones = []
    taken = np.zeros((sum(c[0] for c in CLASSES), 3), np.float32)
    n = density.shape[0]
    for cls in CLASSES:
        placed, tries = 0, 0
        while placed < cls[0] and tries < cls[0] * 60:
            tries += 1
            x, z = rng.uniform(-REACH, REACH, 2)
            shape, s, pose, stretch, sink = draw(rng, cls)
            if rng.random() > density[at(x, z, n)] or not fits(x, z, s, taken[:len(stones)], blocked):
                continue
            taken[len(stones)] = (x, z, s)
            stones.append((shape, x, z, s, pose, stretch, sink))
            placed += 1
    return stones


def settle(h, dust, stones):
    """Heap soil against stones, then return their placement lines."""
    for shape, x, z, s, pose, stretch, sink in stones:
        height, half = spec.ROCKS[shape]
        if s >= 0.6:
            skirt(h, dust, x, z, half * s * max(stretch[0], stretch[2]), 0.13 * height * s)
    lines = []
    for shape, x, z, s, pose, stretch, sink in stones:
        height, half = spec.ROCKS[shape]
        tall = height * s * stretch[1]
        y = max(ground(h, x, z, half * s * 0.8) - sink * tall, ground(h, x, z, 0.0) - 0.7 * tall)
        size = (stretch[0] * s, stretch[1] * s, stretch[2] * s)
        lines.append(line(shape, (x, y, z), (pose[1], pose[0], pose[2]), size))
    return lines


def plants(h):
    out = [line("Spawn", place(h, spec.SPAWN[0], spec.SPAWN[1], 0.15), (0, spec.SPAWN[2], 0), (1, 1, 1))]
    for x, z, yaw in spec.CARROTS:
        out.append(line("Carrot", place(h, x, z, 0.0), (0, yaw, 0), (1, 1, 1)))
    for x, z, yaw in spec.ONIONS:
        out.append(line("Onion", place(h, x, z, 0.0), (0, yaw, 0), (1, 1, 1)))
    for kind, x, z, yaw in spec.POPPIES:
        out.append(line(kind, place(h, x, z, 0.0), (0, yaw, 0), (1, 1, 1)))
    mx, mz, yaw = spec.MELON
    out.append(line("Melon", place(h, mx, mz, 0.0), (0, yaw, 0), (1, 1, 1)))
    return out


def place(h, x, z, lift):
    return x, ground(h, x, z, 1.5) + lift, z
