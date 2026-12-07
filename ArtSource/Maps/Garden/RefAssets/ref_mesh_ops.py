"""Reusable Blender BMesh botanical & rock geometry builders with curved leaves, tendrils, vertex-AO & FBX export."""
import math
import os
import bpy
import bmesh
from mathutils import Euler, Matrix, Vector

EXPORT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Export")


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_obj(name, mat_names):
    me = bpy.data.meshes.new(name)
    for m in mat_names:
        mat = bpy.data.materials.get(m) or bpy.data.materials.new(m)
        me.materials.append(mat)
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def add_stem(bm, pts, radii, segs=10, mat_idx=0, uv_scale=1.0, cap_end=True):
    uv_layer = bm.loops.layers.uv.verify()
    rows, v_acc = [], 0.0
    for i, (pt, rad) in enumerate(zip(pts, radii)):
        c = Vector(pt)
        if i > 0:
            v_acc += (c - Vector(pts[i - 1])).length * uv_scale
        t = (Vector(pts[min(len(pts) - 1, i + 1)]) - Vector(pts[max(0, i - 1)])).normalized()
        ref = Vector((0, 1, 0)) if abs(t.y) < 0.9 else Vector((1, 0, 0))
        ax_x = ref.cross(t).normalized()
        ax_y = t.cross(ax_x).normalized()
        row = [bm.verts.new(c + (ax_x * math.cos(2 * math.pi * s / segs) + ax_y * math.sin(2 * math.pi * s / segs)) * rad) for s in range(segs)]
        rows.append((row, v_acc))
    for i in range(len(rows) - 1):
        (r0, v0), (r1, v1) = rows[i], rows[i + 1]
        for s in range(segs):
            sn = (s + 1) % segs
            f = bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
            f.material_index = mat_idx
            for lp, uv in zip(f.loops, ((s / segs, v0), ((s + 1) / segs, v0), ((s + 1) / segs, v1), (s / segs, v1))):
                lp[uv_layer].uv = uv
    if cap_end:
        bm.faces.new(rows[-1][0]).material_index = mat_idx


def add_curved_leaf(bm, origin, rot_deg, size, bend, mat_idx=0):
    """Subdivided arched, cupped, and naturally ruffled botanical leaf blade with exact (0..1, 0..1) UVs."""
    # size=(width, length), bend=(arch_drop, cup_depth, ripple_amp)
    uv_layer = bm.loops.layers.uv.verify()
    xform = Matrix.Translation(Vector(origin)) @ Euler(tuple(math.radians(a) for a in rot_deg), "XYZ").to_matrix().to_4x4()
    nu, nv = 6, 8
    grid = []
    for iv in range(nv + 1):
        v = iv / nv
        row = []
        for iu in range(nu + 1):
            u = iu / nu
            sx = (u - 0.5) * size[0]
            sy = v * size[1]
            # Arch gracefully forward-and-down, cup transversely across midrib, subtle natural wave
            sz = math.sin(v * math.pi * 0.85) * bend[0] - (v * v) * bend[0] * 0.85
            sz += ((u - 0.5) * 2.0) ** 2 * bend[1] * math.sin(v * math.pi)
            sz += math.sin(v * math.pi * 4.5 + u * 5.0) * bend[2] * abs(u - 0.5) * 2.0
            row.append(bm.verts.new(xform @ Vector((sx, sy, sz))))
        grid.append(row)
    for iv in range(nv):
        for iu in range(nu):
            f = bm.faces.new((grid[iv][iu], grid[iv][iu + 1], grid[iv + 1][iu + 1], grid[iv + 1][iu]))
            f.material_index = mat_idx
            u0, u1, v0, v1 = iu / nu, (iu + 1) / nu, iv / nv, (iv + 1) / nv
            for lp, uv in zip(f.loops, ((u0, v0), (u1, v0), (u1, v1), (u0, v1))):
                lp[uv_layer].uv = uv


def add_ribbed_fruit(bm, center, radii, ribs=(0, 0.0), mat_idx=0, segs_u=24, segs_v=16):
    """Organic slightly ribbed/oblate fruit (tomato, squash, carrot tip) with clean spherical UVs."""
    uv_layer = bm.loops.layers.uv.verify()
    cx, cy, cz = center
    rx, ry, rz = radii
    rows = []
    for iv in range(segs_v + 1):
        v = iv / segs_v
        phi = 0.04 + 0.92 * v
        ang_p = phi * math.pi
        row = []
        for iu in range(segs_u):
            u = iu / segs_u
            th = u * 2.0 * math.pi
            rib = 1.0 + ribs[1] * math.cos(th * ribs[0]) * math.sin(ang_p) if ribs[0] > 0 else 1.0
            r_xy = math.sin(ang_p) * rib
            # Slight dimple at top & bottom poles like real tomato/squash
            dip = 1.0 - 0.12 * (math.cos(ang_p) ** 6)
            p = Vector((cx + math.cos(th) * rx * r_xy, cy + math.sin(th) * ry * r_xy, cz + math.cos(ang_p) * rz * dip))
            row.append(bm.verts.new(p))
        rows.append((row, v))
    for iv in range(segs_v):
        (r0, v0), (r1, v1) = rows[iv], rows[iv + 1]
        for iu in range(segs_u):
            inxt = (iu + 1) % segs_u
            f = bm.faces.new((r0[iu], r0[inxt], r1[inxt], r1[iu]))
            f.material_index = mat_idx
            u0, u1 = iu / segs_u, (iu + 1) / segs_u
            for lp, uv in zip(f.loops, ((u0, 1 - v0), (u1, 1 - v0), (u1, 1 - v1), (u0, 1 - v1))):
                lp[uv_layer].uv = uv
    bm.faces.new(list(reversed(rows[0][0]))).material_index = mat_idx
    bm.faces.new(rows[-1][0]).material_index = mat_idx


def add_tendril(bm, origin, axis_dir, turns=3.5, radius=0.14, length=1.1, mat_idx=0):
    """3D spiraling botanical squash tendril."""
    d = Vector(axis_dir).normalized()
    ref = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))
    u = ref.cross(d).normalized()
    v = d.cross(u).normalized()
    o = Vector(origin)
    pts, rads = [], []
    steps = int(turns * 12)
    for k in range(steps + 1):
        t = k / steps
        ang = t * turns * 2.0 * math.pi
        rr = radius * (0.35 + 0.65 * math.sin(t * math.pi))
        pts.append(o + d * (t * length) + (u * math.cos(ang) + v * math.sin(ang)) * rr)
        rads.append(0.022 * (1.0 - 0.65 * t))
    add_stem(bm, pts, rads, segs=6, mat_idx=mat_idx)


def bake_ao_and_export(bm, obj, filename, height_ao=True):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    col_layer = bm.loops.layers.color.verify()
    zs = [v.co.z for v in bm.verts]
    z_lo, z_span = min(zs), max(max(zs) - min(zs), 0.1)
    for f in bm.faces:
        f.smooth = True
        for lp in f.loops:
            ao = 0.58 + 0.42 * min(1.0, max(0.0, (lp.vert.co.z - z_lo) / (z_span * 0.45))) if height_ao else 0.92
            lp[col_layer] = (ao, ao, ao, 1.0)
    ngons = [f for f in bm.faces if len(f.verts) > 4]
    if ngons:
        bmesh.ops.triangulate(bm, faces=ngons)
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()
    os.makedirs(EXPORT_DIR, exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.export_scene.fbx(
        filepath=os.path.join(EXPORT_DIR, filename), use_selection=True, object_types={"MESH"},
        mesh_smooth_type="FACE", path_mode="STRIP", use_tspace=True,
    )
    print(f"Exported {filename} ({len(obj.data.polygons)} tris/quads)")
