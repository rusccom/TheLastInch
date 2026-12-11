"""Import sculpted ant-scale MicroProps FBXs, bind PBR/GPU-bend materials, Nanite, and exact complex collision."""
import os
import unreal
from Features import project
from Features.Assets.mesh_import import import_mesh, sweep
from Features.MicroProps import micro_materials

MESHES = "/Game/Features/MicroProps/Meshes"
EXPORT = os.path.join(project.ART, "Features", "MicroProps", "Export")
SOLID_KEYS = frozenset(("acorn", "bottle_cap", "mushroom", "fallen_leaf", "gnarled_twig"))

# (key, fbx_name, use_nanite, complex_collision)
ASSETS = (
    ("acorn", "SM_MicroAcorn.fbx", True, True),
    ("bottle_cap", "SM_MicroBottleCap.fbx", True, True),
    ("mushroom", "SM_MicroMushroom.fbx", True, True),
    ("fallen_leaf", "SM_MicroFallenLeaf.fbx", True, True),
    ("gnarled_twig", "SM_MicroGnarledTwig.fbx", True, True),
    ("grass_ribbon", "SM_MicroGrassRibbon.fbx", False, False),
    ("micro_poppy", "SM_MicroPoppy.fbx", False, False),
)


def is_solid(key):
    return key in SOLID_KEYS


def build():
    """Rebuild /Game/Features/MicroProps meshes and materials; returns {key: StaticMesh}."""
    if unreal.EditorAssetLibrary.does_directory_exist(micro_materials.CONTENT):
        unreal.EditorAssetLibrary.delete_directory(micro_materials.CONTENT)
    mats = micro_materials.build()
    out = {}
    for key, fbx, use_nanite, solid in ASSETS:
        mesh = import_mesh(os.path.join(EXPORT, fbx), MESHES)
        dress(mesh, mats, use_nanite, solid)
        out[key] = mesh
    sweep(MESHES)
    return out


def dress(mesh, mats, use_nanite, solid):
    slots = list(mesh.get_editor_property("static_materials"))
    for slot in slots:
        name = str(slot.get_editor_property("material_slot_name"))
        if name in mats:
            slot.set_editor_property("material_interface", mats[name])
    mesh.set_editor_property("static_materials", slots)
    nanite = mesh.get_editor_property("nanite_settings")
    nanite.set_editor_property("enabled", bool(use_nanite))
    mesh.set_editor_property("nanite_settings", nanite)
    configure_collision(mesh, solid)
    unreal.EditorAssetLibrary.save_loaded_asset(mesh)


def configure_collision(mesh, solid):
    editor = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    editor.remove_collisions(mesh)
    body = mesh.get_editor_property("body_setup")
    if not body:
        return
    flag = (unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE if solid
            else unreal.CollisionTraceFlag.CTF_USE_SIMPLE_AS_COMPLEX)
    body.set_editor_property("collision_trace_flag", flag)
    mesh.set_editor_property("body_setup", body)
