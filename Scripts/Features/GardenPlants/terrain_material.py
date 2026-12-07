"""Photoreal 3-layer Garden terrain material (M_RefTerrain) using 4K Poly Haven soil scans,
height-modulated vertex transitions, real PBR roughness/AO, and close-up micro detail normals."""
import unreal
from Features.Assets import material_graph as graph

MEL = graph.MEL
TEX = unreal.MaterialExpressionTextureSampleParameter2D
SOIL = "/Game/Features/Soil"


def build(folder, load_local):
    """Build M_RefTerrain from scanned Dust (path), BrownCrust (bank), and RefMoss (moss)."""
    mat = graph.create(folder, "M_RefTerrain")
    mat.set_editor_property("use_material_attributes", True)
    mat.set_editor_property("used_with_nanite", True)
    attrs = graph.node(mat, unreal.MaterialExpressionMakeMaterialAttributes, 1100, 220)
    vc = graph.node(mat, unreal.MaterialExpressionVertexColor, -1350, -320)
    uv_main = world_uv(mat, 260.0, -1400, 0)
    uv_detail = world_uv(mat, 64.0, -1400, 240)
    layers = sample_layers(mat, uv_main, load_local)
    w_path, w_moss = height_weights(mat, vc, layers)
    wire_outputs(mat, attrs, layers, (w_path, w_moss), uv_detail)
    MEL.connect_material_property(attrs, "", unreal.MaterialProperty.MP_MATERIAL_ATTRIBUTES)
    MEL.recompile_material(mat)
    unreal.EditorAssetLibrary.save_loaded_asset(mat)
    return mat


def world_uv(mat, tile_cm, x, y):
    wp = graph.node(mat, unreal.MaterialExpressionWorldPosition, x, y)
    xy = graph.node(mat, unreal.MaterialExpressionComponentMask, x + 220, y)
    xy.set_editor_property("r", True)
    xy.set_editor_property("g", True)
    graph.link(wp, "", xy, "")
    div = graph.node(mat, unreal.MaterialExpressionDivide, x + 420, y)
    div.set_editor_property("const_b", tile_cm)
    graph.link(xy, "", div, "A")
    return div


def load_soil(name, fallback):
    return unreal.load_asset(f"{SOIL}/{name}") or fallback


def tex_sample(mat, meta, uv, at):
    name, asset, role = meta
    node = graph.parameter(mat, TEX, name, asset, at)
    modes = {"color": unreal.MaterialSamplerType.SAMPLERTYPE_COLOR,
             "normal": unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL,
             "mask": unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR}
    node.set_editor_property("sampler_type", modes[role])
    node.set_editor_property("sampler_source", unreal.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS)
    graph.link(uv, "", node, "UVs")
    return node


def sample_layers(mat, uv, load_local):
    specs = (
        ("Path", load_soil("Dust_Albedo", load_local("RefSoilPath_Albedo", "color")),
         load_soil("Dust_Normal", load_local("RefSoilPath_Normal", "normal")),
         load_soil("Dust_Mask", load_local("RefSoilPath_Mask", "mask")), (1.08, 0.68, 0.38), 0.35),
        ("Bank", load_soil("BrownCrust_Albedo", load_local("RefSoilBank_Albedo", "color")),
         load_soil("BrownCrust_Normal", load_local("RefSoilBank_Normal", "normal")),
         load_soil("BrownCrust_Mask", load_local("RefSoilBank_Mask", "mask")), (0.42, 0.27, 0.15), 0.25),
        ("Moss", load_local("RefMoss_Albedo", "color"),
         load_local("RefMoss_Normal", "normal"),
         load_local("RefMoss_Mask", "mask"), (0.92, 1.08, 0.80), 0.28),
    )
    out = {}
    for i, (tag, alb, nrm, msk, tint, gloss) in enumerate(specs):
        y = -320 + i * 440
        c = tint_rgb(mat, tex_sample(mat, (f"{tag}Albedo", alb, "color"), uv, (-820, y)), tint, (-520, y))
        n = tex_sample(mat, (f"{tag}Normal", nrm, "normal"), uv, (-820, y + 140))
        m = tex_sample(mat, (f"{tag}Mask", msk, "mask"), uv, (-820, y + 280))
        out[tag] = {"color": c, "normal": n, "mask": m, "rough": mask_rough(mat, m, gloss, (-520, y + 280))}
    return out


def tint_rgb(mat, src, rgb, at):
    col = graph.node(mat, unreal.MaterialExpressionConstant3Vector, at[0] - 120, at[1] + 60)
    col.set_editor_property("constant", unreal.LinearColor(*rgb, 1.0))
    mul = graph.node(mat, unreal.MaterialExpressionMultiply, *at)
    graph.link(src, "RGB", mul, "A")
    graph.link(col, "", mul, "B")
    return mul


def mask_rough(mat, mask, gloss, at):
    mul = graph.node(mat, unreal.MaterialExpressionMultiply, at[0], at[1])
    mul.set_editor_property("const_b", gloss)
    graph.link(mask, "A", mul, "A")
    inv = graph.node(mat, unreal.MaterialExpressionOneMinus, at[0] + 160, at[1])
    graph.link(mul, "", inv, "")
    cl = graph.node(mat, unreal.MaterialExpressionClamp, at[0] + 320, at[1])
    cl.set_editor_property("min_default", 0.52)
    cl.set_editor_property("max_default", 0.96)
    graph.link(inv, "", cl, "")
    return cl


def height_weights(mat, vc, layers):
    """Modulate vertex splat weights with real scan height (Mask.B) for sharp organic edges."""
    wp = sharpen_weight(mat, (vc, "R"), (layers["Path"]["mask"], "B"), (layers["Bank"]["mask"], "B"), (-180, -480))
    wm = sharpen_weight(mat, (vc, "B"), (layers["Moss"]["mask"], "B"), (layers["Bank"]["mask"], "B"), (-180, -300))
    return wp, wm


def sharpen_weight(mat, base_w, h_top, h_bot, at):
    diff = graph.node(mat, unreal.MaterialExpressionSubtract, at[0], at[1])
    graph.link(h_top[0], h_top[1], diff, "A")
    graph.link(h_bot[0], h_bot[1], diff, "B")
    mod = graph.node(mat, unreal.MaterialExpressionMultiply, at[0] + 150, at[1])
    mod.set_editor_property("const_b", 0.36)
    graph.link(diff, "", mod, "A")
    add = graph.node(mat, unreal.MaterialExpressionAdd, at[0] + 300, at[1])
    graph.link(base_w[0], base_w[1], add, "A")
    graph.link(mod, "", add, "B")
    sat = graph.node(mat, unreal.MaterialExpressionSaturate, at[0] + 450, at[1])
    graph.link(add, "", sat, "")
    return sat


def blend3(mat, a, b, c, weights, y):
    l1 = graph.node(mat, unreal.MaterialExpressionLinearInterpolate, 220, y)
    graph.link(b[0], b[1], l1, "A")
    graph.link(a[0], a[1], l1, "B")
    graph.link(weights[0], "", l1, "Alpha")
    l2 = graph.node(mat, unreal.MaterialExpressionLinearInterpolate, 440, y)
    graph.link(l1, "", l2, "A")
    graph.link(c[0], c[1], l2, "B")
    graph.link(weights[1], "", l2, "Alpha")
    return l2


def wire_outputs(mat, attrs, layers, weights, uv_detail):
    p, b, m = layers["Path"], layers["Bank"], layers["Moss"]
    graph.link(blend3(mat, (p["color"], ""), (b["color"], ""), (m["color"], ""), weights, -120), "", attrs, "BaseColor")
    graph.link(blend3(mat, (p["rough"], ""), (b["rough"], ""), (m["rough"], ""), weights, 580), "", attrs, "Roughness")
    graph.link(blend3(mat, (p["mask"], "G"), (b["mask"], "G"), (m["mask"], "G"), weights, 780), "", attrs, "AmbientOcclusion")
    base_n = blend3(mat, (p["normal"], "RGB"), (b["normal"], "RGB"), (m["normal"], "RGB"), weights, 240)
    detail_tex = load_soil("Dust_Normal", p["normal"].get_editor_property("texture"))
    detail_n = tex_sample(mat, ("DetailNormal", detail_tex, "normal"), uv_detail, (180, 400))
    graph.link(add_detail_normal(mat, base_n, detail_n, 640, 280), "", attrs, "Normal")


def add_detail_normal(mat, base_n, detail_n, x, y):
    dxy = graph.node(mat, unreal.MaterialExpressionMultiply, x, y + 120)
    dxy.set_editor_property("const_b", 0.42)
    graph.link(detail_n, "RGB", dxy, "A")
    comb = graph.node(mat, unreal.MaterialExpressionAdd, x + 160, y)
    graph.link(base_n, "", comb, "A")
    graph.link(dxy, "", comb, "B")
    norm = graph.node(mat, unreal.MaterialExpressionNormalize, x + 310, y)
    graph.link(comb, "", norm, "")
    return norm
