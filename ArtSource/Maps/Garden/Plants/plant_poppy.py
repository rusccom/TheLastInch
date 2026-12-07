"""Corn poppy (Papaver rhoeas) at ant scale.

Wiry bristly stems 0.9 m thick and 130-185 m tall, scarlet four-petal flowers ~27 m across
with a dark blotch, a glaucous capsule under a rayed stigma disc, ~90 dark stamens,
nodding hairy buds and a rosette of pinnatifid leaves.
"""
import math
from mathutils import Matrix, Vector
from plant_kit import Mesh, bezier, frames, lathe, sheet, spike, tube

UP = Vector((0, 0, 1))


def basis(origin, axis, roll=0.0):
    z = axis.normalized()
    x = Vector((1, 0, 0)) if abs(z.x) < 0.9 else Vector((0, 1, 0))
    x = (x - z * x.dot(z)).normalized()
    m = Matrix((x, z.cross(x), z)).transposed().to_4x4() @ Matrix.Rotation(roll, 4, "Z")
    m.translation = origin
    return m


def bristles(mesh, rng, points, radii, spacing):
    travelled, mark = 0.0, 0.0
    for i, (t, n, b) in enumerate(frames(points)):
        if i:
            travelled += (points[i] - points[i - 1]).length
        if travelled < mark:
            continue
        mark += spacing
        for a in rng.uniform(0, 6.283, 4):
            radial = n * math.cos(a) + b * math.sin(a)
            base = points[i] + radial * radii[i] * 0.95
            spike(mesh, base, radial + t * rng.uniform(0.2, 0.7), rng.uniform(0.35, 0.95), 0.03, "PoppyGreen", (0.25, 0.5))


def stem(mesh, hull, rng, points, thickness):
    n = len(points)
    radii = [thickness * (1 - 0.3 * i / (n - 1)) for i in range(n)]
    radii[-2:] = [thickness * 0.95, thickness * 1.25]
    tube(mesh, points, radii, 10, "PoppyGreen", (0.0, 0.5), 1 / 14)
    tube(hull, points[::6] + [points[-1]], radii[::6] + [radii[-1]], 6, "Collider")
    bristles(mesh, rng, points, radii, 1.1)


def petal_point(s, t, shape, phase):
    """Point and uv of a cupped, crumpled fan petal; shape = (length, half_angle, cup)."""
    length, half_angle, cup = shape
    beta = math.radians(cup[0] + (cup[1] - cup[0]) * t)
    a = math.radians(half_angle) * s
    rho = t * length * (1 - 0.1 * s * s)
    x, y = rho * math.sin(a), 0.7 + rho * math.cos(a) * math.cos(beta)
    waves = ((7, 3), (13, 11), (23, 5))
    wrinkle = 0.22 * t ** 0.7 * sum(math.sin(f * s + g * t + phase[k]) for k, (f, g) in enumerate(waves))
    z = rho * math.cos(a) * math.sin(beta) + 0.1 * x * x / length + wrinkle + 0.7 * t ** 4 * math.sin(9 * s + phase[5])
    u = 0.5 + 0.5 * rho * math.sin(a) / (length * math.sin(math.radians(half_angle)))
    return Vector((x, y, z)), (u, rho * math.cos(a) / length)


def petal(mesh, rng, shape):
    phase = rng.uniform(0, 6.283, 6)
    grid, uvs = [], []
    for i in range(22):
        cells = [petal_point(-1 + 2 * j / 27, i / 21, shape, phase) for j in range(28)]
        grid.append([c[0] for c in cells])
        uvs.append([c[1] for c in cells])
    sheet(mesh, grid, uvs, "PoppyPetal")


def capsule(mesh):
    body = [(0.2, 0.3), (0.5, 0.95), (1.0, 1.2), (1.8, 1.25), (2.5, 1.05), (2.9, 0.8), (3.05, 0.95), (3.2, 1.3)]
    lathe(mesh, body, 24, "PoppyCenter", lambda j, z: (0.5 * j / 24, z / 3.2))
    disc = [(3.2, 1.3), (3.33, 1.0), (3.42, 0.5), (3.45, 0.0)]
    lathe(mesh, disc, 40, "PoppyCenter", lambda j, z: (0.5 + 0.25 * j / 40, (3.45 - z) / 0.25))


def stamens(mesh, rng, count):
    for a in rng.uniform(0, 6.283, count):
        radial = Vector((math.cos(a), math.sin(a), 0))
        lift = math.radians(rng.uniform(25, 62))
        d = (radial * math.cos(lift) + UP * math.sin(lift)).normalized()
        base = radial * rng.uniform(0.95, 1.3) + UP * rng.uniform(0.3, 0.6)
        tip = base + d * rng.uniform(1.9, 2.7)
        tube(mesh, [base, base.lerp(tip, 0.5) + UP * 0.15, tip], [0.05, 0.045, 0.04], 3, "PoppyCenter", (0.76, 0.86), 0.2)
        tube(mesh, [tip, tip + d * 0.25, tip + d * 0.5], [0.03, 0.19, 0.03], 4, "PoppyCenter", (0.86, 0.99), 0.5)


def flower(mesh, rng, top, axis, scale):
    mesh.xf = basis(top, axis, rng.uniform(0, 6.283)) @ Matrix.Scale(scale, 4)
    capsule(mesh)
    stamens(mesh, rng, 150)
    for k in range(4):
        outer = k % 2 == 0
        mesh.xf = basis(top, axis) @ Matrix.Scale(scale, 4) @ Matrix.Rotation(math.radians(90 * k + rng.uniform(-8, 8)), 4, "Z") \
            @ Matrix.Translation((0, 0, 0.0 if outer else 0.18))
        shape = (rng.uniform(13.0, 14.2), 47, (68, 30)) if outer else (rng.uniform(11.4, 12.4), 44, (80, 44))
        petal(mesh, rng, shape)
    mesh.xf = None


def bud(mesh, rng, tip, axis):
    mesh.xf = basis(tip, axis)
    body = [(0.0, 0.45), (0.6, 1.4), (1.6, 1.75), (2.8, 1.7), (3.9, 1.25), (4.6, 0.6), (4.85, 0.0)]
    lathe(mesh, body, 20, "PoppyGreen", lambda j, z: (0.5 + 0.5 * j / 20, z / 4.85))
    for _ in range(140):
        z, a = rng.uniform(0.4, 4.5), rng.uniform(0, 6.283)
        r = 1.75 * math.sin(math.pi * min(z / 4.85, 0.98)) ** 0.7
        radial = Vector((math.cos(a), math.sin(a), 0))
        spike(mesh, radial * r + UP * z, radial + UP * 0.4, rng.uniform(0.6, 1.1), 0.035, "PoppyGreen", (0.25, 0.5))
    mesh.xf = None


def lobe_cut(x):
    """Lobe outline along the leaf: widens slowly to a tip near the lobe's apical end, then cuts
    back steeply into a deep notch, so lobes point toward the leaf apex; small marginal teeth."""
    f = x % 1.0
    tip = f / 0.72 if f < 0.72 else (1 - f) / 0.28
    return 0.28 + 0.66 * tip ** 0.85 + 0.06 * abs(math.sin(math.pi * 4 * x))


def leaf_row(point, tangent, t, shape):
    """Cross-section of a pinnatifid leaf: alternate lobes, folded midrib, drooping wavy edges."""
    wide, lobes, phase = shape
    side = tangent.cross(UP).normalized()
    envelope = math.sin(math.pi * min(t ** 0.8, 1.0)) ** 0.7
    row, uv = [], []
    for k in range(9):
        s = k / 4 - 1
        w = wide * envelope * s * lobe_cut(t * lobes + (phase if s < 0 else 0))
        wave = 0.05 * wide * abs(s) * math.sin(9 * t + 4 * s)
        row.append(point + side * w + UP * (0.06 * wide * abs(s) - 0.12 * wide * s * s * t + wave))
        uv.append((0.75 + 0.245 * w / wide, t))
    return row, uv


def leaf(mesh, rng, base, azimuth, length, lift):
    out = Vector((math.cos(azimuth), math.sin(azimuth), 0))
    rise = 0.3 * length * math.sin(math.radians(lift))
    mid = bezier(base, base + out * 0.3 * length + UP * rise, base + out * 0.7 * length + UP * rise,
                 base + out * length + UP * 0.6, 96)
    shape = (0.2 * length, rng.uniform(5, 7), rng.uniform(0, 1))
    rows = [leaf_row(mid[i], f[0], i / (len(mid) - 1), shape) for i, f in enumerate(frames(mid))]
    sheet(mesh, [r[0] for r in rows], [r[1] for r in rows], "PoppyGreen")


def rosette(mesh, rng, count):
    for k in range(count):
        a = math.radians(k * 360 / count + rng.uniform(-20, 20))
        leaf(mesh, rng, Vector((0, 0, 0.3)), a, rng.uniform(30, 44), rng.uniform(12, 30))


def rise(rng, base, height, lean):
    a = rng.uniform(0, 6.283)
    d, side = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
    return bezier(base, base + UP * 0.33 * height + d * 0.1 * lean + side * rng.uniform(-4, 4),
                  base + UP * 0.66 * height + d * 0.5 * lean + side * rng.uniform(-6, 6),
                  base + UP * height + d * lean, 90)


def nod(rng, start, height, reach):
    """Side shoot whose tip hooks over so the bud hangs."""
    a = rng.uniform(0, 6.283)
    out = Vector((math.cos(a), math.sin(a), 0))
    climb = height - start.z
    return bezier(start, start + out * 4 + UP * 0.6 * climb, start + out * reach + UP * (climb + 5),
                  start + out * (reach + 6) + UP * (climb - 2), 70)


def shoot(mesh, hull, rng, plan):
    """plan: (stem height, lean, flower scale, branch) with branch = None or (kind, from, height)."""
    height, lean, scale, branch = plan
    main = rise(rng, Vector((0, 0, -1.0)), height, lean)
    stem(mesh, hull, rng, main, 0.45)
    flower(mesh, rng, main[-1], main[-1] - main[-3], scale)
    for k, at in enumerate((0.12, 0.24)):
        p = main[int(at * len(main))]
        leaf(mesh, rng, p, rng.uniform(0, 6.283) + k * 2.6, rng.uniform(14, 20), 35)
    if branch:
        side_shoot(mesh, hull, rng, main, branch, scale)


def side_shoot(mesh, hull, rng, main, branch, scale):
    kind, at, top = branch
    start = main[int(at * len(main))]
    if kind == "bud":
        side = nod(rng, start, top, rng.uniform(10, 16))
        stem(mesh, hull, rng, side, 0.36)
        bud(mesh, rng, side[-1], side[-1] - side[-3])
        return
    side = rise(rng, start, top - start.z, rng.uniform(12, 20))
    stem(mesh, hull, rng, side, 0.38)
    flower(mesh, rng, side[-1], side[-1] - side[-3], scale * 0.9)


VARIANTS = {"PoppyA": (168.0, 14.0, 1.0, ("bud", 0.36, 120.0)),
            "PoppyB": (183.0, 26.0, 1.05, None),
            "PoppyC": (152.0, 10.0, 0.96, ("flower", 0.3, 130.0))}


def build(rng, name):
    mesh, hull = Mesh(name), Mesh(name + "_Collider")
    shoot(mesh, hull, rng, VARIANTS[name])
    rosette(mesh, rng, 6)
    return [mesh.build(), hull.build(smooth=False)]
