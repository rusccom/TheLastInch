"""Rebuild FieldScout.blend from TacticalSoldier.glb: bake PBR maps, rig, skin, animate 5 clips, export FBX.
Run: blender -b --python ArtSource/Soldier/rebuild_soldier.py [-- --rebake]
"""
import os
import sys
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import soldier_bake
from soldier_ik import clear_pose, rest_info
from soldier_poses import CLIPS, build_all
from soldier_rig import build_rig
from soldier_skin import bind_and_refine

EXPORT = os.path.join(HERE, "Export")
ANIMS = os.path.join(EXPORT, "Anims")
MAIN_BLEND = os.path.join(HERE, "FieldScout.blend")


def ensure_base_mesh(force_rebake):
    need_bake = force_rebake or not os.path.exists(soldier_bake.BASE_BLEND)
    if need_bake or not os.path.exists(os.path.join(soldier_bake.SURFACES, "Soldier_ORM.png")):
        soldier_bake.build_base()
    bpy.ops.wm.open_mainfile(filepath=soldier_bake.BASE_BLEND)
    return bpy.data.objects["SoldierMesh"]


def export_bind_mesh(arm, mesh_obj):
    clear_pose(arm)
    if arm.animation_data:
        arm.animation_data.action = None
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action="DESELECT")
    arm.select_set(True)
    mesh_obj.select_set(True)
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
    force_rebake = "--rebake" in sys.argv
    mesh_obj = ensure_base_mesh(force_rebake)
    arm = build_rig()
    bind_and_refine(mesh_obj, arm)
    build_all(arm, rest_info(arm))
    bpy.context.scene.render.fps = 30
    os.makedirs(ANIMS, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=MAIN_BLEND)
    export_bind_mesh(arm, mesh_obj)
    for name, f_end in CLIPS:
        export_clip(arm, name, f_end)
    print("SOLDIER_REBUILD_OK")


if __name__ == "__main__":
    main()
