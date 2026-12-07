"""Exact solid-only simple collisions for big Garden plants (trunks, carrot root, squash/melon, chard core).
Leaves, fronds, twigs, grass, clover, sprouts, and delicate flowers get empty collision so vehicles drive right through."""
import unreal

SOLID_KEYS = frozenset(("terrain", "carrot", "tomato", "squash", "chard", "boulder_a", "boulder_b"))

# (center_cm, rot_rpy_deg, radius_cm, length_cm)
CAPSULES = {
    "carrot": (((2.0, -1.0, 28.0), (0.0, 0.0, 0.0), 56.0, 175.0),),
    "tomato": (
        ((18.0, 8.0, 180.0), (0.0, 6.0, 0.0), 25.0, 380.0),
        ((72.0, 2.0, 540.0), (0.0, 10.0, 0.0), 17.0, 360.0),
    ),
    "squash": (((60.0, -10.0, 62.0), (0.0, 74.0, -10.0), 16.0, 400.0),),
    "chard": (((0.0, 0.0, 65.0), (0.0, 0.0, 0.0), 48.0, 110.0),),
}

# (center_cm, radius_cm) — Blender (0.05, -0.75, 0.62) maps to Unreal (5, +75, 62) cm
SPHERES = {
    "squash": (((5.0, 75.0, 62.0), 80.0),),
}


def is_solid(key):
    return key in SOLID_KEYS


def apply(key, mesh):
    """Assign exact solid-part collision to big plants/terrain, and remove all collision from soft foliage/twigs."""
    editor = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    editor.remove_collisions(mesh)
    body = mesh.get_editor_property("body_setup")
    if not body:
        return
    if key in ("terrain", "boulder_a", "boulder_b"):
        body.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        return
    if key not in CAPSULES and key not in SPHERES:
        body.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_SIMPLE_AS_COMPLEX)
        return
    agg = build_geom(key)
    body.set_editor_property("agg_geom", agg)
    body.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_SIMPLE_AS_COMPLEX)
    mesh.set_editor_property("body_setup", body)
    unreal.log(f"Solid plant collision on {mesh.get_name()}: {len(agg.get_editor_property('sphyl_elems'))} capsules, {len(agg.get_editor_property('sphere_elems'))} spheres")


def build_geom(key):
    agg = unreal.KAggregateGeom()
    caps = []
    for center, rot, rad, length in CAPSULES.get(key, ()):
        el = unreal.KSphylElem()
        el.set_editor_property("center", unreal.Vector(*center))
        el.set_editor_property("rotation", unreal.Rotator(roll=rot[0], pitch=rot[1], yaw=rot[2]))
        el.set_editor_property("radius", rad)
        el.set_editor_property("length", length)
        caps.append(el)
    sphs = []
    for center, rad in SPHERES.get(key, ()):
        el = unreal.KSphereElem()
        el.set_editor_property("center", unreal.Vector(*center))
        el.set_editor_property("radius", rad)
        sphs.append(el)
    agg.set_editor_property("sphyl_elems", caps)
    agg.set_editor_property("sphere_elems", sphs)
    return agg
