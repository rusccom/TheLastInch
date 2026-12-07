"""DA_BuggyRig: the buggy's meshes and rest poses from ArtSource/Buggy/BuggyRig.json (Unreal buggy space, cm)."""
import json
import os
import unreal
from Features.Buggy import buggy_paths as paths


def build(meshes):
    with open(os.path.join(paths.ART, "BuggyRig.json"), encoding="utf-8") as fh:
        data = json.load(fh)
    rig = new_rig()
    rig.set_editor_property("body", part(data["body"], meshes))
    rig.set_editor_property("handwheel", part(data["handwheel"], meshes))
    rig.set_editor_property("steering_axis", vector(data["steering_axis"]))
    rig.set_editor_property("driver_mount", vector(data["driver_mount"]))
    rig.set_editor_property("corners", [corner(item, meshes) for item in data["corners"]])
    unreal.EditorAssetLibrary.save_loaded_asset(rig)
    return rig


def new_rig():
    if unreal.EditorAssetLibrary.does_asset_exist(paths.RIG):
        return unreal.load_asset(paths.RIG)
    factory = unreal.DataAssetFactory()
    factory.set_editor_property("data_asset_class", unreal.BuggyRig)
    name = paths.RIG.rsplit("/", 1)[1]
    return unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, paths.CONTENT, unreal.BuggyRig, factory)


def vector(values):
    return unreal.Vector(*values)


def part(item, meshes):
    result = unreal.BuggyPart()
    result.set_editor_property("mesh", meshes[item["mesh"]])
    result.set_editor_property("location", vector(item["location"]))
    result.set_editor_property("rotation", unreal.Quat(*item["rotation"]))
    return result


def link(item, meshes):
    result = unreal.BuggyLinkSpec()
    result.set_editor_property("part", part(item, meshes))
    result.set_editor_property("end", vector(item["end"]))
    result.set_editor_property("stretch", item["stretch"])
    result.set_editor_property("hub_mounted", item["hub_mounted"])
    return result


def corner(item, meshes):
    result = unreal.BuggyCornerSpec()
    result.set_editor_property("name", item["name"])
    result.set_editor_property("front", item["front"])
    result.set_editor_property("left", item["left"])
    result.set_editor_property("hub", vector(item["hub"]))
    result.set_editor_property("wheel", part(item["wheel"], meshes))
    result.set_editor_property("upright", part(item["upright"], meshes))
    result.set_editor_property("links", [link(entry, meshes) for entry in item["links"]])
    return result
