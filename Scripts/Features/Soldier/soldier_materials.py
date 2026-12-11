"""PBR material builder for the baked Meshy TacticalSoldier: 4K Albedo/Normal + 2K ORM with skin SSS mask."""
import os
import unreal
from Features import project
from Features.Assets import material_graph as graph
from Features.Assets.texture_import import import_texture

CONTENT = "/Game/Features/Soldier"
MATERIALS = CONTENT + "/Materials"
SURFACES = CONTENT + "/Surfaces"
ART_SURFACES = os.path.join(project.ART, "Soldier", "Surfaces")
MEL = graph.MEL
TEX = unreal.MaterialExpressionTextureSampleParameter2D
SCALAR = unreal.MaterialExpressionScalarParameter
VEC = unreal.MaterialExpressionVectorParameter


def build():
    """Import baked 4K/2K Soldier textures, build M_Soldier and MI_Soldier, return {'Soldier': mi}."""
    tex = import_textures()
    master = build_master(tex)
    return {"Soldier": make_instance(master, tex)}


def import_textures():
    return {
        "albedo": import_texture(os.path.join(ART_SURFACES, "Soldier_Albedo.png"), SURFACES, "color"),
        "normal": import_texture(os.path.join(ART_SURFACES, "Soldier_Normal.png"), SURFACES, "normal"),
        "orm": import_texture(os.path.join(ART_SURFACES, "Soldier_ORM.png"), SURFACES, "mask"),
    }


def build_master(tex):
    mat = graph.create(MATERIALS, "M_Soldier")
    mat.set_editor_property("use_material_attributes", True)
    mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_SUBSURFACE)
    mat.set_editor_property("used_with_skeletal_mesh", True)
    attrs = graph.node(mat, unreal.MaterialExpressionMakeMaterialAttributes, 560, 160)
    orm = make_orm_node(mat, tex["orm"])
    base = connect_base(mat, attrs, tex["albedo"], orm)
    connect_normal(mat, attrs, tex["normal"])
    connect_surface(mat, attrs, orm)
    connect_skin_sss(mat, attrs, base, orm)
    MEL.connect_material_property(attrs, "", unreal.MaterialProperty.MP_MATERIAL_ATTRIBUTES)
    MEL.recompile_material(mat)
    unreal.EditorAssetLibrary.save_loaded_asset(mat)
    return mat


def make_orm_node(mat, default_tex):
    node = graph.parameter(mat, TEX, "ORMMap", default_tex, (-980, 440))
    node.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    return node


def connect_base(mat, attrs, default_tex, orm):
    albedo = graph.parameter(mat, TEX, "BaseMap", default_tex, (-980, -260))
    tint = graph.parameter(mat, VEC, "Tint", unreal.LinearColor(1.0, 1.0, 1.0, 1.0), (-980, -60))
    tinted = link_mul(mat, (albedo, "RGB"), (tint, ""), (-620, -200))
    cav_ao = link_lerp(mat, 1.0, (orm, "R"), graph.parameter(mat, SCALAR, "CavityStrength", 0.25, (-620, 10)), (-360, -80))
    base = link_mul(mat, (tinted, ""), (cav_ao, ""), (-120, -180))
    graph.link(base, "", attrs, "BaseColor")
    return base


def connect_normal(mat, attrs, default_tex):
    tex = graph.parameter(mat, TEX, "NormalMap", default_tex, (-980, 140))
    tex.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    scale = graph.parameter(mat, SCALAR, "NormalScale", 1.05, (-720, 280))
    xy = mask_ch(mat, (tex, "RGB"), (True, True, False, False), (-720, 140))
    scaled = link_mul(mat, (xy, ""), (scale, ""), (-500, 150))
    z = mask_ch(mat, (tex, "RGB"), (False, False, True, False), (-500, 280))
    app = graph.node(mat, unreal.MaterialExpressionAppendVector, -280, 180)
    graph.link(scaled, "", app, "A")
    graph.link(z, "", app, "B")
    norm = graph.node(mat, unreal.MaterialExpressionNormalize, -80, 180)
    graph.link(app, "", norm, "")
    graph.link(norm, "", attrs, "Normal")


def connect_surface(mat, attrs, orm):
    r_scale = graph.parameter(mat, SCALAR, "RoughnessScale", 1.0, (-680, 560))
    r_mul = link_mul(mat, (orm, "G"), (r_scale, ""), (-440, 520))
    graph.link(clamp(mat, r_mul, 0.22, 0.96, (-180, 520)), "", attrs, "Roughness")
    graph.link(orm, "B", attrs, "Metallic")
    graph.link(orm, "R", attrs, "AmbientOcclusion")
    spec = link_lerp(mat, 0.42, 0.36, (orm, "A"), (-180, 680))
    graph.link(spec, "", attrs, "Specular")


def connect_skin_sss(mat, attrs, base, orm):
    tint = graph.parameter(mat, VEC, "SubsurfaceTint", unreal.LinearColor(0.85, 0.28, 0.14, 1.0), (-680, 820))
    strength = graph.parameter(mat, SCALAR, "SubsurfaceStrength", 0.20, (-680, 960))
    tinted = link_mul(mat, (base, ""), (tint, ""), (-400, 820))
    scaled = link_mul(mat, (tinted, ""), (strength, ""), (-180, 860))
    masked = link_mul(mat, (scaled, ""), (orm, "A"), (60, 880))
    graph.link(masked, "", attrs, "SubsurfaceColor")
    graph.link(graph.parameter(mat, SCALAR, "SubsurfaceOpacity", 0.68, (60, 1020)), "", attrs, "Opacity")


def link_mul(mat, a, b, at):
    node = graph.node(mat, unreal.MaterialExpressionMultiply, *at)
    graph.link(a[0], a[1], node, "A")
    graph.link(b[0], b[1], node, "B")
    return node


def link_lerp(mat, a, b, alpha, at):
    node = graph.node(mat, unreal.MaterialExpressionLinearInterpolate, *at)
    set_lerp_input(node, "const_a", "A", a)
    set_lerp_input(node, "const_b", "B", b)
    if isinstance(alpha, tuple):
        graph.link(alpha[0], alpha[1], node, "Alpha")
    else:
        graph.link(alpha, "", node, "Alpha")
    return node


def set_lerp_input(node, prop, pin, val):
    if isinstance(val, tuple):
        graph.link(val[0], val[1], node, pin)
    else:
        node.set_editor_property(prop, val)


def mask_ch(mat, src, rgba, at):
    node = graph.node(mat, unreal.MaterialExpressionComponentMask, *at)
    for key, flag in zip(("r", "g", "b", "a"), rgba):
        node.set_editor_property(key, flag)
    graph.link(src[0], src[1], node, "")
    return node


def clamp(mat, src, lo, hi, at):
    node = graph.node(mat, unreal.MaterialExpressionClamp, *at)
    node.set_editor_property("min_default", lo)
    node.set_editor_property("max_default", hi)
    graph.link(src, "", node, "")
    return node


def make_instance(master, tex):
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    mi = tools.create_asset("MI_Soldier", MATERIALS, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    MEL.set_material_instance_parent(mi, master)
    for param, key in (("BaseMap", "albedo"), ("NormalMap", "normal"), ("ORMMap", "orm")):
        MEL.set_material_instance_texture_parameter_value(mi, param, tex[key])
    MEL.update_material_instance(mi)
    unreal.EditorAssetLibrary.save_loaded_asset(mi)
    return mi
