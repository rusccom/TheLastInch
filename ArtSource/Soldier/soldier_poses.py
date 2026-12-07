"""Biomechanical locomotion & stance animations (Idle, Walk, Run, CrouchIdle, CrouchWalk) for FieldScoutRig."""
import math
from mathutils import Vector
from soldier_ik import ANKLE_H, clear_pose, foot_cycle, key_all, new_action, pose_arm, pose_leg, set_local_euler

CLIPS = (
    ("Idle", 91),
    ("Walk", 25),
    ("Run", 21),
    ("CrouchIdle", 91),
    ("CrouchWalk", 25),
)


def pose_torso(arm, pel_loc, angles):
    """angles = {bone: (rx, ry, rz)}."""
    arm.pose.bones["Pelvis"].location = Vector(pel_loc)
    for name, rot in angles.items():
        set_local_euler(arm.pose.bones[name], *rot)


def build_idle(arm, info):
    new_action(arm, "Idle")
    for f in range(1, 92):
        clear_pose(arm)
        t = (f - 1) / 90.0
        w, w2 = math.sin(2 * math.pi * t), math.sin(4 * math.pi * t)
        pose_torso(arm, (0.008 * w, -0.024 + 0.004 * w2, 0.0), {
            "Pelvis": (2.0, -3.5 + 1.4 * w, 1.0 * w), "Spine": (2.0 + 0.7 * w2, 1.5 - 0.7 * w, -0.5 * w),
            "Chest": (1.5 + 1.1 * w2, 2.2 - 0.7 * w, -0.5 * w), "Neck": (-1.5, 0.0, 0.0),
            "Head": (-1.5 - 0.5 * w2, -1.0 + 2.2 * math.sin(2 * math.pi * t + 0.7), 0.4 * w),
            "Clavicle.L": (-2.0 + 0.8 * w2, 0.0, -2.5), "Clavicle.R": (2.0 - 0.8 * w2, 0.0, 2.5),
        })
        pose_leg(arm, info, "L", Vector((0.145, -0.055, ANKLE_H)), (0.0, True, 0.12))
        pose_leg(arm, info, "R", Vector((-0.145, 0.045, ANKLE_H)), (0.0, True, 0.12))
        pose_arm(arm, info, "L", Vector((0.255, -0.075 + 0.006 * w, 0.885 + 0.004 * w2)), Vector((0.45, 0.90, -0.20)))
        pose_arm(arm, info, "R", Vector((-0.255, -0.065 - 0.006 * w, 0.885 + 0.004 * w2)), Vector((-0.45, 0.90, -0.20)))
        key_all(arm, f)


def build_walk(arm, info):
    new_action(arm, "Walk")
    gait = (0.68, 0.58, 0.11, 20.0, 32.0, 0.0)  # speed = 0.68 / (0.58 * 0.80) = 1.465 m/s
    for f in range(1, 26):
        clear_pose(arm)
        t = ((f - 1) % 24) / 24.0
        s1, c1 = math.sin(2 * math.pi * t), math.cos(2 * math.pi * t)
        bob = -0.054 - 0.024 * math.cos(4 * math.pi * t - 0.35)
        pose_torso(arm, (0.024 * s1, bob, 0.0), {
            "Pelvis": (5.0, 5.5 * c1, -3.2 * s1), "Spine": (2.0, -4.5 * c1, 2.0 * s1),
            "Chest": (2.0, -6.5 * c1, 1.8 * s1), "Neck": (-2.5, 2.0 * c1, 0.0),
            "Head": (-3.5, 3.5 * c1, -0.6 * s1),
            "Clavicle.L": (-1.5 + 1.0 * s1, 0.0, -3.0 * c1), "Clavicle.R": (1.5 + 1.0 * s1, 0.0, -3.0 * c1),
        })
        ly, lz, lp, lt = foot_cycle(t, gait)
        ry, rz, rp, rt = foot_cycle((t + 0.5) % 1.0, gait)
        pose_leg(arm, info, "L", Vector((0.125, ly, lz)), (lp, lt, 0.08))
        pose_leg(arm, info, "R", Vector((-0.125, ry, rz)), (rp, rt, 0.08))
        pose_arm(arm, info, "L", Vector((0.255, 0.18 * c1 - 0.04, 0.89 + 0.05 * max(0.0, -c1))), Vector((0.35, 0.95, -0.15)))
        pose_arm(arm, info, "R", Vector((-0.255, -0.18 * c1 - 0.04, 0.89 + 0.05 * max(0.0, c1))), Vector((-0.35, 0.95, -0.15)))
        key_all(arm, f)


def build_run(arm, info):
    new_action(arm, "Run")
    gait = (0.90, 0.38, 0.28, 14.0, 40.0, 0.06)  # speed = 0.90 / (0.38 * 0.6667) = 3.55 m/s
    for f in range(1, 22):
        clear_pose(arm)
        t = ((f - 1) % 20) / 20.0
        s1, c1 = math.sin(2 * math.pi * t), math.cos(2 * math.pi * t)
        bob = -0.082 - 0.045 * math.cos(4 * math.pi * t - 0.65)
        pose_torso(arm, (0.020 * s1, bob, 0.02), {
            "Pelvis": (11.0, 8.0 * c1, -4.5 * s1), "Spine": (6.5, -6.5 * c1, 2.5 * s1),
            "Chest": (5.5, -9.5 * c1, 2.5 * s1), "Neck": (-8.0, 3.0 * c1, 0.0),
            "Head": (-12.0, 5.0 * c1, -1.0 * s1),
            "Clavicle.L": (-1.0 + 2.0 * s1, 0.0, -6.0 * c1), "Clavicle.R": (1.0 + 2.0 * s1, 0.0, -6.0 * c1),
        })
        ly, lz, lp, lt = foot_cycle(t, gait)
        ry, rz, rp, rt = foot_cycle((t + 0.5) % 1.0, gait)
        pose_leg(arm, info, "L", Vector((0.115, ly, lz)), (lp, lt, 0.06))
        pose_leg(arm, info, "R", Vector((-0.115, ry, rz)), (rp, rt, 0.06))
        pose_arm(arm, info, "L", Vector((0.235, 0.22 * c1 - 0.16, 1.03 - 0.11 * c1)), Vector((0.35, 0.92, -0.35)))
        pose_arm(arm, info, "R", Vector((-0.235, -0.22 * c1 - 0.16, 1.03 + 0.11 * c1)), Vector((-0.35, 0.92, -0.35)))
        key_all(arm, f)


def build_crouch_idle(arm, info):
    new_action(arm, "CrouchIdle")
    for f in range(1, 92):
        clear_pose(arm)
        t = (f - 1) / 90.0
        w = math.sin(2 * math.pi * t)
        pose_torso(arm, (0.012, -0.345 + 0.007 * w, 0.04), {
            "Pelvis": (16.0, -10.0, 2.0), "Spine": (10.0 + 0.7 * w, 5.0, -1.0),
            "Chest": (8.0 + 1.1 * w, 6.0, -1.0), "Neck": (-12.0, 0.0, 0.0),
            "Head": (-18.0 - 0.7 * w, -1.0 + 2.2 * math.sin(2 * math.pi * t + 0.5), 0.0),
            "Clavicle.L": (-2.0, 0.0, -4.0), "Clavicle.R": (2.0, 0.0, 4.0),
        })
        pose_leg(arm, info, "L", Vector((0.155, -0.17, ANKLE_H)), (0.0, True, 0.24))
        pose_leg(arm, info, "R", Vector((-0.145, 0.20, ANKLE_H + 0.070)), (-34.0, True, 0.24))
        pose_arm(arm, info, "L", Vector((0.27, -0.27, 0.72 + 0.006 * w)), Vector((0.60, 0.78, -0.25)))
        pose_arm(arm, info, "R", Vector((-0.27, -0.24, 0.73 + 0.006 * w)), Vector((-0.60, 0.78, -0.25)))
        key_all(arm, f)


def build_crouch_walk(arm, info):
    new_action(arm, "CrouchWalk")
    gait = (0.56, 0.60, 0.10, 14.0, 32.0, 0.0)  # speed = 0.56 / (0.60 * 0.80) = 1.17 m/s
    for f in range(1, 26):
        clear_pose(arm)
        t = ((f - 1) % 24) / 24.0
        s1, c1 = math.sin(2 * math.pi * t), math.cos(2 * math.pi * t)
        bob = -0.330 - 0.022 * math.cos(4 * math.pi * t - 0.35)
        pose_torso(arm, (0.040 * s1, bob, 0.03), {
            "Pelvis": (17.0, 7.0 * c1, -4.0 * s1), "Spine": (10.0, -5.0 * c1, 2.5 * s1),
            "Chest": (8.0, -7.0 * c1, 2.0 * s1), "Neck": (-12.0, 2.5 * c1, 0.0),
            "Head": (-19.0, 4.0 * c1, -0.8 * s1),
            "Clavicle.L": (-2.0, 0.0, -4.0 * c1), "Clavicle.R": (2.0, 0.0, -4.0 * c1),
        })
        ly, lz, lp, lt = foot_cycle(t, gait)
        ry, rz, rp, rt = foot_cycle((t + 0.5) % 1.0, gait)
        pose_leg(arm, info, "L", Vector((0.155, ly, lz)), (lp, lt, 0.25))
        pose_leg(arm, info, "R", Vector((-0.155, ry, rz)), (rp, rt, 0.25))
        pose_arm(arm, info, "L", Vector((0.28, 0.11 * c1 - 0.25, 0.74 - 0.03 * c1)), Vector((0.60, 0.78, -0.25)))
        pose_arm(arm, info, "R", Vector((-0.28, -0.11 * c1 - 0.25, 0.74 + 0.03 * c1)), Vector((-0.60, 0.78, -0.25)))
        key_all(arm, f)


def build_all(arm, info):
    build_idle(arm, info)
    build_walk(arm, info)
    build_run(arm, info)
    build_crouch_idle(arm, info)
    build_crouch_walk(arm, info)
