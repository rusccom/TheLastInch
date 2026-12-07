"""Import the buggy parts from ArtSource/Buggy/Export, give their slots the ported surfaces, enable Nanite."""
import os
import unreal
from Features.Assets.mesh_import import enable_nanite, import_mesh, sweep
from Features.Buggy import buggy_paths as paths


def build(surfaces):
    """Static meshes by file name."""
    meshes = {}
    for file in sorted(os.listdir(paths.EXPORT)):
        mesh = import_mesh(os.path.join(paths.EXPORT, file), paths.MESHES)
        dress(mesh, surfaces)
        meshes[os.path.splitext(file)[0]] = mesh
    sweep(paths.MESHES)
    return meshes


def dress(mesh, surfaces):
    materials = list(mesh.get_editor_property("static_materials"))
    for slot in materials:
        slot.set_editor_property("material_interface", surfaces[str(slot.get_editor_property("material_slot_name"))])
    mesh.set_editor_property("static_materials", materials)
    enable_nanite(mesh)
    unreal.EditorAssetLibrary.save_loaded_asset(mesh)
    box = mesh.get_bounding_box()
    unreal.log(f"Buggy mesh {mesh.get_name()}: bounds {box.min} .. {box.max}")
