"""Generate the TestGround for an Unreal landscape: a small proving ground for the buggy,
the soil, graphics and objects. Centre: flat spawn pad. North: 10/20/30 degree ramps, a kicker
and a climbing hill. East: bumps, washboard, moguls. South: cracked crust and a side slope from
10 to 35 degrees. West: ditches and a flat stone field. A lumpy bank closes it all off.
Usage: python test_relief.py [preview.png]
"""
import os
import sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "Relief"))
from relief_cracks import voronoi
from relief_export import Terrain, preview, weights, write
from relief_grid import Grid
from relief_noise import crack, fbm, lattice, smoothstep
import test_stones as stones
import test_zones as zones

GRID = Grid(406.4, 2033)        # 8 x 8 components of 2 x 2 sections, 127 quads; 20 cm spacing
BASE = 12.0                     # pad level, metres
TERRAIN = Terrain(HERE, "TestGround", ("DriedMud", "CrackedClay", "BrownCrust", "Dust"), 64.0, 175.0)
CRUST = ((-40, 60), (-170, -60))


def cracks(rng, x, z):
    """Garden-scale crust plates: 30 m polygons, 1 m deep cracks, curled rims."""
    n = GRID.n
    warp = (fbm(rng, 20, 3, n) * 5.0, fbm(rng, 20, 3, n) * 5.0)
    edge, _, _ = voronoi(rng, 30.0, warp, GRID)
    plates = crack(edge, 0.9, 0.95, 0.35)
    fine, _, _ = voronoi(rng, 9.0, (warp[0] * 0.5, warp[1] * 0.5), GRID)
    plates += crack(fine, 0.32, 0.28, 0.06)
    mask = zones.box(x, z, *CRUST, 4.0)
    return plates * mask, edge, mask


def ridge(rng, x, z):
    """Lumpy bank beyond the play area; returns height and its 0..1 share."""
    n = GRID.n
    d = (np.abs(x) ** 6 + np.abs(z) ** 6) ** (1 / 6) + 8.0 * fbm(rng, 6, 2, n)
    share = smoothstep(TERRAIN.play, GRID.half, d) ** 1.5
    lumps = 2.5 * fbm(rng, 16, 3, n) + 0.8 * np.abs(fbm(rng, 70, 2, n))
    return share * (24.0 * (1 + 0.25 * fbm(rng, 4, 2, n)) + lumps), share


def relief(rng):
    x, z = GRID.axis()[None, :], GRID.axis()[:, None]
    pad = zones.box(x, z, (-40, 40), (-40, 40), 15.0)
    h = BASE + 0.35 * fbm(rng, 10, 3, GRID.n) * (1 - pad)
    h += zones.ramps(x, z) + zones.hill(x, z) + zones.bumps(rng, x, z, GRID)
    h += zones.ripples(x, z) + zones.bank(x, z) + zones.ditches(x, z)
    plates, edge, crust = cracks(rng, x, z)
    rise, share = ridge(rng, x, z)
    return (h + plates + rise).astype(np.float32), (x, z, pad, edge, crust, share)


def paint(rng, fields):
    """Dusty pad, crusty ramps and banks, clay plates with dust in the cracks, mud elsewhere."""
    x, z, pad, edge, crust, share = fields
    gap = (1 - smoothstep(0.0, 2.0, edge)) * crust
    built = zones.box(x, z, (-70, 130), (62, 140), 3.0) + zones.box(x, z, (-200, -60), (-160, -70), 4.0)
    mud = 0.6 + 0.4 * np.clip(lattice(rng, 12, GRID.n), 0, 1)
    clay = 1.6 * crust * (1 - gap)
    brown = 1.2 * np.clip(built, 0, 1) + 1.4 * share
    dust = 1.4 * pad + 1.8 * gap
    return weights([mud * (1 - 0.8 * pad), clay, brown, dust])


def main():
    rng = np.random.default_rng(20261205)
    h, fields = relief(rng)
    splat = paint(rng, fields)
    write(TERRAIN, GRID, h, splat, stones.lanes(rng, h, GRID))
    print(f"height {h.min():.2f}..{h.max():.2f} m, pad {h[GRID.n // 2, GRID.n // 2]:.3f} m")
    if len(sys.argv) > 1:
        preview(h, splat, GRID.step, sys.argv[1])


if __name__ == "__main__":
    main()
