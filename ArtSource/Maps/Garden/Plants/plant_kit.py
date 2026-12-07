"""Mesh-building helpers for the Garden plant kit (Blender 5.2, background mode).

Units are game metres (real millimetres x 0.3), Z up, origin at soil level.
Material names match the Unity materials the map builder remaps them to.
"""
import math
import os
import bpy
import numpy as np
from mathutils import Matrix, Vector

TEXTURES = ""          # set by the runner; preview materials read <TEXTURES>/<Name>_Albedo.png


class Mesh:
    """Accumulates vertices, faces with per-corner UVs and material slots for one object."""

    def __init__(self, name):
        self.name, self.verts, self.faces, self.uvs, self.mats, self.slots = name, [], [], [], [], []
        self.xf = None          # optional 4x4 matrix applied to every new vertex

    def vert(self, p):
        if self.xf is not None:
            p = self.xf @ Vector(p)
        self.verts.append((p[0], p[1], p[2]))
        return len(self.verts) - 1

    def face(self, idx, uv, material):
        if material not in self.slots:
            self.slots.append(material)
        self.faces.append(idx)
        self.uvs.extend(uv)
        self.mats.append(self.slots.index(material))

    def build(self, smooth=True):
        me = bpy.data.meshes.new(self.name)
        me.from_pydata(self.verts, [], self.faces)
        me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.asarray(self.uvs, np.float32).ravel())
        for name in self.slots:
            me.materials.append(material(name))
        me.polygons.foreach_set("material_index", self.mats)
        me.polygons.foreach_set("use_smooth", [smooth] * len(self.faces))
        me.update()
        obj = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(obj)
        return obj


def material(name):
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    path = os.path.join(TEXTURES, name + "_Albedo.png")
    if os.path.exists(path):
        node = mat.node_tree.nodes.new("ShaderNodeTexImage")
        node.image = bpy.data.images.load(path, check_existing=True)
        bsdf = mat.node_tree.nodes["Principled BSDF"]
        mat.node_tree.links.new(node.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = 0.6
    return mat


def perpendicular(t):
    ref = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
    return t.cross(ref).normalized()


def frames(points):
    """Tangent, normal, binormal per point with a smoothly transported normal."""
    n = len(points)
    tangents = [(points[min(i + 1, n - 1)] - points[max(i - 1, 0)]).normalized() for i in range(n)]
    normal = perpendicular(tangents[0])
    out = []
    for t in tangents:
        normal = (normal - t * normal.dot(t)).normalized()
        out.append((t, normal, t.cross(normal)))
    return out


def ring(mesh, centre, frame, radius, sides):
    _, n, b = frame
    return [mesh.vert(centre + (n * math.cos(a) + b * math.sin(a)) * radius)
            for a in (2 * math.pi * j / sides for j in range(sides + 1))]


def tube(mesh, points, radii, sides, material_name, u_span=(0.0, 1.0), v_scale=0.05):
    """Tube along a polyline; u wraps u_span once around, v grows with length * v_scale."""
    points = [Vector(p) for p in points]
    rings, v, prev = [], 0.0, points[0]
    for p, r, f in zip(points, radii, frames(points)):
        v += (p - prev).length * v_scale
        prev = p
        rings.append((ring(mesh, p, f, r, sides), v))
    du = (u_span[1] - u_span[0]) / sides
    for (r0, v0), (r1, v1) in zip(rings, rings[1:]):
        for j in range(sides):
            u0, u1 = u_span[0] + j * du, u_span[0] + (j + 1) * du
            mesh.face([r0[j], r0[j + 1], r1[j + 1], r1[j]], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], material_name)


def quads(mesh, ids, uvs, material_name, flip):
    for i in range(len(ids) - 1):
        for j in range(len(ids[0]) - 1):
            idx = [ids[i][j], ids[i][j + 1], ids[i + 1][j + 1], ids[i + 1][j]]
            uv = [uvs[i][j], uvs[i][j + 1], uvs[i + 1][j + 1], uvs[i + 1][j]]
            mesh.face(idx[::-1] if flip else idx, uv[::-1] if flip else uv, material_name)


def sheet(mesh, grid, uvs, material_name):
    """Two-sided surface; grid rows run along, columns left to right seen from the top side."""
    for flip in (False, True):
        ids = [[mesh.vert(p) for p in row] for row in grid]
        quads(mesh, ids, uvs, material_name, flip)


def spike(mesh, base, direction, length, radius, material_name, uv):
    """Three-sided bristle."""
    t = direction.normalized()
    n = perpendicular(t)
    b = t.cross(n)
    ids = [mesh.vert(base + (n * math.cos(a) + b * math.sin(a)) * radius) for a in (0.0, 2.094, 4.189)]
    tip = mesh.vert(base + t * length)
    for j in range(3):
        mesh.face([ids[j], ids[(j + 1) % 3], tip], [uv, uv, uv], material_name)


def bezier(p0, p1, p2, p3, count):
    out = []
    for i in range(count):
        t = i / (count - 1)
        s = 1 - t
        out.append(p0 * s ** 3 + p1 * 3 * s * s * t + p2 * 3 * s * t * t + p3 * t ** 3)
    return out


def spline(points, step):
    """Catmull-Rom through points, resampled roughly every `step` metres."""
    pts = [points[0]] + list(points) + [points[-1]]
    out = []
    for i in range(1, len(pts) - 2):
        a, b, c, d = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        count = max(2, int((c - b).length / step))
        for k in range(count):
            t = k / count
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    out.append(points[-1])
    return out


def lathe(mesh, profile, sides, material_name, uv_of, shape=lambda a, z, r: r):
    """Surface of revolution around Z. profile: (z, r) bottom to top; uv_of(j, z) -> (u, v);
    shape(angle, z, r) -> radius lets callers make the section irregular."""
    rows = []
    for z, r in profile:
        angles = [2 * math.pi * (j % sides) / sides for j in range(sides + 1)]
        rows.append([mesh.vert(Vector((shape(a, z, r) * math.cos(a), shape(a, z, r) * math.sin(a), z))) for a in angles])
    uvs = [[uv_of(j, z) for j in range(sides + 1)] for z, _ in profile]
    quads(mesh, rows, uvs, material_name, False)


def along(points, t):
    """Point and tangent at fraction t of a polyline."""
    i = min(int(t * (len(points) - 1)), len(points) - 2)
    f = t * (len(points) - 1) - i
    p = points[i].lerp(points[i + 1], f)
    return p, (points[i + 1] - points[i]).normalized()


def export(objects, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    visual = [o for o in objects if not o.name.endswith("_Collider")]
    turn = Matrix.Rotation(-math.pi / 2, 4, "Z")
    bpy.ops.object.select_all(action="DESELECT")
    copies = []
    for obj in visual:
        copy = obj.copy()
        copy.data = obj.data.copy()
        copy.data.transform(turn)
        bpy.context.scene.collection.objects.link(copy)
        copy.select_set(True)
        copies.append(copy)
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={"MESH"},
                             mesh_smooth_type="FACE", bake_space_transform=False, add_leaf_bones=False,
                             path_mode="STRIP", use_tspace=True)
    for copy in copies:
        bpy.data.objects.remove(copy, do_unlink=True)
