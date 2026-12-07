"""Import source images as textures configured for their role in a material."""
import os
import unreal

# color: sRGB albedo. normal: OpenGL-style (+Y up) maps, flipped to Unreal's -Y.
# mask: linear packed data, alpha kept at full quality.
ROLES = {
    "color": {},
    "normal": {"compression_settings": unreal.TextureCompressionSettings.TC_NORMALMAP, "srgb": False,
               "flip_green_channel": True},
    "mask": {"compression_settings": unreal.TextureCompressionSettings.TC_BC7, "srgb": False},
}


def import_texture(file, folder, role):
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", file)
    task.set_editor_property("destination_path", folder)
    task.set_editor_property("automated", True)
    task.set_editor_property("replace_existing", True)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    texture = unreal.load_asset(f"{folder}/{os.path.splitext(os.path.basename(file))[0]}")
    if texture is None:
        raise RuntimeError("Texture import failed: " + file)
    for name, value in ROLES[role].items():
        texture.set_editor_property(name, value)
    unreal.EditorAssetLibrary.save_loaded_asset(texture)
    return texture
