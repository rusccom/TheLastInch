"""Build ant-scale bendable botanical flora with per-stalk UV1: SM_MicroGrassRibbon (11-15m) & SM_MicroPoppy.
Run: blender -b --python ArtSource/Features/MicroProps/build_micro_flora.py
"""
import math
import os
import random
import sys
import bmesh
from mathutils import Euler, Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from micro_ops import add_lathe, add_tube, bake_ao_export, make_obj, reset_scene


def tag_uv1(bm, before, uv_root, ox, oy):
    for f in bm.faces:
        if f not in before:
            for lp in f.loops:
                lp[uv_root].uv = (ox, 1.0 + oy)


def add_grass_blade(bm, origin, yaw_deg, height, width, arch, mat_idx=0):
    """V-folded 3D ant-scale grass ribbon (5 cross-section verts, 18 length segments) arching overhead."""
    uv = bm.loops.layers.uv.verify()
    cy, sy = math.cos(math.radians(yaw_deg)), math.sin(math.radians(yaw_deg))
    fwd, side = Vector((cy, sy, 0.0)), Vector((-sy, cy, 0.0))
    ox, oy = origin
    nv, nu = 18, 4
    grid = []
    for iv in range(nv + 1):
        v = iv / nv
        w = width * (1.0 - 0.15 * v) * math.sin(min(1.0, (1.0 - v) * 1.15) * math.pi * 0.5) ** 0.55
        if iv == nv:
            w = 0.015
        bend = arch * (v ** 1.85)
        z = -0.15 + height * (v - 0.28 * (v ** 2.6))
        twist = 0.22 * math.sin(v * math.pi * 1.3)
        center = Vector((ox, oy, 0.0)) + fwd * bend + Vector((0.0, 0.0, z))
        row = []
        for iu in range(nu + 1):
            u = iu / nu
            s = (u - 0.5) * 2.0
            keel = -0.12 * width * (1.0 - abs(s)) * (1.0 - v * 0.65)
            p = center + side * (s * w * 0.5 * math.cos(twist)) + fwd * (keel + s * w * 0.14 * math.sin(twist))
            p.z += abs(s) * 0.08 * width * (1.0 - v * 0.7)
            row.append(bm.verts.new(p))
        grid.append(row)
    for iv in range(nv):
        for iu in range(nu):
            f = bm.faces.new((grid[iv][iu], grid[iv][iu + 1], grid[iv + 1][iu + 1], grid[iv + 1][iu]))
            f.material_index = mat_idx
            for lp, p in zip(f.loops, ((iu / nu, iv / nv), ((iu + 1) / nu, iv / nv), ((iu + 1) / nu, (iv + 1) / nv), (iu / nu, (iv + 1) / nv))):
                lp[uv].uv = p


def build_grass_ribbon():
    """True ant-scale towering wild grass ribbons (0.72m wide x 10-15m tall, V-folded 3D blades with UV1 roots)."""
    reset_scene()
    obj = make_obj("SM_MicroGrassRibbon", ("MicroGrassBlade",))
    bm = bmesh.new()
    bm.loops.layers.uv.verify()
    uv_root = bm.loops.layers.uv.new("StalkRoot")
    rng = random.Random(404)
    for k in range(5):
        ang = k * 72.0 + rng.uniform(-16.0, 16.0)
        rad = rng.uniform(0.28, 0.68)
        ox, oy = math.cos(math.radians(ang)) * rad, math.sin(math.radians(ang)) * rad
        before = set(bm.faces)
        add_grass_blade(bm, (ox, oy), ang + rng.uniform(-18, 18), rng.uniform(9.5, 14.5), rng.uniform(0.62, 0.86), rng.uniform(3.2, 5.4))
        tag_uv1(bm, before, uv_root, ox, oy)
    bake_ao_export(bm, obj, "SM_MicroGrassRibbon.fbx")


def add_silk_petal(bm, origin, rot_deg, size, mat_idx, seed):
    """High-res 10x10 ruffled, scalloped, crinkled translucent poppy silk petal."""
    uv = bm.loops.layers.uv.verify()
    xf = Matrix.Translation(Vector(origin)) @ Euler(tuple(math.radians(a) for a in rot_deg), "XYZ").to_matrix().to_4x4()
    nu, nv = 10, 10
    grid = []
    for iv in range(nv + 1):
        v = iv / nv
        w_env = math.sin(min(1.0, v * 0.88 + 0.12) * math.pi) ** 0.50 * (0.42 + 0.84 * v)
        row = []
        for iu in range(nu + 1):
            u = iu / nu
            s = (u - 0.5) * 2.0
            scallop = 1.0 + 0.06 * math.sin(s * math.pi * 3.5 + seed) * (v ** 1.4)
            sx = s * size[0] * 0.5 * w_env
            sy = v * size[1] * scallop
            cup = 0.42 * size[1] * math.sin(v * math.pi * 0.78) - 0.08 * size[1] * (v * v)
            bowl = 0.22 * size[0] * (s * s) * math.sin(v * math.pi * 0.88)
            crepe = 0.042 * size[0] * math.sin(s * 10.0 + seed) * (v ** 1.2)
            row.append(bm.verts.new(xf @ Vector((sx, sy, cup + bowl + crepe))))
        grid.append(row)
    for iv in range(nv):
        for iu in range(nu):
            f = bm.faces.new((grid[iv][iu], grid[iv][iu + 1], grid[iv + 1][iu + 1], grid[iv + 1][iu]))
            f.material_index = mat_idx
            for lp, p in zip(f.loops, ((iu / nu, iv / nv), ((iu + 1) / nu, iv / nv), ((iu + 1) / nu, (iv + 1) / nv), (iu / nu, (iv + 1) / nv))):
                lp[uv].uv = p


def add_poppy_head(bm, top, rng, seed):
    """Sculpted ribbed seed capsule + crown disc + 28 curved golden-tipped stamens + 6 silk petals."""
    pod_prof = [(max(0.03, 0.22 * math.sin(max(0.06, t) * math.pi * 0.92)), 0.10 + t * 0.38, t) for t in [i / 9.0 for i in range(10)]]
    pod_prof.extend([(0.24, 0.50, 0.95), (0.04, 0.52, 1.0)])
    xf = Matrix.Translation(top)
    add_lathe(bm, pod_prof, segs=18, mat_idx=2, xform=xf, disp_fn=lambda a, v, r, z: (0.020 * math.cos(a * 10) * math.sin(v * math.pi), 0.0))
    for i in range(28):
        ang = 2.0 * math.pi * i / 28.0 + rng.uniform(-0.08, 0.08)
        ca, sa = math.cos(ang), math.sin(ang)
        pts = [top + Vector((ca * (0.12 + 0.26 * t), sa * (0.12 + 0.26 * t), 0.16 + 0.36 * t - 0.06 * t * t)) for t in (0.0, 0.5, 1.0)]
        add_tube(bm, pts, [0.014, 0.012, 0.028], segs=5, mat_idx=2)
    for layer, (pitch, sz, count, off) in enumerate(((18.0, (1.48, 1.36), 3, 0.0), (32.0, (1.56, 1.44), 3, 60.0))):
        for p in range(count):
            add_silk_petal(bm, top + Vector((0, 0, 0.04 + 0.04 * layer)), (pitch + rng.uniform(-4, 4), rng.uniform(-3, 3), p * 120.0 + off + seed * 17), sz, 1, seed + p * 7 + layer * 13)


def add_basal_rosette(bm, origin, rng):
    """Deeply arched basal poppy leaves hugging the soil around the stalk root."""
    for i in range(4):
        ang = i * 90.0 + rng.uniform(-22, 22)
        add_grass_blade(bm, origin, ang, rng.uniform(0.9, 1.4), rng.uniform(0.42, 0.58), rng.uniform(0.95, 1.35), mat_idx=0)


def build_micro_poppy():
    """Production ant-scale 3-stalk sculpted field poppy with 28 stamens/pod, 6 silk petals, and UV1 stalk roots."""
    reset_scene()
    obj = make_obj("SM_MicroPoppy", ("MicroPoppyStem", "MicroPoppyPetal", "RefPoppyCenter"))
    bm = bmesh.new()
    bm.loops.layers.uv.verify()
    uv_root = bm.loops.layers.uv.new("StalkRoot")
    rng = random.Random(909)
    ts = [i / 13.0 for i in range(14)]
    spots = ((0.0, 0.0, 4.4), (0.68, 0.38, 3.6), (-0.58, 0.44, 5.1))
    for k, (ox, oy, h) in enumerate(spots):
        before = set(bm.faces)
        lx, ly = rng.uniform(-0.45, 0.45), rng.uniform(-0.45, 0.45)
        pts = [(ox + lx * (t * t) + 0.12 * math.sin(t * math.pi * 1.5 + k), oy + ly * (t * t), -0.15 + t * h) for t in ts]
        rads = [0.092 - 0.042 * t for t in ts]
        add_tube(bm, pts, rads, segs=10, mat_idx=0, uv_v=0.8)
        add_poppy_head(bm, Vector(pts[-1]), rng, k + 1)
        add_basal_rosette(bm, (ox, oy), rng)
        tag_uv1(bm, before, uv_root, ox, oy)
    bake_ao_export(bm, obj, "SM_MicroPoppy.fbx")


def main():
    build_grass_ribbon()
    build_micro_poppy()


if __name__ == "__main__":
    main()
