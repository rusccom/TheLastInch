"""Automatic heat skinning + surgical tactical-gear weight refinement for SoldierMesh."""
import bpy

ARM_BONES = ("Clavicle.L", "Clavicle.R", "UpperArm.L", "UpperArm.R", "Forearm.L", "Forearm.R", "Hand.L", "Hand.R")
TORSO_BONES = ("Pelvis", "Spine", "Chest")


def bind_and_refine(mesh_obj, arm_obj):
    """Bind mesh_obj to arm_obj with Bone Heat, then refine rigid gear and limb isolation."""
    clear_previous_skin(mesh_obj)
    bpy.ops.object.select_all(action="DESELECT")
    mesh_obj.select_set(True)
    arm_obj.select_set(True)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.parent_set(type="ARMATURE_AUTO")
    ensure_all_weighted(mesh_obj, arm_obj)
    refine_weights(mesh_obj)
    finalize_weights(mesh_obj)
    configure_modifier(mesh_obj, arm_obj)


def clear_previous_skin(mesh_obj):
    mesh_obj.parent = None
    mesh_obj.vertex_groups.clear()
    for mod in list(mesh_obj.modifiers):
        if mod.type == "ARMATURE":
            mesh_obj.modifiers.remove(mod)


def ensure_all_weighted(mesh_obj, arm_obj):
    bones = [b for b in arm_obj.data.bones if b.use_deform]
    centers = [(b.name, 0.5 * (b.head_local + b.tail_local)) for b in bones]
    for v in mesh_obj.data.vertices:
        total = sum(g.weight for g in v.groups)
        if total < 0.01:
            nearest = min(centers, key=lambda item: (v.co - item[1]).length_squared)[0]
            mesh_obj.vertex_groups[nearest].add([v.index], 1.0, "REPLACE")


def set_single_bone(mesh_obj, v_idx, bone_name):
    for vg in mesh_obj.vertex_groups:
        vg.remove([v_idx])
    mesh_obj.vertex_groups[bone_name].add([v_idx], 1.0, "REPLACE")


def shift_weights(mesh_obj, v_idx, drop_names, target_name):
    removed = 0.0
    for name in drop_names:
        vg = mesh_obj.vertex_groups.get(name)
        if not vg:
            continue
        try:
            removed += vg.weight(v_idx)
            vg.remove([v_idx])
        except RuntimeError:
            pass
    if removed > 0.0:
        mesh_obj.vertex_groups[target_name].add([v_idx], removed, "ADD")


def refine_weights(mesh_obj):
    vgs = mesh_obj.vertex_groups
    left_bones = tuple(vg.name for vg in vgs if vg.name.endswith(".L"))
    right_bones = tuple(vg.name for vg in vgs if vg.name.endswith(".R"))
    for v in mesh_obj.data.vertices:
        refine_vertex(mesh_obj, v.index, v.co, (left_bones, right_bones))


def refine_vertex(mesh_obj, idx, co, lr_bones):
    x, y, z = co.x, co.y, co.z
    if x > 0.092 and y < -0.045 and 1.43 < z < 1.64:
        set_single_bone(mesh_obj, idx, "Chest")
        return
    if z > 1.555 and abs(x) < 0.135:
        set_single_bone(mesh_obj, idx, "Head")
        return
    if is_rigid_chest_gear(x, y, z):
        shift_weights(mesh_obj, idx, ARM_BONES, "Chest")
        return
    refine_lower_and_limbs(mesh_obj, idx, co, lr_bones)


def is_rigid_chest_gear(x, y, z):
    backpack = y > 0.105 and abs(x) < 0.195 and 1.02 < z < 1.50
    pouches = y < -0.135 and abs(x) < 0.175 and 1.04 < z < 1.38
    return backpack or pouches


def refine_lower_and_limbs(mesh_obj, idx, co, lr_bones):
    x, y, z = co.x, co.y, co.z
    left_bones, right_bones = lr_bones
    if z < 0.695 and abs(x) > 0.012:
        drop, target = (right_bones, "Thigh.L") if x > 0.0 else (left_bones, "Thigh.R")
        shift_weights(mesh_obj, idx, drop, target)
    if abs(x) > 0.255 and 0.78 < z < 1.35:
        target = "Forearm.L" if x > 0.0 else "Forearm.R"
        shift_weights(mesh_obj, idx, TORSO_BONES + ("Thigh.L", "Thigh.R"), target)
    if z < 0.065 and y > -0.095:
        set_single_bone(mesh_obj, idx, "Foot.L" if x >= 0.0 else "Foot.R")


def finalize_weights(mesh_obj):
    bpy.ops.object.select_all(action="DESELECT")
    mesh_obj.select_set(True)
    bpy.context.view_layer.objects.active = mesh_obj
    bpy.ops.object.mode_set(mode="WEIGHT_PAINT")
    bpy.ops.object.vertex_group_smooth(group_select_mode="ALL", factor=0.25, repeat=1)
    bpy.ops.object.mode_set(mode="OBJECT")
    enforce_rigid_pins(mesh_obj)
    bpy.ops.object.mode_set(mode="WEIGHT_PAINT")
    bpy.ops.object.vertex_group_limit_total(group_select_mode="ALL", limit=4)
    bpy.ops.object.vertex_group_normalize_all(group_select_mode="ALL", lock_active=False)
    bpy.ops.object.mode_set(mode="OBJECT")


def enforce_rigid_pins(mesh_obj):
    for v in mesh_obj.data.vertices:
        x, y, z = v.co.x, v.co.y, v.co.z
        if x > 0.092 and y < -0.045 and 1.43 < z < 1.64:
            set_single_bone(mesh_obj, v.index, "Chest")
        elif z > 1.565 and abs(x) < 0.135:
            set_single_bone(mesh_obj, v.index, "Head")


def configure_modifier(mesh_obj, arm_obj):
    for mod in mesh_obj.modifiers:
        if mod.type == "ARMATURE":
            mod.object = arm_obj
            mod.use_deform_preserve_volume = False
