"""Soft translucent FX master materials for Garden sunlit pollen motes and buggy wheel soil dust."""
import unreal
from Features.Assets import material_graph as graph

MEL = graph.MEL
CONTENT = "/Game/Features/Atmosphere"


def build():
    dust = unreal.load_asset(f"{CONTENT}/M_SoilDust") if unreal.EditorAssetLibrary.does_asset_exist(f"{CONTENT}/M_SoilDust") else build_soil_dust()
    pollen = unreal.load_asset(f"{CONTENT}/M_SunPollen") if unreal.EditorAssetLibrary.does_asset_exist(f"{CONTENT}/M_SunPollen") else build_sun_pollen()
    return {"dust": dust, "pollen": pollen}


def build_soil_dust():
    mat = graph.create(CONTENT, "M_SoilDust")
    mat.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_DEFAULT_LIT)
    mat.set_editor_property("translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_VOLUMETRIC_NON_DIRECTIONAL)
    mat.set_editor_property("used_with_instanced_static_meshes", True)
    col = vec3(mat, (0.48, 0.31, 0.17), (-300, -160))
    MEL.connect_material_property(col, "", unreal.MaterialProperty.MP_BASE_COLOR)
    MEL.connect_material_property(const(mat, 0.96, (-300, 0)), "", unreal.MaterialProperty.MP_ROUGHNESS)
    soft = soft_sphere(mat, 1.8, -520, 160)
    fade = graph.node(mat, unreal.MaterialExpressionDepthFade, -520, 340)
    fade.set_editor_property("fade_distance_default", 42.0)
    faded = graph.node(mat, unreal.MaterialExpressionMultiply, -180, 200)
    graph.link(soft, "", faded, "A")
    graph.link(fade, "", faded, "B")
    alpha = multiply_custom(mat, faded, 0.5, (80, 200))
    MEL.connect_material_property(alpha, "", unreal.MaterialProperty.MP_OPACITY)
    MEL.recompile_material(mat)
    unreal.EditorAssetLibrary.save_loaded_asset(mat)
    return mat


def build_sun_pollen():
    mat = graph.create(CONTENT, "M_SunPollen")
    mat.set_editor_property("blend_mode", unreal.BlendMode.BLEND_ADDITIVE)
    mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    mat.set_editor_property("used_with_instanced_static_meshes", True)
    glow = vec3(mat, (2.6, 2.05, 0.95), (-480, -80))
    soft = soft_sphere(mat, 2.2, -520, 140)
    pulse = multiply_custom(mat, soft, 0.7, (-140, 140))
    emissive = graph.node(mat, unreal.MaterialExpressionMultiply, 100, 20)
    graph.link(glow, "", emissive, "A")
    graph.link(pulse, "", emissive, "B")
    MEL.connect_material_property(emissive, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    MEL.recompile_material(mat)
    unreal.EditorAssetLibrary.save_loaded_asset(mat)
    return mat


def soft_sphere(mat, exp, x, y):
    fr = graph.node(mat, unreal.MaterialExpressionFresnel, x, y)
    fr.set_editor_property("exponent", exp)
    fr.set_editor_property("base_reflect_fraction", 0.0)
    inv = graph.node(mat, unreal.MaterialExpressionOneMinus, x + 200, y)
    graph.link(fr, "", inv, "")
    return inv


def multiply_custom(mat, src, default_val, at):
    cd = graph.node(mat, unreal.MaterialExpressionPerInstanceCustomData, at[0] - 200, at[1] + 120)
    cd.set_editor_property("data_index", 0)
    cd.set_editor_property("const_default_value", default_val)
    mul = graph.node(mat, unreal.MaterialExpressionMultiply, *at)
    graph.link(src, "", mul, "A")
    graph.link(cd, "", mul, "B")
    return mul


def vec3(mat, rgb, at):
    node = graph.node(mat, unreal.MaterialExpressionConstant3Vector, *at)
    node.set_editor_property("constant", unreal.LinearColor(*rgb, 1.0))
    return node


def const(mat, value, at):
    node = graph.node(mat, unreal.MaterialExpressionConstant, *at)
    node.set_editor_property("r", value)
    return node
