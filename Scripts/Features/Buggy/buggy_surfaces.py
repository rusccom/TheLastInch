"""Buggy PBR surfaces: ClearCoat master M_BuggyLit with normalized normals, AO, roughness variation and desert dust."""
import json
import os
import unreal
from Features.Assets import material_graph as graph
from Features.Assets.texture_import import import_texture
from Features.Buggy import buggy_paths as paths

MEL = graph.MEL
TEXTURE = unreal.MaterialExpressionTextureSampleParameter2D
SCALAR = unreal.MaterialExpressionScalarParameter
VECTOR = unreal.MaterialExpressionVectorParameter
SLOTS = {"base_map": ("BaseMap", "color"), "normal_map": ("NormalMap", "normal"),
         "metal_gloss_map": ("MetalGlossMap", "mask")}
SCALARS = (("NormalScale", "normal_scale", 1.0), ("Metallic", "metallic", 0.0),
           ("Smoothness", "smoothness", 0.5), ("ClearCoat", "clear_coat", 0.0),
           ("ClearCoatRoughness", "clear_coat_roughness", 0.15), ("DustAmount", "dust", 0.0),
           ("RoughnessVariation", "roughness_var", 0.0), ("MicroAO", "micro_ao", 0.0))
EMISSION_NITS = 4000.0
DUST_LINEAR = unreal.LinearColor(0.36, 0.25, 0.12, 1.0)


def build():
    with open(os.path.join(paths.ART, "buggy_materials.json"), encoding="utf-8") as fh:
        specs = json.load(fh)
    textures = import_textures(specs)
    mask = next(textures[s["metal_gloss_map"]["file"]] for s in specs.values() if "metal_gloss_map" in s)
    master = master_material(mask)
    return {name: instance(name, spec, master, textures) for name, spec in specs.items()}


def import_textures(specs):
    roles = {spec[k]["file"]: role for spec in specs.values() for k, (_, role) in SLOTS.items() if k in spec}
    folder = os.path.join(paths.ART, "Surfaces")
    return {name: import_texture(os.path.join(folder, name), paths.SURFACES, role) for name, role in roles.items()}


def master_material(mask):
    material = graph.create(paths.MATERIALS, "M_BuggyLit")
    material.set_editor_property("use_material_attributes", True)
    material.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_CLEAR_COAT)
    material.set_editor_property("used_with_nanite", True)
    attrs = graph.node(material, unreal.MaterialExpressionMakeMaterialAttributes, 600, 300)
    base, luma = base_input(material)
    dust = dust_mask(material, luma)
    metal_map = metal_gloss_input(material, mask)
    graph.link(albedo(material, base, dust), "", attrs, "BaseColor")
    graph.link(normal(material), "", attrs, "Normal")
    connect_finish(material, attrs, luma, dust, metal_map)
    graph.link(glow(material), "", attrs, "EmissiveColor")
    MEL.connect_material_property(attrs, "", unreal.MaterialProperty.MP_MATERIAL_ATTRIBUTES)
    MEL.recompile_material(material)
    unreal.EditorAssetLibrary.save_loaded_asset(material)
    return material


def base_input(material):
    tex = graph.parameter(material, TEXTURE, "BaseMap", unreal.load_asset("/Engine/EngineResources/WhiteSquareTexture"), (-1400, -450))
    tint = graph.parameter(material, VECTOR, "BaseColor", unreal.LinearColor(1, 1, 1, 1), (-1400, -200))
    product = op(material, unreal.MaterialExpressionMultiply, (tex, "RGB"), (tint, ""), (-1050, -350))
    weights = vec3(material, (0.299, 0.587, 0.114), (-1150, -100))
    luma = op(material, unreal.MaterialExpressionDotProduct, (tex, "RGB"), (weights, ""), (-900, -100))
    return product, luma


def dust_mask(material, luma):
    wn = graph.node(material, unreal.MaterialExpressionVertexNormalWS, -1200, -700)
    nz = mask_ch(material, wn, (False, False, True, False), (-980, -700))
    up = op(material, unreal.MaterialExpressionAdd, (mul_const(material, nz, 0.65, (-780, -700)), ""), (const(material, 0.35, (-780, -600)), ""), (-580, -680))
    up_sat = unary(material, unreal.MaterialExpressionSaturate, up, (-420, -680))
    grain = op(material, unreal.MaterialExpressionAdd, (mul_const(material, luma, 0.5, (-650, -520)), ""), (const(material, 0.75, (-650, -440)), ""), (-450, -520))
    amount = graph.parameter(material, SCALAR, "DustAmount", 0.0, (-450, -380))
    combined = op(material, unreal.MaterialExpressionMultiply, (up_sat, ""), (grain, ""), (-240, -600))
    return unary(material, unreal.MaterialExpressionSaturate, op(material, unreal.MaterialExpressionMultiply, (combined, ""), (amount, ""), (-80, -520)), (100, -520))


def albedo(material, base, dust):
    dust_color = graph.parameter(material, VECTOR, "DustColor", DUST_LINEAR, (-100, -340))
    return lerp(material, base, dust_color, dust, (260, -320))


def normal(material):
    tex = graph.parameter(material, TEXTURE, "NormalMap", unreal.load_asset("/Engine/EngineMaterials/FlatNormal"), (-1100, 120))
    tex.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    scale = graph.parameter(material, SCALAR, "NormalScale", 1.0, (-850, 260))
    xy = op(material, unreal.MaterialExpressionMultiply, (mask_ch(material, (tex, "RGB"), (True, True, False, False), (-850, 120)), ""), (scale, ""), (-620, 150))
    z = mask_ch(material, (tex, "RGB"), (False, False, True, False), (-620, 280))
    return unary(material, unreal.MaterialExpressionNormalize, op(material, unreal.MaterialExpressionAppendVector, (xy, ""), (z, ""), (-380, 180)), (-160, 180))


def metal_gloss_input(material, mask):
    tex = graph.parameter(material, TEXTURE, "MetalGlossMap", mask, (-1400, 620))
    tex.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    return tex


def connect_finish(material, attrs, luma, dust, metal_map):
    ao = occlusion(material, luma, metal_map)
    graph.link(metallic(material, metal_map, dust), "", attrs, "Metallic")
    graph.link(roughness(material, luma, metal_map, dust), "", attrs, "Roughness")
    graph.link(ao, "", attrs, "AmbientOcclusion")
    graph.link(lerp(material, const(material, 0.35, (0, 1080)), const(material, 0.55, (0, 1140)), ao, (260, 1080)), "", attrs, "Specular")
    connect_coat(material, attrs, dust)


def metallic(material, metal_map, dust):
    scalar = graph.parameter(material, SCALAR, "Metallic", 0.0, (-1050, 560))
    raw = switch(material, (metal_map, "R"), (scalar, ""), (-700, 520))
    keep = unary(material, unreal.MaterialExpressionOneMinus, mul_const(material, dust, 0.85, (-400, 580)), (-200, 580))
    return op(material, unreal.MaterialExpressionMultiply, (raw, ""), (keep, ""), (120, 540))


def roughness(material, luma, metal_map, dust):
    smooth = graph.parameter(material, SCALAR, "Smoothness", 0.5, (-1050, 820))
    mapped = unary(material, unreal.MaterialExpressionOneMinus, unary(material, unreal.MaterialExpressionSaturate, op(material, unreal.MaterialExpressionMultiply, (metal_map, "A"), (smooth, ""), (-760, 740)), (-580, 740)), (-400, 740))
    var = graph.parameter(material, SCALAR, "RoughnessVariation", 0.0, (-1050, 940))
    delta = op(material, unreal.MaterialExpressionMultiply, (op(material, unreal.MaterialExpressionSubtract, (luma, ""), (const(material, 0.3, (-1050, 1020)), ""), (-820, 960)), ""), (var, ""), (-620, 940))
    plain = clamp(material, op(material, unreal.MaterialExpressionAdd, (unary(material, unreal.MaterialExpressionOneMinus, smooth, (-620, 840)), ""), (delta, ""), (-420, 880)), 0.04, 0.98, (-240, 880))
    surface = switch(material, (mapped, ""), (plain, ""), (-40, 800))
    return lerp(material, surface, const(material, 0.94, (-40, 940)), dust, (240, 820))


def occlusion(material, luma, metal_map):
    strength = graph.parameter(material, SCALAR, "MicroAO", 0.0, (-900, 1140))
    floor = unary(material, unreal.MaterialExpressionOneMinus, strength, (-680, 1140))
    t = unary(material, unreal.MaterialExpressionSaturate, mul_const(material, luma, 2.5, (-680, 1220)), (-480, 1220))
    derived = lerp(material, floor, const(material, 1.0, (-480, 1140)), t, (-260, 1160))
    return switch(material, (metal_map, "G"), (derived, ""), (20, 1140))


def connect_coat(material, attrs, dust):
    coat = graph.parameter(material, SCALAR, "ClearCoat", 0.0, (-200, 1320))
    coat_rough = graph.parameter(material, SCALAR, "ClearCoatRoughness", 0.15, (-200, 1440))
    clean = unary(material, unreal.MaterialExpressionOneMinus, dust, (-200, 1240))
    graph.link(op(material, unreal.MaterialExpressionMultiply, (coat, ""), (clean, ""), (160, 1300)), "", attrs, "ClearCoat")
    graph.link(lerp(material, coat_rough, const(material, 0.55, (0, 1480)), dust, (160, 1440)), "", attrs, "ClearCoatRoughness")


def glow(material):
    emission = graph.parameter(material, VECTOR, "Emission", unreal.LinearColor(0, 0, 0, 1), (-300, 1620))
    scale = graph.parameter(material, SCALAR, "EmissionScale", EMISSION_NITS, (-300, 1740))
    return op(material, unreal.MaterialExpressionMultiply, (emission, ""), (scale, ""), (160, 1660))


def switch(material, mapped, constant, at):
    node = graph.node(material, unreal.MaterialExpressionStaticSwitchParameter, *at)
    node.set_editor_property("parameter_name", "UseMetalGloss")
    graph.link(mapped[0], mapped[1], node, "True")
    graph.link(constant[0], constant[1], node, "False")
    return node


def op(material, cls, a, b, at):
    node = graph.node(material, cls, *at)
    graph.link(a[0], a[1], node, "A")
    graph.link(b[0], b[1], node, "B")
    return node


def unary(material, cls, src, at):
    node = graph.node(material, cls, *at)
    graph.link(src, "", node, "")
    return node


def lerp(material, a, b, alpha, at):
    node = graph.node(material, unreal.MaterialExpressionLinearInterpolate, *at)
    graph.link(a, "", node, "A")
    graph.link(b, "", node, "B")
    graph.link(alpha, "", node, "Alpha")
    return node


def const(material, value, at):
    node = graph.node(material, unreal.MaterialExpressionConstant, *at)
    node.set_editor_property("r", value)
    return node


def vec3(material, rgb, at):
    node = graph.node(material, unreal.MaterialExpressionConstant3Vector, *at)
    node.set_editor_property("constant", unreal.LinearColor(*rgb, 1.0))
    return node


def mul_const(material, src, value, at):
    node = graph.node(material, unreal.MaterialExpressionMultiply, *at)
    node.set_editor_property("const_b", value)
    graph.link(src, "", node, "A")
    return node


def clamp(material, src, lo, hi, at):
    node = graph.node(material, unreal.MaterialExpressionClamp, *at)
    node.set_editor_property("min_default", lo)
    node.set_editor_property("max_default", hi)
    graph.link(src, "", node, "")
    return node


def mask_ch(material, src, rgba, at):
    node = graph.node(material, unreal.MaterialExpressionComponentMask, *at)
    for name, flag in zip(("r", "g", "b", "a"), rgba):
        node.set_editor_property(name, flag)
    src_node, pin = src if isinstance(src, tuple) else (src, "")
    graph.link(src_node, pin, node, "")
    return node


def instance(name, spec, master, textures):
    material = new_instance("MI_" + name, master)
    MEL.set_material_instance_vector_parameter_value(material, "BaseColor", linear(spec["base"]))
    MEL.set_material_instance_vector_parameter_value(material, "Emission", linear(spec["emission"]))
    for param, key, default in SCALARS:
        MEL.set_material_instance_scalar_parameter_value(material, param, spec.get(key, default))
    for key, (param, _) in SLOTS.items():
        if key in spec:
            MEL.set_material_instance_texture_parameter_value(material, param, textures[spec[key]["file"]])
    MEL.set_material_instance_static_switch_parameter_value(material, "UseMetalGloss", "metal_gloss_map" in spec)
    MEL.update_material_instance(material)
    unreal.EditorAssetLibrary.save_loaded_asset(material)
    return material


def new_instance(name, parent):
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    factory = unreal.MaterialInstanceConstantFactoryNew()
    material = tools.create_asset(name, paths.MATERIALS, unreal.MaterialInstanceConstant, factory)
    MEL.set_material_instance_parent(material, parent)
    return material


def linear(rgb):
    def channel(v):
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return unreal.LinearColor(*[channel(v) for v in rgb[:3]], 1.0)
