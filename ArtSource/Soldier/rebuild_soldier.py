"""Rebuild FieldScout.blend with realistic sculpted body/gear, fixed eyes, and 5 biomechanical animations,
save FieldScout.blend, and export SK_FieldScout.fbx + AS_*.fbx for Unreal Engine 5.8.
Run: blender -b FieldScout.blend --python rebuild_soldier.py
"""
import os
import sys
import bpy

HERE = os.path.dirname(os.path.abspath(bpy.data.filepath))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from soldier_body import build_boots, build_shirt, build_trousers, fix_eye_uvs, relax_gloves
from soldier_gear import build_carrier, build_helmet, build_webbing
from soldier_ik import clear_pose, rest_info
from soldier_poses import CLIPS, build_all

EXPORT = os.path.join(HERE, "Export")
ANIMS = os.path.join(EXPORT, "Anims")


def rebuild_character_meshes(arm):
    clear_pose(arm)
    if arm.animation_data:
        arm.animation_data.action = None
    bpy.context.view_layer.update()
    fix_eye_uvs()
    relax_gloves()
    build_helmet(arm)
    build_shirt(arm)
    build_trousers(arm)
    build_boots(arm)
    build_carrier(arm)
    build_webbing(arm)
    print("Rebuilt realistic tactical FieldScout body, helmet, carrier, pouches, boots, eyes & gloves")


def export_bind_mesh(arm):
    clear_pose(arm)
    if arm.animation_data:
        arm.animation_data.action = None
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action="DESELECT")
    arm.select_set(True)
    for m in (o for o in bpy.data.objects if o.type == "MESH"):
        m.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.export_scene.fbx(
        filepath=os.path.join(EXPORT, "SK_FieldScout.fbx"),
        use_selection=True, object_types={"ARMATURE", "MESH"},
        mesh_smooth_type="FACE", add_leaf_bones=False, primary_bone_axis="Y", secondary_bone_axis="X",
        bake_anim=False, path_mode="STRIP", use_tspace=True,
    )


def export_clip(arm, name, f_end):
    act = bpy.data.actions[name]
    arm.animation_data.action = act
    if hasattr(act, "slots") and act.slots:
        arm.animation_data.action_slot = act.slots[0]
    bpy.context.scene.frame_start, bpy.context.scene.frame_end = 1, f_end
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action="DESELECT")
    arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.export_scene.fbx(
        filepath=os.path.join(ANIMS, "AS_" + name + ".fbx"),
        use_selection=True, object_types={"ARMATURE"},
        add_leaf_bones=False, primary_bone_axis="Y", secondary_bone_axis="X",
        bake_anim=True, bake_anim_use_all_bones=True, bake_anim_use_nla_strips=False,
        bake_anim_use_all_actions=False, bake_anim_force_startend_keying=True, bake_anim_simplify_factor=0.0,
    )
    print(f"Exported AS_{name}.fbx (1..{f_end} @ 30fps)")


def main():
    arm = bpy.data.objects["FieldScoutRig"]
    rebuild_character_meshes(arm)
    build_all(arm, rest_info(arm))
    bpy.ops.wm.save_mainfile()
    os.makedirs(ANIMS, exist_ok=True)
    bpy.context.scene.render.fps = 30
    export_bind_mesh(arm)
    for name, f_end in CLIPS:
        export_clip(arm, name, f_end)


main()
