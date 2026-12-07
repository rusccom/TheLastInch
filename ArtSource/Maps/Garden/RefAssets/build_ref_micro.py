"""Build ant-scale foreground micro-foliage & trail debris (Grass Tuft, Clover Patch, Fallen Twig).
Run: blender -b --python ArtSource/Maps/Garden/RefAssets/build_ref_micro.py
"""
import math
import os
import random
import sys
import bmesh
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ref_mesh_ops import add_curved_leaf, add_stem, bake_ao_and_export, make_obj, reset_scene


def build_grass_tuft():
    reset_scene()
    obj = make_obj("SM_RefGrassTuft", ("RefGrass",))
    bm = bmesh.new()
    rng = random.Random(301)
    for k in range(11):
        ang = (k / 11.0) * 360.0 + rng.uniform(-14.0, 14.0)
        rad = math.radians(ang)
        r0 = rng.uniform(0.02, 0.14)
        pitch = rng.uniform(48.0, 78.0)
        height = rng.uniform(0.55, 1.15)
        width = rng.uniform(0.06, 0.11)
        origin = (math.cos(rad) * r0, math.sin(rad) * r0, -0.04)
        add_curved_leaf(bm, origin, (pitch, rng.uniform(-12.0, 12.0), ang - 90.0),
                        (width, height), (0.36, 0.05, 0.02), mat_idx=0)
    bake_ao_and_export(bm, obj, "SM_RefGrassTuft.fbx")


def build_clover_patch():
    reset_scene()
    obj = make_obj("SM_RefCloverPatch", ("RefStem", "RefLettuceGreen"))
    bm = bmesh.new()
    rng = random.Random(302)
    for k in range(9):
        ox, oy = rng.uniform(-0.34, 0.34), rng.uniform(-0.34, 0.34)
        h = rng.uniform(0.14, 0.32)
        top = (ox + rng.uniform(-0.04, 0.04), oy + rng.uniform(-0.04, 0.04), h)
        add_stem(bm, [(ox, oy, -0.04), (ox, oy, h * 0.55), top], [0.016, 0.013, 0.010], segs=5, mat_idx=0)
        base_yaw = rng.uniform(0.0, 360.0)
        for j in range(3):
            add_curved_leaf(bm, top, (rng.uniform(4.0, 18.0), 0.0, base_yaw + j * 120.0),
                            (0.20, 0.24), (0.06, 0.03, 0.008), mat_idx=1)
    bake_ao_and_export(bm, obj, "SM_RefCloverPatch.fbx")


def build_twig():
    reset_scene()
    obj = make_obj("SM_RefTwig", ("RefSoilBank",))
    bm = bmesh.new()
    main_pts = [(-0.52, -0.06, 0.04), (-0.18, 0.02, 0.06), (0.16, -0.02, 0.055), (0.54, 0.05, 0.035)]
    add_stem(bm, main_pts, [0.048, 0.040, 0.032, 0.022], segs=8, mat_idx=0)
    fork_pts = [(-0.04, 0.0, 0.055), (0.18, 0.16, 0.08), (0.36, 0.28, 0.06)]
    add_stem(bm, fork_pts, [0.026, 0.020, 0.012], segs=6, mat_idx=0)
    bake_ao_and_export(bm, obj, "SM_RefTwig.fbx", height_ao=False)


def main():
    build_grass_tuft()
    build_clover_patch()
    build_twig()


main()
