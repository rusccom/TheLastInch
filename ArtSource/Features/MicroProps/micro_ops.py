"""Shared Blender 5.2 BMesh sculptural geometry builders, UV/AO baking, and FBX export for ant-scale MicroProps."""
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


def frame_at(tangent):
    t = tangent.normalized()
    ref = Vector((0, 1, 0)) if abs(t.y) < 0.9 else Vector((1, 0, 0))
    ax = ref.cross(t).normalized()
    return ax, t.cross(ax).normalized()


def add_tube(bm, pts, radii, segs=12, mat_idx=0, uv_v=1.0, disp_fn=None, cap=(False, True)):
    uv = bm.loops.layers.uv.verify()
    rows, vacc = [], 0.0
    for i, (pt, rad) in enumerate(zip(pts, radii)):
        c = Vector(pt)
        if i > 0:
            vacc += (c - Vector(pts[i - 1])).length * uv_v
        tang = Vector(pts[min(len(pts) - 1, i + 1)]) - Vector(pts[max(0, i - 1)])
        ax, ay = frame_at(tang)
        t_frac = i / max(len(pts) - 1, 1)
        row = []
        for s in range(segs):
            ang = 2.0 * math.pi * s / segs
            r = rad * (1.0 + disp_fn(ang, t_frac) if disp_fn else 1.0)
            row.append(bm.verts.new(c + (ax * math.cos(ang) + ay * math.sin(ang)) * r))
        rows.append((row, vacc))
    stitch_rings(bm, rows, mat_idx, uv, cap)
    return rows


def stitch_rings(bm, rows, mat_idx, uv, cap=(False, False)):
    segs = len(rows[0][0])
    for i in range(len(rows) - 1):
        (r0, v0), (r1, v1) = rows[i], rows[i + 1]
        for s in range(segs):
            sn = (s + 1) % segs
            f = bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
            f.material_index = mat_idx
            for lp, p in zip(f.loops, ((s / segs, v0), ((s + 1) / segs, v0), ((s + 1) / segs, v1), (s / segs, v1))):
                lp[uv].uv = p
    if cap[0]:
        bm.faces.new(list(reversed(rows[0][0]))).material_index = mat_idx
    if cap[1]:
        bm.faces.new(rows[-1][0]).material_index = mat_idx


def add_lathe(bm, profile, segs=36, mat_idx=0, xform=None, planar_uv=False, disp_fn=None):
    """profile: list of (radius, z, v_coord)."""
    uv = bm.loops.layers.uv.verify()
    xf = xform or Matrix.Identity(4)
    max_r = max((r for r, _, _ in profile), default=1.0) or 1.0
    rows = []
    for r, z, vc in profile:
        row = []
        for s in range(segs):
            ang = 2.0 * math.pi * s / segs
            dr = disp_fn(ang, vc, r, z) if disp_fn else (0.0, 0.0)
            rr = max(r + dr[0], 0.002)
            p = Vector((math.cos(ang) * rr, math.sin(ang) * rr, z + dr[1]))
            row.append(bm.verts.new(xf @ p))
        rows.append((row, vc, r))
    for i in range(len(rows) - 1):
        (r0, v0, rad0), (r1, v1, rad1) = rows[i], rows[i + 1]
        for s in range(segs):
            sn = (s + 1) % segs
            f = bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
            f.material_index = mat_idx
            a0, a1 = 2.0 * math.pi * s / segs, 2.0 * math.pi * (s + 1) / segs
            if planar_uv:
                uvs = (
                    (0.5 + 0.48 * (rad0 / max_r) * math.cos(a0), 0.5 + 0.48 * (rad0 / max_r) * math.sin(a0)),
                    (0.5 + 0.48 * (rad0 / max_r) * math.cos(a1), 0.5 + 0.48 * (rad0 / max_r) * math.sin(a1)),
                    (0.5 + 0.48 * (rad1 / max_r) * math.cos(a1), 0.5 + 0.48 * (rad1 / max_r) * math.sin(a1)),
                    (0.5 + 0.48 * (rad1 / max_r) * math.cos(a0), 0.5 + 0.48 * (rad1 / max_r) * math.sin(a0)),
                )
            else:
                uvs = ((s / segs, v0), ((s + 1) / segs, v0), ((s + 1) / segs, v1), (s / segs, v1))
            for lp, p in zip(f.loops, uvs):
                lp[uv].uv = p
    return rows


def add_scale_bump(bm, center, normal, tangent, size, mat_idx):
    """Sculpted 3D overlapping diamond scale for acorn cupule."""
    uv = bm.loops.layers.uv.verify()
    n, t = normal.normalized(), tangent.normalized()
    b = n.cross(t).normalized()
    w, l, h = size
    v0 = bm.verts.new(center - t * (l * 0.55))
    v1 = bm.verts.new(center + b * (w * 0.5) + n * (h * 0.25))
    v2 = bm.verts.new(center + t * (l * 0.55) + n * (h * 0.15))
    v3 = bm.verts.new(center - b * (w * 0.5) + n * (h * 0.25))
    vc = bm.verts.new(center + t * (l * 0.12) + n * h)
    for tri in ((v0, v1, vc), (v1, v2, vc), (v2, v3, vc), (v3, v0, vc)):
        f = bm.faces.new(tri)
        f.material_index = mat_idx
        for lp, p in zip(f.loops, ((0.2, 0.2), (0.8, 0.2), (0.5, 0.85))):
            lp[uv].uv = p


def bake_ao_export(bm, obj, filename, ao_height=True):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    col = bm.loops.layers.color.verify()
    zs = [v.co.z for v in bm.verts]
    zlo, zsp = min(zs), max(max(zs) - min(zs), 0.15)
    for f in bm.faces:
        f.smooth = True
        for lp in f.loops:
            ao = 0.52 + 0.48 * min(1.0, max(0.0, (lp.vert.co.z - zlo) / (zsp * 0.42))) if ao_height else 0.90
            lp[col] = (ao, ao, ao, 1.0)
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
    print(f"Exported {filename} ({len(obj.data.polygons)} polys)")
