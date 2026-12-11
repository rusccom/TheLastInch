"""Rebuild /Game/Features/Soldier from ArtSource/Soldier, update FieldScout in Garden, capture stills, then quit.
Run: UnrealEditor.exe TheLastInch.uproject -ExecCmds="py Scripts/Features/Soldier/build_soldier.py"
"""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

import unreal
from Features.Editor import ticker
from Features.Soldier import soldier_assets, soldier_capture
from Maps.Garden import garden_paths

STATE = {}


def rebuild_and_update_garden():
    assets = soldier_assets.build()
    STATE["assets"] = assets
    world = unreal.EditorLoadingAndSavingUtils.load_map(garden_paths.LEVEL)
    scout = soldier_capture.find_scout()
    soldier_assets.apply_to_character(scout, assets)
    if not unreal.EditorLoadingAndSavingUtils.save_map(world, garden_paths.LEVEL):
        raise RuntimeError("Could not save " + garden_paths.LEVEL)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    print("SOLDIER_UE_IMPORT_OK")


def finalize():
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    unreal.EditorLoadingAndSavingUtils.save_map(world, garden_paths.LEVEL)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    print("SOLDIER_BUILD_AND_CAPTURE_OK")
    unreal.SystemLibrary.quit_editor()


ticker.run([ticker.assets_scanned, 30, rebuild_and_update_garden, 30, *soldier_capture.steps(), finalize])
