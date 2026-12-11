"""Build 2 detailed tactical grenades in Blender 5.2: SM_WpnFragGrenade (pineapple frag) & SM_WpnSmokeGrenade (M18).
Origin (0,0,0) = palm grip center; +Z = fuse up; safety spoon toward -X; pull-ring toward +X.
Run: blender -b --python ArtSource/Features/Weapons/build_grenades.py
"""
import math
import os
import sys
import bmesh
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from weapon_ops import add_box, add_cyl, add_ring, add_tube, finish_export, make_obj, reset_scene


def add_pineapple_body(bm):
    """Sculpted cast-iron ovoid body with 10x6 crisp raised 3D pineapple fragmentation blocks."""
    rings, nu, nv = [], 30, 18
    for iv in range(nv + 1):
        t = iv / nv
        phi = (t - 0.5) * math.pi
        z = 0.044 * math.sin(phi)
        r_base = 0.031 * max(0.18, math.cos(phi)) ** 0.85
        rib_v = max(0.0, math.sin(t * math.pi * 6.0)) ** 0.32
        row = []
        for iu in range(nu):
            a = 2.0 * math.pi * iu / nu
            rib_u = max(0.0, math.sin(a * 10.0)) ** 0.32
            bump = 0.0055 * rib_u * rib_v * math.cos(phi)
            r = r_base + bump
            row.append(bm.verts.new((math.cos(a) * r, math.sin(a) * r, z)))
        rings.append(row)
    for r0, r1 in zip(rings, rings[1:]):
        for iu in range(nu):
            inext = (iu + 1) % nu
            bm.faces.new((r0[iu], r0[inext], r1[inext], r1[iu])).material_index = 0
    bm.faces.new(list(reversed(rings[0]))).material_index = 0
    bm.faces.new(rings[-1]).material_index = 0


def add_fuse_assembly(bm, z_neck, spoon_x, spoon_bot, mat_fuse=1, mat_ring=2):
    """Detailed grenade fuse collar, striker tower, curved steel safety spoon lever, and pull-ring."""
    add_cyl(bm, (0, 0, z_neck), (0, 0, z_neck + 0.010), 0.013, 0.013, 6, mat_idx=mat_ring)
    add_box(bm, (0.001, 0.0, z_neck + 0.018), (0.022, 0.016, 0.016), mat_idx=mat_fuse, bevel=0.002)
    add_cyl(bm, (0.006, -0.010, z_neck + 0.020), (0.006, 0.010, z_neck + 0.020), 0.0032, 0.0032, 10, mat_idx=mat_fuse)
    add_ring(bm, (0.022, 0.0, z_neck + 0.020), (0, 1, 0), 0.0135, 0.0018, 22, 8, mat_idx=mat_fuse)
    add_box(bm, (-0.003, 0.0, z_neck + 0.027), (0.025, 0.014, 0.0034), mat_idx=mat_fuse, bevel=0.0006)
    add_box(bm, (spoon_x * 0.62, 0.0, z_neck + 0.018), (0.0034, 0.014, 0.026), rot=(0, 48, 0), mat_idx=mat_fuse, bevel=0.0006)
    mid_z = (z_neck + 0.010 + spoon_bot) * 0.5
    h_side = (z_neck + 0.010) - spoon_bot
    add_box(bm, (spoon_x, 0.0, mid_z), (0.0034, 0.014, h_side), rot=(0, 3, 0), mat_idx=mat_fuse, bevel=0.0006)


def build_frag_grenade():
    """Classic cast-iron pineapple fragmentation grenade (~11.8 cm tall)."""
    reset_scene()
    obj = make_obj("SM_WpnFragGrenade", ("WpnOlivePaint", "WpnGunmetal", "WpnBrass"))
    bm = bmesh.new()
    add_pineapple_body(bm)
    add_cyl(bm, (0, 0, 0.034), (0, 0, 0.041), 0.021, 0.017, 20, mat_idx=2)
    add_fuse_assembly(bm, 0.041, -0.039, -0.024, mat_fuse=1, mat_ring=2)
    finish_export(bm, obj, "SM_WpnFragGrenade.fbx", uv_scale=10.0)


def build_smoke_grenade():
    """M18 cylindrical tactical smoke canister (~14.5 cm tall) with 4 top exhaust vents & yellow band."""
    reset_scene()
    obj = make_obj("SM_WpnSmokeGrenade", ("WpnSmokeBody", "WpnGunmetal", "WpnBrass"))
    bm = bmesh.new()
    add_cyl(bm, (0, 0, -0.056), (0, 0, 0.056), 0.0305, 0.0305, 28, mat_idx=0)
    add_cyl(bm, (0, 0, 0.052), (0, 0, 0.059), 0.0322, 0.0322, 28, mat_idx=0)
    add_cyl(bm, (0, 0, -0.059), (0, 0, -0.052), 0.0322, 0.0322, 28, mat_idx=0)
    for rz in (-0.028, 0.0, 0.028):
        add_cyl(bm, (0, 0, rz - 0.002), (0, 0, rz + 0.002), 0.0314, 0.0314, 28, mat_idx=0)
    for k in range(4):
        a = math.radians(k * 90 + 45)
        px, py = math.cos(a) * 0.020, math.sin(a) * 0.020
        add_cyl(bm, (px, py, 0.057), (px, py, 0.061), 0.0055, 0.0055, 12, mat_idx=1)
    add_fuse_assembly(bm, 0.058, -0.036, -0.028, mat_fuse=1, mat_ring=2)
    finish_export(bm, obj, "SM_WpnSmokeGrenade.fbx", uv_scale=8.5)


def main():
    build_frag_grenade()
    build_smoke_grenade()


if __name__ == "__main__":
    main()
