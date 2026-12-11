"""Production PBR materials for ant-scale MicroProps: metallic/detail-normal M_MicroPBR + GPU-bend foliage instances."""
import os
import unreal
from Features import project
from Features.Assets import material_graph as graph
from Features.Assets.texture_import import import_texture
from Features.GardenPlants import ref_materials

MEL = graph.MEL
TEX = unreal.MaterialExpressionTextureSampleParameter2D
SCALAR = unreal.MaterialExpressionScalarParameter
VEC = unreal.MaterialExpressionVectorParameter
CONTENT = "/Game/Features/MicroProps"
MATERIALS = CONTENT + "/Materials"
SURFACES = CONTENT + "/Surfaces"
TEX_DIR = os.path.join(project.ART, "Features", "MicroProps", "Textures")

DETAIL_BLEND_HLSL = """
float3 d = float3(DetailN.xy * DetailStr, 1.0);
return normalize(float3(BaseN.xy + d.xy, max(BaseN.z, 0.01)));
""".strip()

# name: (master_key, tex_prefix, tint_rgb, extra_params)
SOLID_SPECS = {
    "MicroAcornNut": ("solid", "MicroAcornNut", (1.02, 0.96, 0.90), {"RoughnessScale": 0.85, "DetailTile": 6.0, "DetailStrength": 0.25}),
    "MicroAcornCap": ("solid", "MicroAcornCap", (0.98, 0.94, 0.88), {"RoughnessScale": 1.05, "DetailTile": 8.0, "DetailStrength": 0.45}),
    "MicroBottleCap": ("solid", "MicroBottleCap", (1.02, 0.98, 0.96), {"MetallicScale": 1.0, "RoughnessScale": 0.88, "DetailTile": 10.0, "DetailStrength": 0.22}),
    "MicroMushroomCap": ("solid", "MicroMushroomCap", (1.02, 0.98, 0.94), {"RoughnessScale": 0.95, "DetailTile": 7.0, "DetailStrength": 0.30}),
    "MicroMushroomGills": ("twosided", "MicroMushroomGills", (1.02, 0.99, 0.94), {"RoughnessScale": 1.0, "DetailTile": 6.0, "DetailStrength": 0.20}),
    "MicroMushroomStalk": ("solid", "MicroMushroomStalk", (1.0, 0.98, 0.95), {"RoughnessScale": 1.0, "DetailTile": 8.0, "DetailStrength": 0.35}),
    "MicroFallenLeaf": ("twosided", "MicroFallenLeaf", (1.04, 0.96, 0.88), {"RoughnessScale": 0.95, "DetailTile": 8.0, "DetailStrength": 0.40}),
    "MicroBark": ("solid", "MicroBark", (0.96, 0.92, 0.88), {"RoughnessScale": 1.05, "DetailTile": 7.0, "DetailStrength": 0.55}),
    "MicroWoodCore": ("solid", "MicroWoodCore", (1.04, 0.98, 0.90), {"RoughnessScale": 0.95, "DetailTile": 6.0, "DetailStrength": 0.35}),
}

# name: (tex_prefix, tint_rgb, extra_params) — inherits M_RefPetal for full 3D GPU bend + OBB exclusion
FOLIAGE_SPECS = {
    "MicroGrassBlade": ("MicroGrassBlade", (0.96, 1.06, 0.86), {"Gloss": 0.95, "SubsurfaceStrength": 0.82, "SubsurfaceTint": (0.80, 1.0, 0.22), "WindStrength": 12.0, "BendStrength": 1.0, "HasStalkUV": 1.0}),
    "MicroPoppyPetal": ("MicroPoppyPetal", (1.06, 0.96, 0.92), {"Gloss": 0.85, "SubsurfaceStrength": 0.94, "SubsurfaceTint": (1.0, 0.26, 0.05), "WindStrength": 4.0, "BendStrength": 1.0, "HasStalkUV": 1.0}),
    "MicroPoppyStem": ("MicroPoppyStem", (0.94, 1.06, 0.88), {"Gloss": 0.80, "SubsurfaceStrength": 0.28, "SubsurfaceTint": (0.68, 0.96, 0.26), "WindStrength": 4.0, "BendStrength": 1.0, "HasStalkUV": 1.0}),
}


def build():
    """Import all MicroProps PBR textures, compile solid masters, and return {slot_name: MaterialInstance}."""
    cache = {}
    def load(name, role):
        if name not in cache:
            cache[name] = import_texture(os.path.join(TEX_DIR, name + ".png"), SURFACES, role)
        return cache[name]

    defs = (load("MicroAcornNut_Albedo", "color"), load("MicroAcornNut_Normal", "normal"),
            load("MicroAcornNut_Mask", "mask"), load("MicroDetail_Normal", "normal"))
    masters = {"solid": build_pbr_master("M_MicroPBR", defs, False),
               "twosided": build_pbr_master("M_MicroPBRTwoSided", defs, True)}
    return build_instances(load, masters)


def build_instances(load, masters):
    out = {}
    for name, (mk, prefix, tint, extra) in SOLID_SPECS.items():
        maps = (load(prefix + "_Albedo", "color"), load(prefix + "_Normal", "normal"), load(prefix + "_Mask", "mask"))
        out[name] = make_inst(name, masters[mk], maps, tint, extra)
    petal = unreal.load_asset(ref_materials.MATERIALS + "/M_RefPetal")
    for name, (prefix, tint, extra) in FOLIAGE_SPECS.items():
        maps = (load(prefix + "_Albedo", "color"), load(prefix + "_Normal", "normal"), load(prefix + "_Mask", "mask"))
        out[name] = make_inst(name, petal, maps, tint, extra)
    center = unreal.load_asset(ref_materials.MATERIALS + "/MI_RefPoppyCenter")
    if center:
        out["RefPoppyCenter"] = center
    return out


def build_pbr_master(name, defaults, two_sided):
    """Metallic/Roughness/AO + VertexColor AO + PerInstanceRandom tint + tiled DetailNormal master."""
    mat = graph.create(MATERIALS, name)
    mat.set_editor_property("use_material_attributes", True)
    mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_DEFAULT_LIT)
    mat.set_editor_property("two_sided", two_sided)
    mat.set_editor_property("used_with_nanite", True)
    mat.set_editor_property("used_with_instanced_static_meshes", True)
    attrs = graph.node(mat, unreal.MaterialExpressionMakeMaterialAttributes, 520, 180)
    connect_color(mat, attrs, defaults[0])
    connect_normals(mat, attrs, defaults[1], defaults[3])
    connect_mask(mat, attrs, defaults[2])
    MEL.connect_material_property(attrs, "", unreal.MaterialProperty.MP_MATERIAL_ATTRIBUTES)
    MEL.recompile_material(mat)
    unreal.EditorAssetLibrary.save_loaded_asset(mat)
    return mat


def connect_color(mat, attrs, def_alb):
    tex = graph.parameter(mat, TEX, "BaseMap", def_alb, (-920, -260))
    tint = graph.parameter(mat, VEC, "Tint", unreal.LinearColor(1, 1, 1, 1), (-920, -40))
    vcol = graph.node(mat, unreal.MaterialExpressionVertexColor, -920, -440)
    m1 = graph.node(mat, unreal.MaterialExpressionMultiply, -580, -200)
    graph.link(tex, "RGB", m1, "A")
    graph.link(tint, "", m1, "B")
    m2 = graph.node(mat, unreal.MaterialExpressionMultiply, -360, -260)
    graph.link(m1, "", m2, "A")
    graph.link(vcol, "R", m2, "B")
    rand = graph.node(mat, unreal.MaterialExpressionPerInstanceRandom, -580, -40)
    var = graph.node(mat, unreal.MaterialExpressionLinearInterpolate, -360, -60)
    var.set_editor_property("const_a", 0.92)
    var.set_editor_property("const_b", 1.08)
    graph.link(rand, "", var, "Alpha")
    out = graph.node(mat, unreal.MaterialExpressionMultiply, -120, -200)
    graph.link(m2, "", out, "A")
    graph.link(var, "", out, "B")
    graph.link(out, "", attrs, "BaseColor")


def connect_normals(mat, attrs, def_nrm, def_detail):
    base = graph.parameter(mat, TEX, "NormalMap", def_nrm, (-920, 140))
    base.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    tc = graph.node(mat, unreal.MaterialExpressionTextureCoordinate, -1180, 360)
    tile = graph.parameter(mat, SCALAR, "DetailTile", 6.0, (-1180, 480))
    uv = graph.node(mat, unreal.MaterialExpressionMultiply, -1000, 380)
    graph.link(tc, "", uv, "A")
    graph.link(tile, "", uv, "B")
    det = graph.parameter(mat, TEX, "DetailNormal", def_detail, (-800, 340))
    det.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    graph.link(uv, "", det, "UVs")
    dstr = graph.parameter(mat, SCALAR, "DetailStrength", 0.35, (-520, 440))
    blend = custom_normal_blend(mat, base, det, dstr, (-320, 220))
    graph.link(blend, "", attrs, "Normal")


def custom_normal_blend(mat, base, det, dstr, at):
    node = graph.node(mat, unreal.MaterialExpressionCustom, *at)
    node.set_editor_property("description", "BlendDetailNormal")
    node.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    node.set_editor_property("code", DETAIL_BLEND_HLSL)
    inputs = []
    for name in ("BaseN", "DetailN", "DetailStr"):
        inp = unreal.CustomInput()
        inp.set_editor_property("input_name", name)
        inputs.append(inp)
    node.set_editor_property("inputs", inputs)
    graph.link(base, "RGB", node, "BaseN")
    graph.link(det, "RGB", node, "DetailN")
    graph.link(dstr, "", node, "DetailStr")
    return node


def connect_mask(mat, attrs, def_msk):
    tex = graph.parameter(mat, TEX, "MaskMap", def_msk, (-920, 620))
    tex.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    m_sc = graph.parameter(mat, SCALAR, "MetallicScale", 1.0, (-680, 560))
    met = graph.node(mat, unreal.MaterialExpressionMultiply, -440, 580)
    graph.link(tex, "R", met, "A")
    graph.link(m_sc, "", met, "B")
    met_cl = graph.node(mat, unreal.MaterialExpressionSaturate, -220, 580)
    graph.link(met, "", met_cl, "")
    graph.link(met_cl, "", attrs, "Metallic")
    r_sc = graph.parameter(mat, SCALAR, "RoughnessScale", 1.0, (-680, 740))
    rmul = graph.node(mat, unreal.MaterialExpressionMultiply, -440, 720)
    graph.link(tex, "B", rmul, "A")
    graph.link(r_sc, "", rmul, "B")
    rcl = graph.node(mat, unreal.MaterialExpressionClamp, -220, 720)
    rcl.set_editor_property("min_default", 0.08)
    rcl.set_editor_property("max_default", 0.96)
    graph.link(rmul, "", rcl, "")
    graph.link(rcl, "", attrs, "Roughness")
    graph.link(tex, "G", attrs, "AmbientOcclusion")


def make_inst(name, master, maps, tint, extra):
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    mi = tools.create_asset("MI_" + name, MATERIALS, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    MEL.set_material_instance_parent(mi, master)
    for param, tex in zip(("BaseMap", "NormalMap", "MaskMap"), maps):
        MEL.set_material_instance_texture_parameter_value(mi, param, tex)
    MEL.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(*tint, 1.0))
    for param, val in extra.items():
        if isinstance(val, tuple):
            MEL.set_material_instance_vector_parameter_value(mi, param, unreal.LinearColor(*val, 1.0))
        else:
            MEL.set_material_instance_scalar_parameter_value(mi, param, val)
    MEL.update_material_instance(mi)
    unreal.EditorAssetLibrary.save_loaded_asset(mi)
    return mi
