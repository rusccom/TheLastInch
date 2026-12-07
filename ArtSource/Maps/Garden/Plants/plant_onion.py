"""Garden onion (Allium cepa) at ant scale.

Copper-gold papery bulb ~24 m across half-buried in dry soil (z = -10 to +12.2 m),
ringed with soil crumbs and topped by 11 soaring hollow blue-green tubular stalks 58-96 m tall.
"""
import math
from mathutils import Matrix, Vector
from plant_clods import lump
from plant_kit import Mesh, bezier, lathe, tube

PROFILE = [(-10.0, 2.2), (-8.5, 6.2), (-6.2, 9.6), (-3.2, 11.6), (0.0, 12.2),
           (2.8, 11.8), (5.5, 10.4), (7.8, 8.2), (9.6, 5.4), (11.0, 3.2), (12.2, 2.5)]
TOP, BOTTOM = 12.2, -10.0
UP = Vector((0, 0, 1))


def refine(profile, steps):
    out = []
    for (z0, r0), (z1, r1) in zip(profile, profile[1:]):
        out += [(z0 + (z1 - z0) * k / steps, r0 + (r1 - r0) * k / steps) for k in range(steps)]
    return out + [profile[-1]]


def bulb(mesh, rng, sides, steps):
    phase = rng.uniform(0, 6.283, 3)
    shape = lambda a, z, r: r * (1.0 + 0.04 * math.sin(2 * a + phase[0]) + 0.025 * math.sin(3 * a + phase[1])
                                 + 0.015 * math.sin(11 * a + phase[2]))
    uv = lambda j, z: (3.0 * j / sides, (z - BOTTOM) / (TOP - BOTTOM))
    lathe(mesh, refine(PROFILE, steps), sides, "OnionBulb", uv, shape)


def stalk_points(rng, base, out, height, bend):
    p1 = base + UP * (0.35 * height) + out * (0.14 * bend)
    p2 = base + UP * (0.74 * height) + out * (0.58 * bend)
    p3 = base + UP * (0.94 * height) + out * bend
    return bezier(base, p1, p2, p3, 32)


def stalk_radii(count, base_r):
    out = []
    for i in range(count):
        t = i / (count - 1)
        swell = 1.0 + 0.14 * math.sin(math.pi * min(t / 0.45, 1.0))
        out.append(max(0.08, base_r * swell * (1.0 - t ** 1.45)))
    return out


def stalk(mesh, hull, rng, index, count):
    ring_share = index / max(count - 1, 1)
    az = math.radians(index * 137.5 + rng.uniform(-10, 10))
    out = Vector((math.cos(az), math.sin(az), 0.0))
    base = out * (0.4 + 1.65 * ring_share) + UP * (TOP - 1.2)
    height = rng.uniform(58.0, 96.0) * (1.05 - 0.25 * ring_share)
    bend = (10.0 + 26.0 * ring_share) * rng.uniform(0.85, 1.2)
    pts = stalk_points(rng, base, out, height, bend)
    rad = stalk_radii(len(pts), rng.uniform(1.15, 1.75))
    tube(mesh, pts, rad, 14, "OnionLeaf", (0.0, 1.0), 1.0 / height)
    tube(hull, pts[::6] + [pts[-1]], rad[::6] + [rad[-1]], 6, "Collider")


def collar(mesh, rng, count):
    for k in range(count):
        a = rng.uniform(0, 6.283)
        r = 11.4 + 3.2 * rng.random() ** 1.5
        size = rng.uniform(0.45, 1.7) * (1.2 - 0.06 * (r - 11.4))
        drop = 1.1 * (math.exp(-(r / 18.0) ** 2) - 1.0) - 0.2 * size
        place = Matrix.Translation((r * math.cos(a), r * math.sin(a), drop))
        spin = Matrix.Rotation(rng.uniform(0, 6.283), 4, "Z")
        mesh.xf = place @ spin @ Matrix.Diagonal((size, size * rng.uniform(0.75, 1.25), size * 0.8, 1))
        lump(mesh, k % 9 + 1, rng.uniform(0.55, 0.8), rng.uniform(0.35, 0.55), "Clod")
    mesh.xf = None


def build(rng):
    mesh, hull = Mesh("Onion"), Mesh("Onion_Collider")
    bulb(mesh, rng, 72, 3)
    bulb(hull, rng, 16, 1)
    count = 11
    for i in range(count):
        stalk(mesh, hull, rng, i, count)
    collar(mesh, rng, 65)
    return [mesh.build(), hull.build(smooth=False)]
