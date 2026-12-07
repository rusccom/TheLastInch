"""Export the scanned stones of Rocks.blend for Unreal: LOD0 only (Nanite builds the rest),
pivot at the base centre, 1 m max dimension. Writes Export/<Name>.fbx.
Usage: blender -b Rocks.blend --python export_rocks.py
"""
import os
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
EXPORT = os.path.join(HERE, "Export")
ROCKS = ("Boulder", "Cobble", "FlatPebble", "Granite")


def export(name):
    source = bpy.data.objects[name + "_LOD0"]
    bpy.ops.object.select_all(action="DESELECT")
    copy = source.copy()
    copy.data = source.data.copy()
    copy.name = name
    bpy.context.scene.collection.objects.link(copy)
    copy.select_set(True)
    bpy.context.view_layer.objects.active = copy
    bpy.ops.export_scene.fbx(filepath=os.path.join(EXPORT, name + ".fbx"), use_selection=True,
                             object_types={"MESH"}, mesh_smooth_type="FACE", add_leaf_bones=False,
                             bake_anim=False, path_mode="STRIP")
    bpy.ops.object.delete()


def main():
    os.makedirs(EXPORT, exist_ok=True)
    for name in ROCKS:
        export(name)
        print(f"Exported {name}")


main()
