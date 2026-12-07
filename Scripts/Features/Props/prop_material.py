"""Plain painted surface for primitive props: one master with Color and Roughness, an instance per paint."""
import unreal
from Features.Assets import material_graph as graph

MEL = graph.MEL


def master(folder):
    material = graph.create(folder, "M_Prop")
    color = graph.parameter(material, unreal.MaterialExpressionVectorParameter, "Color",
                            unreal.LinearColor(0.5, 0.5, 0.5, 1), (-500, -100))
    rough = graph.parameter(material, unreal.MaterialExpressionScalarParameter, "Roughness", 0.6, (-500, 150))
    MEL.connect_material_property(color, "", unreal.MaterialProperty.MP_BASE_COLOR)
    MEL.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
    MEL.recompile_material(material)
    unreal.EditorAssetLibrary.save_loaded_asset(material)
    return material


def paint(folder, name, finish, parent):
    """MI_<name>; finish: (linear r, g, b, roughness)."""
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    factory = unreal.MaterialInstanceConstantFactoryNew()
    material = tools.create_asset("MI_" + name, folder, unreal.MaterialInstanceConstant, factory)
    MEL.set_material_instance_parent(material, parent)
    MEL.set_material_instance_vector_parameter_value(material, "Color", unreal.LinearColor(*finish[:3], 1))
    MEL.set_material_instance_scalar_parameter_value(material, "Roughness", finish[3])
    MEL.update_material_instance(material)
    unreal.EditorAssetLibrary.save_loaded_asset(material)
    return material
