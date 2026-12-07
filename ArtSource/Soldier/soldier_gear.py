"""Reference Image/Soldier/1 gear: OPS-CORE FAST helmet, JPC vest w/ 3 PMAGs & radio, domed MOLLE pack, drop-leg holster & knee pads."""
import math
import bmesh
from mathutils import Vector
from soldier_mesh_ops import add_chamfer_box, add_loft, bind_armature, finish_bmesh, make_mesh_obj, skin_by_bones, skin_rigid


def helmet_shell_pt(theta, phi, thick):
    ear_arch = math.exp(-((abs(theta) - 1.56) / 0.36) ** 2)
    brim_z = 1.692 + 0.010 * ear_arch - 0.095 * max(0.0, -math.cos(theta)) ** 1.2
    z = 1.828 * (1.0 - phi) + brim_z * phi + 0.020 * math.sin(phi * math.pi)
    prof = math.sin(phi * math.pi * 0.52) ** 0.70
    return Vector((math.sin(theta) * (0.097 + thick) * prof, 0.002 - math.cos(theta) * (0.118 + thick) * prof, z))


def add_helmet_shell(bm):
    segs, rings = 32, 12
    outer, inner = [], []
    for r in range(rings + 1):
        phi = 0.06 + 0.94 * (r / rings)
        outer.append([bm.verts.new(helmet_shell_pt(2 * math.pi * s / segs, phi, 0.011)) for s in range(segs)])
        inner.append([bm.verts.new(helmet_shell_pt(2 * math.pi * s / segs, phi, 0.000)) for s in range(segs)])
    for r in range(rings):
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((outer[r][s], outer[r][sn], outer[r + 1][sn], outer[r + 1][s]))
            bm.faces.new((inner[r][s], inner[r + 1][s], inner[r + 1][sn], inner[r][sn]))
    for s in range(segs):
        sn = (s + 1) % segs
        bm.faces.new((outer[rings][s], outer[rings][sn], inner[rings][sn], inner[rings][s]))
    bm.faces.new(list(reversed(outer[0])))
    bm.faces.new(inner[0])


def add_helmet_hardware(bm):
    # Dark Wilcox NVG shroud (mat 1 = ScoutWebbing) + rear Velcro loop panel (mat 0) + counterweight
    add_chamfer_box(bm, (0.0, -0.120, 1.736), (0.048, 0.016, 0.054), bevel=0.003, rot=(-22.0, 0.0, 0.0), mat_idx=1)
    add_chamfer_box(bm, (0.0, -0.128, 1.737), (0.026, 0.008, 0.032), bevel=0.002, rot=(-22.0, 0.0, 0.0), mat_idx=1)
    add_chamfer_box(bm, (0.0, 0.106, 1.732), (0.088, 0.012, 0.050), bevel=0.002, rot=(18.0, 0.0, 0.0), mat_idx=0)
    for s in (1.0, -1.0):
        # ARC side rail + segmented Picatinny teeth + side Velcro patch + black snug Y-chinstrap (mat 1)
        add_chamfer_box(bm, (s * 0.106, -0.018, 1.716), (0.014, 0.130, 0.024), bevel=0.003, rot=(6.0, s * -10.0, s * -6.0), mat_idx=0)
        for ty in (-0.068, -0.052, -0.036, -0.020):
            add_chamfer_box(bm, (s * 0.114, ty, 1.718), (0.006, 0.010, 0.013), bevel=0.001, mat_idx=1)
        add_chamfer_box(bm, (s * 0.090, 0.022, 1.762), (0.008, 0.080, 0.046), bevel=0.002, rot=(0.0, s * -32.0, 0.0), mat_idx=0)
        strap = [((s * 0.086, -0.028, 1.686), 0.005, 0.008), ((s * 0.068, -0.044, 1.624), 0.005, 0.008),
                 ((s * 0.050, -0.068, 1.572), 0.005, 0.008), ((s * 0.024, -0.086, 1.552), 0.005, 0.009)]
        add_loft(bm, strap, uv_scale=6.0, caps=(True, True), segs=10, mat_idx=1)
    add_chamfer_box(bm, (0.0, -0.088, 1.550), (0.056, 0.016, 0.014), bevel=0.004, rot=(18.0, 0.0, 0.0), mat_idx=1)


def build_helmet(arm):
    obj = make_mesh_obj("Field helmet", arm, ("ScoutHelmet", "ScoutWebbing"))
    bm = bmesh.new()
    add_helmet_shell(bm)
    add_helmet_hardware(bm)
    finish_bmesh(bm, obj, sharp_deg=40.0, uv_scale=4.5, overwrite_uv=True)
    skin_rigid(obj, arm, "Head")
    return obj


def add_domed_assault_pack(bm):
    """Curved ergonomic domed MOLLE assault pack matching BACKPACK DETAIL in Image/Soldier/1."""
    pack = [
        ((0.0, 0.212, 1.075), 0.118, 0.052), ((0.0, 0.222, 1.135), 0.132, 0.068),
        ((0.0, 0.228, 1.245), 0.130, 0.072), ((0.0, 0.224, 1.355), 0.120, 0.064),
        ((0.0, 0.214, 1.425), 0.098, 0.048), ((0.0, 0.202, 1.462), 0.064, 0.030),
    ]
    add_loft(bm, pack, uv_scale=5.0, caps=(True, True), segs=22)
    # Front upper/lower zippered sub-compartments + grab handle + side compression straps
    add_chamfer_box(bm, (0.0, 0.278, 1.185), (0.190, 0.042, 0.175), bevel=0.016)
    add_chamfer_box(bm, (0.0, 0.272, 1.345), (0.168, 0.034, 0.098), bevel=0.014)
    add_chamfer_box(bm, (0.0, 0.205, 1.472), (0.082, 0.020, 0.014), bevel=0.004)
    for zm in (1.13, 1.19, 1.25, 1.33, 1.38):
        add_chamfer_box(bm, (0.0, 0.300 if zm < 1.28 else 0.290, zm), (0.165, 0.008, 0.017), bevel=0.002)
    for s in (1.0, -1.0):
        for zs in (1.16, 1.31):
            add_chamfer_box(bm, (s * 0.128, 0.225, zs), (0.014, 0.118, 0.022), bevel=0.003)


def build_carrier(arm):
    """Khaki-Olive JPC Plate Carrier: SAPI bags, padded shoulder straps, triple open-top pouches, curved cummerbund & pack."""
    obj = make_mesh_obj("Carrier and backpack", arm, "ScoutCarrier")
    bm = bmesh.new()
    # Front & rear SAPI plate bags + triple open-top mag pouches
    add_chamfer_box(bm, (0.0, -0.148, 1.202), (0.258, 0.036, 0.252), bevel=0.010)
    add_chamfer_box(bm, (0.0, -0.144, 1.356), (0.192, 0.030, 0.110), bevel=0.008, rot=(12.0, 0.0, 0.0))
    add_chamfer_box(bm, (0.0, 0.144, 1.202), (0.258, 0.036, 0.252), bevel=0.010)
    add_chamfer_box(bm, (0.0, 0.140, 1.356), (0.192, 0.030, 0.110), bevel=0.008, rot=(-12.0, 0.0, 0.0))
    for xm in (-0.082, 0.0, 0.082):
        add_chamfer_box(bm, (xm, -0.182, 1.112), (0.072, 0.036, 0.132), bevel=0.006)
    for zm in (1.10, 1.16, 1.22, 1.27, 1.32, 1.37):
        add_chamfer_box(bm, (0.0, -0.168, zm), (0.236 if zm < 1.30 else 0.172, 0.008, 0.018), bevel=0.002)
    add_domed_assault_pack(bm)
    for s in (1.0, -1.0):
        strap = [((s * 0.095, -0.142, 1.374), 0.031, 0.011), ((s * 0.108, -0.075, 1.464), 0.033, 0.012),
                 ((s * 0.110, 0.018, 1.484), 0.033, 0.012), ((s * 0.098, 0.136, 1.386), 0.031, 0.011)]
        add_loft(bm, strap, uv_scale=5.0, caps=(True, True), segs=12)
        for zc in (1.105, 1.165, 1.225):
            band = [((s * 0.125, -0.142, zc), 0.010, 0.022), ((s * 0.172, -0.078, zc), 0.010, 0.022),
                    ((s * 0.184, 0.004, zc), 0.010, 0.022), ((s * 0.170, 0.084, zc), 0.010, 0.022), ((s * 0.125, 0.138, zc), 0.010, 0.022)]
            add_loft(bm, band, uv_scale=5.0, caps=(True, True), segs=10)
    finish_bmesh(bm, obj, sharp_deg=42.0, uv_scale=4.8, overwrite_uv=True)
    skin_by_bones(obj, arm, ("Spine", "Chest"), sharpness=14.0, smooth_passes=3)
    return obj


def add_mags_and_radio(bm):
    """3 dark curved rifle PMAGs protruding from chest pouches + PRC-152 radio on left upper chest (Image/Soldier/1)."""
    for xm in (-0.082, 0.0, 0.082):
        add_chamfer_box(bm, (xm, -0.183, 1.198), (0.058, 0.024, 0.076), bevel=0.004, rot=(4.0, 0.0, 0.0))
        add_chamfer_box(bm, (xm, -0.197, 1.160), (0.010, 0.008, 0.085), bevel=0.002)
    # PRC-152 tactical radio on LEFT upper chest + tall flexible whip antenna (exact Image/Soldier/1 placement!)
    add_chamfer_box(bm, (0.118, -0.164, 1.335), (0.044, 0.032, 0.106), bevel=0.005)
    add_loft(bm, [((0.128, -0.162, 1.388), 0.004, 0.004), ((0.138, -0.145, 1.545), 0.0025, 0.0025),
                  ((0.148, -0.128, 1.665), 0.0018, 0.0018)], uv_scale=6.0, caps=(True, True), segs=8)


def add_belt_holster_and_knees(bm):
    """Gun belt + Cobra buckle + hip pouches + right-thigh drop-leg holster + Crye AirFlex knee pads."""
    belt = [((0.0, 0.008, 0.902), 0.165, 0.120), ((0.0, 0.008, 0.948), 0.165, 0.120)]
    add_loft(bm, belt, uv_scale=5.0, caps=(True, True), segs=28)
    add_chamfer_box(bm, (0.0, -0.120, 0.925), (0.072, 0.020, 0.052), bevel=0.004)
    for sx in (-1.0, 1.0):
        add_chamfer_box(bm, (sx * 0.178, -0.015, 0.892), (0.040, 0.078, 0.098), bevel=0.008)
    # Drop-leg tactical holster & dual retention straps on RIGHT thigh (-X) matching Image/Soldier/1!
    add_chamfer_box(bm, (-0.214, -0.018, 0.755), (0.034, 0.076, 0.138), bevel=0.008, rot=(0.0, 4.0, 0.0))
    for zt in (0.720, 0.785):
        band = [((-0.112 + 0.098 * math.cos(2 * math.pi * k / 18), -0.006 + 0.104 * math.sin(2 * math.pi * k / 18), zt), 0.006, 0.014) for k in range(19)]
        add_loft(bm, band, uv_scale=6.0, caps=(False, False), segs=8)
    # Charcoal Crye AirFlex rounded shield knee pads (matching PANTS / KNEE detail!)
    for s in (1.0, -1.0):
        add_chamfer_box(bm, (s * 0.125, -0.096, 0.548), (0.088, 0.022, 0.118), bevel=0.012, rot=(5.0, 0.0, s * -6.0))
        add_chamfer_box(bm, (s * 0.125, -0.102, 0.548), (0.068, 0.014, 0.094), bevel=0.010, rot=(5.0, 0.0, s * -6.0))


def build_webbing(arm):
    obj = make_mesh_obj("Trim and pockets", arm, "ScoutWebbing")
    bm = bmesh.new()
    add_mags_and_radio(bm)
    add_belt_holster_and_knees(bm)
    finish_bmesh(bm, obj, sharp_deg=38.0, uv_scale=5.0, overwrite_uv=True)
    skin_webbing(obj, arm)
    return obj


def skin_webbing(obj, arm):
    bind_armature(obj, arm)
    names = ("Pelvis", "Spine", "Chest", "Thigh.L", "Shin.L", "Thigh.R", "Shin.R")
    vgs = {n: obj.vertex_groups.new(name=n) for n in names}
    for v in obj.data.vertices:
        p = v.co
        if p.z < 0.65:
            side = "L" if p.x >= 0.0 else "R"
            vgs["Thigh." + side].add([v.index], 0.5, "REPLACE")
            vgs["Shin." + side].add([v.index], 0.5, "REPLACE")
        elif p.z < 0.84 and p.x < 0.0:
            vgs["Thigh.R"].add([v.index], 1.0, "REPLACE")
        elif p.z < 0.99:
            vgs["Pelvis"].add([v.index], 1.0, "REPLACE")
        else:
            vgs["Chest"].add([v.index], 1.0, "REPLACE")
