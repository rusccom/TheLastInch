"""Rebuild every buggy asset: surfaces, meshes and the rig."""
import unreal
from Features.Buggy import buggy_meshes, buggy_paths as paths, buggy_rig, buggy_surfaces


def rebuild():
    for folder in (paths.MESHES, paths.MATERIALS):
        if unreal.EditorAssetLibrary.does_directory_exist(folder):
            unreal.EditorAssetLibrary.delete_directory(folder)
    buggy_rig.build(buggy_meshes.build(buggy_surfaces.build()))


def place(location, yaw):
    """Spawn the buggy in the open level, driven by the first player."""
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    buggy = actors.spawn_actor_from_class(unreal.BuggyPawn, location, unreal.Rotator(roll=0, pitch=0, yaw=yaw))
    buggy.set_actor_label("Buggy")
    buggy.set_editor_property("auto_possess_player", unreal.AutoReceiveInput.PLAYER0)
    buggy.set_editor_property("rig", unreal.load_asset(paths.RIG))
    return buggy
