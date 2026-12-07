"""Quick look-dev renders of each plant collection (Blender background mode)."""
import math
import bpy
from mathutils import Vector


def stage():
    scene = bpy.context.scene
    world = bpy.data.worlds.new("Sky")
    world.color = (0.55, 0.65, 0.8)
    scene.world = world
    sun = bpy.data.lights.new("Sun", "SUN")
    sun.energy = 4.0
    sun.angle = math.radians(1.5)
    obj = bpy.data.objects.new("Sun", sun)
    obj.rotation_euler = (math.radians(40), 0, math.radians(-145))
    scene.collection.objects.link(obj)
    cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    scene.render.resolution_x, scene.render.resolution_y = 1280, 900
    scene.view_settings.view_transform = "AgX"
    return cam


def frame(cam, objects, azimuth, elevation):
    pts = [o.matrix_world @ Vector(c) for o in objects for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    centre, size = (lo + hi) / 2, (hi - lo).length
    a, e = math.radians(azimuth), math.radians(elevation)
    cam.location = centre + Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) * size * 1.05
    cam.rotation_euler = (centre - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 35
    cam.data.clip_end = size * 10


def render(collections, path_of, views):
    scene = bpy.context.scene
    cam = stage()
    for engine in ("BLENDER_EEVEE", "CYCLES"):
        try:
            scene.render.engine = engine
            break
        except TypeError:
            continue
    scene.cycles.samples = 24
    for name, coll in collections.items():
        for other in collections.values():
            other.hide_render = other is not coll
        meshes = [o for o in coll.objects if not o.name.endswith("_Collider")]
        for o in coll.objects:
            o.hide_render = o.name.endswith("_Collider")
        for tag, (az, el) in views.items():
            frame(cam, meshes, az, el)
            scene.render.filepath = path_of(name, tag)
            bpy.ops.render.render(write_still=True)
