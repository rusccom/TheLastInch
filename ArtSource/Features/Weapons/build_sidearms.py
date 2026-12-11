"""Build 3 detailed sidearms/special weapons in Blender 5.2: SM_WpnPistol, SM_WpnFlareGun, SM_WpnFlamethrower.
Origin (0,0,0) = pistol-grip palm center; +X = muzzle forward; +Z = sights up.
Run: blender -b --python ArtSource/Features/Weapons/build_sidearms.py
"""
import math
import os
import sys
import bmesh

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from weapon_ops import (
    add_box, add_cyl, add_hollow_barrel, add_picatinny, add_ring,
    add_tube, finish_export, make_obj, reset_scene,
)


def build_pistol():
    """Tactical 9mm sidearm (~21 cm): serrated steel slide, threaded barrel, 3-dot sights, stippled rail frame."""
    reset_scene()
    obj = make_obj("SM_WpnPistol", ("WpnGunmetal", "WpnPolymer", "WpnBrass", "WpnSafetyOrange"))
    bm = bmesh.new()
    add_box(bm, (-0.004, 0.0, 0.002), (0.046, 0.028, 0.114), rot=(0, 17, 0), mat_idx=1, bevel=0.004)
    add_box(bm, (-0.021, 0.0, -0.054), (0.051, 0.030, 0.012), rot=(0, 17, 0), mat_idx=0, bevel=0.002)
    add_box(bm, (0.065, 0.0, 0.052), (0.175, 0.027, 0.022), mat_idx=1, bevel=0.0025)
    add_picatinny(bm, 0.095, 0.148, 0.039, width=0.020, mat_idx=1)
    add_box(bm, (0.048, 0.0, 0.014), (0.074, 0.012, 0.0055), mat_idx=1, bevel=0.001)
    add_box(bm, (0.082, 0.0, 0.030), (0.006, 0.012, 0.034), mat_idx=1, bevel=0.001)
    add_box(bm, (0.046, 0.0, 0.032), (0.006, 0.006, 0.024), rot=(0, -22, 0), mat_idx=0, bevel=0.001)
    add_box(bm, (0.066, 0.0, 0.078), (0.184, 0.0275, 0.029), mat_idx=0, bevel=0.0032)
    add_box(bm, (0.072, -0.005, 0.088), (0.032, 0.020, 0.012), mat_idx=2, bevel=0.001)
    for k in range(6):
        add_box(bm, (-0.014 + k * 0.0065, 0.0, 0.078), (0.0024, 0.029, 0.022), mat_idx=0, bevel=0.0004)
    for k in range(4):
        add_box(bm, (0.122 + k * 0.0065, 0.0, 0.078), (0.0024, 0.029, 0.022), mat_idx=0, bevel=0.0004)
    add_hollow_barrel(bm, (0.148, 0.0, 0.080), (0.172, 0.0, 0.080), 0.0085, 0.0052, 18, mat_idx=0)
    add_box(bm, (-0.014, 0.006, 0.097), (0.012, 0.006, 0.009), mat_idx=0, bevel=0.0008)
    add_box(bm, (-0.014, -0.006, 0.097), (0.012, 0.006, 0.009), mat_idx=0, bevel=0.0008)
    add_box(bm, (0.148, 0.0, 0.097), (0.010, 0.005, 0.009), mat_idx=3, bevel=0.0008)
    finish_export(bm, obj, "SM_WpnPistol.fbx", uv_scale=8.0)


def build_flare_gun():
    """26.5mm wide-bore break-action rescue signal flare pistol (~23.5 cm) in safety orange & gunmetal."""
    reset_scene()
    obj = make_obj("SM_WpnFlareGun", ("WpnSafetyOrange", "WpnGunmetal", "WpnBrass", "WpnPolymer"))
    bm = bmesh.new()
    add_box(bm, (-0.004, 0.0, 0.006), (0.046, 0.032, 0.116), rot=(0, 22, 0), mat_idx=0, bevel=0.005)
    for k in range(4):
        add_box(bm, (0.018 - k * 0.008, 0.0, 0.026 - k * 0.019), (0.008, 0.034, 0.007), rot=(0, 22, 0), mat_idx=3, bevel=0.001)
    add_ring(bm, (-0.028, 0.0, -0.054), (0, 1, 0), 0.010, 0.0028, 16, 8, mat_idx=1)
    add_box(bm, (0.040, 0.0, 0.064), (0.094, 0.034, 0.044), mat_idx=0, bevel=0.004)
    add_box(bm, (0.052, 0.0, 0.016), (0.072, 0.014, 0.007), mat_idx=0, bevel=0.0015)
    add_box(bm, (0.086, 0.0, 0.035), (0.009, 0.014, 0.040), mat_idx=0, bevel=0.0015)
    add_box(bm, (0.048, 0.0, 0.036), (0.007, 0.007, 0.026), rot=(0, -22, 0), mat_idx=1, bevel=0.001)
    add_box(bm, (-0.006, 0.0, 0.095), (0.022, 0.012, 0.028), rot=(0, -34, 0), mat_idx=1, bevel=0.002)
    add_box(bm, (-0.020, 0.0, 0.106), (0.018, 0.016, 0.008), rot=(0, -14, 0), mat_idx=1, bevel=0.0015)
    add_cyl(bm, (0.072, -0.021, 0.060), (0.072, 0.021, 0.060), 0.0065, 0.0065, 14, mat_idx=1)
    add_cyl(bm, (0.028, 0.0, 0.092), (0.042, 0.0, 0.092), 0.0215, 0.0215, 22, mat_idx=2)
    add_hollow_barrel(bm, (0.038, 0.0, 0.092), (0.205, 0.0, 0.092), 0.021, 0.0155, 26, mat_idx=0)
    add_hollow_barrel(bm, (0.188, 0.0, 0.092), (0.212, 0.0, 0.092), 0.0235, 0.0155, 26, mat_idx=1)
    add_box(bm, (0.122, 0.0, 0.114), (0.156, 0.010, 0.007), mat_idx=0, bevel=0.0012)
    add_box(bm, (0.194, 0.0, 0.121), (0.012, 0.006, 0.009), mat_idx=1, bevel=0.001)
    finish_export(bm, obj, "SM_WpnFlareGun.fbx", uv_scale=7.0)


def add_flamer_chassis(bm):
    """Rear shoulder brace, heavy receiver, dual grips, pressure gauge, valve wheel & top handle."""
    add_box(bm, (0.0, 0.0, 0.006), (0.040, 0.032, 0.114), rot=(0, 18, 0), mat_idx=4, bevel=0.004)
    add_box(bm, (0.038, 0.0, -0.042), (0.098, 0.016, 0.009), mat_idx=0, bevel=0.0015)
    add_box(bm, (0.084, 0.0, 0.006), (0.010, 0.016, 0.100), mat_idx=0, bevel=0.0015)
    add_box(bm, (0.046, 0.0, 0.032), (0.008, 0.008, 0.032), rot=(0, -20, 0), mat_idx=3, bevel=0.001)
    add_box(bm, (0.115, 0.0, 0.088), (0.310, 0.058, 0.072), mat_idx=2, bevel=0.005)
    add_cyl(bm, (-0.04, 0.0, 0.098), (-0.235, 0.0, 0.082), 0.015, 0.014, 14, mat_idx=0)
    add_cyl(bm, (-0.04, 0.0, 0.066), (-0.235, 0.0, 0.032), 0.013, 0.012, 14, mat_idx=0)
    add_box(bm, (-0.242, 0.0, 0.056), (0.022, 0.044, 0.118), mat_idx=4, bevel=0.004)
    add_box(bm, (0.14, 0.0, 0.166), (0.245, 0.022, 0.016), mat_idx=0, bevel=0.003)
    add_box(bm, (0.028, 0.0, 0.142), (0.020, 0.022, 0.046), mat_idx=0, bevel=0.002)
    add_box(bm, (0.250, 0.0, 0.142), (0.020, 0.022, 0.046), mat_idx=0, bevel=0.002)
    add_cyl(bm, (0.105, 0.0, 0.124), (0.105, 0.0, 0.144), 0.022, 0.022, 20, mat_idx=3)
    add_ring(bm, (0.13, -0.044, 0.088), (0, 1, 0), 0.024, 0.005, 18, 8, mat_idx=3)
    add_cyl(bm, (0.13, -0.028, 0.088), (0.13, -0.046, 0.088), 0.007, 0.007, 12, mat_idx=3)


def add_flamer_tanks_and_nozzle(bm):
    """Pressurized hazard-red fuel tank, olive propellant cylinder, hose, cooling barrel & pilot nozzle."""
    add_cyl(bm, (0.115, 0.0, -0.012), (0.455, 0.0, -0.012), 0.056, 0.056, 26, mat_idx=1)
    add_cyl(bm, (0.088, 0.0, -0.012), (0.115, 0.0, -0.012), 0.036, 0.056, 26, mat_idx=1)
    add_cyl(bm, (0.455, 0.0, -0.012), (0.482, 0.0, -0.012), 0.056, 0.034, 26, mat_idx=1)
    for cx in (0.175, 0.395):
        add_cyl(bm, (cx - 0.012, 0.0, -0.012), (cx + 0.012, 0.0, -0.012), 0.060, 0.060, 24, mat_idx=0)
    add_cyl(bm, (0.275, 0.0, -0.012), (0.295, 0.0, -0.012), 0.0575, 0.0575, 26, mat_idx=3)
    add_cyl(bm, (0.14, 0.064, 0.054), (0.40, 0.064, 0.054), 0.032, 0.032, 20, mat_idx=2)
    add_cyl(bm, (0.40, 0.064, 0.054), (0.422, 0.064, 0.054), 0.032, 0.015, 20, mat_idx=3)
    hose = [(0.42, 0.064, 0.054), (0.47, 0.064, 0.065), (0.45, 0.048, 0.095), (0.34, 0.034, 0.098), (0.25, 0.026, 0.095)]
    add_tube(bm, hose, [0.0085] * len(hose), segs=10, mat_idx=4)
    add_cyl(bm, (0.42, 0.0, -0.062), (0.405, 0.0, -0.145), 0.015, 0.014, 14, mat_idx=4)
    add_hollow_barrel(bm, (0.265, 0.0, 0.095), (0.745, 0.0, 0.095), 0.019, 0.013, 22, mat_idx=0)
    for k in range(10):
        rx = 0.31 + k * 0.040
        add_cyl(bm, (rx, 0.0, 0.095), (rx + 0.014, 0.0, 0.095), 0.028, 0.028, 20, mat_idx=0)
    add_hollow_barrel(bm, (0.740, 0.0, 0.095), (0.825, 0.0, 0.095), 0.028, 0.020, 22, mat_idx=3)
    pilot = [(0.62, 0.0, 0.072), (0.76, 0.0, 0.062), (0.835, 0.0, 0.068), (0.848, 0.0, 0.086)]
    add_tube(bm, pilot, [0.0055, 0.005, 0.0045, 0.004], segs=10, mat_idx=3)


def build_flamethrower():
    """Heavy tactical squad flamethrower (~1.06 m) with hazard fuel tank, propellant cylinder & pilot nozzle."""
    reset_scene()
    obj = make_obj("SM_WpnFlamethrower", ("WpnGunmetal", "WpnHazardRed", "WpnOlivePaint", "WpnBrass", "WpnPolymer"))
    bm = bmesh.new()
    add_flamer_chassis(bm)
    add_flamer_tanks_and_nozzle(bm)
    finish_export(bm, obj, "SM_WpnFlamethrower.fbx", uv_scale=4.5)


def main():
    build_pistol()
    build_flare_gun()
    build_flamethrower()


if __name__ == "__main__":
    main()
