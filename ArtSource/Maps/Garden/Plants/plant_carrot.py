"""Carrot (Daucus carota) at ant scale.

Orange shoulder 11 m wide standing 4.3 m out of the soil (root modelled down to z = -14),
13 feathery tripinnate leaves 85-110 m long on sheathing petioles.
"""
import math
from mathutils import Matrix, Vector
from plant_clods import lump
from plant_kit import Mesh, along, bezier, lathe, tube

PROFILE = [(-14, 3.9), (-10, 4.5), (-6, 4.95), (-3, 5.25), (0, 5.45), (1.5, 5.5), (2.5, 5.3),
           (3.3, 4.7), (3.85, 3.7), (4.15, 2.5), (4.3, 1.3), (4.28, 0.0)]
TOP, BOTTOM = 4.3, -14.0
UP = Vector((0, 0, 1))


def refine(profile, steps):
    out = []
    for (z0, r0), (z1, r1) in zip(profile, profile[1:]):
        out += [(z0 + (z1 - z0) * k / steps, r0 + (r1 - r0) * k / steps) for k in range(steps)]
    return out + [profile[-1]]


def root(mesh, rng, sides, steps):
    phase = rng.uniform(0, 6.3, 3)
    shape = lambda a, z, r: r * (1 + 0.03 * math.sin(2 * a + phase[0]) + 0.02 * math.sin(3 * a + phase[1])
                                 + 0.012 * math.sin(7 * a + z * 0.9 + phase[2]))
    uv = lambda j, z: (4.0 * j / sides, (z - BOTTOM) / (TOP - BOTTOM))
    lathe(mesh, refine(PROFILE, steps), sides, "CarrotRoot", uv, shape)


def rotate(v, axis, degrees):
    return Matrix.Rotation(math.radians(degrees), 3, axis) @ v


def lobe(mesh, base, direction, normal, size):
    """Narrow folded leaf segment, two-sided; size = (length, width)."""
    length, width = size
    side = direction.cross(normal)
    mid = base + direction * 0.45 * length
    rows = [[base - side * 0.12 * width, base, base + side * 0.12 * width],
            [mid - side * 0.5 * width, mid - normal * 0.12 * width, mid + side * 0.5 * width]]
    tip = base + direction * length - normal * 0.05 * length
    uvs = [[(0.02, 0.0), (0.25, 0.0), (0.48, 0.0)], [(0.02, 0.45), (0.25, 0.45), (0.48, 0.45)]]
    for flip in (False, True):
        a = [[mesh.vert(p) for p in row] for row in rows]
        t = mesh.vert(tip)
        faces = [([a[0][0], a[0][1], a[1][1], a[1][0]], [uvs[0][0], uvs[0][1], uvs[1][1], uvs[1][0]]),
                 ([a[0][1], a[0][2], a[1][2], a[1][1]], [uvs[0][1], uvs[0][2], uvs[1][2], uvs[1][1]]),
                 ([a[1][0], a[1][1], t], [uvs[1][0], uvs[1][1], (0.25, 1.0)]),
                 ([a[1][1], a[1][2], t], [uvs[1][1], uvs[1][2], (0.25, 1.0)])]
        for idx, uv in faces:
            mesh.face(idx[::-1] if flip else idx, uv[::-1] if flip else uv, "CarrotLeaf")


LOBES = {3: ((-27, 0.7), (0, 1.0), (27, 0.7)),
         5: ((-44, 0.5), (-22, 0.78), (0, 1.0), (22, 0.78), (44, 0.5))}


def fan(mesh, rng, base, direction, normal, length):
    """A leaflet cut into three or five narrow segments."""
    for angle, share in LOBES[5 if length > 3.0 else 3]:
        d = rotate(direction, normal, angle + rng.uniform(-6, 6))
        n = rotate(normal, d, rng.uniform(-22, 22))
        lobe(mesh, base, d, n, (length * share, max(0.3, length * 0.13)))


def pinna(mesh, rng, base, frame, side, length):
    tangent, normal = frame
    lateral = tangent.cross(normal) * side
    direction = (tangent * 0.62 + lateral * 0.78 + normal * 0.12).normalized()
    end = base + direction * length - normal * 0.12 * length
    axis = bezier(base, base + direction * 0.35 * length, end - tangent * 0.1 * length, end, 7)
    tube(mesh, axis, [0.17 - 0.11 * i / 6 for i in range(7)], 4, "CarrotLeaf", (0.5, 1.0), 1 / 12)
    pairs = max(3, round(3 + 5 * min(1.0, length / 26)))
    for m in range(pairs):
        f = 0.12 + 0.78 * m / pairs
        q, t = along(axis, f)
        n = (normal - t * normal.dot(t)).normalized()
        for s in (-1, 1):
            d = (t * 0.66 + t.cross(n) * s * 0.75).normalized()
            fan(mesh, rng, q, d, n, max(1.2, min(4.6, 0.26 * length * (1 - 0.6 * f))))
    q, t = along(axis, 0.999)
    fan(mesh, rng, q, t, (normal - t * normal.dot(t)).normalized(), max(1.4, min(4.0, 0.18 * length)))


def rachis(rng, base, out, length, elevation, droop):
    e = math.radians(elevation)
    p1 = base + (out * 0.18 + UP).normalized() * 0.3 * length
    p2 = base + out * 0.55 * length * math.cos(e) + UP * 0.78 * length * math.sin(e)
    p3 = base + out * 0.95 * length * math.cos(e) + UP * length * (0.62 * math.sin(e) - droop)
    return bezier(base, p1, p2, p3, 48)


def radii(count, petiole):
    out = []
    for i in range(count):
        t = i / (count - 1)
        sheath = 1.15 - 0.6 * min(t / 0.08, 1.0)
        out.append(max(0.12, sheath - 0.33 * max(0.0, t - petiole) / (1 - petiole)) if t > 0.08 else sheath)
    return out


def leaf(mesh, hull, rng, index, count):
    age = index / (count - 1)
    azimuth = math.radians(index * 137.5 + rng.uniform(-12, 12))
    out = Vector((math.cos(azimuth), math.sin(azimuth), 0))
    base = out * (0.5 + 1.7 * (1 - age)) + UP * (TOP - 0.25)
    length = rng.uniform(95, 122) - 10 * (1 - age)
    axis = rachis(rng, base, out, length, 42 + 34 * age + rng.uniform(-6, 6), 0.18 * (1 - age) + 0.03)
    petiole = rng.uniform(0.22, 0.28)
    tube(mesh, axis, radii(len(axis), petiole), 7, "CarrotLeaf", (0.5, 1.0), 1 / 12)
    cut = int(petiole * (len(axis) - 1)) + 1
    tube(hull, axis[:cut:3] + [axis[cut]], radii(len(axis), petiole)[:cut:3] + [0.45], 5, "Collider")
    blade(mesh, rng, axis, petiole, length)


def blade(mesh, rng, axis, petiole, length):
    pairs = rng.integers(11, 14)
    for k in range(pairs):
        s = k / pairs
        p, t = along(axis, petiole + (0.97 - petiole) * s ** 0.92)
        normal = (UP - t * UP.dot(t)).normalized()
        normal = rotate(normal, t, rng.uniform(-14, 14))
        for side in (-1, 1):
            q, _ = along(axis, min(0.99, petiole + (0.97 - petiole) * s ** 0.92 + side * 0.006))
            pinna(mesh, rng, q, (t, normal), side, 0.3 * length * (1 - s) ** 0.85 + 3.0)
    q, t = along(axis, 0.999)
    fan(mesh, rng, q, t, (UP - t * UP.dot(t)).normalized(), 5.5)


def collar(mesh, rng, count):
    """Dry soil crumbs heaped against the shoulder where the root leaves the ground; heights
    follow the 1.3 m crown mound of the relief (garden_relief beds)."""
    for k in range(count):
        a = rng.uniform(0, 2 * math.pi)
        r = 5.3 + 2.4 * rng.random() ** 1.6
        size = rng.uniform(0.35, 1.5) * (1.25 - 0.08 * (r - 5.3))
        drop = 1.3 * (math.exp(-(r / 13) ** 2) - 1) - 0.25 * size
        place = Matrix.Translation((r * math.cos(a), r * math.sin(a), drop))
        spin = Matrix.Rotation(rng.uniform(0, 6.283), 4, "Z")
        mesh.xf = place @ spin @ Matrix.Diagonal((size, size * rng.uniform(0.75, 1.25), size * 0.8, 1))
        lump(mesh, k % 9 + 1, rng.uniform(0.55, 0.8), rng.uniform(0.35, 0.55), "Clod")
    mesh.xf = None


def build(rng):
    mesh, hull = Mesh("Carrot"), Mesh("Carrot_Collider")
    root(mesh, rng, 96, 4)
    root(hull, rng, 16, 1)
    count = 13
    for i in range(count):
        leaf(mesh, hull, rng, i, count)
    collar(mesh, rng, 80)
    return [mesh.build(), hull.build(smooth=False)]
