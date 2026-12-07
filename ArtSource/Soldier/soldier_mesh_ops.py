"""BMesh lofting, voxel-remesh organic cloth sculpting, cavity-AO baking, chamfered gear, UVs & skinning."""
import math
import bpy
import bmesh
from mathutils import Euler, Matrix, Vector


def ensure_mat(name):
    return bpy.data.materials.get(name) or bpy.data.materials.new(name)


def make_mesh_obj(name, arm, mat_names):
    old = bpy.data.objects.get(name)
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    me = bpy.data.meshes.new(name)
    for m in ((mat_names,) if isinstance(mat_names, str) else mat_names):
        me.materials.append(ensure_mat(m))
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    obj.parent = arm
    return obj


def bind_armature(obj, arm):
    mod = obj.modifiers.get("Armature") or obj.modifiers.new("Armature", "ARMATURE")
    mod.object = arm


def ring_frame(center, prev_c, next_c):
    tang = next_c - prev_c
    tang = tang.normalized() if tang.length > 1e-6 else Vector((0, 0, 1))
    ref = Vector((0, -1, 0)) if abs(tang.y) < 0.92 else Vector((1, 0, 0))
    ax_x = ref.cross(tang).normalized()
    return ax_x, tang.cross(ax_x).normalized()


def make_ring_verts(bm, spec, prev_c, next_c, segs):
    c, rx, ry = Vector(spec[0]), spec[1], spec[2]
    ax_x, ax_y = ring_frame(c, Vector(prev_c), Vector(next_c))
    return [bm.verts.new(c + ax_x * (math.cos(2 * math.pi * s / segs) * rx) + ax_y * (math.sin(2 * math.pi * s / segs) * ry))
            for s in range(segs)]


def add_loft(bm, rings, uv_scale=4.0, caps=(False, False), segs=24, mat_idx=0):
    uv_layer = bm.loops.layers.uv.verify()
    rows, v_acc = [], 0.0
    for i, spec in enumerate(rings):
        if i > 0:
            v_acc += (Vector(spec[0]) - Vector(rings[i - 1][0])).length * uv_scale
        row = make_ring_verts(bm, spec, rings[max(0, i - 1)][0], rings[min(len(rings) - 1, i + 1)][0], segs)
        rows.append((row, v_acc, (spec[1] + spec[2]) * math.pi * uv_scale))
    for i in range(len(rows) - 1):
        (r0, v0, u0), (r1, v1, u1) = rows[i], rows[i + 1]
        for s in range(segs):
            sn = (s + 1) % segs
            f = bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
            f.material_index = mat_idx
            for lp, uv in zip(f.loops, (((s / segs) * u0, v0), (((s + 1) / segs) * u0, v0), (((s + 1) / segs) * u1, v1), ((s / segs) * u1, v1))):
                lp[uv_layer].uv = uv
    if caps[0]: bm.faces.new(list(reversed(rows[0][0]))).material_index = mat_idx
    if caps[1]: bm.faces.new(rows[-1][0]).material_index = mat_idx


def add_sphere(bm, center, radii, mat_idx=0):
    mat = Matrix.Translation(Vector(center)) @ Matrix.Diagonal((radii[0], radii[1], radii[2], 1.0))
    res = bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=1.0, matrix=mat)
    for f in {fc for v in res["verts"] for fc in v.link_faces}:
        f.material_index = mat_idx


def add_chamfer_box(bm, center, size, bevel=0.005, rot=(0.0, 0.0, 0.0), mat_idx=0):
    mat = Matrix.Translation(Vector(center)) @ Euler(tuple(math.radians(a) for a in rot), "XYZ").to_matrix().to_4x4()
    res = bmesh.ops.create_cube(bm, size=1.0, matrix=mat @ Matrix.Diagonal((size[0], size[1], size[2], 1.0)))
    verts = res["verts"]
    for f in {fc for v in verts for fc in v.link_faces}:
        f.material_index = mat_idx
    if bevel > 0.0:
        bmesh.ops.bevel(bm, geom=list({e for v in verts for e in v.link_edges}), offset=bevel, segments=2, affect="EDGES", clamp_overlap=True)


def remesh_organic(obj, voxel=0.008, smooth_iters=10, decimate=0.65):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    rm = obj.modifiers.new("Remesh", "REMESH")
    rm.mode, rm.voxel_size, rm.use_smooth_shade = "VOXEL", voxel, True
    bpy.ops.object.modifier_apply(modifier=rm.name)
    sm = obj.modifiers.new("Smooth", "SMOOTH")
    sm.factor, sm.iterations = 0.55, smooth_iters
    bpy.ops.object.modifier_apply(modifier=sm.name)
    if decimate < 0.99:
        dc = obj.modifiers.new("Decimate", "DECIMATE")
        dc.ratio = decimate
        bpy.ops.object.modifier_apply(modifier=dc.name)


def sculpt_cloth_folds(bm, amp=0.0038, joints=()):
    """Sculpt directional realistic military uniform cloth folds & knee/elbow/waist compression creases."""
    bm.normal_update()
    for v in bm.verts:
        p = v.co
        boost = 1.0 + sum(1.15 * math.exp(-((p.z - jz) / 0.068) ** 2) for jz in joints)
        w1 = math.sin(p.z * 42.0 + math.sin(p.x * 18.0 + p.y * 14.0) * 2.4)
        w2 = math.sin((p.x - p.y) * 28.0 + p.z * 22.0) * 0.60
        w3 = math.cos(p.z * 80.0 - p.x * 26.0) * 0.25
        v.co += v.normal * (amp * boost * (w1 * 0.55 + w2 + w3) * 0.62)


def bake_cavity_ao(bm, strength=10.0, floor=0.62):
    """Bake discrete Laplacian cavity / crevice Ambient Occlusion into vertex color 'Col'."""
    bm.normal_update()
    col_layer = bm.loops.layers.color.verify()
    ao_per_vert = {}
    for v in bm.verts:
        nbs = [e.other_vert(v).co for e in v.link_edges]
        if not nbs:
            ao_per_vert[v.index] = 1.0
            continue
        avg = sum(nbs, Vector()) / len(nbs)
        concavity = max(0.0, (avg - v.co).dot(v.normal))
        ao_per_vert[v.index] = max(floor, min(1.0, 1.0 - concavity * strength))
    for f in bm.faces:
        for lp in f.loops:
            c = ao_per_vert[lp.vert.index]
            lp[col_layer] = (c, c, c, 1.0)


def box_project_uvs(bm, scale=4.5, overwrite=False):
    uv_layer = bm.loops.layers.uv.verify()
    bm.normal_update()
    for f in bm.faces:
        if not overwrite and any(lp[uv_layer].uv.length_squared > 1e-8 for lp in f.loops):
            continue
        ax, ay, az = abs(f.normal.x), abs(f.normal.y), abs(f.normal.z)
        for lp in f.loops:
            co = lp.vert.co
            lp[uv_layer].uv = (co.x * scale, co.y * scale) if az >= max(ax, ay) else ((co.y * scale, co.z * scale) if ax >= ay else (co.x * scale, co.z * scale))


def finish_bmesh(bm, obj, sharp_deg=44.0, uv_scale=4.5, overwrite_uv=False):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    box_project_uvs(bm, uv_scale, overwrite=overwrite_uv)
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


def seg_dist(p, a, b):
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-8)))
    return (p - (a + ab * t)).length


def skin_rigid(obj, arm, bone_name):
    bind_armature(obj, arm)
    vg = obj.vertex_groups.get(bone_name) or obj.vertex_groups.new(name=bone_name)
    vg.add(list(range(len(obj.data.vertices))), 1.0, "REPLACE")


def smooth_weights(weights, adj, passes):
    for _ in range(passes):
        nxt = []
        for i, wd in enumerate(weights):
            acc = {k: v * 0.6 for k, v in wd.items()}
            k_nb = 0.4 / max(len(adj[i]), 1)
            for j in adj[i]:
                for bn, w in weights[j].items():
                    acc[bn] = acc.get(bn, 0.0) + w * k_nb
            tot = sum(acc.values()) or 1.0
            nxt.append({bn: w / tot for bn, w in sorted(acc.items(), key=lambda x: x[1], reverse=True)[:4]})
        weights = nxt
    return weights


def skin_by_bones(obj, arm, bone_names, sharpness=18.0, smooth_passes=4):
    bind_armature(obj, arm)
    segs = [(n, arm.data.bones[n].head_local.copy(), arm.data.bones[n].tail_local.copy()) for n in bone_names]
    vgs = {n: (obj.vertex_groups.get(n) or obj.vertex_groups.new(name=n)) for n in bone_names}
    verts = obj.data.vertices
    weights = []
    for v in verts:
        raw = sorted(((n, math.exp(-sharpness * seg_dist(v.co, a, b))) for n, a, b in segs), key=lambda x: x[1], reverse=True)[:3]
        tot = sum(w for _, w in raw) or 1.0
        weights.append({n: w / tot for n, w in raw if w / tot > 0.01})
    adj = [set() for _ in verts]
    for e in obj.data.edges:
        adj[e.vertices[0]].add(e.vertices[1])
        adj[e.vertices[1]].add(e.vertices[0])
    for i, wd in enumerate(smooth_weights(weights, adj, smooth_passes)):
        for bn, w in wd.items():
            vgs[bn].add([i], w, "REPLACE")
