"""Reference Image/Soldier/1 body: Ranger Green rolled-sleeve shirt, muscular skin forearms, tactical watch, Crye pants & Lowa boots."""
import math
import bpy
import bmesh
from soldier_mesh_ops import (add_chamfer_box, add_loft, add_sphere, bind_armature, finish_bmesh,
                              make_mesh_obj, remesh_organic, sculpt_cloth_folds, seg_dist, skin_by_bones)

SHIRT_BONES = ("Pelvis", "Spine", "Chest", "Neck", "Clavicle.L", "Clavicle.R",
               "UpperArm.L", "UpperArm.R", "Forearm.L", "Forearm.R", "Hand.L", "Hand.R")


def fix_eye_uvs():
    eye_obj = bpy.data.objects.get("Eyes, eyelids and lashes")
    if not eye_obj or not eye_obj.data.uv_layers:
        return
    me = eye_obj.data
    uv = me.uv_layers.active.data
    eye_mat = next((i for i, m in enumerate(me.materials) if m and m.name == "EyeSurface"), 1)
    for poly in me.polygons:
        if poly.material_index != eye_mat:
            continue
        cx = 0.0306 if poly.center.x >= 0.0 else -0.0306
        for li, vi in zip(poly.loop_indices, poly.vertices):
            co = me.vertices[vi].co
            uv[li].uv = (0.5 + (co.x - cx) / 0.0290, 0.5 + (co.z - 1.6776) / 0.0290)
    me.update()


def relax_gloves():
    glove = bpy.data.objects.get("Anatomical gloves")
    if not glove or glove.get("fingers_relaxed"):
        return
    for v in glove.data.vertices:
        if v.co.z < 0.905:
            dz = 0.905 - v.co.z
            s = 1.0 if v.co.x >= 0.0 else -1.0
            v.co.x -= s * (dz * dz) * 1.4
            v.co.y -= (dz * dz) * 0.9
    glove["fingers_relaxed"] = True
    glove.data.update()


def add_upper_sleeve_volume(bm, s):
    """Rounded deltoid + rolled-up upper sleeve ending just below elbow (Z~1.145) matching Image/Soldier/1."""
    add_sphere(bm, (s * 0.195, 0.002, 1.404), (0.078, 0.078, 0.072))
    add_sphere(bm, (s * 0.145, 0.006, 1.425), (0.076, 0.088, 0.068))
    sleeve = [
        ((s * 0.185, 0.002, 1.410), 0.073, 0.073),
        ((s * 0.238, 0.004, 1.365), 0.066, 0.068),
        ((s * 0.285, 0.010, 1.288), 0.062, 0.064),
        ((s * 0.326, 0.016, 1.205), 0.059, 0.061),
        ((s * 0.341, -0.002, 1.145), 0.061, 0.062),  # thick rolled-up sleeve cuff
    ]
    add_loft(bm, sleeve, caps=(True, True), segs=22)


def add_bare_forearms_and_watch(bm):
    """Muscular bare tanned forearms below the rolled-up sleeves + chunky black tactical watch on left wrist."""
    for s in (1.0, -1.0):
        # Rolled cuff ring (mat 0 = ScoutShirt)
        cuff = [((s * 0.336, 0.003, 1.168), 0.062, 0.063), ((s * 0.343, -0.006, 1.132), 0.061, 0.062)]
        add_loft(bm, cuff, uv_scale=5.0, caps=(True, True), segs=22, mat_idx=0)
        # Exposed muscular forearm skin (mat 1 = ScoutArmSkin)
        arm = [
            ((s * 0.338, 0.002, 1.152), 0.051, 0.052),
            ((s * 0.346, -0.010, 1.118), 0.049, 0.051),
            ((s * 0.356, -0.026, 1.062), 0.043, 0.045),
            ((s * 0.366, -0.044, 1.010), 0.036, 0.038),
            ((s * 0.371, -0.050, 0.978), 0.033, 0.034),
        ]
        add_loft(bm, arm, uv_scale=4.0, caps=(True, True), segs=20, mat_idx=1)
        # Angled upper-arm tactical Velcro pocket (mat 0 = ScoutShirt, Velcro mat 2 = ScoutWebbing)
        add_chamfer_box(bm, (s * 0.304, 0.005, 1.335), (0.018, 0.076, 0.106), bevel=0.004, rot=(0.0, s * -22.0, 0.0), mat_idx=0)
        add_chamfer_box(bm, (s * 0.312, 0.004, 1.340), (0.006, 0.062, 0.082), bevel=0.002, rot=(0.0, s * -22.0, 0.0), mat_idx=2)
    # Chunky black tactical watch on left wrist (mat 2 = ScoutWebbing)
    band = [((0.364, -0.040, 1.022), 0.041, 0.042), ((0.367, -0.046, 1.002), 0.040, 0.041)]
    add_loft(bm, band, uv_scale=6.0, caps=(True, True), segs=18, mat_idx=2)
    add_chamfer_box(bm, (0.398, -0.056, 1.012), (0.014, 0.036, 0.036), bevel=0.004, rot=(0.0, 0.0, 28.0), mat_idx=2)


def build_shirt(arm):
    """Ranger Green combat shirt with rolled sleeves, bare forearms, watch & dark open polo collar."""
    obj = make_mesh_obj("Field combat shirt", arm, ("ScoutShirt", "ScoutArmSkin", "ScoutWebbing"))
    bm = bmesh.new()
    torso = [
        ((0.0, 0.008, 0.880), 0.146, 0.104), ((0.0, 0.006, 0.960), 0.146, 0.104),
        ((0.0, 0.004, 1.060), 0.158, 0.112), ((0.0, 0.000, 1.180), 0.176, 0.124),
        ((0.0, -0.004, 1.300), 0.192, 0.130), ((0.0, 0.000, 1.392), 0.188, 0.122),
        ((0.0, 0.010, 1.458), 0.136, 0.102), ((0.0, 0.020, 1.500), 0.088, 0.084),
        ((0.0, 0.024, 1.530), 0.075, 0.075),
    ]
    add_loft(bm, torso, caps=(True, True), segs=26)
    for s in (1.0, -1.0):
        add_upper_sleeve_volume(bm, s)
    bm.to_mesh(obj.data)
    bm.free()
    remesh_organic(obj, voxel=0.008, smooth_iters=10, decimate=0.62)
    bm2 = bmesh.new()
    bm2.from_mesh(obj.data)
    sculpt_cloth_folds(bm2, amp=0.0040, joints=(1.38, 1.205, 1.15))
    # Dark charcoal open polo collar (mat 2 = ScoutWebbing) matching Image/Soldier/1
    collar = [((0.0, 0.022, 1.502), 0.086, 0.083), ((0.0, 0.024, 1.544), 0.078, 0.079)]
    add_loft(bm2, collar, uv_scale=5.0, caps=(False, True), segs=24, mat_idx=2)
    add_bare_forearms_and_watch(bm2)
    finish_bmesh(bm2, obj, sharp_deg=48.0, uv_scale=4.2, overwrite_uv=True)
    skin_by_bones(obj, arm, SHIRT_BONES, sharpness=20.0, smooth_passes=4)
    return obj


def add_leg_volume(bm, s):
    leg = [
        ((s * 0.095, 0.006, 0.900), 0.098, 0.105), ((s * 0.108, 0.000, 0.815), 0.094, 0.102),
        ((s * 0.115, -0.008, 0.715), 0.086, 0.092), ((s * 0.121, -0.016, 0.625), 0.078, 0.083),
        ((s * 0.124, -0.025, 0.545), 0.072, 0.076), ((s * 0.127, -0.012, 0.455), 0.071, 0.075),
        ((s * 0.130, 0.000, 0.355), 0.066, 0.070), ((s * 0.132, 0.008, 0.258), 0.066, 0.069),
        ((s * 0.132, 0.010, 0.215), 0.052, 0.055),
    ]
    add_loft(bm, leg, caps=(True, True), segs=22)


def build_trousers(arm):
    """Ranger Green Crye combat pants with rich knee/blousing folds & pleated thigh cargo pockets."""
    obj = make_mesh_obj("Field trousers", arm, "ScoutTrousers")
    bm = bmesh.new()
    pelvis = [
        ((0.0, 0.010, 0.770), 0.150, 0.112), ((0.0, 0.015, 0.845), 0.168, 0.124),
        ((0.0, 0.012, 0.908), 0.162, 0.118), ((0.0, 0.008, 0.956), 0.152, 0.110),
    ]
    add_loft(bm, pelvis, caps=(True, True), segs=24)
    for s in (1.0, -1.0):
        add_leg_volume(bm, s)
    bm.to_mesh(obj.data)
    bm.free()
    remesh_organic(obj, voxel=0.0085, smooth_iters=10, decimate=0.60)
    bm2 = bmesh.new()
    bm2.from_mesh(obj.data)
    sculpt_cloth_folds(bm2, amp=0.0046, joints=(0.84, 0.545, 0.260))
    for s in (1.0, -1.0):
        add_chamfer_box(bm2, (s * 0.198, -0.006, 0.715), (0.026, 0.110, 0.152), bevel=0.006, rot=(0.0, s * -4.0, 0.0))
        add_chamfer_box(bm2, (s * 0.208, -0.006, 0.782), (0.012, 0.114, 0.038), bevel=0.003, rot=(0.0, s * -4.0, 0.0))
    finish_bmesh(bm2, obj, sharp_deg=48.0, uv_scale=4.2, overwrite_uv=True)
    skin_trousers(obj, arm)
    return obj


def skin_trousers(obj, arm):
    bind_armature(obj, arm)
    vgs = {n: obj.vertex_groups.new(name=n) for n in ("Pelvis", "Thigh.L", "Shin.L", "Thigh.R", "Shin.R")}
    b_map = {n: (arm.data.bones[n].head_local.copy(), arm.data.bones[n].tail_local.copy()) for n in vgs}
    for v in obj.data.vertices:
        p = v.co
        bones = ("Pelvis", "Thigh.L", "Thigh.R") if p.z > 0.875 else (("Pelvis", "Thigh.L", "Shin.L") if p.x >= 0.0 else ("Pelvis", "Thigh.R", "Shin.R"))
        ws = [(n, math.exp(-22.0 * seg_dist(p, *b_map[n]))) for n in bones]
        tot = sum(w for _, w in ws) or 1.0
        for n, w in ws:
            if w / tot > 0.01:
                vgs[n].add([v.index], w / tot, "REPLACE")


def add_boot_upper(bm, cx):
    shaft = [((cx, 0.008, 0.095), 0.048, 0.062), ((cx, 0.010, 0.148), 0.047, 0.058),
             ((cx, 0.012, 0.198), 0.049, 0.056), ((cx, 0.012, 0.246), 0.053, 0.059)]
    foot = [((cx, 0.072, 0.070), 0.044, 0.044), ((cx, 0.035, 0.074), 0.048, 0.048),
            ((cx, -0.025, 0.066), 0.048, 0.044), ((cx, -0.095, 0.055), 0.049, 0.036),
            ((cx, -0.150, 0.046), 0.045, 0.028), ((cx, -0.188, 0.037), 0.034, 0.020), ((cx, -0.200, 0.029), 0.020, 0.012)]
    add_loft(bm, shaft, caps=(True, True), segs=20)
    add_loft(bm, foot, caps=(True, True), segs=20)


def add_boot_sole_and_laces(bm, cx):
    # Dark charcoal rubber outsole + toe bumper + Vibram lugs (mat 1 = ScoutWebbing) matching BOOT DETAIL
    add_chamfer_box(bm, (cx, -0.058, 0.025), (0.100, 0.268, 0.028), bevel=0.008, mat_idx=1)
    add_sphere(bm, (cx, -0.175, 0.036), (0.046, 0.038, 0.026), mat_idx=1)
    for y_lug in (-0.174, -0.142, -0.108, -0.074, -0.038, 0.010, 0.046):
        add_chamfer_box(bm, (cx, y_lug, 0.007), (0.080 if y_lug > -0.15 else 0.062, 0.020, 0.014), bevel=0.002, mat_idx=1)
    # Crisscrossed speed laces & dark metal eyelets
    for idx, (yl, zl) in enumerate(((-0.092, 0.092), (-0.076, 0.112), (-0.062, 0.134), (-0.052, 0.158), (-0.046, 0.182), (-0.044, 0.206), (-0.044, 0.228))):
        add_chamfer_box(bm, (cx, yl, zl), (0.046, 0.010, 0.007), bevel=0.002, rot=(18.0, 0.0, 16.0 if idx % 2 else -16.0), mat_idx=1)
        for sx in (-0.026, 0.026):
            add_chamfer_box(bm, (cx + sx, yl + 0.004, zl), (0.008, 0.008, 0.008), bevel=0.002, mat_idx=1)


def build_boots(arm):
    """Lowa/Salomon combat boots: dark rubber lug outsole + toe cap, weathered olive-brown leather shaft & laces."""
    obj = make_mesh_obj("Weathered lace-up boots", arm, ("ScoutBoots", "ScoutWebbing"))
    bm = bmesh.new()
    for s in (1.0, -1.0):
        add_boot_upper(bm, s * 0.132)
    bm.to_mesh(obj.data)
    bm.free()
    remesh_organic(obj, voxel=0.006, smooth_iters=6, decimate=0.65)
    bm2 = bmesh.new()
    bm2.from_mesh(obj.data)
    for s in (1.0, -1.0):
        add_boot_sole_and_laces(bm2, s * 0.132)
    finish_bmesh(bm2, obj, sharp_deg=42.0, uv_scale=5.0, overwrite_uv=True)
    skin_boots(obj, arm)
    return obj


def skin_boots(obj, arm):
    bind_armature(obj, arm)
    vgs = {n: obj.vertex_groups.new(name=n) for n in ("Shin.L", "Foot.L", "Toe.L", "Shin.R", "Foot.R", "Toe.R")}
    for v in obj.data.vertices:
        p = v.co
        side = "L" if p.x >= 0.0 else "R"
        w_shin = max(0.0, min(1.0, (p.z - 0.145) / 0.065))
        w_toe = max(0.0, min(1.0, (-0.105 - p.y) / 0.040)) * (1.0 - w_shin)
        w_foot = max(0.0, 1.0 - w_shin - w_toe)
        for bn, w in (("Shin." + side, w_shin), ("Foot." + side, w_foot), ("Toe." + side, w_toe)):
            if w > 0.01:
                vgs[bn].add([v.index], w, "REPLACE")
