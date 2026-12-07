"""Dense full-map instanced micro-scatter across 72m x 72m: ALL stones active to suspension, twigs/grass non-colliding."""
import math
import random
import unreal


def populate(meshes, scanned_rocks, sample_fn):
    """Every stone (small FlatPebble & medium Cobble) collides for suspension; twigs/grass/clover/sprouts do not."""
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    field = actors.spawn_actor_from_class(unreal.ScatterField, unreal.Vector(0, 0, 0), unreal.Rotator())
    field.set_actor_label("Garden ecosystem")
    rng = random.Random(404)
    add_layer(field, scanned_rocks["FlatPebble"], rock_spots(rng, sample_fn, (380, (0.16, 0.44), -0.02)), True)
    add_layer(field, scanned_rocks["Cobble"], cobble_spots(rng, sample_fn, (140, (0.32, 0.78), -0.06)), True)
    add_layer(field, meshes["twig"], trail_spots(rng, sample_fn, (170, (0.45, 1.20), -0.02)), False)
    add_layer(field, meshes["grass"], bank_spots(rng, sample_fn, (650, (0.65, 1.55), -0.06)), False)
    add_layer(field, meshes["clover"], moss_spots(rng, sample_fn, (280, (0.70, 1.55), -0.04)), False)
    add_layer(field, meshes["sprout"], trail_spots(rng, sample_fn, (180, (0.65, 1.35), -0.03)), False)
    return field


def add_layer(field, mesh, transforms, collide):
    if mesh and transforms:
        field.add_instances(mesh, transforms, collide)
        unreal.log(f"Garden scatter: {len(transforms)} x {mesh.get_name()} (collide={collide})")


def make_xf(pos_m, rng, sc_range, flat_z=1.0):
    sc = rng.uniform(*sc_range)
    rot = unreal.Rotator(roll=rng.uniform(-10.0, 10.0), pitch=rng.uniform(-10.0, 10.0), yaw=rng.uniform(0.0, 360.0))
    return unreal.Transform(unreal.Vector(pos_m[0] * 100.0, pos_m[1] * 100.0, pos_m[2] * 100.0), rot, unreal.Vector(sc, sc, sc * flat_z))


def near_spawn(x_m, y_m):
    return math.hypot(x_m + 5.6, y_m - 0.15) < 1.6 or math.hypot(x_m + 13.2, y_m + 0.75) < 2.8


def sample_filtered(rng, sample_fn, spec, accept):
    count, sc_range, dz_m = spec
    out, tries = [], 0
    while len(out) < count and tries < count * 22:
        tries += 1
        x_m, y_m = rng.uniform(-33.0, 33.0), rng.uniform(-33.0, 33.0)
        if near_spawn(x_m, y_m):
            continue
        z_m, wp, wb, wm = sample_fn(x_m, y_m)
        if accept(wp, wb, wm):
            out.append(make_xf((x_m, y_m, z_m + dz_m), rng, sc_range))
    return out


def rock_spots(rng, sample_fn, spec):
    return sample_filtered(rng, sample_fn, spec, lambda wp, wb, wm: wp >= 0.12)


def cobble_spots(rng, sample_fn, spec):
    return sample_filtered(rng, sample_fn, spec, lambda wp, wb, wm: 0.04 <= wp <= 0.78)


def trail_spots(rng, sample_fn, spec):
    return sample_filtered(rng, sample_fn, spec, lambda wp, wb, wm: 0.16 <= wp <= 0.88)


def bank_spots(rng, sample_fn, spec):
    return sample_filtered(rng, sample_fn, spec, lambda wp, wb, wm: wp < 0.28 and (wb + wm) > 0.62)


def moss_spots(rng, sample_fn, spec):
    return sample_filtered(rng, sample_fn, spec, lambda wp, wb, wm: wp < 0.24 and wm > 0.24)
