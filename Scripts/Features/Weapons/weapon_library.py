"""Import all 7 sculpted Weapons FBXs into /Game/Features/Weapons/Meshes and bind PBR materials."""
import os
import unreal
from Features import project
from Features.Assets.mesh_import import import_mesh, sweep
from Features.Weapons import weapon_materials

MESHES = "/Game/Features/Weapons/Meshes"
EXPORT = os.path.join(project.ART, "Features", "Weapons", "Export")

# (key, fbx_filename)
ASSETS = (
    ("carbine", "SM_WpnCarbine.fbx"),
    ("rifle_ak", "SM_WpnRifleAK.fbx"),
    ("pistol", "SM_WpnPistol.fbx"),
    ("flare_gun", "SM_WpnFlareGun.fbx"),
    ("flamethrower", "SM_WpnFlamethrower.fbx"),
    ("frag_grenade", "SM_WpnFragGrenade.fbx"),
    ("smoke_grenade", "SM_WpnSmokeGrenade.fbx"),
)


def build():
    """Rebuild /Game/Features/Weapons with all 7 weapon static meshes & PBR materials; returns {key: StaticMesh}."""
    if unreal.EditorAssetLibrary.does_directory_exist(weapon_materials.CONTENT):
        unreal.EditorAssetLibrary.delete_directory(weapon_materials.CONTENT)
    mats = weapon_materials.build()
    out = {}
    for key, fbx in ASSETS:
        mesh = import_mesh(os.path.join(EXPORT, fbx), MESHES)
        dress(mesh, mats)
        out[key] = mesh
    sweep(MESHES)
    return out


def dress(mesh, mats):
    slots = list(mesh.get_editor_property("static_materials"))
    for slot in slots:
        name = str(slot.get_editor_property("material_slot_name"))
        if name in mats:
            slot.set_editor_property("material_interface", mats[name])
    mesh.set_editor_property("static_materials", slots)
    nanite = mesh.get_editor_property("nanite_settings")
    nanite.set_editor_property("enabled", False)
    mesh.set_editor_property("nanite_settings", nanite)
    unreal.EditorAssetLibrary.save_loaded_asset(mesh)
