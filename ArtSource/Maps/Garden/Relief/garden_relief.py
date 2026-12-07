"""Generate the Garden ground for an Unreal landscape: heights (.r16), layer weights (.r8)
and placements (.txt).

Dry garden soil seen by an ant: broad undulation, tilled lumps, a sun-baked crust broken
into curling polygonal plates (5-13 cm real -> 15-40 m game), soil heaped around stones
and plant crowns, and furrow ridges that close the bed off at the horizon.
Usage: python garden_relief.py [preview.png]
"""
import os
import sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "Relief"))
import garden_spec as spec
from relief_cracks import voronoi
from relief_export import Terrain, preview, weights, write
from relief_fields import GRID, HALF, N
from relief_noise import crack, fbm, lattice, smoothstep
from relief_layout import beds, keepouts, plants, scatter, settle

HEIGHT = 84.0       # vertical range of the 16-bit heights, metres
BASE = 14.0         # mean soil level
TERRAIN = Terrain(HERE, "Garden", ("DriedMud", "CrackedClay", "BrownCrust", "Dust"), HEIGHT, spec.PLAY)


def cracks(rng, crust):
    """Crust plates: main polygon cracks, curling rims, tilted plates, fine fractures."""
    wx, wz = fbm(rng, 40, 3, N) * 5.0, fbm(rng, 40, 3, N) * 5.0
    edge, owner, pts = voronoi(rng, 30.0, (wx, wz), GRID)
    width = 0.6 + 0.6 * np.clip(lattice(rng, 60, N) + 0.5, 0, 1)
    h = crack(edge, width, 0.95, 0.35)
    x = GRID.axis()
    tilt = rng.uniform(-0.012, 0.012, (len(pts), 2)).astype(np.float32)
    h += (x[None, :] - pts[owner, 0]) * tilt[owner, 0] + (x[:, None] - pts[owner, 1]) * tilt[owner, 1]
    h += rng.uniform(-0.25, 0.25, len(pts)).astype(np.float32)[owner]
    del owner
    fine, _, _ = voronoi(rng, 9.0, (wx * 0.5, wz * 0.5), GRID)
    h += crack(fine, 0.32, 0.28, 0.06) * smoothstep(-0.1, 0.3, lattice(rng, 30, N))
    return h * crust, edge


def ridge(rng):
    """Loose tilled bank closing the bed: wandering foot, lumpy clod-strewn slope."""
    x = GRID.axis()
    d = (np.abs(x[None, :]) ** 6 + np.abs(x[:, None]) ** 6) ** (1 / 6) + 22.0 * fbm(rng, 7, 2, N)
    share = smoothstep(spec.PLAY - 30, HALF, d) ** 1.5
    lumps = 5.0 * fbm(rng, 30, 3, N) + 1.6 * np.abs(fbm(rng, 140, 2, N))
    return share * (42.0 * (1 + 0.3 * fbm(rng, 8, 2, N)) + lumps), share


def relief(rng):
    crust = (0.3 + 0.7 * smoothstep(-0.35, 0.45, fbm(rng, 4, 3, N))).astype(np.float32)
    h = BASE + 3.5 * fbm(rng, 5, 3, N)
    h += 0.5 * fbm(rng, 90, 3, N) * (1 - 0.6 * crust) + 0.12 * fbm(rng, 400, 2, N)
    rise, share = ridge(rng)
    crust *= 1 - smoothstep(0.05, 0.4, share)
    plates, edge = cracks(rng, crust)
    return h + plates + rise, crust, edge, share


def paint(rng, fields, moist, dust):
    """Per-vertex layer weights summing to 255, same grid as the heights."""
    crust, edge, share = fields
    gap = 1 - smoothstep(0.0, 2.0, edge)
    mud = 0.75 + 0.5 * (1 - crust)
    clay = 0.85 * crust ** 2 * (1 - gap)
    brown = np.clip(0.15 + 0.6 * lattice(rng, 10, N), 0, 1) + 1.2 * moist + 1.4 * share
    powder = 1.6 * gap * crust + 0.9 * dust + 0.3 * share
    return weights([mud, clay, brown, powder])


def main():
    rng = np.random.default_rng(20261204)
    h, crust, edge, share = relief(rng)
    moist, dust = np.zeros_like(h), np.zeros_like(h)
    beds(h, moist)
    coarse = crust[::4, ::4]
    density = np.clip(0.45 + 0.9 * lattice(rng, 14, len(coarse)), 0.04, 1) * (1.15 - 0.5 * coarse)
    stones = scatter(rng, density, keepouts())
    lines = settle(h, dust, stones) + plants(h)
    splat = paint(rng, (crust, edge, share), moist, dust)
    write(TERRAIN, GRID, h, splat, lines)
    print(f"height {h.min():.2f}..{h.max():.2f} m, stones {len(stones)}, lines {len(lines)}")
    if len(sys.argv) > 1:
        preview(h, splat, GRID.step, sys.argv[1])


if __name__ == "__main__":
    main()
