"""Build 5 production ant-scale solid hero props in Blender 5.2: Acorn, BottleCap, Mushroom, FallenLeaf, GnarledTwig.
Run: blender -b --python ArtSource/Features/MicroProps/build_micro_props.py
"""
import math
import os
import random
import sys
import bmesh
from mathutils import Euler, Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from micro_ops import add_lathe, add_scale_bump, add_tube, bake_ao_export, make_obj, reset_scene


def build_acorn():
    """3.4m x 2.3m sculpted oak acorn lying naturally on its side with 160 overlapping 3D cupule scales."""
    reset_scene()
    obj = make_obj("SM_MicroAcorn", ("MicroAcornNut", "MicroAcornCap"))
    bm = bmesh.new()
    xf = Matrix.Translation((0.0, 0.0, 1.02)) @ Euler((math.radians(82), 0.0, 0.0), "XYZ").to_matrix().to_4x4()
    nut_prof = []
    for i in range(28):
        t = i / 27.0
        z = -0.35 + t * 2.65
        r = 1.06 * math.sin(min(1.0, (t + 0.14) * 0.88) * math.pi) ** 0.72
        if t > 0.90:
            r = max(0.02, r * (1.0 - (t - 0.90) / 0.10) + 0.05 * math.exp(-((t - 0.97) / 0.03) ** 2))
        nut_prof.append((r, z, t))
    add_lathe(bm, nut_prof, segs=44, mat_idx=0, xform=xf, disp_fn=lambda a, v, r, z: (0.018 * math.sin(a * 14 + v * 4), 0.0))
    cap_prof = [(max(0.04, 1.11 * math.sin(max(0.02, (i / 14.0)) * math.pi * 0.60)), -1.04 + (i / 14.0) * 1.18, i / 14.0) for i in range(15)]
    cap_prof.extend([(1.01, 0.14, 0.96), (0.86, 0.04, 1.0)])
    add_lathe(bm, cap_prof, segs=40, mat_idx=1, xform=xf)
    add_acorn_scales(bm, xf)
    stem = [xf @ Vector((0.04 * t, -0.08 * t * t, -1.02 - t * 0.72)) for t in (0.0, 0.35, 0.7, 1.0)]
    add_tube(bm, stem, [0.16, 0.13, 0.11, 0.14], segs=10, mat_idx=1)
    bake_ao_export(bm, obj, "SM_MicroAcorn.fbx")


def add_acorn_scales(bm, xf):
    golden = math.pi * (3.0 - math.sqrt(5.0))
    rot3 = xf.to_3x3()
    for i in range(160):
        t = (i + 0.5) / 160.0
        ang = i * golden
        z = -0.98 + t * 1.08
        r = 1.09 * math.sin(max(0.08, t) * math.pi * 0.60)
        p = xf @ Vector((math.cos(ang) * r, math.sin(ang) * r, z))
        n = (rot3 @ Vector((math.cos(ang), math.sin(ang), -0.45 * (1.0 - t)))).normalized()
        tang = (rot3 @ Vector((0.0, 0.0, 1.0)) - n * (rot3 @ Vector((0.0, 0.0, 1.0))).dot(n)).normalized()
        sc = 0.24 + 0.06 * math.sin(t * math.pi)
        add_scale_bump(bm, p, n, tang, (sc, sc * 1.15, 0.095), mat_idx=1)


def build_bottle_cap():
    """3.1m wide x 0.68m tall weathered 21-tooth crimped crown steel bottle cap (crawlable off-road ramp!)."""
    reset_scene()
    obj = make_obj("SM_MicroBottleCap", ("MicroBottleCap",))
    bm = bmesh.new()
    prof = [
        (0.03, 0.60, 0.0), (0.48, 0.595, 0.15), (0.94, 0.590, 0.30), (1.12, 0.565, 0.38),
        (1.24, 0.592, 0.45), (1.33, 0.555, 0.52), (1.37, 0.42, 0.62), (1.42, 0.22, 0.74),
        (1.48, 0.06, 0.86), (1.51, 0.01, 0.91), (1.45, 0.00, 0.95), (1.37, 0.06, 0.98), (1.28, 0.44, 1.0),
    ]
    def crimp(ang, vc, r, z):
        skirt = max(0.0, (vc - 0.50) / 0.50)
        wave = math.cos(ang * 21.0)
        warp = 0.016 * math.sin(ang * 2.0 + 0.7)
        return (0.115 * wave * (skirt ** 0.95), warp + 0.020 * wave * skirt * (1.0 - skirt))
    add_lathe(bm, prof, segs=168, mat_idx=0, planar_uv=True, disp_fn=crimp)
    bake_ao_export(bm, obj, "SM_MicroBottleCap.fbx")


def add_single_mushroom(bm, base_xy, scale, lean, seed):
    rng = random.Random(seed)
    bx, by = base_xy
    h = 6.8 * scale
    pts = [(bx + lean[0] * (t * t), by + lean[1] * (t * t), -0.25 + t * h) for t in [i / 11.0 for i in range(12)]]
    rads = [scale * (0.78 - 0.36 * (t ** 0.55) + 0.16 * math.exp(-((t - 0.72) / 0.06) ** 2)) for t in [i / 11.0 for i in range(12)]]
    add_tube(bm, pts, rads, segs=16, mat_idx=2, uv_v=0.45, disp_fn=lambda a, t: 0.04 * math.sin(a * 7 + t * 9 + seed))
    top = Vector(pts[-1])
    xf = Matrix.Translation(top) @ Euler((lean[1] * 0.14, -lean[0] * 0.14, rng.uniform(0, 6.28)), "XYZ").to_matrix().to_4x4()
    cap_r = 3.05 * scale
    cap_prof = [(max(0.05, cap_r * math.sin(t * math.pi * 0.52)), scale * (1.25 * math.cos(t * math.pi * 0.55) - 0.15), t) for t in [i / 13.0 for i in range(14)]]
    cap_prof.extend([(cap_r * 0.96, -0.22 * scale, 1.0), (cap_r * 0.85, -0.14 * scale, 0.95)])
    def cap_disp(a, v, r, z):
        w = (0.07 * math.sin(a * 5 + seed) + 0.04 * math.cos(a * 9 - seed)) * v * scale
        return (w * 1.4, w * 0.9)
    add_lathe(bm, cap_prof, segs=44, mat_idx=0, xform=xf, planar_uv=True, disp_fn=cap_disp)
    add_mushroom_gills(bm, xf, cap_r * 0.93, scale)


def add_mushroom_gills(bm, xf, max_r, scale):
    uv = bm.loops.layers.uv.verify()
    count = 64
    for i in range(count):
        a = 2.0 * math.pi * i / count
        ca, sa = math.cos(a), math.sin(a)
        px, py = -sa * 0.015 * scale, ca * 0.015 * scale
        r_in, r_out = 0.42 * scale, max_r
        z_top_in, z_top_out = 0.55 * scale, -0.12 * scale
        z_bot_in, z_bot_out = 0.05 * scale, -0.24 * scale
        pts = [
            xf @ Vector((ca * r_in + px, sa * r_in + py, z_top_in)),
            xf @ Vector((ca * r_out + px, sa * r_out + py, z_top_out)),
            xf @ Vector((ca * r_out - px, sa * r_out - py, z_bot_out)),
            xf @ Vector((ca * r_in - px, sa * r_in - py, z_bot_in)),
        ]
        f = bm.faces.new([bm.verts.new(p) for p in pts])
        f.material_index = 1
        for lp, uvc in zip(f.loops, ((i / count, 0.0), (i / count, 1.0), ((i + 1) / count, 1.0), ((i + 1) / count, 0.0))):
            lp[uv].uv = uvc


def build_mushroom():
    """7.5m tall sculpted parasol mushroom cluster with 3D radial gills and two side companion mushrooms."""
    reset_scene()
    obj = make_obj("SM_MicroMushroom", ("MicroMushroomCap", "MicroMushroomGills", "MicroMushroomStalk"))
    bm = bmesh.new()
    add_single_mushroom(bm, (0.0, 0.0), 1.0, (0.55, 0.20), 11)
    add_single_mushroom(bm, (1.45, 0.95), 0.54, (0.85, 0.45), 23)
    add_single_mushroom(bm, (-1.20, 0.85), 0.38, (-0.65, 0.50), 37)
    bake_ao_export(bm, obj, "SM_MicroMushroom.fbx")


def leaf_width(v):
    """Sculpted oak/broadleaf multi-lobed contour width (0..1)."""
    env = math.sin(max(0.0, min(1.0, v)) * math.pi) ** 0.72
    lobes = 0.74 + 0.26 * math.sin(v * math.pi * 6.0 - 0.5)
    return max(0.06, env * lobes)


def build_fallen_leaf():
    """9.5m long x 5.8m wide curled oak fallen leaf ramp with 3D sculpted central midrib and 10 lateral veins."""
    reset_scene()
    obj = make_obj("SM_MicroFallenLeaf", ("MicroFallenLeaf",))
    bm = bmesh.new()
    uv = bm.loops.layers.uv.verify()
    nu, nv = 24, 42
    grid = []
    for iv in range(nv + 1):
        v = iv / nv
        half_w = 2.85 * leaf_width(v)
        x = (v - 0.5) * 9.2
        arch = 0.28 * math.sin(v * math.pi) - 0.08 * math.sin(v * math.pi * 2.0)
        row = []
        for iu in range(nu + 1):
            u = iu / nu
            s = (u - 0.5) * 2.0
            y = s * half_w
            curl = 0.34 * (abs(s) ** 2.2) * (0.55 + 0.45 * math.sin(v * math.pi * 3.0))
            rib = 0.08 * math.exp(-((s / 0.07) ** 2)) * (1.1 - v * 0.6)
            lat = 0.04 * max(0.0, math.cos((v * 7.5 - abs(s) * 2.2) * math.pi)) ** 8 * (1.0 - abs(s) * 0.5)
            z = max(-0.02, arch + curl + rib + lat - 0.04)
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)
    for iv in range(nv):
        for iu in range(nu):
            f = bm.faces.new((grid[iv][iu], grid[iv][iu + 1], grid[iv + 1][iu + 1], grid[iv + 1][iu]))
            f.material_index = 0
            u0, u1, v0, v1 = iu / nu, (iu + 1) / nu, iv / nv, (iv + 1) / nv
            for lp, p in zip(f.loops, ((u0, v0), (u1, v0), (u1, v1), (u0, v1))):
                lp[uv].uv = p
    # Add sculpted woody petiole stalk at leaf base
    pet = [(-4.6 - t * 1.45, 0.14 * t * t, 0.08 + 0.16 * t) for t in (0.0, 0.35, 0.7, 1.0)]
    add_tube(bm, pet, [0.11, 0.09, 0.08, 0.10], segs=8, mat_idx=0)
    bake_ao_export(bm, obj, "SM_MicroFallenLeaf.fbx", ao_height=False)


def build_gnarled_twig():
    """9.0m long x 0.85m thick furrowed bark log bridge with forked stub and splintered heartwood ends."""
    reset_scene()
    obj = make_obj("SM_MicroGnarledTwig", ("MicroBark", "MicroWoodCore"))
    bm = bmesh.new()
    ts = [i / 23.0 for i in range(24)]
    pts = [(-4.5 + t * 9.0, 0.42 * math.sin(t * math.pi * 1.4) - 0.18 * t, 0.34 + 0.16 * math.sin(t * math.pi)) for t in ts]
    rads = [0.46 - 0.10 * t + 0.09 * math.exp(-((t - 0.38) / 0.08) ** 2) + 0.06 * math.exp(-((t - 0.72) / 0.07) ** 2) for t in ts]
    bark_disp = lambda a, t: 0.095 * math.sin(a * 9 + t * 8) + 0.055 * math.cos(a * 17 - t * 14)
    rows = add_tube(bm, pts, rads, segs=22, mat_idx=0, uv_v=0.45, disp_fn=bark_disp, cap=(False, False))
    add_splinter_cap(bm, rows[0][0], Vector((-1, 0, 0)), 1)
    add_splinter_cap(bm, list(reversed(rows[-1][0])), Vector((1, 0, 0)), 1)
    fork_o = Vector(pts[9])
    fork_pts = [fork_o + Vector((t * 1.65, t * 1.45 + 0.12 * math.sin(t * 3), t * 0.75)) for t in [i / 7.0 for i in range(8)]]
    fork_rads = [0.27 - 0.10 * t for t in [i / 7.0 for i in range(8)]]
    frows = add_tube(bm, fork_pts, fork_rads, segs=14, mat_idx=0, uv_v=0.5, disp_fn=bark_disp, cap=(False, False))
    add_splinter_cap(bm, list(reversed(frows[-1][0])), Vector((0.7, 0.6, 0.3)).normalized(), 1)
    bake_ao_export(bm, obj, "SM_MicroGnarledTwig.fbx")


def add_splinter_cap(bm, ring, out_dir, mat_idx):
    uv = bm.loops.layers.uv.verify()
    center = sum((v.co for v in ring), Vector()) / len(ring)
    tip = bm.verts.new(center + out_dir * 0.24)
    for i in range(len(ring)):
        v0, v1 = ring[i], ring[(i + 1) % len(ring)]
        f = bm.faces.new((v0, v1, tip))
        f.material_index = mat_idx
        for lp, p in zip(f.loops, ((0.0, 0.0), (1.0, 0.0), (0.5, 1.0))):
            lp[uv].uv = p


def main():
    build_acorn()
    build_bottle_cap()
    build_mushroom()
    build_fallen_leaf()
    build_gnarled_twig()


if __name__ == "__main__":
    main()
