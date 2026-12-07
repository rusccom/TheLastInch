"""Scanned stones shared by every map (ArtSource/Rocks): dusted Poly Haven scans, 1 m max dimension,
pivot at the base centre. Nanite meshes with convex-hull collision the buggy's wheels can climb."""
import os
import unreal
from Features import project
from Features.Assets.mesh_import import enable_nanite, import_mesh, sweep
from Features.Assets.texture_import import import_texture
from Features.Rocks import rock_material

CONTENT = "/Game/Features/Rocks"
MESHES = CONTENT + "/Meshes"
SURFACES = CONTENT + "/Surfaces"
ART = os.path.join(project.ART, "Rocks")
ROCKS = ("Boulder", "Cobble", "FlatPebble", "Granite")
HULLS = (4, 24, 100000)         # convex pieces, vertices per piece, voxels


def build():
    """Static meshes by rock name; rebuilds every rock asset."""
    if unreal.EditorAssetLibrary.does_directory_exist(CONTENT):
        unreal.EditorAssetLibrary.delete_directory(CONTENT)
    maps = {name: textures(name) for name in ROCKS}
    master = rock_material.master(CONTENT, maps[ROCKS[0]])
    meshes = {name: mesh(name, rock_material.instance(CONTENT, name, maps[name], master)) for name in ROCKS}
    sweep(MESHES)
    return meshes


def textures(name):
    source = os.path.join(ART, "Textures", name)
    return (import_texture(source + "_Albedo.jpg", SURFACES, "color"),
            import_texture(source + "_Normal.jpg", SURFACES, "normal"),
            import_texture(source + "_Mask.png", SURFACES, "mask"))


def mesh(name, surface):
    rock = import_mesh(os.path.join(ART, "Export", name + ".fbx"), MESHES)
    rock.set_material(0, surface)
    editor = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    editor.set_convex_decomposition_collisions(rock, *HULLS)
    enable_nanite(rock)
    unreal.EditorAssetLibrary.save_loaded_asset(rock)
    box = rock.get_bounding_box()
    unreal.log(f"Rock {name}: bounds {box.min} .. {box.max}, hulls {editor.get_convex_collision_count(rock)}")
    return rock
