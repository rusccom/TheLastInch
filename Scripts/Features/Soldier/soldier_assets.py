"""FieldScout skeletal asset builder: imports SK_FieldScout, 5 AnimSequences, and spawns/updates ASoldierCharacter."""
import os
import unreal
from Features import project
from Features.Soldier import soldier_materials

CONTENT = "/Game/Features/Soldier"
MESHES = CONTENT + "/Meshes"
ANIMS = CONTENT + "/Anims"
EXPORT = os.path.join(project.ART, "Soldier", "Export")
CLIP_NAMES = ("Idle", "Walk", "Run", "CrouchIdle", "CrouchWalk")
CAPSULE_HALF_H = 90.0


def build():
    """Rebuild SK_FieldScout, M_Soldier/MI_Soldier, and 5 AnimSequences; returns {'mesh', 'skeleton', 'clips'}."""
    if unreal.EditorAssetLibrary.does_directory_exist(CONTENT):
        unreal.EditorAssetLibrary.delete_directory(CONTENT)
    surfaces = soldier_materials.build()
    mesh, skeleton = import_skeletal_mesh(os.path.join(EXPORT, "SK_FieldScout.fbx"))
    dress_skeletal(mesh, surfaces)
    clips = {name: import_anim(os.path.join(EXPORT, "Anims", f"AS_{name}.fbx"), skeleton) for name in CLIP_NAMES}
    return {"mesh": mesh, "skeleton": skeleton, "clips": clips}


def make_override(pipe):
    override = unreal.InterchangePipelineStackOverride()
    override.add_pipeline(pipe)
    return override


def run_import(file_path, folder, pipe):
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", file_path)
    task.set_editor_property("destination_path", folder)
    task.set_editor_property("automated", True)
    task.set_editor_property("replace_existing", True)
    task.set_editor_property("options", make_override(pipe))
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    return [unreal.load_asset(p) for p in task.get_editor_property("imported_object_paths")]


def import_skeletal_mesh(file_path):
    pipe = unreal.InterchangeGenericAssetsPipeline()
    pipe.mesh_pipeline.set_editor_property("import_skeletal_meshes", True)
    pipe.mesh_pipeline.set_editor_property("import_static_meshes", False)
    pipe.mesh_pipeline.set_editor_property("combine_skeletal_meshes_behavior", unreal.InterchangeCombineSkeletalMeshesBehavior.BY_SKELETON)
    pipe.material_pipeline.set_editor_property("import_materials", False)
    pipe.animation_pipeline.set_editor_property("import_animations", False)
    imported = run_import(file_path, MESHES, pipe)
    mesh = next((a for a in imported if isinstance(a, unreal.SkeletalMesh)), None)
    skeleton = next((a for a in imported if isinstance(a, unreal.Skeleton)), None)
    if mesh and not skeleton:
        skeleton = mesh.get_editor_property("skeleton")
    if not mesh or not skeleton:
        raise RuntimeError(f"Skeletal import failed for {file_path}: {imported}")
    for asset in imported:
        if asset:
            unreal.EditorAssetLibrary.save_loaded_asset(asset)
    return mesh, skeleton


def import_anim(file_path, skeleton):
    pipe = unreal.InterchangeGenericAssetsPipeline()
    pipe.mesh_pipeline.set_editor_property("import_skeletal_meshes", False)
    pipe.mesh_pipeline.set_editor_property("import_static_meshes", False)
    pipe.material_pipeline.set_editor_property("import_materials", False)
    pipe.animation_pipeline.set_editor_property("import_animations", True)
    pipe.animation_pipeline.set_editor_property("animation_range", unreal.InterchangeAnimationRange.TIMELINE)
    common = pipe.common_skeletal_meshes_and_animations_properties
    common.set_editor_property("import_only_animations", True)
    common.set_editor_property("try_auto_select_skeleton", False)
    common.set_editor_property("skeleton", skeleton)
    imported = run_import(file_path, ANIMS, pipe)
    seq = next((a for a in imported if isinstance(a, unreal.AnimSequence)), None)
    if not seq or seq.get_play_length() <= 0.0:
        raise RuntimeError(f"Anim import failed for {file_path}: {imported}")
    unreal.EditorAssetLibrary.save_loaded_asset(seq)
    return seq


def dress_skeletal(mesh, surfaces):
    slots = list(mesh.get_editor_property("materials"))
    default_mat = surfaces.get("Soldier")
    for slot in slots:
        key = str(slot.get_editor_property("material_slot_name"))
        mat = surfaces.get(key, default_mat)
        if mat:
            slot.set_editor_property("material_interface", mat)
    mesh.set_editor_property("materials", slots)
    unreal.EditorAssetLibrary.save_loaded_asset(mesh)


def make_clips_struct(clips):
    struct = unreal.SoldierClips()
    struct.set_editor_property("idle", clips["Idle"])
    struct.set_editor_property("walk", clips["Walk"])
    struct.set_editor_property("run", clips["Run"])
    struct.set_editor_property("crouch_idle", clips["CrouchIdle"])
    struct.set_editor_property("crouch_walk", clips["CrouchWalk"])
    return struct


def apply_to_character(scout, assets):
    scout.set_editor_property("clips", make_clips_struct(assets["clips"]))
    scout.mesh.set_skeletal_mesh_asset(assets["mesh"])
    scout.mesh.set_anim_instance_class(unreal.SoldierAnim)
    scout.mesh.set_animation_mode(unreal.AnimationMode.ANIMATION_BLUEPRINT, True)


def place(assets, ground_pos, yaw, auto_possess=True):
    """Spawn playable ASoldierCharacter standing on ground_pos (cm), facing yaw (deg)."""
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    pos = unreal.Vector(ground_pos.x, ground_pos.y, ground_pos.z + CAPSULE_HALF_H)
    scout = actors.spawn_actor_from_class(unreal.SoldierCharacter, pos, unreal.Rotator(roll=0, pitch=0, yaw=yaw))
    scout.set_actor_label("FieldScout")
    apply_to_character(scout, assets)
    if auto_possess:
        scout.set_editor_property("auto_possess_player", unreal.AutoReceiveInput.PLAYER0)
    return scout
