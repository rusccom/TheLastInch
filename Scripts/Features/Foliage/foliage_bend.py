"""True 3D volumetric GPU foliage bending with 128x128 spring-damper RenderTarget + 3D chassis OBB exclusion."""
import unreal
from Features.Assets import material_graph as graph

FOLDER = "/Game/Features/Foliage"
MPC_NAME = "MPC_FoliageBend"
MPC_PATH = f"{FOLDER}/{MPC_NAME}"
RT_NAME = "RT_FoliageBend"
RT_PATH = f"{FOLDER}/{RT_NAME}"
MPC_VECS = ("FieldOrigin", "CarPos", "CarFwd", "CarRight")
GRID_SIZE = 128
SPAN_CM = 2560.0

BEND_VS_HLSL = """
BendInfo = float3(1, 0, 0);
if (Origin.w < 1.0 || Strength < 0.01) return float3(0, 0, 0);
float2 dWin = abs(RootPos.xy - Origin.xy);
if (max(dWin.x, dWin.y) > Origin.w * 0.45 || abs(RootPos.z - Origin.z) > 300.0) return float3(0, 0, 0);
float3 rel = WorldPos - RootPos;
float h = max(rel.z, 0.0);
if (h < 0.5) return float3(0, 0, 0);
float3 wpo = float3(0, 0, 0);
float2 bVec = Field.xy * Strength;
float mag = length(bVec);
if (mag >= 0.002)
{
    float2 dir = bVec / mag;
    float clampedMag = min(mag, 1.15);
    float theta = min(clampedMag * 1.56, 1.565);
    float L = lerp(115.0, 26.0, saturate(clampedMag));
    float zArc = min(h, L);
    float zTop = max(h - L, 0.0);
    float a = theta * (zArc / L);
    float R = L / max(theta, 0.0001);
    float sh = sin(0.5 * a);
    float arcAlong = 2.0 * R * sh * sh;
    float arcZ = R * sin(a);
    float along = dot(rel.xy, dir);
    float s = sin(a);
    float c = cos(a);
    float alongNew = arcAlong + along * c + zTop * s;
    float hNew = arcZ - along * s + zTop * c;
    float flutter = Field.z * Strength * saturate(h / 180.0) * sin(Time * 22.0 + RootPos.x * 0.13 + RootPos.y * 0.17) * 2.0;
    BendInfo = float3(dir.x, dir.y, a);
    wpo = float3(dir.x * (alongNew - along) - dir.y * flutter, dir.y * (alongNew - along) + dir.x * flutter, hNew - h);
}
if (CarPos.w > 1.0)
{
    float3 carUp = normalize(cross(CarFwd.xyz, CarRight.xyz));
    float3 dv = (WorldPos + wpo) - CarPos.xyz;
    float lx = dot(dv, CarFwd.xyz);
    float ly = dot(dv, CarRight.xyz);
    float lz = dot(dv, carUp);
    float hx = CarPos.w;
    float hy = CarFwd.w;
    float bellyZ = CarRight.w;
    if (abs(lx) < hx && abs(ly) < hy && lz > bellyZ && lz < 188.0)
    {
        float penDown = lz - bellyZ;
        float penSide = hy - abs(ly);
        float penFwd = hx - abs(lx);
        if (penDown < penSide * 0.85 && penDown < penFwd * 0.85)
        {
            wpo -= carUp * penDown;
        }
        else if (penSide <= penFwd)
        {
            wpo += CarRight.xyz * ((ly >= 0.0 ? 1.0 : -1.0) * penSide);
        }
        else
        {
            wpo += CarFwd.xyz * ((lx >= 0.0 ? 1.0 : -1.0) * penFwd);
        }
    }
}
return wpo;
""".strip()

NORMAL_PS_HLSL = """
float a = BendInfo.z;
if (a < 0.001) return WorldNormal;
float2 dir = normalize(BendInfo.xy + float2(0.0001, 0.0));
float s = sin(a);
float c = cos(a);
float na = dot(WorldNormal.xy, dir);
float nz = WorldNormal.z;
float naNew = na * c + nz * s;
float nzNew = -na * s + nz * c;
return normalize(float3(WorldNormal.xy + dir * (naNew - na), nzNew));
""".strip()


def ensure_assets():
    """Create or update MPC_FoliageBend and 128x128 RGBA16F RT_FoliageBend; returns (mpc, rt)."""
    return ensure_mpc(), ensure_rt()


def ensure_mpc():
    if unreal.EditorAssetLibrary.does_asset_exist(MPC_PATH):
        mpc = unreal.load_asset(MPC_PATH)
    else:
        tools = unreal.AssetToolsHelpers.get_asset_tools()
        mpc = tools.create_asset(MPC_NAME, FOLDER, unreal.MaterialParameterCollection, unreal.MaterialParameterCollectionFactoryNew())
    existing = {str(p.get_editor_property("parameter_name")): p for p in mpc.get_editor_property("vector_parameters")}
    params = []
    for name in MPC_VECS:
        if name in existing:
            params.append(existing[name])
        else:
            p = unreal.CollectionVectorParameter()
            p.set_editor_property("parameter_name", name)
            p.set_editor_property("default_value", unreal.LinearColor(0.0, 0.0, 0.0, 0.0))
            params.append(p)
    mpc.set_editor_property("vector_parameters", params)
    unreal.EditorAssetLibrary.save_loaded_asset(mpc)
    return mpc


def ensure_rt():
    if unreal.EditorAssetLibrary.does_asset_exist(RT_PATH):
        rt = unreal.load_asset(RT_PATH)
    else:
        tools = unreal.AssetToolsHelpers.get_asset_tools()
        rt = tools.create_asset(RT_NAME, FOLDER, unreal.TextureRenderTarget2D, unreal.TextureRenderTargetFactoryNew())
    rt.set_editor_property("size_x", GRID_SIZE)
    rt.set_editor_property("size_y", GRID_SIZE)
    rt.set_editor_property("render_target_format", unreal.TextureRenderTargetFormat.RTF_RGBA16F)
    rt.set_editor_property("address_x", unreal.TextureAddress.TA_WRAP)
    rt.set_editor_property("address_y", unreal.TextureAddress.TA_WRAP)
    rt.set_editor_property("filter", unreal.TextureFilter.TF_BILINEAR)
    rt.set_editor_property("clear_color", unreal.LinearColor(0.0, 0.0, 0.0, 0.0))
    unreal.EditorAssetLibrary.save_loaded_asset(rt)
    return rt


def stalk_root_local(mat, x, y):
    uv1 = graph.node(mat, unreal.MaterialExpressionTextureCoordinate, x - 480, y)
    uv1.set_editor_property("coordinate_index", 1)
    has_uv = graph.parameter(mat, unreal.MaterialExpressionScalarParameter, "HasStalkUV", 0.0, (x - 480, y + 100))
    scaled = graph.node(mat, unreal.MaterialExpressionMultiply, x - 320, y)
    scaled.set_editor_property("const_b", 100.0)
    graph.link(uv1, "", scaled, "A")
    gated = graph.node(mat, unreal.MaterialExpressionMultiply, x - 200, y)
    graph.link(scaled, "", gated, "A")
    graph.link(has_uv, "", gated, "B")
    zero_z = graph.node(mat, unreal.MaterialExpressionConstant, x - 200, y + 100)
    zero_z.set_editor_property("r", 0.0)
    local_root = graph.node(mat, unreal.MaterialExpressionAppendVector, x - 80, y)
    graph.link(gated, "", local_root, "A")
    graph.link(zero_z, "", local_root, "B")
    return local_root


def world_and_root(mat, x, y):
    wp = graph.node(mat, unreal.MaterialExpressionWorldPosition, x, y)
    wp.set_editor_property("world_position_shader_offset", unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
    local_root = stalk_root_local(mat, x, y + 120)
    root = graph.node(mat, unreal.MaterialExpressionTransformPosition, x + 60, y + 120)
    root.set_editor_property("transform_source_type", unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_INSTANCE)
    root.set_editor_property("transform_type", unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_WORLD)
    graph.link(local_root, "", root, "")
    return wp, root


def sample_field(mat, rt, root, at):
    x, y = at
    xy = graph.node(mat, unreal.MaterialExpressionComponentMask, x - 260, y)
    for ch, flag in zip(("r", "g", "b", "a"), (True, True, False, False)):
        xy.set_editor_property(ch, flag)
    graph.link(root, "", xy, "")
    uv = graph.node(mat, unreal.MaterialExpressionDivide, x - 140, y)
    uv.set_editor_property("const_b", SPAN_CM)
    graph.link(xy, "", uv, "A")
    tex = graph.node(mat, unreal.MaterialExpressionTextureSample, x, y)
    tex.set_editor_property("texture", rt)
    tex.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    tex.set_editor_property("mip_value_mode", unreal.TextureMipValueMode.TMVM_MIP_LEVEL)
    tex.set_editor_property("const_mip_value", 0)
    graph.link(uv, "", tex, "UVs")
    return tex


def mpc_node(mat, mpc, name, at):
    node = graph.node(mat, unreal.MaterialExpressionCollectionParameter, *at)
    node.set_editor_property("collection", mpc)
    node.set_editor_property("parameter_name", name)
    return node


def make_custom_input(name):
    inp = unreal.CustomInput()
    inp.set_editor_property("input_name", name)
    return inp


def make_custom_output(name):
    out = unreal.CustomOutput()
    out.set_editor_property("output_name", name)
    out.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    return out


def connect_bend(mat, assets, x=-680, y=1560):
    """Sample toroidal spring-damper field RT + 3D car OBB exclusion, returning (wpo, bend_interp, wp, root)."""
    mpc, rt = assets
    wp, root = world_and_root(mat, x, y)
    field_tex = sample_field(mat, rt, root, (x + 140, y + 260))
    origin = mpc_node(mat, mpc, "FieldOrigin", (x, y + 400))
    car_pos = mpc_node(mat, mpc, "CarPos", (x, y + 490))
    car_fwd = mpc_node(mat, mpc, "CarFwd", (x, y + 580))
    car_right = mpc_node(mat, mpc, "CarRight", (x, y + 670))
    time_node = graph.node(mat, unreal.MaterialExpressionTime, x, y + 760)
    strength = graph.parameter(mat, unreal.MaterialExpressionScalarParameter, "BendStrength", 0.0, (x, y + 850))
    custom = graph.node(mat, unreal.MaterialExpressionCustom, x + 440, y + 280)
    custom.set_editor_property("description", "FoliageBendField3D")
    custom.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    custom.set_editor_property("code", BEND_VS_HLSL)
    pairs = (
        ("WorldPos", wp, ""), ("RootPos", root, ""), ("Field", field_tex, "RGB"),
        ("Origin", origin, ""), ("CarPos", car_pos, ""), ("CarFwd", car_fwd, ""),
        ("CarRight", car_right, ""), ("Time", time_node, ""), ("Strength", strength, ""),
    )
    custom.set_editor_property("inputs", [make_custom_input(n) for n, _, _ in pairs])
    custom.set_editor_property("additional_outputs", [make_custom_output("BendInfo")])
    for name, src, out_pin in pairs:
        graph.link(src, out_pin, custom, name)
    interp = graph.node(mat, unreal.MaterialExpressionVertexInterpolator, x + 700, y + 360)
    graph.link(custom, "BendInfo", interp, "")
    return custom, interp, wp, root


def rotate_world_normal(mat, tangent_normal, bend_interp, at):
    x, y = at
    to_world = graph.node(mat, unreal.MaterialExpressionTransform, x, y)
    to_world.set_editor_property("transform_source_type", unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_TANGENT)
    to_world.set_editor_property("transform_type", unreal.MaterialVectorCoordTransform.TRANSFORM_WORLD)
    graph.link(tangent_normal, "RGB", to_world, "")
    rot = graph.node(mat, unreal.MaterialExpressionCustom, x + 240, y)
    rot.set_editor_property("description", "RotateBendNormal")
    rot.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    rot.set_editor_property("code", NORMAL_PS_HLSL)
    rot.set_editor_property("inputs", [make_custom_input("WorldNormal"), make_custom_input("BendInfo")])
    graph.link(to_world, "", rot, "WorldNormal")
    graph.link(bend_interp, "", rot, "BendInfo")
    return rot
