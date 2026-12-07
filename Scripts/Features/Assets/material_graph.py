"""Helpers for building material graphs from Python."""
import unreal

MEL = unreal.MaterialEditingLibrary


def create(folder, name):
    """A fresh, empty material at folder/name (an existing one is deleted first)."""
    path = f"{folder}/{name}"
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        unreal.EditorAssetLibrary.delete_asset(path)
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    return tools.create_asset(name, folder, unreal.Material, unreal.MaterialFactoryNew())


def node(material, expression_class, x, y):
    return MEL.create_material_expression(material, expression_class, x, y)


def parameter(material, expression_class, name, value, at):
    """Scalar, vector or texture parameter node with its default `value` at `at` = (x, y)."""
    expression = node(material, expression_class, *at)
    expression.set_editor_property("parameter_name", name)
    key = {unreal.MaterialExpressionScalarParameter: "default_value",
           unreal.MaterialExpressionVectorParameter: "default_value"}.get(expression_class, "texture")
    expression.set_editor_property(key, value)
    return expression


def link(source, output, target, pin):
    MEL.connect_material_expressions(source, output, target, pin)
