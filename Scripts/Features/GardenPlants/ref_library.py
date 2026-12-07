"""Import all 13 reference Image/Map/1.png 3D meshes, dress PBR materials & configure physics collision."""
import os
import unreal
from Features import project
from Features.Assets.mesh_import import enable_nanite, import_mesh, sweep
from Features.GardenPlants import plant_collision, ref_materials

MESHES = "/Game/Features/GardenPlants/Meshes"
EXPORT = os.path.join(project.ART, "Maps", "Garden", "RefAssets", "Export")
# (key, fbx, use_nanite)
ASSETS = (
    ("terrain", "SM_RefTerrain.fbx", True),
    ("carrot", "SM_RefCarrot.fbx", False),
    ("tomato", "SM_RefTomatoTree.fbx", False),
    ("chard", "SM_RefSwissChard.fbx", False),
    ("lettuce_g", "SM_RefLettuceGreen.fbx", False),
    ("lettuce_r", "SM_RefLettuceRed.fbx", False),
    ("squash", "SM_RefSquashVine.fbx", False),
    ("boulder_a", "SM_RefBoulderA.fbx", True),
    ("boulder_b", "SM_RefBoulderB.fbx", True),
    ("poppy", "SM_RefPoppyCluster.fbx", False),
    ("lupine", "SM_RefLupineCluster.fbx", False),
    ("sprout", "SM_RefSprout.fbx", False),
    ("clod", "SM_RefClodPebble.fbx", True),
    ("grass", "SM_RefGrassTuft.fbx", False),
    ("clover", "SM_RefCloverPatch.fbx", False),
    ("twig", "SM_RefTwig.fbx", True),
)


def build():
    """Rebuild /Game/Features/GardenPlants with all reference meshes & materials; returns {key: StaticMesh}."""
    if unreal.EditorAssetLibrary.does_directory_exist(ref_materials.CONTENT):
        unreal.EditorAssetLibrary.delete_directory(ref_materials.CONTENT)
    mats = ref_materials.build()
    out = {}
    for key, fbx, use_nanite in ASSETS:
        mesh = import_mesh(os.path.join(EXPORT, fbx), MESHES)
        dress(key, mesh, mats, use_nanite)
        out[key] = mesh
    sweep(MESHES)
    return out


def dress(key, mesh, mats, use_nanite):
    slots = list(mesh.get_editor_property("static_materials"))
    for slot in slots:
        name = str(slot.get_editor_property("material_slot_name"))
        if name in mats:
            slot.set_editor_property("material_interface", mats[name])
    mesh.set_editor_property("static_materials", slots)
    if use_nanite:
        enable_nanite(mesh)
    plant_collision.apply(key, mesh)
    unreal.EditorAssetLibrary.save_loaded_asset(mesh)
