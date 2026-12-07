"""Landscape material that height-blends painted layers (SoilLook) in material-attributes mode.
Every layer samples world-aligned UVs, so tiling is in metres whatever the landscape scale."""
import unreal
from Features.Assets.material_graph import MEL, create, node

ROW = 700   # node graph spacing between layers


def build(folder, name, looks):
    material = create(folder, name)
    material.set_editor_property("use_material_attributes", True)
    blend = node(material, unreal.MaterialExpressionLandscapeLayerBlend, 1800, 0)
    blend.set_editor_property("layers", [blend_input(look.name, i == 0) for i, look in enumerate(looks)])
    ground = world_xy(material)
    for i, look in enumerate(looks):
        attributes, mask = surface(material, ground, look, i * ROW)
        MEL.connect_material_expressions(attributes, "", blend, "Layer " + look.name)
        MEL.connect_material_expressions(mask, "B", blend, "Height " + look.name)
    MEL.connect_material_property(blend, "", unreal.MaterialProperty.MP_MATERIAL_ATTRIBUTES)
    MEL.recompile_material(material)
    unreal.EditorAssetLibrary.save_loaded_asset(material)
    return material


def blend_input(name, first):
    layer = unreal.LayerBlendInput()
    layer.set_editor_property("layer_name", name)
    layer.set_editor_property("blend_type", unreal.LandscapeLayerBlendType.LB_HEIGHT_BLEND)
    layer.set_editor_property("preview_weight", 1.0 if first else 0.0)
    return layer


def world_xy(material):
    position = node(material, unreal.MaterialExpressionWorldPosition, -1400, 0)
    xy = node(material, unreal.MaterialExpressionComponentMask, -1200, 0)
    xy.set_editor_property("r", True)
    xy.set_editor_property("g", True)
    MEL.connect_material_expressions(position, "", xy, "")
    return xy


def surface(material, ground, look, y):
    """Material attributes of one layer and its mask sampler (B = height)."""
    uv = node(material, unreal.MaterialExpressionDivide, -1000, y)
    uv.set_editor_property("const_b", look.tile * 100)
    MEL.connect_material_expressions(ground, "", uv, "A")
    color = sample(material, look.name + "Color", look.color, uv, y)
    normal = sample(material, look.name + "Normal", look.normal, uv, y + 220)
    mask = sample(material, look.name + "Mask", look.mask, uv, y + 440)
    attributes = node(material, unreal.MaterialExpressionMakeMaterialAttributes, 1200, y)
    MEL.connect_material_expressions(tinted(material, color, look.tint, y), "", attributes, "BaseColor")
    MEL.connect_material_expressions(normal, "RGB", attributes, "Normal")
    MEL.connect_material_expressions(roughness(material, mask, look.gloss, y), "", attributes, "Roughness")
    MEL.connect_material_expressions(mask, "G", attributes, "AmbientOcclusion")
    return attributes, mask


SAMPLERS = {
    "Color": unreal.MaterialSamplerType.SAMPLERTYPE_COLOR,
    "Normal": unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL,
    "Mask": unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR,
}


def sample(material, parameter, texture, uv, y):
    kind = next(k for k in SAMPLERS if parameter.endswith(k))
    expression = node(material, unreal.MaterialExpressionTextureSampleParameter2D, -700, y)
    expression.set_editor_property("parameter_name", parameter)
    expression.set_editor_property("texture", texture)
    expression.set_editor_property("sampler_type", SAMPLERS[kind])
    # Shared samplers keep many layers under the 16-sampler limit next to the landscape's own maps.
    expression.set_editor_property("sampler_source", unreal.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS)
    MEL.connect_material_expressions(uv, "", expression, "UVs")
    return expression


def tinted(material, color, tint, y):
    constant = node(material, unreal.MaterialExpressionConstant3Vector, -300, y + 120)
    constant.set_editor_property("constant", unreal.LinearColor(*tint, 1.0))
    product = node(material, unreal.MaterialExpressionMultiply, 0, y)
    MEL.connect_material_expressions(color, "RGB", product, "A")
    MEL.connect_material_expressions(constant, "", product, "B")
    return product


def roughness(material, mask, gloss, y):
    smooth = node(material, unreal.MaterialExpressionMultiply, 0, y + 440)
    smooth.set_editor_property("const_b", gloss)
    MEL.connect_material_expressions(mask, "A", smooth, "A")
    rough = node(material, unreal.MaterialExpressionOneMinus, 300, y + 440)
    MEL.connect_material_expressions(smooth, "", rough, "")
    return rough
