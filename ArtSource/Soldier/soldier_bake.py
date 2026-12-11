"""Import TacticalSoldier.glb, normalize to 1.825m, decimate to 55k tris, bake 4K PBR maps, save FieldScoutBase.blend."""
import math
import os
import bpy
import bmesh
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
GLB_PATH = os.path.join(HERE, "TacticalSoldier.glb")
SURFACES = os.path.join(HERE, "Surfaces")
BASE_BLEND = os.path.join(HERE, "FieldScoutBase.blend")
TARGET_H = 1.825
TARGET_TRIS = 55000
BAKE_HIGH = 4096
BAKE_MASK = 2048


def try_backend(prefs, backend):
    try:
        prefs.compute_device_type = backend
        prefs.get_devices()
        gpu = [d for d in prefs.devices if d.type == backend]
        if not gpu:
            return False
        for d in prefs.devices:
            d.use = (d.type == backend)
        return True
    except Exception:
        return False


def configure_optix(scene):
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for backend in ("OPTIX", "CUDA", "NONE"):
        if try_backend(prefs, backend):
            scene.cycles.device = "GPU"
            return
    scene.cycles.device = "CPU"


def import_and_normalize(glb_path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=glb_path)
    hp = next(o for o in bpy.data.objects if o.type == "MESH")
    hp.name = "SoldierHigh"
    bpy.context.view_layer.objects.active = hp
    hp.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    normalize_vertices(hp.data)
    return hp


def normalize_vertices(me):
    n = len(me.vertices)
    co = np.empty(n * 3, dtype=np.float32)
    me.vertices.foreach_get("co", co)
    pts = co.reshape(n, 3)
    cx = 0.5 * (pts[:, 0].min() + pts[:, 0].max())
    zmin, zmax = pts[:, 2].min(), pts[:, 2].max()
    scale = TARGET_H / float(zmax - zmin)
    pts[:, 0] = (pts[:, 0] - cx) * scale
    pts[:, 1] = pts[:, 1] * scale
    pts[:, 2] = (pts[:, 2] - zmin) * scale
    me.vertices.foreach_set("co", pts.ravel())
    me.update()


def build_lowpoly(hp):
    lp = hp.copy()
    lp.data = hp.data.copy()
    lp.name = "SoldierMesh"
    bpy.context.scene.collection.objects.link(lp)
    weld_mesh(lp.data)
    decimate_and_unwrap(lp)
    return lp


def weld_mesh(me):
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
    bm.to_mesh(me)
    bm.free()
    me.update()


def decimate_and_unwrap(lp):
    bpy.ops.object.select_all(action="DESELECT")
    lp.select_set(True)
    bpy.context.view_layer.objects.active = lp
    mod = lp.modifiers.new("Decimate", "DECIMATE")
    mod.decimate_type = "COLLAPSE"
    mod.ratio = TARGET_TRIS / max(1.0, float(len(lp.data.polygons)))
    mod.use_collapse_triangulate = True
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.ops.object.shade_smooth()
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(74.0), island_margin=0.0018, area_weight=0.5)
    bpy.ops.object.mode_set(mode="OBJECT")


def setup_hp_emit_albedo(hp):
    mat = hp.data.materials[0]
    nt = mat.node_tree
    tex = next(n for n in nt.nodes if n.type == "TEX_IMAGE")
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    emit = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(tex.outputs["Color"], emit.inputs["Color"])
    nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])


def setup_pos_material():
    mat = bpy.data.materials.new("PosBakeMat")
    nt = mat.node_tree
    nt.nodes.clear()
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    add = nt.nodes.new("ShaderNodeVectorMath")
    add.operation = "ADD"
    add.inputs[1].default_value = (0.6, 0.4, 0.0)
    div = nt.nodes.new("ShaderNodeVectorMath")
    div.operation = "DIVIDE"
    div.inputs[1].default_value = (1.2, 0.8, 1.9)
    emit = nt.nodes.new("ShaderNodeEmission")
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(geo.outputs["Position"], add.inputs[0])
    nt.links.new(add.outputs["Vector"], div.inputs[0])
    nt.links.new(div.outputs["Vector"], emit.inputs["Color"])
    nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
    return mat


def make_bake_target(lp):
    mat = bpy.data.materials.new("SoldierBakeTarget")
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    img_node = nt.nodes.new("ShaderNodeTexImage")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    lp.data.materials.clear()
    lp.data.materials.append(mat)
    return nt, img_node


def run_bake(hp, lp, node_pair, spec):
    """spec = (name, bake_type, size, samples, colorspace, margin)."""
    name, btype, size, samples, cspace, margin = spec
    nt, img_node = node_pair
    img = bpy.data.images.new(name, width=size, height=size, alpha=False, float_buffer=(name == "Soldier_Pos"))
    img.colorspace_settings.name = cspace
    img_node.image = img
    nt.nodes.active = img_node
    bpy.context.scene.cycles.samples = samples
    bpy.ops.object.select_all(action="DESELECT")
    hp.select_set(True)
    lp.select_set(True)
    bpy.context.view_layer.objects.active = lp
    bpy.ops.object.bake(
        type=btype, use_selected_to_active=True, cage_extrusion=0.004,
        max_ray_distance=0.015, margin=margin, margin_type="EXTEND",
        normal_space="TANGENT", use_clear=True,
    )
    return img


def save_image(img, path):
    img.filepath_raw = path
    img.file_format = "PNG"
    img.save()


def read_rgba(img):
    w, h = img.size[0], img.size[1]
    buf = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(buf)
    return buf.reshape(h, w, 4)


def smoothstep(lo, hi, val):
    t = np.clip((val - lo) / max(hi - lo, 1e-6), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def classify_skin(rgb, x, y, z):
    r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    warm = smoothstep(0.035, 0.085, r - b) * smoothstep(0.012, 0.045, r - g)
    bright = smoothstep(0.11, 0.22, r) * smoothstep(0.025, 0.075, g)
    not_olive = smoothstep(0.005, 0.045, (r - g) - 0.35 * (g - b))
    head = smoothstep(1.40, 1.46, z) * (1.0 - smoothstep(1.66, 1.72, z)) * (1.0 - smoothstep(0.09, 0.13, np.abs(x))) * (1.0 - smoothstep(-0.01, 0.04, y))
    arms = smoothstep(0.97, 1.02, z) * (1.0 - smoothstep(1.18, 1.24, z)) * smoothstep(0.28, 0.34, np.abs(x))
    return np.clip(warm * bright * not_olive * np.maximum(head, arms), 0.0, 1.0)


def build_orm_arrays(col_2k, ao_2k, pos_2k):
    x = pos_2k[:, :, 0] * 1.2 - 0.6
    y = pos_2k[:, :, 1] * 0.8 - 0.4
    z = pos_2k[:, :, 2] * 1.9
    rgb = col_2k[:, :, :3]
    lum = 0.299 * rgb[:, :, 0] + 0.587 * rgb[:, :, 1] + 0.114 * rgb[:, :, 2]
    sat = np.max(rgb, axis=2) - np.min(rgb, axis=2)
    ao = np.clip(ao_2k[:, :, 0], 0.0, 1.0)
    skin = classify_skin(rgb, x, y, z)
    rough, metal = compute_pbr_masks((x, y, z), (lum, sat), ao, skin)
    return np.dstack((ao, rough, metal, skin)).astype(np.float32)


def compute_pbr_masks(coords, color_stats, ao, skin):
    x, y, z = coords
    lum, sat = color_stats
    rough = 0.85 - 0.07 * (ao - 0.5)
    metal = np.zeros_like(rough)
    boots = 1.0 - smoothstep(0.20, 0.26, z)
    gloves = (1.0 - smoothstep(0.96, 1.02, z)) * smoothstep(0.36, 0.41, np.abs(x))
    helmet = smoothstep(1.62, 1.67, z) * (1.0 - skin)
    knees = smoothstep(0.41, 0.45, z) * (1.0 - smoothstep(0.54, 0.58, z)) * (1.0 - smoothstep(-0.08, -0.04, y)) * (1.0 - smoothstep(0.025, 0.055, sat))
    hardware = (1.0 - smoothstep(0.06, 0.12, lum)) * (1.0 - smoothstep(0.015, 0.035, sat)) * smoothstep(0.30, 0.40, z) * (1.0 - skin)
    rough = np.where(boots > 0.01, rough * (1.0 - boots) + 0.60 * boots, rough)
    rough = np.where(gloves > 0.01, rough * (1.0 - gloves) + 0.58 * gloves, rough)
    rough = np.where(helmet > 0.01, rough * (1.0 - helmet) + 0.52 * helmet, rough)
    rough = np.where(knees > 0.01, rough * (1.0 - knees) + 0.48 * knees, rough)
    rough = rough * (1.0 - hardware) + 0.40 * hardware
    metal = np.clip(metal + 0.04 * helmet + 0.06 * knees + 0.30 * hardware, 0.0, 0.45)
    rough = rough * (1.0 - skin) + 0.50 * skin
    metal = metal * (1.0 - skin)
    return np.clip(rough, 0.22, 0.96), metal


def save_orm_texture(col_img, ao_img, pos_img):
    col_hi = read_rgba(col_img)
    step = col_img.size[0] // BAKE_MASK
    col_2k = col_hi[::step, ::step, :]
    orm = build_orm_arrays(col_2k, read_rgba(ao_img), read_rgba(pos_img))
    img = bpy.data.images.new("Soldier_ORM", width=BAKE_MASK, height=BAKE_MASK, alpha=True)
    img.colorspace_settings.name = "Non-Color"
    img.pixels.foreach_set(orm.ravel())
    save_image(img, os.path.join(SURFACES, "Soldier_ORM.png"))
    return img


def assign_preview_material(lp, paths):
    mat = bpy.data.materials.new("Soldier")
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    col = load_tex(nt, paths["albedo"], "sRGB")
    nrm = load_tex(nt, paths["normal"], "Non-Color")
    orm = load_tex(nt, paths["orm"], "Non-Color")
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nmap = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(col.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(orm.outputs["Color"], sep.inputs["Color"])
    nt.links.new(sep.outputs["Green"], bsdf.inputs["Roughness"])
    nt.links.new(sep.outputs["Blue"], bsdf.inputs["Metallic"])
    nt.links.new(nrm.outputs["Color"], nmap.inputs["Color"])
    nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    lp.data.materials.clear()
    lp.data.materials.append(mat)


def load_tex(nt, path, cspace):
    node = nt.nodes.new("ShaderNodeTexImage")
    img = bpy.data.images.load(path, check_existing=True)
    img.colorspace_settings.name = cspace
    node.image = img
    return node


def bake_all_maps(hp, lp):
    configure_optix(bpy.context.scene)
    setup_hp_emit_albedo(hp)
    target = make_bake_target(lp)
    col = run_bake(hp, lp, target, ("Soldier_Albedo", "EMIT", BAKE_HIGH, 1, "sRGB", 24))
    nrm = run_bake(hp, lp, target, ("Soldier_Normal", "NORMAL", BAKE_HIGH, 1, "Non-Color", 24))
    ao = run_bake(hp, lp, target, ("Soldier_AO", "AO", BAKE_MASK, 24, "Non-Color", 16))
    hp.data.materials[0] = setup_pos_material()
    pos = run_bake(hp, lp, target, ("Soldier_Pos", "EMIT", BAKE_MASK, 1, "Non-Color", 16))
    return col, nrm, ao, pos


def build_base():
    os.makedirs(SURFACES, exist_ok=True)
    hp = import_and_normalize(GLB_PATH)
    lp = build_lowpoly(hp)
    col, nrm, ao, pos = bake_all_maps(hp, lp)
    paths = {k: os.path.join(SURFACES, f"Soldier_{n}.png") for k, n in (("albedo", "Albedo"), ("normal", "Normal"), ("orm", "ORM"))}
    save_image(col, paths["albedo"])
    save_image(nrm, paths["normal"])
    save_orm_texture(col, ao, pos)
    bpy.data.objects.remove(hp, do_unlink=True)
    assign_preview_material(lp, paths)
    bpy.ops.wm.save_as_mainfile(filepath=BASE_BLEND)
    print(f"SOLDIER_BASE_OK: {len(lp.data.vertices)} verts, {len(lp.data.polygons)} tris -> {BASE_BLEND}")


if __name__ == "__main__":
    build_base()
