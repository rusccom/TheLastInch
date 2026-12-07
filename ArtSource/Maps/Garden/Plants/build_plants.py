"""Build the Garden plant kit: carrot, three poppy variants, melon, soil crumbs.

blender --background --factory-startup --python build_plants.py -- <fbx folder> <blend file> [preview folder]
Textures are read from ./Textures (run make_textures.py first).
"""
import json
import os
import sys
import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import plant_carrot
import plant_clods
import plant_kit
import plant_melon
import plant_onion
import plant_poppy
import plant_preview


def triangles(objects):
    total = 0
    for obj in objects:
        obj.data.calc_loop_triangles()
        total += len(obj.data.loop_triangles)
    return total


def kit():
    textures = os.path.join(HERE, "Textures")
    return {
        "Carrot": lambda: plant_carrot.build(np.random.default_rng(101)),
        "Onion": lambda: plant_onion.build(np.random.default_rng(151)),
        "PoppyA": lambda: plant_poppy.build(np.random.default_rng(201), "PoppyA"),
        "PoppyB": lambda: plant_poppy.build(np.random.default_rng(202), "PoppyB"),
        "PoppyC": lambda: plant_poppy.build(np.random.default_rng(203), "PoppyC"),
        "Melon": lambda: plant_melon.build(np.random.default_rng(301), textures),
        "Clods": lambda: plant_clods.build(np.random.default_rng(401)),
    }


def plant(name, make, out):
    """Build one plant into its own collection and export it; returns (collection, triangle counts)."""
    objects = make()
    coll = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(coll)
    for obj in objects:
        bpy.context.scene.collection.objects.unlink(obj)
        coll.objects.link(obj)
    plant_kit.export(objects, os.path.join(out, name + ".fbx"))
    return coll, {o.name: triangles([o]) for o in objects}


def main():
    args = sys.argv[sys.argv.index("--") + 1:]
    out, blend = args[0], args[1]
    plant_kit.TEXTURES = os.path.join(HERE, "Textures")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    collections, stats = {}, {}
    for name, make in kit().items():
        collections[name], stats[name] = plant(name, make, out)
    bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)
    print("PLANT STATS " + json.dumps(stats))
    if len(args) > 2:
        views = {"side": (-60, 8), "high": (-120, 38)}
        plant_preview.render(collections, lambda n, t: os.path.join(args[2], f"{n}_{t}.png"), views)


main()
