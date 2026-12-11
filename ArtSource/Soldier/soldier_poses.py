"""Biomechanical locomotion and stance animations (Idle, Walk, Run, CrouchIdle, CrouchWalk) for FieldScoutRig."""
import math
from mathutils import Vector
from soldier_ik import (
    ANKLE_H, clear_pose, foot_cycle, key_all, new_action,
    pose_arm, pose_fingers, pose_leg, set_local_euler,
)

CLIPS = (
    ("Idle", 91),
    ("Walk", 25),
    ("Run", 21),
    ("CrouchIdle", 91),
    ("CrouchWalk", 25),
)


def pose_torso(arm, pel_loc, angles):
    """pel_loc = (dx, dz_up, dy_fwd); angles = {bone: (rx, ry, rz)}."""
    arm.pose.bones["Pelvis"].location = Vector(pel_loc)
    for name, rot in angles.items():
        set_local_euler(arm.pose.bones[name], *rot)


def pose_both_hands(arm, info, left_spec, right_spec, grip):
    """left_spec/right_spec = (target, pole); grip = (finger_deg, thumb_deg)."""
    pose_arm(arm, info, "L", Vector(left_spec[0]), Vector(left_spec[1]))
    pose_arm(arm, info, "R", Vector(right_spec[0]), Vector(right_spec[1]))
    pose_fingers(arm, "L", grip[0], grip[1])
    pose_fingers(arm, "R", grip[0], grip[1])


def pose_idle_frame(arm, info, t):
    w, w2 = math.sin(2 * math.pi * t), math.sin(4 * math.pi * t)
    pose_torso(arm, (0.008 * w, -0.036 + 0.005 * w2, 0.0), {
        "Pelvis": (3.5, -6.0 + 1.2 * w, 1.0 * w), "Spine": (2.0 + 0.6 * w2, 2.5 - 0.6 * w, -0.5 * w),
        "Chest": (2.0 + 1.1 * w2, 3.5 - 0.6 * w, -0.5 * w), "Neck": (-2.0, 0.0, 0.0),
        "Head": (-2.0 - 0.5 * w2, -1.0 + 3.2 * math.sin(2 * math.pi * t + 0.7), 0.5 * w),
        "Clavicle.L": (-2.0 + 0.7 * w2, 0.0, -3.0), "Clavicle.R": (2.0 - 0.7 * w2, 0.0, 3.0),
    })
    pose_leg(arm, info, "L", Vector((0.168, -0.068, ANKLE_H)), (0.0, True, 0.16))
    pose_leg(arm, info, "R", Vector((-0.164, 0.058, ANKLE_H)), (0.0, True, 0.16))
    pose_both_hands(
        arm, info,
        ((0.305, -0.155 + 0.008 * w, 0.965 + 0.005 * w2), (0.58, 0.80, -0.15)),
        ((-0.305, -0.142 - 0.008 * w, 0.960 + 0.005 * w2), (-0.58, 0.80, -0.15)),
        (42.0, 22.0),
    )


def pose_walk_frame(arm, info, t):
    gait = (0.68, 0.58, 0.11, 20.0, 32.0, 0.0)  # cycle = 117.2 cm @ 0.80s = 1.465 m/s
    s1, c1 = math.sin(2 * math.pi * t), math.cos(2 * math.pi * t)
    bob = -0.048 - 0.022 * math.cos(4 * math.pi * t - 0.35)
    pose_torso(arm, (0.022 * s1, bob, 0.0), {
        "Pelvis": (4.5, 5.5 * c1, -3.0 * s1), "Spine": (2.0, -4.5 * c1, 1.8 * s1),
        "Chest": (2.0, -6.0 * c1, 1.6 * s1), "Neck": (-2.5, 2.0 * c1, 0.0),
        "Head": (-3.0, 3.5 * c1, -0.6 * s1),
        "Clavicle.L": (-1.5 + 1.0 * s1, 0.0, -3.0 * c1), "Clavicle.R": (1.5 + 1.0 * s1, 0.0, -3.0 * c1),
    })
    ly, lz, lp, lt = foot_cycle(t, gait)
    ry, rz, rp, rt = foot_cycle((t + 0.5) % 1.0, gait)
    pose_leg(arm, info, "L", Vector((0.142, ly, lz)), (lp, lt, 0.08))
    pose_leg(arm, info, "R", Vector((-0.142, ry, rz)), (rp, rt, 0.08))
    pose_both_hands(
        arm, info,
        ((0.312, 0.17 * c1 - 0.06, 0.95 + 0.045 * max(0.0, -c1)), (0.48, 0.86, -0.14)),
        ((-0.312, -0.17 * c1 - 0.06, 0.95 + 0.045 * max(0.0, c1)), (-0.48, 0.86, -0.14)),
        (48.0, 24.0),
    )


def pose_run_frame(arm, info, t):
    gait = (0.90, 0.38, 0.27, 14.0, 38.0, 0.05)  # cycle = 236.8 cm @ 0.667s = 3.55 m/s
    s1, c1 = math.sin(2 * math.pi * t), math.cos(2 * math.pi * t)
    bob = -0.072 - 0.042 * math.cos(4 * math.pi * t - 0.65)
    pose_torso(arm, (0.018 * s1, bob, 0.02), {
        "Pelvis": (10.5, 7.5 * c1, -4.0 * s1), "Spine": (6.0, -6.0 * c1, 2.2 * s1),
        "Chest": (5.5, -9.0 * c1, 2.2 * s1), "Neck": (-7.5, 3.0 * c1, 0.0),
        "Head": (-11.5, 5.0 * c1, -1.0 * s1),
        "Clavicle.L": (-1.0 + 1.8 * s1, 0.0, -5.5 * c1), "Clavicle.R": (1.0 + 1.8 * s1, 0.0, -5.5 * c1),
    })
    ly, lz, lp, lt = foot_cycle(t, gait)
    ry, rz, rp, rt = foot_cycle((t + 0.5) % 1.0, gait)
    pose_leg(arm, info, "L", Vector((0.132, ly, lz)), (lp, lt, 0.06))
    pose_leg(arm, info, "R", Vector((-0.132, ry, rz)), (rp, rt, 0.06))
    pose_both_hands(
        arm, info,
        ((0.300, 0.17 * c1 - 0.17, 1.07 - 0.08 * c1), (0.52, 0.82, -0.34)),
        ((-0.300, -0.17 * c1 - 0.17, 1.07 + 0.08 * c1), (-0.52, 0.82, -0.34)),
        (72.0, 32.0),
    )


def pose_crouch_idle_frame(arm, info, t):
    w = math.sin(2 * math.pi * t)
    pose_torso(arm, (0.010, -0.310 + 0.006 * w, 0.04), {
        "Pelvis": (15.0, -9.0, 1.8), "Spine": (9.5 + 0.6 * w, 4.5, -0.8),
        "Chest": (7.5 + 1.0 * w, 5.5, -0.8), "Neck": (-11.0, 0.0, 0.0),
        "Head": (-17.0 - 0.6 * w, -1.0 + 2.2 * math.sin(2 * math.pi * t + 0.5), 0.0),
        "Clavicle.L": (-2.0, 0.0, -3.5), "Clavicle.R": (2.0, 0.0, 3.5),
    })
    pose_leg(arm, info, "L", Vector((0.168, -0.165, ANKLE_H)), (0.0, True, 0.24))
    pose_leg(arm, info, "R", Vector((-0.158, 0.195, ANKLE_H + 0.055)), (-32.0, True, 0.24))
    pose_both_hands(
        arm, info,
        ((0.300, -0.275, 0.73 + 0.005 * w), (0.62, 0.76, -0.22)),
        ((-0.300, -0.250, 0.74 + 0.005 * w), (-0.62, 0.76, -0.22)),
        (52.0, 24.0),
    )


def pose_crouch_walk_frame(arm, info, t):
    gait = (0.56, 0.60, 0.10, 14.0, 30.0, 0.0)  # cycle = 93.3 cm @ 0.80s = 1.17 m/s
    s1, c1 = math.sin(2 * math.pi * t), math.cos(2 * math.pi * t)
    bob = -0.295 - 0.020 * math.cos(4 * math.pi * t - 0.35)
    pose_torso(arm, (0.036 * s1, bob, 0.03), {
        "Pelvis": (16.0, 6.5 * c1, -3.5 * s1), "Spine": (9.5, -4.5 * c1, 2.2 * s1),
        "Chest": (7.5, -6.5 * c1, 1.8 * s1), "Neck": (-11.0, 2.2 * c1, 0.0),
        "Head": (-18.0, 3.8 * c1, -0.8 * s1),
        "Clavicle.L": (-2.0, 0.0, -3.5 * c1), "Clavicle.R": (2.0, 0.0, -3.5 * c1),
    })
    ly, lz, lp, lt = foot_cycle(t, gait)
    ry, rz, rp, rt = foot_cycle((t + 0.5) % 1.0, gait)
    pose_leg(arm, info, "L", Vector((0.165, ly, lz)), (lp, lt, 0.24))
    pose_leg(arm, info, "R", Vector((-0.165, ry, rz)), (rp, rt, 0.24))
    pose_both_hands(
        arm, info,
        ((0.305, 0.10 * c1 - 0.26, 0.75 - 0.025 * c1), (0.62, 0.76, -0.22)),
        ((-0.305, -0.10 * c1 - 0.26, 0.75 + 0.025 * c1), (-0.62, 0.76, -0.22)),
        (54.0, 24.0),
    )


BUILDERS = {
    "Idle": (91, 90.0, pose_idle_frame),
    "Walk": (25, 24.0, pose_walk_frame),
    "Run": (21, 20.0, pose_run_frame),
    "CrouchIdle": (91, 90.0, pose_crouch_idle_frame),
    "CrouchWalk": (25, 24.0, pose_crouch_walk_frame),
}


def build_clip(arm, info, name):
    f_end, period, fn = BUILDERS[name]
    new_action(arm, name)
    for f in range(1, f_end + 1):
        clear_pose(arm)
        t = ((f - 1) % int(period)) / period if f_end <= 30 else (f - 1) / period
        fn(arm, info, t)
        key_all(arm, f)


def build_all(arm, info):
    for name, _ in CLIPS:
        build_clip(arm, info, name)
