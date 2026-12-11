"""PBR materials for the Weapons feature: metallic/clearcoat cavity-AO M_WeaponPBR + 9 tactical MaterialInstances."""
import os
import unreal
from Features import project
from Features.Assets import material_graph as graph
from Features.Assets.texture_import import import_texture

MEL = graph.MEL
TEX = unreal.MaterialExpressionTextureSampleParameter2D
SCALAR = unreal.MaterialExpressionScalarParameter
VEC = unreal.MaterialExpressionVectorParameter
CONTENT = "/Game/Features/Weapons"
MATERIALS = CONTENT + "/Materials"
SURFACES = CONTENT + "/Surfaces"
TEX_DIR = os.path.join(project.ART, "Features", "Weapons", "Textures")

# name: (tint_rgb, extra_scalars)
SPECS = {
    "WpnGunmetal": ((1.04, 1.06, 1.10), {"MetallicScale": 1.0, "RoughnessScale": 0.88, "NormalScale": 0.48, "ClearCoat": 0.14, "ClearCoatRoughness": 0.26}),
    "WpnPolymer": ((1.0, 1.0, 1.0), {"MetallicScale": 1.0, "RoughnessScale": 1.0, "NormalScale": 0.72, "ClearCoat": 0.0, "ClearCoatRoughness": 0.5}),
    "WpnOlivePaint": ((1.04, 1.06, 0.98), {"MetallicScale": 1.0, "RoughnessScale": 0.92, "NormalScale": 0.45, "ClearCoat": 0.16, "ClearCoatRoughness": 0.30}),
    "WpnWood": ((1.06, 0.98, 0.92), {"MetallicScale": 0.0, "RoughnessScale": 0.84, "NormalScale": 0.45, "ClearCoat": 0.42, "ClearCoatRoughness": 0.20}),
    "WpnBrass": ((1.06, 1.02, 0.94), {"MetallicScale": 1.0, "RoughnessScale": 0.82, "NormalScale": 0.42, "ClearCoat": 0.18, "ClearCoatRoughness": 0.18}),
    "WpnSafetyOrange": ((1.05, 1.0, 0.96), {"MetallicScale": 1.0, "RoughnessScale": 0.88, "NormalScale": 0.52, "ClearCoat": 0.30, "ClearCoatRoughness": 0.22}),
    "WpnHazardRed": ((1.04, 1.0, 0.98), {"MetallicScale": 1.0, "RoughnessScale": 0.88, "NormalScale": 0.45, "ClearCoat": 0.34, "ClearCoatRoughness": 0.20}),
    "WpnSmokeBody": ((1.02, 1.04, 1.02), {"MetallicScale": 1.0, "RoughnessScale": 0.94, "NormalScale": 0.48, "ClearCoat": 0.12, "ClearCoatRoughness": 0.32}),
    "WpnOpticLens": ((1.0, 1.0, 1.0), {"MetallicScale": 1.0, "RoughnessScale": 0.65, "NormalScale": 0.15, "ClearCoat": 0.95, "ClearCoatRoughness": 0.04}),
}


def build():
    """Import all Weapons PBR textures, compile M_WeaponPBR, and return {slot_name: MaterialInstance}."""
    cache = {}
    def load(name, role):
        if name not in cache:
            cache[name] = import_texture(os.path.join(TEX_DIR, name + ".png"), SURFACES, role)
        return cache[name]

    defs = (load("WpnGunmetal_Albedo", "color"), load("WpnGunmetal_Normal", "normal"), load("WpnGunmetal_Mask", "mask"))
    master = build_master(defs)
    out = {}
    for name, (tint, extra) in SPECS.items():
        maps = (load(name + "_Albedo", "color"), load(name + "_Normal", "normal"), load(name + "_Mask", "mask"))
        out[name] = make_inst(name, master, maps, tint, extra)
    return out


def build_master(defaults):
    mat = graph.create(MATERIALS, "M_WeaponPBR")
    mat.set_editor_property("use_material_attributes", True)
    mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_CLEAR_COAT)
    attrs = graph.node(mat, unreal.MaterialExpressionMakeMaterialAttributes, 520, 180)
    vcol = graph.node(mat, unreal.MaterialExpressionVertexColor, -900, -420)
    connect_color(mat, attrs, defaults[0], vcol)
    connect_normal(mat, attrs, defaults[1])
    connect_mask(mat, attrs, defaults[2], vcol)
    MEL.connect_material_property(attrs, "", unreal.MaterialProperty.MP_MATERIAL_ATTRIBUTES)
    MEL.recompile_material(mat)
    unreal.EditorAssetLibrary.save_loaded_asset(mat)
    return mat


def connect_color(mat, attrs, def_alb, vcol):
    tex = graph.parameter(mat, TEX, "BaseMap", def_alb, (-900, -240))
    tint = graph.parameter(mat, VEC, "Tint", unreal.LinearColor(1, 1, 1, 1), (-900, -20))
    m1 = graph.node(mat, unreal.MaterialExpressionMultiply, -520, -180)
    graph.link(tex, "RGB", m1, "A")
    graph.link(tint, "", m1, "B")
    m2 = graph.node(mat, unreal.MaterialExpressionMultiply, -240, -240)
    graph.link(m1, "", m2, "A")
    graph.link(vcol, "R", m2, "B")
    graph.link(m2, "", attrs, "BaseColor")


def connect_normal(mat, attrs, def_nrm):
    tex = graph.parameter(mat, TEX, "NormalMap", def_nrm, (-900, 160))
    tex.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    scale = graph.parameter(mat, SCALAR, "NormalScale", 1.2, (-680, 310))
    xy = mask_ch(mat, (tex, "RGB"), (True, True, False, False), (-660, 160))
    mul = graph.node(mat, unreal.MaterialExpressionMultiply, -460, 180)
    graph.link(xy, "", mul, "A")
    graph.link(scale, "", mul, "B")
    z = mask_ch(mat, (tex, "RGB"), (False, False, True, False), (-460, 310))
    app = graph.node(mat, unreal.MaterialExpressionAppendVector, -240, 200)
    graph.link(mul, "", app, "A")
    graph.link(z, "", app, "B")
    norm = graph.node(mat, unreal.MaterialExpressionNormalize, -40, 200)
    graph.link(app, "", norm, "")
    graph.link(norm, "", attrs, "Normal")


def connect_mask(mat, attrs, def_msk, vcol):
    tex = graph.parameter(mat, TEX, "MaskMap", def_msk, (-900, 560))
    tex.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    connect_met_rough(mat, attrs, tex)
    ao = graph.node(mat, unreal.MaterialExpressionMultiply, -240, 820)
    graph.link(tex, "G", ao, "A")
    graph.link(vcol, "R", ao, "B")
    graph.link(ao, "", attrs, "AmbientOcclusion")
    graph.link(graph.parameter(mat, SCALAR, "ClearCoat", 0.0, (-240, 960)), "", attrs, "ClearCoat")
    graph.link(graph.parameter(mat, SCALAR, "ClearCoatRoughness", 0.25, (-240, 1080)), "", attrs, "ClearCoatRoughness")


def connect_met_rough(mat, attrs, tex):
    met = graph.node(mat, unreal.MaterialExpressionMultiply, -480, 500)
    graph.link(tex, "R", met, "A")
    graph.link(graph.parameter(mat, SCALAR, "MetallicScale", 1.0, (-700, 480)), "", met, "B")
    sat = graph.node(mat, unreal.MaterialExpressionSaturate, -240, 500)
    graph.link(met, "", sat, "")
    graph.link(sat, "", attrs, "Metallic")
    rmul = graph.node(mat, unreal.MaterialExpressionMultiply, -480, 660)
    graph.link(tex, "B", rmul, "A")
    graph.link(graph.parameter(mat, SCALAR, "RoughnessScale", 1.0, (-700, 680)), "", rmul, "B")
    rcl = graph.node(mat, unreal.MaterialExpressionClamp, -240, 660)
    rcl.set_editor_property("min_default", 0.05)
    rcl.set_editor_property("max_default", 0.95)
    graph.link(rmul, "", rcl, "")
    graph.link(rcl, "", attrs, "Roughness")


def mask_ch(mat, src, rgba, at):
    node = graph.node(mat, unreal.MaterialExpressionComponentMask, *at)
    for ch, flag in zip(("r", "g", "b", "a"), rgba):
        node.set_editor_property(ch, flag)
    graph.link(src[0], src[1], node, "")
    return node


def make_inst(name, master, maps, tint, extra):
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    mi = tools.create_asset("MI_" + name, MATERIALS, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    MEL.set_material_instance_parent(mi, master)
    for param, tex in zip(("BaseMap", "NormalMap", "MaskMap"), maps):
        MEL.set_material_instance_texture_parameter_value(mi, param, tex)
    MEL.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(*tint, 1.0))
    for param, val in extra.items():
        MEL.set_material_instance_scalar_parameter_value(mi, param, val)
    MEL.update_material_instance(mi)
    unreal.EditorAssetLibrary.save_loaded_asset(mi)
    return mi
