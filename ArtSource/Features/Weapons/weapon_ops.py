"""Hard-surface Blender 5.2 BMesh builders, Picatinny rails, cavity-AO baking, and FBX export for Weapons."""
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
        me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def xform(center, rot_deg=(0.0, 0.0, 0.0)):
    return Matrix.Translation(Vector(center)) @ Euler(tuple(math.radians(a) for a in rot_deg), "XYZ").to_matrix().to_4x4()


def add_box(bm, center, size, rot=(0.0, 0.0, 0.0), mat_idx=0, bevel=0.0025):
    xf = xform(center, rot) @ Matrix.Diagonal((size[0], size[1], size[2], 1.0))
    verts = bmesh.ops.create_cube(bm, size=1.0, matrix=xf)["verts"]
    for f in {fc for v in verts for fc in v.link_faces}:
        f.material_index = mat_idx
    if bevel > 0.0:
        edges = list({e for v in verts for e in v.link_edges})
        bmesh.ops.bevel(bm, geom=edges, offset=bevel, segments=2, affect="EDGES", clamp_overlap=True)


def add_profile_prism(bm, xz_pts, width_y, mat_idx=0, bevel=0.003):
    """Extrude a 2D closed polygon in XZ plane along Y (-hy..+hy) with beveled edges (ideal for sculpted stocks/grips)."""
    hy = width_y * 0.5
    front = [bm.verts.new((x, -hy, z)) for x, z in xz_pts]
    back = [bm.verts.new((x, hy, z)) for x, z in xz_pts]
    faces = [bm.faces.new(front), bm.faces.new(list(reversed(back)))]
    n = len(xz_pts)
    for i in range(n):
        j = (i + 1) % n
        faces.append(bm.faces.new((front[i], back[i], back[j], front[j])))
    for f in faces:
        f.material_index = mat_idx
    if bevel > 0.0:
        edges = list({e for f in faces for e in f.edges})
        bmesh.ops.bevel(bm, geom=edges, offset=bevel, segments=2, affect="EDGES", clamp_overlap=True)


def add_cyl(bm, p0, p1, r0, r1=None, segs=20, mat_idx=0, cap=True):
    a, b = Vector(p0), Vector(p1)
    vec = b - a
    length = vec.length
    if length < 1e-6:
        return
    quat = Vector((0.0, 0.0, 1.0)).rotation_difference(vec.normalized())
    xf = Matrix.Translation((a + b) * 0.5) @ quat.to_matrix().to_4x4()
    res = bmesh.ops.create_cone(
        bm, cap_ends=cap, cap_tris=False, segments=segs,
        radius1=r0, radius2=r0 if r1 is None else r1, depth=length, matrix=xf,
    )
    for f in {fc for v in res["verts"] for fc in v.link_faces}:
        f.material_index = mat_idx


def add_hollow_barrel(bm, p0, p1, r_out, r_in, segs=24, mat_idx=0):
    """True chamfered hollow weapon muzzle/barrel with visible inner bore wall."""
    a, b = Vector(p0), Vector(p1)
    axis = (b - a).normalized()
    ref = Vector((0, 1, 0)) if abs(axis.y) < 0.9 else Vector((1, 0, 0))
    ax = ref.cross(axis).normalized()
    ay = axis.cross(ax).normalized()
    rings = []
    for pos, rad in ((a, r_out), (b, r_out), (b, r_in), (b - axis * min((b - a).length * 0.35, 0.06), r_in)):
        rings.append([bm.verts.new(pos + (ax * math.cos(2 * math.pi * i / segs) + ay * math.sin(2 * math.pi * i / segs)) * rad) for i in range(segs)])
    for rA, rB in zip(rings, rings[1:]):
        for i in range(segs):
            inext = (i + 1) % segs
            bm.faces.new((rA[i], rA[inext], rB[inext], rB[i])).material_index = mat_idx
    bm.faces.new(list(reversed(rings[0]))).material_index = mat_idx
    bm.faces.new(rings[-1]).material_index = mat_idx


def add_ring(bm, center, normal, major_r, minor_r, segs_u=20, segs_v=10, mat_idx=0):
    """Torus pull-ring or sling loop oriented perpendicular to normal."""
    n = Vector(normal).normalized()
    ref = Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))
    ax = ref.cross(n).normalized()
    ay = n.cross(ax).normalized()
    c = Vector(center)
    grid = []
    for i in range(segs_u):
        a = 2.0 * math.pi * i / segs_u
        rad_dir = ax * math.cos(a) + ay * math.sin(a)
        rc = c + rad_dir * major_r
        grid.append([bm.verts.new(rc + (rad_dir * math.cos(2 * math.pi * j / segs_v) + n * math.sin(2 * math.pi * j / segs_v)) * minor_r) for j in range(segs_v)])
    for i in range(segs_u):
        inext = (i + 1) % segs_u
        for j in range(segs_v):
            jnext = (j + 1) % segs_v
            bm.faces.new((grid[i][j], grid[inext][j], grid[inext][jnext], grid[i][jnext])).material_index = mat_idx


def add_tube(bm, pts, radii, segs=12, mat_idx=0, cap=(True, True)):
    rows = []
    for i, (pt, rad) in enumerate(zip(pts, radii)):
        c = Vector(pt)
        tang = (Vector(pts[min(len(pts) - 1, i + 1)]) - Vector(pts[max(0, i - 1)])).normalized()
        ref = Vector((0, 1, 0)) if abs(tang.y) < 0.9 else Vector((1, 0, 0))
        ax = ref.cross(tang).normalized()
        ay = tang.cross(ax).normalized()
        rows.append([bm.verts.new(c + (ax * math.cos(2 * math.pi * s / segs) + ay * math.sin(2 * math.pi * s / segs)) * rad) for s in range(segs)])
    for r0, r1 in zip(rows, rows[1:]):
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((r0[s], r0[sn], r1[sn], r1[s])).material_index = mat_idx
    if cap[0]:
        bm.faces.new(list(reversed(rows[0]))).material_index = mat_idx
    if cap[1]:
        bm.faces.new(rows[-1]).material_index = mat_idx


def add_curved_mag(bm, pts, width_x, thick_y, mat_idx=0):
    """Curved rectangular rifle magazine following centerline pts in XZ plane."""
    rings = []
    hx, hy = width_x * 0.5, thick_y * 0.5
    for i, pt in enumerate(pts):
        c = Vector(pt)
        tang = (Vector(pts[min(len(pts) - 1, i + 1)]) - Vector(pts[max(0, i - 1)])).normalized()
        fwd = Vector((tang.z, 0.0, -tang.x)).normalized()
        rings.append([
            bm.verts.new(c + fwd * hx + Vector((0, -hy, 0))),
            bm.verts.new(c + fwd * hx + Vector((0, hy, 0))),
            bm.verts.new(c - fwd * hx + Vector((0, hy, 0))),
            bm.verts.new(c - fwd * hx + Vector((0, -hy, 0))),
        ])
    for r0, r1 in zip(rings, rings[1:]):
        for s in range(4):
            sn = (s + 1) % 4
            bm.faces.new((r0[s], r0[sn], r1[sn], r1[s])).material_index = mat_idx
    bm.faces.new(list(reversed(rings[0]))).material_index = mat_idx
    bm.faces.new(rings[-1]).material_index = mat_idx


def add_picatinny(bm, x0, x1, z_top, width=0.021, mat_idx=0):
    """Milled Picatinny rail spine with individual crisp rail teeth."""
    length = x1 - x0
    add_box(bm, ((x0 + x1) * 0.5, 0.0, z_top - 0.004), (length, width * 0.72, 0.007), mat_idx=mat_idx, bevel=0.0008)
    step = 0.011
    n = max(1, int(length / step))
    for i in range(n):
        tx = x0 + (i + 0.5) * (length / n)
        add_box(bm, (tx, 0.0, z_top), (step * 0.56, width, 0.0045), mat_idx=mat_idx, bevel=0.0007)


def box_uv(bm, scale=4.5):
    uv = bm.loops.layers.uv.verify()
    bm.normal_update()
    for f in bm.faces:
        ax, ay, az = abs(f.normal.x), abs(f.normal.y), abs(f.normal.z)
        for lp in f.loops:
            p = lp.vert.co
            lp[uv].uv = (p.x * scale, p.y * scale) if az >= max(ax, ay) else ((p.y * scale, p.z * scale) if ax >= ay else (p.x * scale, p.z * scale))


def bake_cavity_ao(bm, strength=14.0, floor=0.58):
    bm.normal_update()
    col = bm.loops.layers.color.verify()
    ao = {}
    for v in bm.verts:
        nbs = [e.other_vert(v).co for e in v.link_edges]
        if not nbs:
            ao[v.index] = 1.0
            continue
        conc = max(0.0, (sum(nbs, Vector()) / len(nbs) - v.co).dot(v.normal))
        ao[v.index] = max(floor, min(1.0, 1.0 - conc * strength))
    for f in bm.faces:
        for lp in f.loops:
            c = ao[lp.vert.index]
            lp[col] = (c, c, c, 1.0)


def finish_export(bm, obj, filename, uv_scale=5.5, sharp_deg=42.0):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    box_uv(bm, uv_scale)
    bake_cavity_ao(bm)
    ngons = [f for f in bm.faces if len(f.verts) > 4]
    if ngons:
        bmesh.ops.triangulate(bm, faces=ngons)
    limit = math.radians(sharp_deg)
    for e in bm.edges:
        e.smooth = not (len(e.link_faces) == 2 and e.calc_face_angle(0.0) > limit)
    for f in bm.faces:
        f.smooth = True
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
