"""Load the 4K Poly Haven scanned Nanite rocks (/Game/Features/Rocks) and mossy Garden variants."""
import unreal
from Features.Assets import material_graph as graph
from Features.Rocks import rock_library, rock_material

MEL = graph.MEL
ROCKS = "/Game/Features/Rocks"
GARDEN_MATS = "/Game/Features/GardenPlants/Materials"
GARDEN_SURFACES = "/Game/Features/GardenPlants/Surfaces"


def ensure_scanned_rocks():
    """Return {'Boulder', 'Granite', 'Cobble', 'FlatPebble'} scanned Nanite meshes & mossy hero MIs."""
    meshes = {name: unreal.load_asset(f"{ROCKS}/Meshes/{name}1") for name in rock_library.ROCKS}
    if not all(meshes.values()):
        meshes = rock_library.build()
    rebuild_rock_master()
    moss_alb = unreal.load_asset(f"{GARDEN_SURFACES}/RefMoss_Albedo")
    moss_nrm = unreal.load_asset(f"{GARDEN_SURFACES}/RefMoss_Normal")
    mossy = {
        "Boulder": make_mossy_instance("Boulder", 0.82, moss_alb, moss_nrm),
        "Granite": make_mossy_instance("Granite", 0.72, moss_alb, moss_nrm),
    }
    return meshes, mossy


def rebuild_rock_master():
    defaults = tuple(unreal.load_asset(f"{ROCKS}/Surfaces/Boulder_{s}") for s in ("Albedo", "Normal", "Mask"))
    master = rock_material.master(ROCKS, defaults)
    for name in rock_library.ROCKS:
        mi = unreal.load_asset(f"{ROCKS}/MI_{name}")
        if mi:
            MEL.set_material_instance_parent(mi, master)
            MEL.update_material_instance(mi)
            unreal.EditorAssetLibrary.save_loaded_asset(mi)


def make_mossy_instance(rock_name, moss_amt, moss_alb, moss_nrm):
    parent = unreal.load_asset(f"{ROCKS}/MI_{rock_name}")
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    path = f"{GARDEN_MATS}/MI_Garden{rock_name}"
    mi = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else tools.create_asset(
        f"MI_Garden{rock_name}", GARDEN_MATS, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()
    )
    MEL.set_material_instance_parent(mi, parent)
    MEL.set_material_instance_scalar_parameter_value(mi, "MossAmount", moss_amt)
    MEL.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(0.90, 0.88, 0.84, 1.0))
    if moss_alb:
        MEL.set_material_instance_texture_parameter_value(mi, "MossBaseMap", moss_alb)
    if moss_nrm:
        MEL.set_material_instance_texture_parameter_value(mi, "MossNormalMap", moss_nrm)
    MEL.update_material_instance(mi)
    unreal.EditorAssetLibrary.save_loaded_asset(mi)
    return mi
