"""Build hero reference plants part B (Squash Vine + Blossom + Striped Gourd, Mossy Boulders, Poppies, Lupines, Sprouts).
Run: blender -b --python ArtSource/Maps/Garden/RefAssets/build_ref_plants_b.py
"""
import math
import os
import sys
import random
import bmesh
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ref_mesh_ops import add_curved_leaf, add_ribbed_fruit, add_stem, add_tendril, bake_ao_and_export, make_obj, reset_scene


def add_squash_blossom(bm, origin, rot_deg):
    """Radiant fluted 5-petal golden-orange trumpet squash blossom (Image/Map/1.png right foreground)."""
    for k in range(5):
        add_curved_leaf(bm, origin, (rot_deg[0] + 18.0, rot_deg[1], rot_deg[2] + k * 72.0),
                        (0.68, 1.48), (-0.34, 0.24, 0.06), mat_idx=3)


def build_squash_vine():
    reset_scene()
    obj = make_obj("SM_RefSquashVine", ("RefStem", "RefSquashLeaf", "RefSquashRind", "RefSquashFlower"))
    bm = bmesh.new()
    # Thick winding hairy green squash vine cascading down the right embankment
    vine = [(-1.8, -0.3, 0.15), (-0.6, 0.1, 0.35), (0.6, -0.1, 0.55), (1.9, 0.2, 0.95), (3.1, 0.4, 1.45)]
    add_stem(bm, vine, [0.16, 0.15, 0.14, 0.12, 0.09], segs=10, mat_idx=0)
    # 7 huge 5-lobed palmate squash leaves forming the dramatic overhead glowing canopy
    leaf_specs = [
        ((0.4, 0.2, 0.6), (1.2, -1.8, 3.8), (-18, 14, -125), 3.9),
        ((1.2, 0.1, 0.8), (0.2, -1.2, 4.4), (-12, -10, -150), 4.2),
        ((1.8, 0.3, 1.0), (2.4, -0.8, 3.4), (-22, 18, -95), 3.6),
        ((-0.4, 0.1, 0.4), (-1.4, -0.6, 2.3), (-25, -14, -170), 3.1),
        ((2.5, 0.4, 1.2), (3.2, 0.8, 2.9), (-16, 8, -45), 3.4),
        ((0.8, 0.2, 0.7), (1.5, 1.6, 2.6), (-18, -8, -10), 3.2),
        ((-1.2, -0.2, 0.2), (-2.0, 0.8, 1.8), (-24, 12, 130), 2.7),
    ]
    for base, tip, rot, sz in leaf_specs:
        mid = (Vector(base) + Vector(tip)) * 0.5 + Vector((0, 0, 0.45))
        add_stem(bm, [base, mid, tip], [0.09, 0.07, 0.05], segs=8, mat_idx=0)
        add_curved_leaf(bm, tip, rot, (sz, sz * 0.96), (0.72, 0.28, 0.10), mat_idx=1)
    # Iconic striped green & cream kabocha squash nestled against the bank + glowing golden trumpet blossom
    add_ribbed_fruit(bm, (0.05, -0.75, 0.62), (0.86, 0.84, 0.72), ribs=(10, 0.055), mat_idx=2, segs_u=28, segs_v=18)
    add_stem(bm, [(0.05, -0.75, 1.26), (0.20, -0.45, 1.48), (0.45, -0.10, 0.75)], [0.09, 0.07, 0.06], segs=7, mat_idx=0)
    add_stem(bm, [(0.85, -0.15, 0.65), (0.75, -0.75, 1.35), (0.45, -1.25, 1.72)], [0.07, 0.055, 0.045], segs=7, mat_idx=0)
    add_squash_blossom(bm, (0.45, -1.25, 1.72), (-52.0, 12.0, -145.0))
    # 4 curling 3D helical tendrils draping onto the dirt embankment
    add_tendril(bm, (-0.35, -0.25, 0.35), (-0.7, -0.6, -0.2), turns=3.2, radius=0.14, length=1.25, mat_idx=0)
    add_tendril(bm, (0.55, -0.30, 0.55), (-0.4, -0.8, -0.3), turns=2.8, radius=0.12, length=1.10, mat_idx=0)
    add_tendril(bm, (1.45, 0.05, 0.85), (0.3, -0.8, 0.2), turns=3.0, radius=0.13, length=1.15, mat_idx=0)
    bake_ao_and_export(bm, obj, "SM_RefSquashVine.fbx")


def build_moss_boulder(name, radii, seed):
    reset_scene()
    obj = make_obj(name, ("RefBoulder", "RefMoss"))
    bm = bmesh.new()
    rng = random.Random(seed)
    add_ribbed_fruit(bm, (0, 0, radii[2] * 0.55), radii, ribs=(0, 0.0), mat_idx=0, segs_u=24, segs_v=16)
    bm.normal_update()
    # Natural smooth river-stone asymmetry & warm weathered bump
    for v in bm.verts:
        p = v.co
        bump = 0.08 * math.sin(p.x * 2.4 + seed) * math.cos(p.y * 2.1 - seed) + 0.04 * math.sin(p.z * 3.8 + p.x * 3.0)
        v.co += v.normal * (bump * min(radii))
    # Velvety emerald moss patches hugging upper & lower-side curves of the stone
    bm.normal_update()
    for f in bm.faces:
        if f.normal.z > 0.35 and (f.calc_center_median().z > radii[2] * 0.72 or math.sin(f.calc_center_median().x * 3.2 + seed) > 0.25):
            f.material_index = 1
    bake_ao_and_export(bm, obj, name + ".fbx")


def build_poppy_cluster():
    reset_scene()
    obj = make_obj("SM_RefPoppyCluster", ("RefPoppyStem", "RefPoppy", "RefPoppyCenter"))
    bm = bmesh.new()
    bm.loops.layers.uv.verify()
    uv_root = bm.loops.layers.uv.new("StalkRoot")
    rng = random.Random(55)
    ts = [i / 9.0 for i in range(10)]
    for k in range(5):
        ox, oy = rng.uniform(-0.55, 0.55), rng.uniform(-0.55, 0.55)
        h = rng.uniform(2.2, 3.3)
        lean_x, lean_y = rng.uniform(-0.26, 0.26), rng.uniform(-0.26, 0.26)
        pts = [(ox + lean_x * (t * t), oy + lean_y * (t * t), -0.1 + t * h) for t in ts]
        radii = [0.056 - 0.026 * t for t in ts]
        before = set(bm.faces)
        add_stem(bm, pts, radii, segs=7, mat_idx=0)
        top = Vector(pts[-1])
        add_ribbed_fruit(bm, top + Vector((0, 0, 0.14)), (0.16, 0.16, 0.13), mat_idx=2, segs_u=12, segs_v=8)
        for p_idx in range(4):
            add_curved_leaf(bm, top, (44.0 + rng.uniform(-6, 6), 0.0, p_idx * 90.0 + k * 19.0),
                            (0.88, 0.92), (-0.28, 0.24, 0.05), mat_idx=1)
        for f in bm.faces:
            if f not in before:
                for lp in f.loops:
                    lp[uv_root].uv = (ox, 1.0 + oy)
    bake_ao_and_export(bm, obj, "SM_RefPoppyCluster.fbx")


def build_lupine_cluster():
    reset_scene()
    obj = make_obj("SM_RefLupineCluster", ("RefStem", "RefLupine"))
    bm = bmesh.new()
    rng = random.Random(66)
    for k in range(4):
        ox, oy = rng.uniform(-0.65, 0.65), rng.uniform(-0.65, 0.65)
        h = rng.uniform(3.4, 5.2)
        pts = [(ox, oy, -0.1), (ox + 0.12 * (k - 1.5), oy, h * 0.5), (ox + 0.18 * (k - 1.5), oy + 0.08, h)]
        add_stem(bm, pts, [0.065, 0.048, 0.022], segs=7, mat_idx=0)
        # Dense tapering spire of tiered purple-violet blossoms along upper 55% of stalk
        for tier in range(11):
            tf = 0.42 + (tier / 10.0) * 0.56
            pos = Vector(pts[0]).lerp(Vector(pts[-1]), tf)
            sc = 1.0 - (tier / 11.0) * 0.65
            for b in range(5):
                ang = b * 72.0 + tier * 24.0
                add_curved_leaf(bm, pos, (35.0, 0.0, ang), (0.30 * sc, 0.42 * sc), (-0.12, 0.10, 0.02), mat_idx=1)
    bake_ao_and_export(bm, obj, "SM_RefLupineCluster.fbx")


def build_sprout():
    reset_scene()
    obj = make_obj("SM_RefSprout", ("RefStem", "RefLettuceGreen"))
    bm = bmesh.new()
    # Delicate translucent twin-leaf seedling matching foreground path edges of Image/Map/1.png
    add_stem(bm, [(0, 0, -0.05), (0.02, 0, 0.22), (0.03, 0, 0.42)], [0.028, 0.022, 0.018], segs=6, mat_idx=0)
    add_curved_leaf(bm, (0.03, 0, 0.41), (18.0, 0.0, 0.0), (0.28, 0.42), (0.14, 0.06, 0.01), mat_idx=1)
    add_curved_leaf(bm, (0.03, 0, 0.41), (18.0, 0.0, 180.0), (0.28, 0.42), (0.14, 0.06, 0.01), mat_idx=1)
    bake_ao_and_export(bm, obj, "SM_RefSprout.fbx")


def main():
    build_squash_vine()
    build_moss_boulder("SM_RefBoulderA", (1.45, 1.15, 0.92), 71)
    build_moss_boulder("SM_RefBoulderB", (1.15, 0.95, 0.78), 72)
    build_poppy_cluster()
    build_lupine_cluster()
    build_sprout()


main()
