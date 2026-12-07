"""Reference Image/Soldier/1 PBR materials: bearded SSS M_SoldierSkin, vertex-AO M_SoldierGear & bare forearm skin."""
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

# Matched directly to Image/Soldier/1 MATERIALS / PALETTE swatches (linear tints over ~0.58 texture luminance)
# (tex_prefix, tint_linear, uv_scale, metallic, gloss_scale, clear_coat, coat_rough, normal_scale)
GEAR_SPECS = {
    "ScoutHelmet": ("SoldierPolymer", (0.21, 0.22, 0.16), 2.5, 0.05, 0.65, 0.05, 0.36, 1.3),
    "ScoutShirt": ("SoldierRipstop", (0.175, 0.210, 0.130), 2.6, 0.0, 0.34, 0.0, 0.5, 1.6),
    "ScoutTrousers": ("SoldierRipstop", (0.180, 0.215, 0.135), 2.6, 0.0, 0.34, 0.0, 0.5, 1.6),
    "ScoutArmSkin": ("SoldierArmSkin", (0.68, 0.61, 0.54), 1.8, 0.0, 0.48, 0.0, 0.5, 1.0),
    "ScoutCarrier": ("SoldierCordura", (0.25, 0.235, 0.16), 2.4, 0.0, 0.42, 0.0, 0.5, 1.7),
    "ScoutWebbing": ("SoldierPolymer", (0.11, 0.112, 0.108), 2.8, 0.12, 0.58, 0.0, 0.4, 1.2),
    "ScoutGloves": ("SoldierLeather", (0.11, 0.115, 0.102), 2.6, 0.0, 0.55, 0.0, 0.4, 1.3),
    "ScoutBoots": ("SoldierLeather", (0.20, 0.175, 0.132), 2.4, 0.0, 0.50, 0.0, 0.4, 1.5),
    "EyeSurface": ("SoldierEye", (0.88, 0.86, 0.83), 1.0, 0.0, 2.2, 1.0, 0.04, 0.8),
    "LashFiber": ("SoldierPolymer", (0.04, 0.035, 0.03), 1.0, 0.0, 0.20, 0.0, 0.5, 0.2),
}


def build():
    """Import all Soldier scan & reference fabric maps, build M_SoldierSkin & M_SoldierGear, and all 11 MIs."""
    tex = import_all_textures()
    skin_master = build_skin_master(tex)
    gear_master = build_gear_master(tex)
    surfaces = {"PortraitSkin": make_skin_instance(skin_master, tex)}
    for name, spec in GEAR_SPECS.items():
        surfaces[name] = make_gear_instance(name, spec, gear_master, tex)
    return surfaces


def import_all_textures():
    out = {
        "skin_color": import_texture(os.path.join(ART_SURFACES, "SoldierFace_Albedo.jpg"), SURFACES, "color"),
        "skin_normal": import_texture(os.path.join(ART_SURFACES, "HumanScanNormal.png"), SURFACES, "normal"),
        "skin_spec": import_texture(os.path.join(ART_SURFACES, "HumanScanSpecular.png"), SURFACES, "mask"),
        "SoldierEye_Albedo": import_texture(os.path.join(ART_SURFACES, "SoldierEye_Albedo.png"), SURFACES, "color"),
        "SoldierEye_Normal": import_texture(os.path.join(ART_SURFACES, "SoldierEye_Normal.png"), SURFACES, "normal"),
    }
    for prefix in ("SoldierRipstop", "SoldierCordura", "SoldierLeather", "SoldierPolymer", "SoldierArmSkin"):
        out[prefix + "_Albedo"] = import_texture(os.path.join(ART_SURFACES, prefix + "_Albedo.png"), SURFACES, "color")
        out[prefix + "_Normal"] = import_texture(os.path.join(ART_SURFACES, prefix + "_Normal.png"), SURFACES, "normal")
        out[prefix + "_Mask"] = import_texture(os.path.join(ART_SURFACES, prefix + "_Mask.png"), SURFACES, "mask")
    return out


def build_skin_master(tex):
    mat = graph.create(MATERIALS, "M_SoldierSkin")
    mat.set_editor_property("use_material_attributes", True)
    mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_SUBSURFACE)
    attrs = graph.node(mat, unreal.MaterialExpressionMakeMaterialAttributes, 480, 180)
    base = connect_skin_base(mat, attrs, tex["skin_color"])
    connect_normal_node(mat, attrs, tex["skin_normal"], None, 1.25)
    connect_skin_spec(mat, attrs, tex["skin_spec"])
    connect_skin_sss(mat, attrs, base)
    MEL.connect_material_property(attrs, "", unreal.MaterialProperty.MP_MATERIAL_ATTRIBUTES)
    MEL.recompile_material(mat)
    unreal.EditorAssetLibrary.save_loaded_asset(mat)
    return mat


def connect_skin_base(mat, attrs, default_tex):
    tex = graph.parameter(mat, TEX, "BaseMap", default_tex, (-900, -240))
    pw = graph.node(mat, unreal.MaterialExpressionPower, -640, -240)
    pw.set_editor_property("const_exponent", 1.28)
    graph.link(tex, "RGB", pw, "Base")
    tint = graph.parameter(mat, VEC, "Tint", unreal.LinearColor(0.58, 0.54, 0.50, 1.0), (-640, -40))
    mul = graph.node(mat, unreal.MaterialExpressionMultiply, -360, -160)
    graph.link(pw, "", mul, "A")
    graph.link(tint, "", mul, "B")
    graph.link(mul, "", attrs, "BaseColor")
    return mul


def connect_skin_spec(mat, attrs, default_tex):
    tex = graph.parameter(mat, TEX, "SpecMap", default_tex, (-900, 500))
    tex.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    oil = mul_const(mat, (tex, "R"), 0.72, (-560, 500))
    sub = graph.node(mat, unreal.MaterialExpressionSubtract, -340, 500)
    sub.set_editor_property("const_a", 0.74)
    graph.link(oil, "", sub, "B")
    graph.link(clamp(mat, sub, 0.34, 0.74, (-120, 500)), "", attrs, "Roughness")
    spec = add_const(mat, mul_const(mat, (tex, "R"), 0.35, (-560, 660)), 0.32, (-340, 660))
    graph.link(clamp(mat, spec, 0.32, 0.50, (-120, 660)), "", attrs, "Specular")


def connect_skin_sss(mat, attrs, base):
    tint = graph.parameter(mat, VEC, "SubsurfaceTint", unreal.LinearColor(0.85, 0.24, 0.12, 1.0), (-520, 840))
    strength = graph.parameter(mat, SCALAR, "SubsurfaceStrength", 0.18, (-520, 980))
    tinted = graph.node(mat, unreal.MaterialExpressionMultiply, -240, 840)
    graph.link(base, "", tinted, "A")
    graph.link(tint, "", tinted, "B")
    scaled = graph.node(mat, unreal.MaterialExpressionMultiply, -40, 880)
    graph.link(tinted, "", scaled, "A")
    graph.link(strength, "", scaled, "B")
    graph.link(scaled, "", attrs, "SubsurfaceColor")
    graph.link(graph.parameter(mat, SCALAR, "SubsurfaceOpacity", 0.65, (-40, 1020)), "", attrs, "Opacity")


def build_gear_master(tex):
    mat = graph.create(MATERIALS, "M_SoldierGear")
    mat.set_editor_property("use_material_attributes", True)
    mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_CLEAR_COAT)
    attrs = graph.node(mat, unreal.MaterialExpressionMakeMaterialAttributes, 520, 200)
    uv = scaled_uv(mat)
    vcol = graph.node(mat, unreal.MaterialExpressionVertexColor, -500, -400)
    connect_gear_base(mat, attrs, tex["SoldierRipstop_Albedo"], uv, vcol)
    connect_normal_node(mat, attrs, tex["SoldierRipstop_Normal"], uv, 1.0)
    connect_gear_mask(mat, attrs, tex["SoldierRipstop_Mask"], uv, vcol)
    MEL.connect_material_property(attrs, "", unreal.MaterialProperty.MP_MATERIAL_ATTRIBUTES)
    MEL.recompile_material(mat)
    unreal.EditorAssetLibrary.save_loaded_asset(mat)
    return mat


def scaled_uv(mat):
    tc = graph.node(mat, unreal.MaterialExpressionTextureCoordinate, -1250, 100)
    scale = graph.parameter(mat, SCALAR, "UVScale", 1.0, (-1250, 260))
    mul = graph.node(mat, unreal.MaterialExpressionMultiply, -1040, 160)
    graph.link(tc, "", mul, "A")
    graph.link(scale, "", mul, "B")
    return mul


def connect_gear_base(mat, attrs, default_tex, uv, vcol):
    tex = graph.parameter(mat, TEX, "BaseMap", default_tex, (-820, -240))
    graph.link(uv, "", tex, "UVs")
    tint = graph.parameter(mat, VEC, "Tint", unreal.LinearColor(1, 1, 1, 1), (-820, -40))
    mul = graph.node(mat, unreal.MaterialExpressionMultiply, -440, -160)
    graph.link(tex, "RGB", mul, "A")
    graph.link(tint, "", mul, "B")
    cav = graph.node(mat, unreal.MaterialExpressionMultiply, -160, -220)
    graph.link(mul, "", cav, "A")
    graph.link(vcol, "R", cav, "B")
    graph.link(cav, "", attrs, "BaseColor")


def connect_normal_node(mat, attrs, default_tex, uv, default_scale):
    tex = graph.parameter(mat, TEX, "NormalMap", default_tex, (-840, 160))
    tex.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    if uv:
        graph.link(uv, "", tex, "UVs")
    scale = graph.parameter(mat, SCALAR, "NormalScale", default_scale, (-640, 310))
    xy = mask_ch(mat, (tex, "RGB"), (True, True, False, False), (-620, 160))
    mul = graph.node(mat, unreal.MaterialExpressionMultiply, -440, 180)
    graph.link(xy, "", mul, "A")
    graph.link(scale, "", mul, "B")
    z = mask_ch(mat, (tex, "RGB"), (False, False, True, False), (-440, 310))
    app = graph.node(mat, unreal.MaterialExpressionAppendVector, -240, 200)
    graph.link(mul, "", app, "A")
    graph.link(z, "", app, "B")
    norm = graph.node(mat, unreal.MaterialExpressionNormalize, -60, 200)
    graph.link(app, "", norm, "")
    graph.link(norm, "", attrs, "Normal")


def connect_gear_mask(mat, attrs, default_tex, uv, vcol):
    tex = graph.parameter(mat, TEX, "MaskMap", default_tex, (-840, 520))
    tex.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    graph.link(uv, "", tex, "UVs")
    gloss = graph.parameter(mat, SCALAR, "GlossScale", 0.5, (-640, 680))
    prod = graph.node(mat, unreal.MaterialExpressionMultiply, -440, 560)
    graph.link(tex, "A", prod, "A")
    graph.link(gloss, "", prod, "B")
    inv = graph.node(mat, unreal.MaterialExpressionOneMinus, -240, 560)
    graph.link(prod, "", inv, "")
    graph.link(clamp(mat, inv, 0.08, 0.96, (-60, 560)), "", attrs, "Roughness")
    ao_mul = graph.node(mat, unreal.MaterialExpressionMultiply, -60, 440)
    graph.link(tex, "G", ao_mul, "A")
    graph.link(vcol, "R", ao_mul, "B")
    graph.link(ao_mul, "", attrs, "AmbientOcclusion")
    graph.link(graph.parameter(mat, SCALAR, "Metallic", 0.0, (-60, 720)), "", attrs, "Metallic")
    graph.link(graph.parameter(mat, SCALAR, "ClearCoat", 0.0, (-60, 840)), "", attrs, "ClearCoat")
    graph.link(graph.parameter(mat, SCALAR, "ClearCoatRoughness", 0.25, (-60, 960)), "", attrs, "ClearCoatRoughness")


def mask_ch(mat, src, rgba, at):
    node = graph.node(mat, unreal.MaterialExpressionComponentMask, *at)
    for key, flag in zip(("r", "g", "b", "a"), rgba):
        node.set_editor_property(key, flag)
    graph.link(src[0], src[1], node, "")
    return node


def mul_const(mat, src, val, at):
    node = graph.node(mat, unreal.MaterialExpressionMultiply, *at)
    node.set_editor_property("const_b", val)
    graph.link(src[0], src[1], node, "A")
    return node


def add_const(mat, src, val, at):
    node = graph.node(mat, unreal.MaterialExpressionAdd, *at)
    node.set_editor_property("const_b", val)
    graph.link(src, "", node, "A")
    return node


def clamp(mat, src, lo, hi, at):
    node = graph.node(mat, unreal.MaterialExpressionClamp, *at)
    node.set_editor_property("min_default", lo)
    node.set_editor_property("max_default", hi)
    graph.link(src, "", node, "")
    return node


def make_skin_instance(master, tex):
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    mi = tools.create_asset("MI_PortraitSkin", MATERIALS, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    MEL.set_material_instance_parent(mi, master)
    for p, k in (("BaseMap", "skin_color"), ("NormalMap", "skin_normal"), ("SpecMap", "skin_spec")):
        MEL.set_material_instance_texture_parameter_value(mi, p, tex[k])
    MEL.update_material_instance(mi)
    unreal.EditorAssetLibrary.save_loaded_asset(mi)
    return mi


def make_gear_instance(name, spec, master, tex):
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    mi = tools.create_asset("MI_" + name, MATERIALS, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    MEL.set_material_instance_parent(mi, master)
    prefix = spec[0]
    MEL.set_material_instance_texture_parameter_value(mi, "BaseMap", tex[prefix + "_Albedo"])
    MEL.set_material_instance_texture_parameter_value(mi, "NormalMap", tex[prefix + "_Normal"])
    MEL.set_material_instance_texture_parameter_value(mi, "MaskMap", tex.get(prefix + "_Mask", tex["SoldierPolymer_Mask"]))
    MEL.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(*spec[1], 1.0))
    for param, val in (("UVScale", spec[2]), ("Metallic", spec[3]), ("GlossScale", spec[4]),
                       ("ClearCoat", spec[5]), ("ClearCoatRoughness", spec[6]), ("NormalScale", spec[7])):
        MEL.set_material_instance_scalar_parameter_value(mi, param, val)
    MEL.update_material_instance(mi)
    unreal.EditorAssetLibrary.save_loaded_asset(mi)
    return mi
