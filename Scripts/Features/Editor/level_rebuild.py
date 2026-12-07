"""Rebuild a level from scratch: blank map, delete the old level and its landscape layer infos,
let `dress(world)` fill it, then save."""
import unreal


def rebuild(level, layer_folder, dress):
    world = unreal.EditorLoadingAndSavingUtils.new_blank_map(False)
    clear(level, layer_folder)
    dress(world)
    if not unreal.EditorLoadingAndSavingUtils.save_map(world, level):
        raise RuntimeError("Could not save " + level)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)


def clear(level, layer_folder):
    assets = unreal.EditorAssetLibrary
    if assets.does_asset_exist(level):
        assets.delete_asset(level)
    if assets.does_directory_exist(layer_folder):
        assets.delete_directory(layer_folder)
