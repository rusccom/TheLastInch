"""Analytical 2-bone world-space IK and foot-locked gait helpers for FieldScoutRig."""
import math
import bpy
from mathutils import Euler, Matrix, Quaternion, Vector

ANKLE_H = 0.150
BALL_LEN = 0.126


def rest_info(arm):
    return {b.name: (b.head_local.copy(), b.tail_local.copy(), b.length) for b in arm.data.bones}


def world_rot_from_yz(y_dir, z_hint):
    y = y_dir.normalized()
    x = y.cross(z_hint)
    x = (x if x.length >= 1e-5 else y.cross(Vector((1, 0, 0)))).normalized()
    return Matrix((x, y, x.cross(y).normalized())).transposed()


def set_world_rot(pb, world_rot3):
    parent_rot = pb.parent.matrix.to_3x3() if pb.parent else Matrix.Identity(3)
    rest_local = (pb.bone.parent.matrix_local.to_3x3().inverted() @ pb.bone.matrix_local.to_3x3()
                  if pb.bone.parent else pb.bone.matrix_local.to_3x3())
    basis = rest_local.inverted() @ (parent_rot.inverted() @ world_rot3)
    pb.rotation_mode = "QUATERNION"
    pb.rotation_quaternion = basis.to_quaternion()


def set_local_euler(pb, rx, ry, rz):
    pb.rotation_mode = "QUATERNION"
    pb.rotation_quaternion = Euler((math.radians(rx), math.radians(ry), math.radians(rz)), "XYZ").to_quaternion()


def solve_two_bone(hip, target, l1, l2, pole_dir):
    v = target - hip
    d = max(0.05, min(v.length, l1 + l2 - 0.002))
    u = v.normalized()
    a = (l1 * l1 - l2 * l2 + d * d) / (2.0 * d)
    h = math.sqrt(max(l1 * l1 - a * a, 0.0))
    q = pole_dir - u * pole_dir.dot(u)
    q = (q if q.length > 1e-4 else Vector((0, -1, 0))).normalized()
    return hip + u * a + q * h, q


def pose_foot(arm, side, pitch_deg, toe_flat):
    pb_ft, pb_to = arm.pose.bones["Foot." + side], arm.pose.bones["Toe." + side]
    r = math.radians(pitch_deg)
    c, s = math.cos(r), math.sin(r)
    # Rest Foot Y=(0,-0.92,-0.40), Z=(0,+0.40,-0.92). +pitch tilts toe UP (heel strike), -pitch lifts heel (push-off).
    fy = Vector((0.0, -0.92 * c - 0.40 * s, -0.40 * c + 0.92 * s))
    fz = Vector((0.0, 0.40 * c - 0.92 * s, -0.92 * c - 0.40 * s))
    set_world_rot(pb_ft, world_rot_from_yz(fy, fz))
    bpy.context.view_layer.update()
    if toe_flat:
        set_world_rot(pb_to, world_rot_from_yz(Vector((0.0, -0.99, -0.14)), Vector((0.0, 0.14, -0.99))))
    else:
        pb_to.rotation_mode = "QUATERNION"
        pb_to.rotation_quaternion = Quaternion()


def pose_leg(arm, info, side, target, spec):
    """spec = (pitch_deg, toe_flat, pole_out)."""
    pb_th, pb_sh = arm.pose.bones["Thigh." + side], arm.pose.bones["Shin." + side]
    bpy.context.view_layer.update()
    hip = pb_th.matrix.translation.copy()
    sx = 1.0 if side == "L" else -1.0
    pole = Vector((sx * spec[2], -1.0, 0.05)).normalized()
    knee, q = solve_two_bone(hip, target, info["Thigh." + side][2], info["Shin." + side][2], pole)
    set_world_rot(pb_th, world_rot_from_yz(knee - hip, -q))
    bpy.context.view_layer.update()
    set_world_rot(pb_sh, world_rot_from_yz(target - knee, -q))
    bpy.context.view_layer.update()
    pose_foot(arm, side, spec[0], spec[1])


def pose_arm(arm, info, side, hand_target, elbow_pole):
    pb_up, pb_fo, pb_ha = (arm.pose.bones[n + "." + side] for n in ("UpperArm", "Forearm", "Hand"))
    bpy.context.view_layer.update()
    sh = pb_up.matrix.translation.copy()
    elbow, q = solve_two_bone(sh, hand_target, info["UpperArm." + side][2], info["Forearm." + side][2], elbow_pole)
    set_world_rot(pb_up, world_rot_from_yz(elbow - sh, q))
    bpy.context.view_layer.update()
    set_world_rot(pb_fo, world_rot_from_yz(hand_target - elbow, q))
    bpy.context.view_layer.update()
    set_local_euler(pb_ha, 4.0, 0.0, 0.0)


def foot_cycle(phase, gait):
    """gait = (stride, stance_frac, lift_h, heel_deg, push_deg, y_shift). Returns (y, z, pitch, toe_flat)."""
    stride, stance, lift_h, heel, push, shift = gait
    if phase < stance:
        s = phase / stance
        y = shift - 0.5 * stride + s * stride
        if s < 0.14:
            k = 1.0 - s / 0.14
            return y, ANKLE_H + 0.016 * k, heel * k, False
        if s > 0.72:
            k = (s - 0.72) / 0.28
            return y, ANKLE_H + BALL_LEN * math.sin(math.radians(push * k)), -push * k, True
        return y, ANKLE_H, 0.0, True
    sw = (phase - stance) / (1.0 - stance)
    y = shift + 0.5 * stride - stride * (0.5 - 0.5 * math.cos(math.pi * sw))
    z = ANKLE_H + lift_h * math.sin(math.pi * sw) ** 0.85
    return y, z, -push * (1.0 - sw) + heel * sw, False


def key_all(arm, frame):
    for pb in arm.pose.bones:
        pb.keyframe_insert("rotation_quaternion", frame=frame)
        if pb.name == "Pelvis":
            pb.keyframe_insert("location", frame=frame)


def clear_pose(arm):
    for pb in arm.pose.bones:
        pb.location = Vector()
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion = Quaternion()
        pb.scale = Vector((1, 1, 1))


def new_action(arm, name):
    old = bpy.data.actions.get(name)
    if old:
        bpy.data.actions.remove(old)
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    if not arm.animation_data:
        arm.animation_data_create()
    arm.animation_data.action = act
    return act
