"""Build high-res sculpted forked-path diorama terrain SM_RefTerrain.fbx + foreground soil clods/pebbles/twigs.
Run: blender -b --python ArtSource/Maps/Garden/RefAssets/build_ref_terrain.py
"""
import math
import os
import sys
import random
import bmesh
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ref_mesh_ops import EXPORT_DIR, add_ribbed_fruit, add_stem, bake_ao_and_export, make_obj, reset_scene
from ref_terrain_math import sample_terrain
import bpy


def build_terrain():
    reset_scene()
    obj = make_obj("SM_RefTerrain", ("RefTerrainSoil",))
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.verify()
    col_layer = bm.loops.layers.color.verify()
    n, span = 240, 72.0  # 30cm vertex resolution over 72m x 72m off-road garden arena
    half = span * 0.5
    grid, cols = [], []
    for iy in range(n + 1):
        y = -half + (iy / n) * span
        row, crow = [], []
        for ix in range(n + 1):
            x = -half + (ix / n) * span
            z, wp, wb, wm = sample_terrain(x, -y)
            row.append(bm.verts.new((x, y, z)))
            crow.append((wp, wb, wm, 1.0))
        grid.append(row)
        cols.append(crow)
    for iy in range(n):
        for ix in range(n):
            f = bm.faces.new((grid[iy][ix], grid[iy][ix + 1], grid[iy + 1][ix + 1], grid[iy + 1][ix]))
            f.smooth = True
            for lp, (jy, jx) in zip(f.loops, ((iy, ix), (iy, ix + 1), (iy + 1, ix + 1), (iy + 1, ix))):
                co = lp.vert.co
                lp[uv_layer].uv = (co.x * 0.95, co.y * 0.95)
                lp[col_layer] = cols[jy][jx]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()
    os.makedirs(EXPORT_DIR, exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.export_scene.fbx(
        filepath=os.path.join(EXPORT_DIR, "SM_RefTerrain.fbx"), use_selection=True, object_types={"MESH"},
        mesh_smooth_type="FACE", path_mode="STRIP", use_tspace=True,
    )
    print(f"Exported SM_RefTerrain.fbx ({len(obj.data.polygons)} quads)")


def build_clod_and_twig():
    reset_scene()
    obj = make_obj("SM_RefClodPebble", ("RefBoulder", "RefSoilBank"))
    bm = bmesh.new()
    rng = random.Random(88)
    # Cluster of rounded pebbles, dark soil clods, and a weathered fallen twig for foreground trail realism
    add_ribbed_fruit(bm, (0.0, 0.0, 0.14), (0.32, 0.26, 0.20), mat_idx=0, segs_u=14, segs_v=10)
    add_ribbed_fruit(bm, (0.48, 0.22, 0.08), (0.18, 0.15, 0.12), mat_idx=1, segs_u=10, segs_v=8)
    add_ribbed_fruit(bm, (-0.36, 0.30, 0.07), (0.14, 0.16, 0.11), mat_idx=0, segs_u=10, segs_v=8)
    add_stem(bm, [(-0.45, -0.35, 0.05), (0.05, -0.28, 0.07), (0.58, -0.32, 0.05)], [0.045, 0.038, 0.028], segs=7, mat_idx=1)
    bake_ao_and_export(bm, obj, "SM_RefClodPebble.fbx", height_ao=False)


build_terrain()
build_clod_and_twig()
