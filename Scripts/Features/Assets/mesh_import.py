"""Import FBX static meshes through Interchange and drop the extra assets it creates."""
import unreal

ASSETS = unreal.EditorAssetLibrary


def import_mesh(file, folder):
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", file)
    task.set_editor_property("destination_path", folder)
    task.set_editor_property("automated", True)
    task.set_editor_property("replace_existing", True)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    for path in task.get_editor_property("imported_object_paths"):
        asset = unreal.load_asset(path)
        if isinstance(asset, unreal.StaticMesh):
            return asset
    raise RuntimeError("No static mesh imported from " + file)


def enable_nanite(mesh):
    nanite = mesh.get_editor_property("nanite_settings")
    nanite.set_editor_property("enabled", True)
    mesh.set_editor_property("nanite_settings", nanite)


def sweep(folder):
    """Delete every non-mesh asset in folder: the materials and textures an FBX import made."""
    for path in ASSETS.list_assets(folder, recursive=True):
        if not isinstance(unreal.load_asset(path), unreal.StaticMesh):
            ASSETS.delete_asset(path)
