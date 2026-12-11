"""Build 2 detailed assault rifles in Blender 5.2: SM_WpnCarbine (M4/HK416) & SM_WpnRifleAK (AK-74M).
Origin (0,0,0) = pistol-grip palm center; +X = muzzle forward; +Z = sights up.
Run: blender -b --python ArtSource/Features/Weapons/build_rifles.py
"""
import math
import os
import sys
import bmesh

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from weapon_ops import (
    add_box, add_curved_mag, add_cyl, add_hollow_barrel, add_picatinny,
    add_profile_prism, add_ring, finish_export, make_obj, reset_scene,
)


def add_carbine_body(bm):
    """Upper/lower receivers, ejection details, ergonomic grip, trigger, and sleek Magpul-style stock."""
    add_box(bm, (0.06, 0.0, 0.098), (0.20, 0.034, 0.042), mat_idx=0, bevel=0.003)
    add_box(bm, (0.068, 0.0, 0.062), (0.175, 0.032, 0.038), mat_idx=2, bevel=0.0028)
    add_box(bm, (0.118, 0.0, 0.042), (0.066, 0.036, 0.038), mat_idx=2, bevel=0.0025)
    add_box(bm, (0.075, -0.018, 0.098), (0.065, 0.006, 0.018), mat_idx=1, bevel=0.001)
    add_cyl(bm, (0.01, -0.022, 0.092), (-0.01, -0.022, 0.092), 0.0065, 0.008, 12, mat_idx=0)
    add_box(bm, (-0.048, 0.0, 0.110), (0.022, 0.038, 0.011), mat_idx=0, bevel=0.0015)
    add_box(bm, (0.0, 0.0, 0.006), (0.036, 0.029, 0.106), rot=(0, 20, 0), mat_idx=1, bevel=0.004)
    for k in range(4):
        add_box(bm, (0.014 - k * 0.006, 0.0, 0.026 - k * 0.017), (0.008, 0.031, 0.0055), rot=(0, 20, 0), mat_idx=1, bevel=0.001)
    add_box(bm, (0.048, 0.0, 0.020), (0.076, 0.012, 0.0055), mat_idx=0, bevel=0.001)
    add_box(bm, (0.084, 0.0, 0.034), (0.006, 0.012, 0.030), rot=(0, -14, 0), mat_idx=0, bevel=0.001)
    add_box(bm, (0.048, 0.0, 0.038), (0.006, 0.006, 0.024), rot=(0, -20, 0), mat_idx=0, bevel=0.001)
    add_cyl(bm, (-0.038, 0.0, 0.096), (-0.245, 0.0, 0.096), 0.0145, 0.0145, 18, mat_idx=0)
    add_profile_prism(bm, ((-0.125, 0.112), (-0.262, 0.112), (-0.268, -0.004), (-0.236, -0.004), (-0.125, 0.076)), 0.038, mat_idx=1, bevel=0.004)
    add_box(bm, (-0.188, 0.0, 0.048), (0.082, 0.042, 0.024), rot=(0, -32, 0), mat_idx=2, bevel=0.003)
    add_box(bm, (-0.268, 0.0, 0.054), (0.014, 0.040, 0.118), rot=(0, 3, 0), mat_idx=0, bevel=0.0025)
    add_ring(bm, (-0.228, 0.0, 0.014), (0, 1, 0), 0.010, 0.0025, 14, 8, mat_idx=0)


def add_carbine_front(bm):
    """M-LOK ventilated handguard, rifled barrel, flash hider, curved PMAG, and foregrip."""
    add_box(bm, (0.275, 0.0, 0.096), (0.225, 0.040, 0.048), mat_idx=2, bevel=0.005)
    for i in range(5):
        x = 0.195 + i * 0.038
        add_box(bm, (x, 0.021, 0.096), (0.022, 0.004, 0.010), mat_idx=0, bevel=0.001)
        add_box(bm, (x, -0.021, 0.096), (0.022, 0.004, 0.010), mat_idx=0, bevel=0.001)
    add_picatinny(bm, -0.032, 0.382, 0.124, width=0.021, mat_idx=0)
    add_picatinny(bm, 0.220, 0.345, 0.068, width=0.018, mat_idx=0)
    add_cyl(bm, (0.280, 0.0, 0.066), (0.272, 0.0, -0.015), 0.014, 0.0125, 14, mat_idx=1)
    add_hollow_barrel(bm, (0.375, 0.0, 0.098), (0.525, 0.0, 0.098), 0.0105, 0.006, 20, mat_idx=0)
    add_hollow_barrel(bm, (0.518, 0.0, 0.098), (0.568, 0.0, 0.098), 0.013, 0.008, 16, mat_idx=0)
    for k in range(4):
        a = math.radians(k * 90 + 45)
        add_box(bm, (0.545, math.cos(a) * 0.011, 0.098 + math.sin(a) * 0.011), (0.024, 0.005, 0.005), mat_idx=1, bevel=0.0005)
    pts = [(0.118 + 0.028 * (t * t), 0.0, 0.040 - 0.172 * t) for t in (0.0, 0.25, 0.5, 0.75, 1.0)]
    add_curved_mag(bm, pts, 0.056, 0.024, mat_idx=1)
    add_box(bm, (0.148, 0.0, -0.135), (0.062, 0.028, 0.011), rot=(0, -14, 0), mat_idx=1, bevel=0.0015)


def add_carbine_optic(bm):
    """Tactical holographic sight with lens hood, brass turrets, glass lens, and flip-up BUIS."""
    add_box(bm, (0.068, 0.0, 0.135), (0.088, 0.028, 0.016), mat_idx=0, bevel=0.002)
    add_box(bm, (0.068, 0.0, 0.158), (0.072, 0.036, 0.036), mat_idx=1, bevel=0.004)
    add_box(bm, (0.068, 0.0, 0.176), (0.078, 0.039, 0.007), mat_idx=0, bevel=0.0015)
    add_cyl(bm, (0.034, 0.0, 0.158), (0.102, 0.0, 0.158), 0.014, 0.014, 18, mat_idx=3)
    add_cyl(bm, (0.072, -0.020, 0.158), (0.072, -0.027, 0.158), 0.006, 0.006, 12, mat_idx=4)
    add_box(bm, (0.372, 0.0, 0.146), (0.016, 0.018, 0.034), mat_idx=0, bevel=0.0015)
    add_box(bm, (-0.018, 0.0, 0.142), (0.018, 0.020, 0.026), mat_idx=0, bevel=0.0015)


def build_carbine():
    reset_scene()
    obj = make_obj("SM_WpnCarbine", ("WpnGunmetal", "WpnPolymer", "WpnOlivePaint", "WpnOpticLens", "WpnBrass"))
    bm = bmesh.new()
    add_carbine_body(bm)
    add_carbine_front(bm)
    add_carbine_optic(bm)
    finish_export(bm, obj, "SM_WpnCarbine.fbx", uv_scale=6.0)


def add_ak_receiver(bm):
    """Stamped AK steel receiver, curved ribbed dust cover, grip, trigger, and wooden buttstock."""
    add_box(bm, (0.088, 0.0, 0.080), (0.245, 0.034, 0.048), mat_idx=0, bevel=0.0025)
    add_cyl(bm, (-0.032, 0.0, 0.098), (0.165, 0.0, 0.098), 0.017, 0.016, 16, mat_idx=0)
    for k in range(3):
        add_box(bm, (0.01 + k * 0.042, 0.0, 0.114), (0.009, 0.026, 0.005), mat_idx=0, bevel=0.001)
    add_box(bm, (0.112, -0.021, 0.095), (0.048, 0.008, 0.010), mat_idx=0, bevel=0.001)
    add_cyl(bm, (0.132, -0.020, 0.096), (0.132, -0.040, 0.096), 0.0055, 0.0045, 10, mat_idx=0)
    add_box(bm, (0.068, -0.019, 0.078), (0.105, 0.004, 0.012), rot=(0, -6, 0), mat_idx=0, bevel=0.0008)
    add_box(bm, (0.0, 0.0, 0.010), (0.034, 0.028, 0.104), rot=(0, 24, 0), mat_idx=2, bevel=0.004)
    add_box(bm, (0.052, 0.0, 0.028), (0.078, 0.010, 0.0055), mat_idx=0, bevel=0.001)
    add_box(bm, (0.048, 0.0, 0.044), (0.006, 0.005, 0.022), rot=(0, -20, 0), mat_idx=0, bevel=0.001)
    add_box(bm, (0.092, 0.0, 0.042), (0.008, 0.012, 0.028), rot=(0, 12, 0), mat_idx=0, bevel=0.001)
    add_profile_prism(bm, ((-0.032, 0.098), (-0.264, 0.078), (-0.272, -0.028), (-0.032, 0.054)), 0.035, mat_idx=1, bevel=0.0045)
    add_box(bm, (-0.272, 0.0, 0.025), (0.010, 0.036, 0.108), rot=(0, 4, 0), mat_idx=0, bevel=0.0018)
    add_ring(bm, (-0.215, -0.018, 0.005), (0, 1, 0), 0.009, 0.0022, 14, 8, mat_idx=0)


def add_ak_front(bm):
    """Laminated wood handguard, upper gas tube, 45-deg gas block, sight tower, brake & banana mag."""
    add_box(bm, (0.295, 0.0, 0.076), (0.168, 0.039, 0.036), mat_idx=1, bevel=0.005)
    add_cyl(bm, (0.215, 0.0, 0.109), (0.372, 0.0, 0.109), 0.014, 0.013, 16, mat_idx=1)
    add_box(bm, (0.295, 0.0, 0.104), (0.130, 0.030, 0.022), mat_idx=1, bevel=0.003)
    add_box(bm, (0.188, 0.0, 0.116), (0.042, 0.026, 0.024), mat_idx=0, bevel=0.002)
    add_cyl(bm, (0.370, 0.0, 0.109), (0.422, 0.0, 0.109), 0.0095, 0.0095, 14, mat_idx=0)
    add_box(bm, (0.420, 0.0, 0.098), (0.026, 0.022, 0.038), rot=(0, 28, 0), mat_idx=0, bevel=0.002)
    add_hollow_barrel(bm, (0.375, 0.0, 0.084), (0.575, 0.0, 0.084), 0.0095, 0.0055, 20, mat_idx=0)
    add_cyl(bm, (0.375, 0.0, 0.068), (0.535, 0.0, 0.068), 0.0032, 0.0032, 10, mat_idx=0)
    add_box(bm, (0.535, 0.0, 0.114), (0.020, 0.016, 0.048), mat_idx=0, bevel=0.0015)
    add_ring(bm, (0.535, 0.0, 0.138), (1, 0, 0), 0.011, 0.0024, 16, 8, mat_idx=0)
    add_hollow_barrel(bm, (0.572, 0.0, 0.084), (0.635, 0.0, 0.084), 0.0135, 0.0075, 18, mat_idx=0)
    add_box(bm, (0.605, 0.0, 0.084), (0.012, 0.030, 0.018), mat_idx=0, bevel=0.0015)
    pts = [(0.135 + 0.082 * (t ** 1.85), 0.0, 0.052 - 0.215 * t) for t in (0.0, 0.22, 0.48, 0.75, 1.0)]
    add_curved_mag(bm, pts, 0.058, 0.025, mat_idx=2)
    add_box(bm, (0.219, 0.0, -0.166), (0.064, 0.028, 0.010), rot=(0, -32, 0), mat_idx=0, bevel=0.0015)


def build_rifle_ak():
    reset_scene()
    obj = make_obj("SM_WpnRifleAK", ("WpnGunmetal", "WpnWood", "WpnPolymer", "WpnBrass"))
    bm = bmesh.new()
    add_ak_receiver(bm)
    add_ak_front(bm)
    finish_export(bm, obj, "SM_WpnRifleAK.fbx", uv_scale=6.0)


def main():
    build_carbine()
    build_rifle_ak()


if __name__ == "__main__":
    main()
