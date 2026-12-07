"""Build hero reference plants part A (Carrot, Tomato Tree w/ Clusters, Swiss Chard, Green & Red Lettuce).
Run: blender -b --python ArtSource/Maps/Garden/RefAssets/build_ref_plants_a.py
"""
import math
import os
import sys
import random
import bmesh
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ref_mesh_ops import add_curved_leaf, add_ribbed_fruit, add_stem, bake_ao_and_export, make_obj, reset_scene


def build_carrot():
    reset_scene()
    obj = make_obj("SM_RefCarrot", ("RefCarrotRoot", "RefStem", "RefCarrotFrond"))
    bm = bmesh.new()
    # Tapered grooved orange carrot body half-buried in soil (z=-0.9..+1.35 m)
    pts = [(0.0, 0.0, -0.90), (0.04, 0.02, -0.35), (0.06, 0.03, 0.25), (0.04, 0.02, 0.85),
           (0.01, 0.01, 1.22), (0.0, 0.0, 1.38)]
    rads = [0.22, 0.42, 0.56, 0.65, 0.62, 0.40]
    add_stem(bm, pts, rads, segs=32, mat_idx=0, uv_scale=0.45, cap_end=True)
    # 16 arching crisp green stalks + dense feathery pinnate carrot fronds curving overhead
    rng = random.Random(11)
    for k in range(16):
        ang = (k / 16.0) * 2.0 * math.pi + rng.uniform(-0.12, 0.12)
        pitch = 26.0 + (k % 3) * 16.0 + rng.uniform(-4, 4)
        length = 3.2 + (k % 3) * 0.9 + rng.uniform(-0.2, 0.3)
        dx, dy = math.cos(ang), math.sin(ang)
        s_pts = [(dx * (0.14 + t * length * 0.52), dy * (0.14 + t * length * 0.52),
                  1.30 + t * length * 0.85 - (t * t) * 0.45) for t in (0.0, 0.35, 0.7, 1.0)]
        add_stem(bm, s_pts, [0.075, 0.055, 0.035, 0.018], segs=7, mat_idx=1)
        # 2 layered feathery fronds per stalk for rich backlit fern volume
        for off_t, sc in ((0.42, 0.82), (0.78, 1.05)):
            base = Vector(s_pts[1]).lerp(Vector(s_pts[3]), off_t)
            yaw = math.degrees(ang) - 90.0
            add_curved_leaf(bm, base, (pitch, rng.uniform(-18, 18), yaw), (1.35 * sc, 2.35 * sc), (0.65, 0.14, 0.06), mat_idx=2)
    bake_ao_and_export(bm, obj, "SM_RefCarrot.fbx")


def add_tomato_truss(bm, anchor, yaw_deg, seed):
    rng = random.Random(seed)
    ang = math.radians(yaw_deg)
    d = Vector((math.cos(ang), math.sin(ang), 0.0))
    # Hanging curved raceme stem with 5 glossy ripe/ripening tomatoes + 5-pointed star calyces
    p0 = Vector(anchor)
    pts = [p0 + d * (t * 0.85) + Vector((0, 0, -0.15 - t * 1.15)) for t in (0.0, 0.35, 0.7, 1.0)]
    add_stem(bm, pts, [0.052, 0.040, 0.030, 0.020], segs=6, mat_idx=0)
    for k, (frac, ripe) in enumerate(((0.22, True), (0.42, False), (0.58, True), (0.78, True), (0.95, True))):
        p = Vector(pts[0]).lerp(Vector(pts[-1]), frac)
        side = Vector((-d.y, d.x, 0.0)) * (0.34 if k % 2 else -0.34)
        fruit_c = p + side + Vector((rng.uniform(-0.08, 0.08), rng.uniform(-0.08, 0.08), -0.34))
        rad = rng.uniform(0.32, 0.42)
        add_stem(bm, [p, fruit_c + Vector((0, 0, rad * 0.85))], [0.024, 0.018], segs=5, mat_idx=0)
        add_ribbed_fruit(bm, fruit_c, (rad, rad, rad * 0.88), ribs=(5, 0.03), mat_idx=(2 if ripe else 3), segs_u=18, segs_v=12)
        # 5-point crisp green star calyx hugging top of tomato
        top = fruit_c + Vector((0, 0, rad * 0.82))
        for j in range(5):
            add_curved_leaf(bm, top, (-16.0, 0.0, j * 72.0 + rng.uniform(-10, 10)), (0.11, rad * 0.95), (-0.12, 0.04, 0.01), mat_idx=0)


def build_tomato_tree():
    reset_scene()
    obj = make_obj("SM_RefTomatoTree", ("RefStem", "RefTomatoLeaf", "RefTomatoRipe", "RefTomatoGreen"))
    bm = bmesh.new()
    # Thick branching tomato tree trunk arching over the trail (z=0..8.8m)
    trunk = [(0.0, 0.0, -0.3), (0.12, -0.05, 1.8), (0.35, -0.15, 3.8), (0.68, -0.10, 5.8), (1.10, 0.05, 7.6), (1.55, 0.20, 8.8)]
    add_stem(bm, trunk, [0.28, 0.24, 0.20, 0.16, 0.12, 0.07], segs=12, mat_idx=0)
    rng = random.Random(22)
    # 7 arching major branches with compound serrated tomato leaf sprays + hanging tomato trusses
    for b_idx, (tz, yaw, reach) in enumerate(((2.6, -25, 2.8), (3.4, 155, 2.6), (4.3, 45, 3.4), (5.0, -110, 3.2),
                                              (5.9, 12, 3.8), (6.7, 130, 3.3), (7.5, -55, 3.1))):
        t = min(1.0, tz / 8.8)
        root = Vector(trunk[0]).lerp(Vector(trunk[-1]), t)
        a = math.radians(yaw)
        d = Vector((math.cos(a), math.sin(a), 0.0))
        br = [root + d * (u * reach) + Vector((0, 0, math.sin(u * math.pi * 0.75) * 0.9 - u * u * 0.35)) for u in (0.0, 0.35, 0.7, 1.0)]
        add_stem(bm, br, [0.13, 0.095, 0.065, 0.032], segs=8, mat_idx=0)
        for u_lf in (0.30, 0.55, 0.80, 0.98):
            pos = Vector(br[0]).lerp(Vector(br[-1]), u_lf)
            for s in (-1.0, 1.0):
                add_curved_leaf(bm, pos, (rng.uniform(-14, 18), rng.uniform(-16, 16), yaw - 90.0 + s * 42.0),
                                (1.45, 2.15), (0.48, 0.16, 0.06), mat_idx=1)
        if b_idx in (0, 2, 3, 4, 5):
            add_tomato_truss(bm, Vector(br[1]).lerp(Vector(br[2]), 0.45), yaw + 25.0, 100 + b_idx)
    bake_ao_and_export(bm, obj, "SM_RefTomatoTree.fbx")


def build_swiss_chard():
    reset_scene()
    obj = make_obj("SM_RefSwissChard", ("RefChardLeaf",))
    bm = bmesh.new()
    # Centerpiece rosette of 15 lush ruby-stalked crinkled Swiss Chard leaves (2.2..3.6m tall)
    rng = random.Random(33)
    for k in range(15):
        ring = k // 5
        ang = (k % 5) * 72.0 + ring * 26.0 + rng.uniform(-8, 8)
        tilt = 14.0 + ring * 18.0 + rng.uniform(-4, 4)
        h = 3.55 - ring * 0.45 + rng.uniform(-0.15, 0.20)
        w = 1.65 - ring * 0.10
        r0 = 0.14 + ring * 0.18
        rad = math.radians(ang)
        origin = (math.cos(rad) * r0, math.sin(rad) * r0, -0.05)
        add_curved_leaf(bm, origin, (90.0 - tilt, rng.uniform(-12, 12), ang - 90.0), (w, h), (0.85, 0.28, 0.11), mat_idx=0)
    bake_ao_and_export(bm, obj, "SM_RefSwissChard.fbx")


def build_lettuce(name, mat_name, seed):
    reset_scene()
    obj = make_obj(name, (mat_name,))
    bm = bmesh.new()
    rng = random.Random(seed)
    # 24 ruffled curly rosette leaves spiraling cleanly outward from compact center
    for k in range(24):
        frac = k / 23.0
        ang = k * 137.5 + rng.uniform(-6, 6)
        pitch = 74.0 - frac * 54.0 + rng.uniform(-5, 5)
        length = 0.65 + frac * 1.05
        width = 0.58 + frac * 0.72
        rad = math.radians(ang)
        r0 = 0.08 + frac * 0.26
        add_curved_leaf(bm, (math.cos(rad) * r0, math.sin(rad) * r0, -0.02),
                        (pitch, rng.uniform(-14, 14), ang - 90.0), (width, length), (0.35 + frac * 0.28, 0.22, 0.12), mat_idx=0)
    bake_ao_and_export(bm, obj, name + ".fbx")


def main():
    build_carrot()
    build_tomato_tree()
    build_swiss_chard()
    build_lettuce("SM_RefLettuceGreen", "RefLettuceGreen", 44)
    build_lettuce("SM_RefLettuceRed", "RefLettuceRed", 45)


main()
