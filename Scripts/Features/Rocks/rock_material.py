"""Material of the scanned stones: albedo x tint, normal map, packed mask (G occlusion, A smoothness)."""
import unreal
from Features.Assets import material_graph as graph

MEL = graph.MEL
TEXTURE = unreal.MaterialExpressionTextureSampleParameter2D
SCALAR = unreal.MaterialExpressionScalarParameter
VECTOR = unreal.MaterialExpressionVectorParameter
MAPS = ("BaseMap", "NormalMap", "MaskMap")


def master(folder, defaults):
    """defaults: (albedo, normal, mask) textures the master itself shows."""
    material = graph.create(folder, "M_Rock")
    material.set_editor_property("used_with_nanite", True)
    material.set_editor_property("used_with_instanced_static_meshes", True)
    albedo, normal, mask = defaults
    moss = moss_mask(material, -900, -560)
    color(material, albedo, moss)
    bump(material, normal, moss)
    finish(material, mask, moss)
    MEL.recompile_material(material)
    unreal.EditorAssetLibrary.save_loaded_asset(material)
    return material


def moss_mask(material, x, y):
    """World-up velvety moss mask (0 on dry TestGround stones, >0 on mossy Garden boulders)."""
    wn = graph.node(material, unreal.MaterialExpressionVertexNormalWS, x, y)
    nz = graph.node(material, unreal.MaterialExpressionComponentMask, x + 180, y)
    for ch, flag in zip(("r", "g", "b", "a"), (False, False, True, False)):
        nz.set_editor_property(ch, flag)
    graph.link(wn, "", nz, "")
    sub = graph.node(material, unreal.MaterialExpressionSubtract, x + 320, y)
    sub.set_editor_property("const_b", 0.36)
    graph.link(nz, "", sub, "A")
    sharp = graph.node(material, unreal.MaterialExpressionMultiply, x + 460, y)
    sharp.set_editor_property("const_b", 2.8)
    graph.link(sub, "", sharp, "A")
    up = graph.node(material, unreal.MaterialExpressionSaturate, x + 600, y)
    graph.link(sharp, "", up, "")
    amt = graph.parameter(material, SCALAR, "MossAmount", 0.0, (x + 600, y + 110))
    out = graph.node(material, unreal.MaterialExpressionMultiply, x + 760, y)
    graph.link(up, "", out, "A")
    graph.link(amt, "", out, "B")
    return out


def color(material, albedo, moss):
    base = graph.parameter(material, TEXTURE, "BaseMap", albedo, (-900, -300))
    tint = graph.parameter(material, VECTOR, "Tint", unreal.LinearColor(1, 1, 1, 1), (-900, -50))
    product = graph.node(material, unreal.MaterialExpressionMultiply, -500, -200)
    graph.link(base, "RGB", product, "A")
    graph.link(tint, "", product, "B")
    moss_tex = graph.parameter(material, TEXTURE, "MossBaseMap", albedo, (-500, -400))
    moss_col = graph.node(material, unreal.MaterialExpressionMultiply, -240, -360)
    moss_tint = graph.parameter(material, VECTOR, "MossTint", unreal.LinearColor(0.75, 0.98, 0.52, 1), (-500, -520))
    graph.link(moss_tex, "RGB", moss_col, "A")
    graph.link(moss_tint, "", moss_col, "B")
    blend = graph.node(material, unreal.MaterialExpressionLinearInterpolate, 40, -240)
    graph.link(product, "", blend, "A")
    graph.link(moss_col, "", blend, "B")
    graph.link(moss, "", blend, "Alpha")
    MEL.connect_material_property(blend, "", unreal.MaterialProperty.MP_BASE_COLOR)


def bump(material, normal, moss):
    texture = graph.parameter(material, TEXTURE, "NormalMap", normal, (-900, 200))
    texture.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    moss_n = graph.parameter(material, TEXTURE, "MossNormalMap", normal, (-900, 380))
    moss_n.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    blend = graph.node(material, unreal.MaterialExpressionLinearInterpolate, -200, 240)
    graph.link(texture, "RGB", blend, "A")
    graph.link(moss_n, "RGB", blend, "B")
    graph.link(moss, "", blend, "Alpha")
    MEL.connect_material_property(blend, "", unreal.MaterialProperty.MP_NORMAL)


def finish(material, mask, moss):
    """Occlusion from G; roughness = 1 - smoothness (A) x Gloss, matte where mossy."""
    texture = graph.parameter(material, TEXTURE, "MaskMap", mask, (-900, 620))
    texture.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    gloss = graph.parameter(material, SCALAR, "Gloss", 0.6, (-900, 840))     # dust dulls the scans' sheen
    smooth = graph.node(material, unreal.MaterialExpressionMultiply, -500, 680)
    graph.link(texture, "A", smooth, "A")
    graph.link(gloss, "", smooth, "B")
    rough = graph.node(material, unreal.MaterialExpressionOneMinus, -300, 680)
    graph.link(smooth, "", rough, "")
    moss_r = graph.node(material, unreal.MaterialExpressionConstant, -300, 820)
    moss_r.set_editor_property("r", 0.90)
    final_r = graph.node(material, unreal.MaterialExpressionLinearInterpolate, -80, 720)
    graph.link(rough, "", final_r, "A")
    graph.link(moss_r, "", final_r, "B")
    graph.link(moss, "", final_r, "Alpha")
    MEL.connect_material_property(final_r, "", unreal.MaterialProperty.MP_ROUGHNESS)
    MEL.connect_material_property(texture, "G", unreal.MaterialProperty.MP_AMBIENT_OCCLUSION)


def instance(folder, name, textures, parent):
    """MI_<name> with the rock's (albedo, normal, mask) textures."""
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    factory = unreal.MaterialInstanceConstantFactoryNew()
    material = tools.create_asset("MI_" + name, folder, unreal.MaterialInstanceConstant, factory)
    MEL.set_material_instance_parent(material, parent)
    for parameter, texture in zip(MAPS, textures):
        MEL.set_material_instance_texture_parameter_value(material, parameter, texture)
    MEL.update_material_instance(material)
    unreal.EditorAssetLibrary.save_loaded_asset(material)
    return material
