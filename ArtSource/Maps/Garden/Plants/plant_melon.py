"""Cantaloupe (Cucumis melo) at ant scale.

Five hairy pentagonal vines (1.9 m thick) creep over the soil from the root crown, with
round five-lobed leaves 30-40 m wide on 16-26 m petioles, coiled tendrils, small yellow
flowers and three netted fruits 48-60 m across, sunk into the soil, at the positions in
garden_spec.MELON_FRUITS (local x -> Blender x, local z -> Blender y).
"""
import math
import os
import bpy
import numpy as np
from mathutils import Matrix, Vector
from plant_kit import Mesh, along, bezier, quads, sheet, spike, spline, tube
import garden_spec as spec

UP = Vector((0, 0, 1))
SINK, MOUND = 2.8, 0.7
VINE_UV, PETAL_UV = (0.75, 0.875), (0.875, 1.0)


def soil(p):
    """Soil height relative to the crown, which sits on a 0.7 m mound of radius 7 m."""
    return -MOUND * (1 - math.exp(-((p.x * p.x + p.y * p.y) / 49.0)))


def oriented(origin, forward, normal):
    z = normal.normalized()
    y = (forward - z * forward.dot(z)).normalized()
    m = Matrix((y.cross(z), y, z)).transposed().to_4x4()
    m.translation = origin
    return m


def fruits():
    return [(Vector((x, z, 0.0)), r) for x, z, r in spec.MELON_FRUITS]


def route(rng, target, reach):
    """Waypoints from the crown towards `target`, bending around a fruit if one is given."""
    a = math.atan2(target.y, target.x)
    side = Vector((-math.sin(a), math.cos(a), 0))
    pts = [Vector((0, 0, 0)), target * 0.45 + side * rng.uniform(-9, 9)]
    pts.append(target)
    pts.append(target * (reach / target.length) + side * rng.uniform(-12, 12))
    return pts


def settle(points, radius):
    return [Vector((p.x, p.y, soil(p) + radius + 0.15 + 0.25 * math.sin(p.length * 0.21))) for p in points]


def vine_paths(rng):
    paths = []
    for centre, r in fruits():
        a = math.atan2(centre.y, centre.x) + math.radians(rng.uniform(-14, 14))
        beside = centre + Vector((-math.sin(a), math.cos(a), 0)) * (r + 2.0) * rng.choice((-1, 1))
        paths.append(route(rng, beside, min(86.0, centre.length + 24)))
    for a in (rng.uniform(150, 200), rng.uniform(250, 300)):
        aim = Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0)) * rng.uniform(48, 60)
        paths.append(route(rng, aim, rng.uniform(76, 86)))
    return [settle(spline(p, 1.5), 0.95) for p in paths]


def vine(mesh, hull, rng, points, thickness):
    n = len(points)
    radii = [thickness * (1 - 0.5 * i / (n - 1)) for i in range(n)]
    tube(mesh, points, radii, 5, "MelonLeaf", VINE_UV, 0.1)
    tube(hull, points[::4] + [points[-1]], radii[::4] + [radii[-1]], 5, "Collider")
    for i in range(1, n):
        p, t = points[i], (points[i] - points[i - 1]).normalized()
        for a in rng.uniform(0, 6.283, 2):
            radial = Matrix.Rotation(a, 3, t) @ t.cross(UP).normalized()
            spike(mesh, p + radial * radii[i], radial + t * 0.5, rng.uniform(0.3, 0.6), 0.03, "MelonLeaf", (0.81, 0.5))


def blade_point(theta, f, diameter, phase):
    lobed = 0.84 + 0.16 * abs(math.cos(2.5 * theta)) ** 0.6 + 0.022 * ((theta * 31 / math.pi) % 1.0)
    reach = 0.5 * diameter * lobed * (1 - 0.22 * math.exp(-((theta - math.pi) / 0.3) ** 2))
    rho = max(f, 0.03) * reach
    x, y = rho * math.sin(theta), 0.38 * diameter + rho * math.cos(theta)
    crumple = 0.012 * math.sin(13 * theta + 5 * f + phase) * f * f + 0.009 * math.sin(23 * theta - phase) * f ** 3
    z = diameter * (0.05 * f * f + 0.02 * f ** 3 * math.sin(7 * theta + phase) + crumple)
    return Vector((x, y, z)), (0.75 * (0.5 + x / (1.06 * diameter)), y / (1.06 * diameter) + 0.12)


def blade(mesh, rng, joint, forward, diameter):
    tilt = math.radians(rng.uniform(-8, 28))
    mesh.xf = oriented(joint, forward, UP * math.cos(tilt) - forward * math.sin(tilt))
    phase = rng.uniform(0, 6.283)
    rows = [[blade_point(2 * math.pi * j / 72, i / 12, diameter, phase) for j in range(73)] for i in range(13)]
    sheet(mesh, [[c[0] for c in r] for r in rows], [[c[1] for c in r] for r in rows], "MelonLeaf")
    mesh.xf = None


def leaf(mesh, rng, node, lateral):
    rise = math.radians(rng.uniform(52, 70))
    d = (lateral * math.cos(rise) + UP * math.sin(rise)).normalized()
    length = rng.uniform(16, 26)
    tip = node + d * length
    stalk = bezier(node, node + d * 0.4 * length, tip - UP * 2 + lateral * 2, tip + lateral * 1.5, 10)
    tube(mesh, stalk, [0.45 - 0.13 * i / 9 for i in range(10)], 6, "MelonLeaf", VINE_UV, 0.1)
    blade(mesh, rng, stalk[-1], lateral, rng.uniform(30, 40))


def tendril(mesh, rng, node, lateral):
    axis = (lateral + UP * 0.35).normalized()
    a, b = axis.cross(UP).normalized(), axis.cross(axis.cross(UP)).normalized()
    pts = []
    for k in range(61):
        t = k / 60
        coil = 0.55 * min(1.0, t / 0.2)
        pts.append(node + axis * 5.5 * t + (a * math.cos(t * 37.7) + b * math.sin(t * 37.7)) * coil)
    tube(mesh, pts, [0.11] * len(pts), 3, "MelonLeaf", VINE_UV, 0.1)


def flower(mesh, rng, node):
    top = node + UP * rng.uniform(3.0, 4.5)
    tube(mesh, [node, node.lerp(top, 0.5), top], [0.2, 0.17, 0.15], 4, "MelonLeaf", VINE_UV, 0.1)
    for k in range(5):
        mesh.xf = Matrix.Translation(top) @ Matrix.Rotation(math.radians(72 * k + rng.uniform(-6, 6)), 4, "Z")
        rows = [[flower_point(-1 + 2 * j / 6, i / 5) for j in range(7)] for i in range(6)]
        sheet(mesh, [[c[0] for c in r] for r in rows], [[c[1] for c in r] for r in rows], "MelonLeaf")
    mesh.xf = None


def flower_point(s, t):
    a, rho = math.radians(38) * s, t * 3.2 * (1 - 0.15 * s * s)
    beta = math.radians(55 - 40 * t)
    p = Vector((rho * math.sin(a), 0.25 + rho * math.cos(a) * math.cos(beta), rho * math.cos(a) * math.sin(beta)))
    return p, (PETAL_UV[0] + 0.125 * (0.5 + 0.5 * math.sin(a) * t / math.sin(math.radians(38))), t)


def nodes(mesh, rng, points, start, spacing):
    travelled, mark, side = 0.0, start, 1
    for i in range(1, len(points) - 3):
        travelled += (points[i] - points[i - 1]).length
        if travelled < mark:
            continue
        mark += spacing * rng.uniform(0.8, 1.2)
        side = -side
        t = (points[i + 1] - points[i]).normalized()
        node(mesh, rng, points[i], (t.cross(UP) * side).normalized())


def node(mesh, rng, p, lateral):
    for centre, r in fruits():
        if (p + lateral * 20 - centre).xy.length < r + 12:
            lateral = -lateral
    leaf(mesh, rng, p, lateral)
    if rng.random() < 0.65:
        tendril(mesh, rng, p, -lateral)
    if rng.random() < 0.35:
        flower(mesh, rng, p + lateral * 1.2)


def rind_heights(path):
    """Blurred rind relief in metres, rows from the soil-side pole (v = 0) upwards."""
    img = bpy.data.images.load(path, check_existing=True)
    img.colorspace_settings.name = "Non-Color"
    w, h = img.size
    px = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(px)
    g = px.reshape(h, w, 4)[..., 0] * 65.535 - 0.5
    return g.reshape(h // 4, 4, w // 4, 4).mean((1, 3))


def sphere(mesh, origin, radius, grid, relief):
    """Oblate netted fruit; equirectangular uv with the pale soil spot at the bottom pole."""
    rows, cols = grid
    ids, uvs = [], []
    for i in range(rows + 1):
        v = i / rows
        lat = (v - 0.5) * math.pi
        row, uv = [], []
        for j in range(cols + 1):
            u = j / cols
            d = Vector((math.cos(lat) * math.cos(2 * math.pi * u), math.cos(lat) * math.sin(2 * math.pi * u), 0.88 * math.sin(lat)))
            lift = relief[int(v * (relief.shape[0] - 1)), int(u * (relief.shape[1] - 1))] if relief is not None else 0.0
            row.append(mesh.vert(origin + d * radius + d.normalized() * lift))
            uv.append((u, v))
        ids.append(row)
        uvs.append(uv)
    quads(mesh, ids, uvs, "MelonRind" if relief is not None else "Collider", False)


def fruit(mesh, hull, rng, centre, radius, relief):
    origin = Vector((centre.x, centre.y, soil(centre) + 0.88 * radius - SINK))
    mesh.xf = Matrix.Translation(origin) @ Matrix.Rotation(rng.uniform(0, 6.283), 4, "Z")
    sphere(mesh, Vector(), radius, (96, 192), relief)
    mesh.xf = None
    sphere(hull, origin, radius, (12, 24), None)
    return origin


def peduncle(mesh, hull, points, origin, radius):
    near = min(points, key=lambda p: (p - origin).xy.length)
    toward = Vector(((near - origin).x, (near - origin).y, 0)).normalized()
    attach = origin + (toward * 0.55 + UP * 0.8).normalized() * radius * 0.9
    stalk = bezier(near, near + UP * 2.5, attach + UP * 3.0 + toward * 1.5, attach, 12)
    radii = [0.6 + 0.3 * i / 11 for i in range(12)]
    tube(mesh, stalk, radii, 6, "MelonLeaf", VINE_UV, 0.1)
    tube(hull, stalk[::3] + [stalk[-1]], radii[::3] + [radii[-1]], 5, "Collider")


def branches(mesh, hull, rng, points):
    for f in rng.uniform(0.2, 0.75, 3):
        start, t = along(points, f)
        a = math.radians(rng.choice((-1, 1)) * rng.uniform(35, 60))
        d = Matrix.Rotation(a, 3, "Z") @ Vector((t.x, t.y, 0)).normalized()
        length = min(rng.uniform(22, 38), max(8.0, 92 - start.xy.length))
        mid = start + d * length * 0.5 + d.cross(UP) * rng.uniform(-4, 4)
        path = settle(spline([start, mid, start + d * length], 1.5), 0.7)
        vine(mesh, hull, rng, path, 0.7)
        nodes(mesh, rng, path, 5.0, 10.0)


def build(rng, textures):
    mesh, hull = Mesh("Melon"), Mesh("Melon_Collider")
    relief = rind_heights(os.path.join(textures, "MelonRind_Height.png"))
    paths = vine_paths(rng)
    for points in paths:
        vine(mesh, hull, rng, points, 0.95)
        nodes(mesh, rng, points, 8.0, 11.0)
        branches(mesh, hull, rng, points)
    for (centre, radius), points in zip(fruits(), paths):
        origin = fruit(mesh, hull, rng, centre, radius, relief)
        peduncle(mesh, hull, points, origin, radius)
    return [mesh.build(), hull.build(smooth=False)]
