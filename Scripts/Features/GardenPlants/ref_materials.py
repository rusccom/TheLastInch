"""Reference Image/Map/1.png PBR materials: alpha-masked SSS M_RefFoliage, glossy M_RefSolid, 3-layer M_RefTerrain."""
import os
import unreal
from Features import project
from Features.Assets import material_graph as graph
from Features.Assets.texture_import import import_texture
from Features.Foliage import foliage_bend
from Features.GardenPlants import terrain_material

MEL = graph.MEL
TEX = unreal.MaterialExpressionTextureSampleParameter2D
SCALAR = unreal.MaterialExpressionScalarParameter
VEC = unreal.MaterialExpressionVectorParameter
CONTENT = "/Game/Features/GardenPlants"
MATERIALS = CONTENT + "/Materials"
SURFACES = CONTENT + "/Surfaces"
TEX_DIR = os.path.join(project.ART, "Maps", "Garden", "RefAssets", "Textures")

# (kind, albedo_file, normal_file, mask_file, tint, extra)
MAT_SPECS = {
    "RefCarrotRoot": ("solid", "RefCarrotRoot_Albedo", "RefCarrotRoot_Normal", "RefCarrotRoot_Mask", (1.0, 0.95, 0.90), {"ClearCoat": 0.22, "ClearCoatRoughness": 0.30, "Gloss": 1.0}),
    "RefCarrotFrond": ("foliage", "RefCarrotFrond_Albedo", "RefCarrotFrond_Normal", "RefCarrotFrond_Mask", (0.95, 1.05, 0.85), {"SubsurfaceStrength": 0.72, "SubsurfaceTint": (0.78, 1.0, 0.22)}),
    "RefStem": ("solid", "RefMoss_Albedo", "RefMoss_Normal", "RefMoss_Mask", (0.82, 1.15, 0.72), {"ClearCoat": 0.08, "ClearCoatRoughness": 0.42, "Gloss": 0.85}),
    "RefTomatoLeaf": ("foliage", "RefTomatoLeaf_Albedo", "RefTomatoLeaf_Normal", "RefTomatoLeaf_Mask", (0.92, 1.02, 0.88), {"SubsurfaceStrength": 0.65, "SubsurfaceTint": (0.70, 1.0, 0.22)}),
    "RefTomatoRipe": ("solid", "RefTomatoRipe_Albedo", "RefTomato_Normal", "RefTomato_Mask", (1.0, 0.95, 0.92), {"ClearCoat": 0.85, "ClearCoatRoughness": 0.14, "Gloss": 1.05}),
    "RefTomatoGreen": ("solid", "RefTomatoGreen_Albedo", "RefTomato_Normal", "RefTomato_Mask", (0.98, 1.0, 0.92), {"ClearCoat": 0.70, "ClearCoatRoughness": 0.18, "Gloss": 1.0}),
    "RefChardLeaf": ("foliage", "RefChardLeaf_Albedo", "RefChardLeaf_Normal", "RefChardLeaf_Mask", (1.0, 1.0, 0.96), {"SubsurfaceStrength": 0.68, "SubsurfaceTint": (0.85, 0.92, 0.28)}),
    "RefLettuceGreen": ("foliage", "RefLettuceGreen_Albedo", "RefLettuce_Normal", "RefLettuce_Mask", (1.0, 1.05, 0.90), {"SubsurfaceStrength": 0.75, "SubsurfaceTint": (0.85, 1.0, 0.30), "BendStrength": 0.85}),
    "RefLettuceRed": ("foliage", "RefLettuceRed_Albedo", "RefLettuce_Normal", "RefLettuce_Mask", (1.0, 0.96, 0.94), {"SubsurfaceStrength": 0.65, "SubsurfaceTint": (0.95, 0.42, 0.28)}),
    "RefSquashLeaf": ("foliage", "RefSquashLeaf_Albedo", "RefSquashLeaf_Normal", "RefSquashLeaf_Mask", (0.96, 1.04, 0.88), {"SubsurfaceStrength": 0.78, "SubsurfaceTint": (0.82, 1.0, 0.22)}),
    "RefSquashRind": ("solid", "RefSquashRind_Albedo", "RefSquashRind_Normal", "RefSquashRind_Mask", (1.0, 1.0, 0.95), {"ClearCoat": 0.26, "ClearCoatRoughness": 0.32, "Gloss": 0.95}),
    "RefSquashFlower": ("foliage_opaque", "RefSquashFlower_Albedo", "RefSquashFlower_Normal", "RefSquashFlower_Mask", (1.05, 1.0, 0.88), {"SubsurfaceStrength": 0.88, "SubsurfaceTint": (1.0, 0.68, 0.10)}),
    "RefBoulder": ("solid", "RefBoulder_Albedo", "RefBoulder_Normal", "RefBoulder_Mask", (0.95, 0.94, 0.90), {"ClearCoat": 0.0, "ClearCoatRoughness": 0.55, "Gloss": 0.72}),
    "RefMoss": ("solid", "RefMoss_Albedo", "RefMoss_Normal", "RefMoss_Mask", (0.96, 1.06, 0.86), {"ClearCoat": 0.0, "ClearCoatRoughness": 0.60, "Gloss": 0.65}),
    "RefPoppyStem": ("foliage_opaque", "RefMoss_Albedo", "RefMoss_Normal", "RefMoss_Mask", (0.82, 1.15, 0.72), {"SubsurfaceStrength": 0.22, "SubsurfaceTint": (0.65, 0.95, 0.25), "WindStrength": 4.0, "BendStrength": 1.0, "HasStalkUV": 1.0}),
    "RefPoppy": ("foliage_opaque", "RefPoppy_Albedo", "RefLettuce_Normal", "RefLettuce_Mask", (1.05, 0.95, 0.90), {"SubsurfaceStrength": 0.92, "SubsurfaceTint": (1.0, 0.26, 0.06), "WindStrength": 4.0, "BendStrength": 1.0, "HasStalkUV": 1.0}),
    "RefPoppyCenter": ("foliage_opaque", "RefSoilBank_Albedo", "RefSoilBank_Normal", "RefSoilBank_Mask", (0.35, 0.32, 0.25), {"SubsurfaceStrength": 0.0, "Gloss": 0.5, "WindStrength": 4.0, "BendStrength": 1.0, "HasStalkUV": 1.0}),
    "RefLupine": ("foliage_opaque", "RefLupine_Albedo", "RefLettuce_Normal", "RefLettuce_Mask", (1.02, 0.96, 1.08), {"SubsurfaceStrength": 0.72, "SubsurfaceTint": (0.62, 0.36, 1.0), "WindStrength": 6.5}),
    "RefGrass": ("foliage", "RefGrass_Albedo", "RefGrass_Normal", "RefGrass_Mask", (0.96, 1.05, 0.88), {"SubsurfaceStrength": 0.76, "SubsurfaceTint": (0.80, 1.0, 0.24), "WindStrength": 4.2, "BendStrength": 1.0}),
    "RefSoilBank": ("solid", "RefSoilBank_Albedo", "RefSoilBank_Normal", "RefSoilBank_Mask", (0.95, 0.92, 0.88), {"ClearCoat": 0.0, "ClearCoatRoughness": 0.6, "Gloss": 0.55}),
}


def build():
    """Import all reference botanical/soil maps, compile masters, and return all material instances."""
    cache = {}
    def load(name, role):
        if name not in cache:
            cache[name] = import_texture(os.path.join(TEX_DIR, name + ".png"), SURFACES, role)
        return cache[name]

    bend_assets = foliage_bend.ensure_assets()
    masters = {
        "foliage": build_foliage_master("M_RefFoliage", True, (load("RefSquashLeaf_Albedo", "color"), load("RefSquashLeaf_Normal", "normal"), load("RefSquashLeaf_Mask", "mask")), bend_assets),
        "foliage_opaque": build_foliage_master("M_RefPetal", False, (load("RefPoppy_Albedo", "color"), load("RefLettuce_Normal", "normal"), load("RefLettuce_Mask", "mask")), bend_assets),
        "solid": build_solid_master("M_RefSolid", (load("RefCarrotRoot_Albedo", "color"), load("RefCarrotRoot_Normal", "normal"), load("RefCarrotRoot_Mask", "mask"))),
    }
    out = {k: make_inst(k, s, masters[s[0]], (load(s[1], "color"), load(s[2], "normal"), load(s[3], "mask"))) for k, s in MAT_SPECS.items()}
    out["RefTerrainSoil"] = terrain_material.build(MATERIALS, load)
    return out


def build_foliage_master(name, masked, defaults, mpc):
    mat = graph.create(MATERIALS, name)
    mat.set_editor_property("use_material_attributes", True)
    mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
    mat.set_editor_property("two_sided", True)
    mat.set_editor_property("tangent_space_normal", False)
    mat.set_editor_property("used_with_instanced_static_meshes", True)
    if masked:
        mat.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED)
        mat.set_editor_property("opacity_mask_clip_value", 0.38)
    attrs = graph.node(mat, unreal.MaterialExpressionMakeMaterialAttributes, 480, 180)
    tex_b = graph.parameter(mat, TEX, "BaseMap", defaults[0], (-860, -240))
    base = connect_base(mat, attrs, tex_b)
    if masked:
        graph.link(tex_b, "A", attrs, "OpacityMask")
    bend_interp = connect_motion(mat, attrs, mpc, use_height_wind=not masked)
    connect_foliage_normal(mat, attrs, defaults[1], bend_interp)
    connect_mask(mat, attrs, defaults[2])
    connect_sss(mat, attrs, base)
    MEL.connect_material_property(attrs, "", unreal.MaterialProperty.MP_MATERIAL_ATTRIBUTES)
    MEL.recompile_material(mat)
    unreal.EditorAssetLibrary.save_loaded_asset(mat)
    return mat


def build_solid_master(name, defaults):
    mat = graph.create(MATERIALS, name)
    mat.set_editor_property("use_material_attributes", True)
    mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_CLEAR_COAT)
    mat.set_editor_property("used_with_nanite", True)
    mat.set_editor_property("used_with_instanced_static_meshes", True)
    attrs = graph.node(mat, unreal.MaterialExpressionMakeMaterialAttributes, 480, 180)
    tex_b = graph.parameter(mat, TEX, "BaseMap", defaults[0], (-860, -240))
    connect_base(mat, attrs, tex_b)
    connect_normal(mat, attrs, defaults[1])
    connect_mask(mat, attrs, defaults[2])
    graph.link(graph.parameter(mat, SCALAR, "ClearCoat", 0.1, (-200, 820)), "", attrs, "ClearCoat")
    graph.link(graph.parameter(mat, SCALAR, "ClearCoatRoughness", 0.32, (-200, 940)), "", attrs, "ClearCoatRoughness")
    MEL.connect_material_property(attrs, "", unreal.MaterialProperty.MP_MATERIAL_ATTRIBUTES)
    MEL.recompile_material(mat)
    unreal.EditorAssetLibrary.save_loaded_asset(mat)
    return mat


def connect_base(mat, attrs, tex_b):
    tint = graph.parameter(mat, VEC, "Tint", unreal.LinearColor(1, 1, 1, 1), (-860, -20))
    vcol = graph.node(mat, unreal.MaterialExpressionVertexColor, -860, -440)
    m1 = graph.node(mat, unreal.MaterialExpressionMultiply, -480, -180)
    graph.link(tex_b, "RGB", m1, "A")
    graph.link(tint, "", m1, "B")
    m2 = graph.node(mat, unreal.MaterialExpressionMultiply, -220, -240)
    graph.link(m1, "", m2, "A")
    graph.link(vcol, "R", m2, "B")
    graph.link(m2, "", attrs, "BaseColor")
    return m2


def connect_normal(mat, attrs, def_nrm):
    tex = graph.parameter(mat, TEX, "NormalMap", def_nrm, (-860, 180))
    tex.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    graph.link(tex, "RGB", attrs, "Normal")


def connect_foliage_normal(mat, attrs, def_nrm, bend_interp):
    tex = graph.parameter(mat, TEX, "NormalMap", def_nrm, (-860, 180))
    tex.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    rot = foliage_bend.rotate_world_normal(mat, tex, bend_interp, (-540, 180))
    graph.link(rot, "", attrs, "Normal")


def connect_mask(mat, attrs, def_msk):
    tex = graph.parameter(mat, TEX, "MaskMap", def_msk, (-860, 500))
    tex.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    gloss = graph.parameter(mat, SCALAR, "Gloss", 0.9, (-620, 640))
    mul = graph.node(mat, unreal.MaterialExpressionMultiply, -420, 540)
    graph.link(tex, "A", mul, "A")
    graph.link(gloss, "", mul, "B")
    inv = graph.node(mat, unreal.MaterialExpressionOneMinus, -220, 540)
    graph.link(mul, "", inv, "")
    cl = graph.node(mat, unreal.MaterialExpressionClamp, -40, 540)
    cl.set_editor_property("min_default", 0.10)
    cl.set_editor_property("max_default", 0.96)
    graph.link(inv, "", cl, "")
    graph.link(cl, "", attrs, "Roughness")
    graph.link(tex, "G", attrs, "AmbientOcclusion")


def connect_sss(mat, attrs, base):
    tint = graph.parameter(mat, VEC, "SubsurfaceTint", unreal.LinearColor(0.8, 1.0, 0.25, 1.0), (-500, 820))
    strength = graph.parameter(mat, SCALAR, "SubsurfaceStrength", 0.72, (-500, 960))
    m1 = graph.node(mat, unreal.MaterialExpressionMultiply, -240, 820)
    graph.link(base, "", m1, "A")
    graph.link(tint, "", m1, "B")
    m2 = graph.node(mat, unreal.MaterialExpressionMultiply, -40, 860)
    graph.link(m1, "", m2, "A")
    graph.link(strength, "", m2, "B")
    graph.link(m2, "", attrs, "SubsurfaceColor")


def connect_motion(mat, attrs, mpc, use_height_wind):
    """Combine gentle breeze sway with true 3D GPU vehicle bend WPO and return VertexInterpolator(BendInfo)."""
    bend, interp, wp, root = foliage_bend.connect_bend(mat, mpc)
    phase = wind_phase(mat, -900, 1140)
    wave = graph.node(mat, unreal.MaterialExpressionSine, -440, 1140)
    wave.set_editor_property("period", 3.6)
    graph.link(phase, "", wave, "")
    amp = height_wind_weight(mat, wp, root, (-700, 1300)) if use_height_wind else wind_weight(mat, -700, 1300)
    disp = graph.node(mat, unreal.MaterialExpressionMultiply, -200, 1180)
    graph.link(wave, "", disp, "A")
    graph.link(amp, "", disp, "B")
    axis = graph.node(mat, unreal.MaterialExpressionConstant3Vector, -200, 1340)
    axis.set_editor_property("constant", unreal.LinearColor(0.85, 0.52, 0.14, 1.0))
    wind = graph.node(mat, unreal.MaterialExpressionMultiply, 40, 1220)
    graph.link(disp, "", wind, "A")
    graph.link(axis, "", wind, "B")
    total = graph.node(mat, unreal.MaterialExpressionAdd, 240, 1320)
    graph.link(wind, "", total, "A")
    graph.link(bend, "", total, "B")
    graph.link(total, "", attrs, "WorldPositionOffset")
    return interp


def height_wind_weight(mat, wp, root, at):
    """Height-based sway pinned at RootPos.z so stem, seed pod and petals never separate."""
    x, y = at
    diff = graph.node(mat, unreal.MaterialExpressionSubtract, x, y)
    graph.link(wp, "", diff, "A")
    graph.link(root, "", diff, "B")
    hz = mask_channel(mat, diff, (False, False, True, False), (x + 140, y))
    norm = graph.node(mat, unreal.MaterialExpressionDivide, x + 260, y)
    norm.set_editor_property("const_b", 280.0)
    graph.link(hz, "", norm, "A")
    cl = graph.node(mat, unreal.MaterialExpressionSaturate, x + 380, y)
    graph.link(norm, "", cl, "")
    strength = graph.parameter(mat, SCALAR, "WindStrength", 4.5, (x + 380, y + 120))
    mul = graph.node(mat, unreal.MaterialExpressionMultiply, x + 520, y)
    graph.link(cl, "", mul, "A")
    graph.link(strength, "", mul, "B")
    return mul


def wind_phase(mat, x, y):
    t = graph.node(mat, unreal.MaterialExpressionTime, x, y)
    wp = graph.node(mat, unreal.MaterialExpressionWorldPosition, x, y + 100)
    wx = mask_channel(mat, wp, (True, False, False, False), (x + 180, y + 100))
    scaled = graph.node(mat, unreal.MaterialExpressionDivide, x + 310, y + 100)
    scaled.set_editor_property("const_b", 380.0)
    graph.link(wx, "", scaled, "A")
    add = graph.node(mat, unreal.MaterialExpressionAdd, x + 440, y)
    graph.link(t, "", add, "A")
    graph.link(scaled, "", add, "B")
    return add


def wind_weight(mat, x, y):
    tc = graph.node(mat, unreal.MaterialExpressionTextureCoordinate, x, y)
    v_ch = mask_channel(mat, tc, (False, True, False, False), (x + 160, y))
    tip = graph.node(mat, unreal.MaterialExpressionOneMinus, x + 300, y)
    graph.link(v_ch, "", tip, "")
    strength = graph.parameter(mat, SCALAR, "WindStrength", 4.5, (x + 300, y + 120))
    mul = graph.node(mat, unreal.MaterialExpressionMultiply, x + 460, y)
    graph.link(tip, "", mul, "A")
    graph.link(strength, "", mul, "B")
    return mul


def mask_channel(mat, src, rgba, at):
    node = graph.node(mat, unreal.MaterialExpressionComponentMask, *at)
    for ch, flag in zip(("r", "g", "b", "a"), rgba):
        node.set_editor_property(ch, flag)
    graph.link(src, "", node, "")
    return node


def make_inst(name, spec, master, maps):
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    mi = tools.create_asset("MI_" + name, MATERIALS, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    MEL.set_material_instance_parent(mi, master)
    for p, t in zip(("BaseMap", "NormalMap", "MaskMap"), maps):
        MEL.set_material_instance_texture_parameter_value(mi, p, t)
    MEL.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(*spec[4], 1.0))
    for p, v in spec[5].items():
        if isinstance(v, tuple):
            MEL.set_material_instance_vector_parameter_value(mi, p, unreal.LinearColor(*v, 1.0))
        else:
            MEL.set_material_instance_scalar_parameter_value(mi, p, v)
    MEL.update_material_instance(mi)
    unreal.EditorAssetLibrary.save_loaded_asset(mi)
    return mi
