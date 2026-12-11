"""Build the 26-bone FieldScoutRig armature fitted to the 1.825m normalized TacticalSoldier mesh."""
import bpy
from mathutils import Vector

ARM_NAME = "FieldScoutRig"

SPINE_SPEC = (
    ("Root", None, False, (0.0, 0.0, 0.0), (0.0, 0.0, 0.12)),
    ("Pelvis", "Root", False, (0.0, -0.030, 0.855), (0.0, -0.024, 0.995)),
    ("Spine", "Pelvis", True, (0.0, -0.024, 0.995), (0.0, -0.016, 1.185)),
    ("Chest", "Spine", True, (0.0, -0.016, 1.185), (0.0, -0.015, 1.435)),
    ("Neck", "Chest", True, (0.0, -0.015, 1.435), (0.0, -0.028, 1.530)),
    ("Head", "Neck", True, (0.0, -0.028, 1.530), (0.0, -0.040, 1.815)),
)


def limb_specs(side):
    """Return mirrored arm, hand, and leg bone specs for side ('L' or 'R')."""
    s = 1.0 if side == "L" else -1.0
    arm_z = (s * 0.45, 0.90, 0.0)
    return (
        (f"Clavicle.{side}", "Chest", False, (s * 0.025, -0.010, 1.385), (s * 0.192, -0.002, 1.372), (0.0, 0.0, 1.0)),
        (f"UpperArm.{side}", f"Clavicle.{side}", True, (s * 0.192, -0.002, 1.372), (s * 0.326, -0.010, 1.185), arm_z),
        (f"Forearm.{side}", f"UpperArm.{side}", True, (s * 0.326, -0.010, 1.185), (s * 0.436, -0.078, 0.995), arm_z),
        (f"Hand.{side}", f"Forearm.{side}", True, (s * 0.436, -0.078, 0.995), (s * 0.478, -0.114, 0.906), arm_z),
        (f"Fingers.{side}", f"Hand.{side}", True, (s * 0.478, -0.114, 0.906), (s * 0.494, -0.120, 0.818), (s, 0.0, 0.0)),
        (f"Thumb.{side}", f"Hand.{side}", False, (s * 0.438, -0.112, 0.946), (s * 0.415, -0.146, 0.878), (s * 0.6, -0.8, 0.0)),
        (f"Thigh.{side}", "Pelvis", False, (s * 0.112, -0.028, 0.870), (s * 0.138, -0.028, 0.490), (0.0, 1.0, 0.0)),
        (f"Shin.{side}", f"Thigh.{side}", True, (s * 0.138, -0.028, 0.490), (s * 0.172, 0.002, 0.128), (0.0, 1.0, 0.0)),
        (f"Foot.{side}", f"Shin.{side}", True, (s * 0.172, 0.002, 0.128), (s * 0.184, -0.112, 0.044), (0.0, 0.59, -0.81)),
        (f"Toe.{side}", f"Foot.{side}", True, (s * 0.184, -0.112, 0.044), (s * 0.185, -0.182, 0.036), (0.0, 0.11, -0.99)),
    )


def add_edit_bone(ebones, spec):
    name, parent_name, connected, head, tail, z_hint = spec
    eb = ebones.new(name)
    eb.head = Vector(head)
    eb.tail = Vector(tail)
    eb.use_deform = (name != "Root")
    if parent_name:
        eb.parent = ebones[parent_name]
        eb.use_connect = connected
    eb.align_roll(Vector(z_hint))
    return eb


def remove_existing_rig():
    old = bpy.data.objects.get(ARM_NAME)
    if old:
        data = old.data
        bpy.data.objects.remove(old, do_unlink=True)
        if data.users == 0:
            bpy.data.armatures.remove(data)


def build_rig():
    """Create a fresh FieldScoutRig armature in the active scene and return it."""
    remove_existing_rig()
    arm_data = bpy.data.armatures.new(ARM_NAME)
    arm_data.display_type = "OCTAHEDRAL"
    arm = bpy.data.objects.new(ARM_NAME, arm_data)
    bpy.context.scene.collection.objects.link(arm)
    bpy.ops.object.select_all(action="DESELECT")
    arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm.data.edit_bones
    for name, parent, conn, head, tail in SPINE_SPEC:
        add_edit_bone(eb, (name, parent, conn, head, tail, (0.0, -1.0, 0.0)))
    for side in ("L", "R"):
        for spec in limb_specs(side):
            add_edit_bone(eb, spec)
    bpy.ops.object.mode_set(mode="OBJECT")
    return arm
