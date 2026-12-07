"""Export DuneBuggy.blend for Unreal: one FBX per part (mesh in its own object space) and
BuggyRig.json with every part's rest pose in buggy space.
Run: blender -b DuneBuggy.blend --python export_buggy.py

Blender buggy: front -Y, left +X, ground at z = 0. Unreal buggy: front +X, right +Y, cm.
FBX import keeps Blender axes with Y mirrored, so a Blender point b lands at (bx, -by, bz);
the buggy is turned 90 degrees about Z first so that its front ends up on +X.
"""
import json
import os
import bpy
import numpy as np
from mathutils import Matrix

HERE = os.path.dirname(os.path.abspath(bpy.data.filepath))
EXPORT = os.path.join(HERE, "Export")
TURN = Matrix.Rotation(np.pi / 2, 4, "Z")
BODY = ["Chassis", "Expedition cage", "Stowed field luggage", "Bucket seats and instruments",
        "Drivetrain and towers", "Cooling, pedals and mounts"]
# link name, telescopes, mounted on the hub (else on the chassis)
LINKS = [("Lower", False, False), ("Upper", False, False), ("Tie", False, False),
         ("Damper", False, False), ("Spring", True, False), ("Piston", False, True)]
CORNERS = [("FL", True, True), ("FR", True, False), ("RL", False, True), ("RR", False, False)]


def point(v):
    """Blender world point (m) to Unreal buggy space (cm)."""
    return [round(-v.y * 100, 3), round(-v.x * 100, 3), round(v.z * 100, 3)]


def rotation(matrix):
    """Blender world rotation to the Unreal quaternion (x, y, z, w) of the imported mesh."""
    q = (TURN @ matrix).to_quaternion()
    return [round(-q.x, 6), round(q.y, 6), round(-q.z, 6), round(q.w, 6)]


def pose(obj, mesh):
    return {"mesh": mesh, "location": point(obj.matrix_world.translation), "rotation": rotation(obj.matrix_world)}


def export(objects, name):
    """Copy the objects to the origin with identity transforms, join them and write <name>.fbx."""
    bpy.ops.object.select_all(action="DESELECT")
    copies = []
    for obj in objects:
        copy = obj.copy()
        copy.data = obj.data.copy()
        copy.matrix_world = Matrix.Identity(4)
        bpy.context.scene.collection.objects.link(copy)
        copy.select_set(True)
        copies.append(copy)
    bpy.context.view_layer.objects.active = copies[0]
    if len(copies) > 1:
        bpy.ops.object.join()
    bpy.ops.export_scene.fbx(filepath=os.path.join(EXPORT, name + ".fbx"), use_selection=True,
                             object_types={"MESH"}, mesh_smooth_type="FACE", add_leaf_bones=False,
                             bake_anim=False, path_mode="STRIP")
    bpy.ops.object.delete()


def same_shape(a, b):
    va = np.array([v.co for v in bpy.data.objects[a].data.vertices])
    vb = np.array([v.co for v in bpy.data.objects[b].data.vertices])
    return va.shape == vb.shape and np.allclose(va, vb, atol=1e-4)


def link(name, corner, side):
    obj = bpy.data.objects[f"{name}_{corner}"]
    entry = pose(obj, f"SM_{name}_{side}")
    _, telescopes, hub_mounted = next(item for item in LINKS if item[0] == name)
    entry.update(end=point(bpy.data.objects[f"End{name}_{corner}"].matrix_world.translation),
                 stretch=telescopes, hub_mounted=hub_mounted)
    return entry


def corner(name, front, left):
    side = "L" if left else "R"
    wheel = bpy.data.objects["Wheel_" + name]
    return {"name": name, "front": front, "left": left, "hub": point(wheel.matrix_world.translation),
            "wheel": pose(wheel, "SM_Wheel_" + side),
            "upright": pose(bpy.data.objects["Upright_" + name], "SM_Upright_" + side),
            "links": [link(item[0], name, side) for item in LINKS]}


def parts():
    """Front-left and front-right parts stand for both axles; rear copies must match them."""
    for part in ["Wheel", "Upright"] + [item[0] for item in LINKS]:
        for front, rear, side in (("FL", "RL", "L"), ("FR", "RR", "R")):
            assert same_shape(f"{part}_{front}", f"{part}_{rear}"), f"{part}_{rear} differs from {front}"
            export([bpy.data.objects[f"{part}_{front}"]], f"SM_{part}_{side}")


def main():
    os.makedirs(EXPORT, exist_ok=True)
    export([bpy.data.objects[name] for name in BODY], "SM_BuggyBody")
    export([bpy.data.objects["Handwheel"]], "SM_BuggyHandwheel")
    parts()
    rig = {"body": pose(bpy.data.objects["Chassis"], "SM_BuggyBody"),
           "handwheel": pose(bpy.data.objects["Handwheel"], "SM_BuggyHandwheel"),
           "steering_axis": point(bpy.data.objects["SteeringAxis"].matrix_world.translation),
           "driver_mount": point(bpy.data.objects["DriverMount"].matrix_world.translation),
           "corners": [corner(*item) for item in CORNERS]}
    with open(os.path.join(HERE, "BuggyRig.json"), "w", encoding="utf-8") as fh:
        json.dump(rig, fh, indent=1)
    print("EXPORTED", len(os.listdir(EXPORT)), "files")


main()
