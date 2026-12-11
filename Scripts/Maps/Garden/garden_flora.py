"""Full-map balanced distribution of solid big plants, soft flowers, and climbable mossy 4K boulders."""
import math
import random
import unreal
from Maps.Garden import garden_scene

# (key, count, min_dist_m, scale_range, dz_m, collide, tilt_mode, max_wp, layer)
PLANT_SPECS = (
    ("tomato", 16, 7.2, (0.92, 1.28), -0.35, True, "upright", 0.06, "big"),
    ("squash", 14, 6.8, (0.88, 1.24), -0.25, True, "slope", 0.06, "big"),
    ("mushroom", 10, 5.4, (0.78, 1.25), -0.20, True, "upright", 0.16, "big"),
    ("carrot", 18, 4.8, (0.85, 1.22), -0.45, True, "carrot", 0.08, "big"),
    ("chard", 18, 4.4, (0.88, 1.32), -0.25, True, "upright", 0.12, "big"),
    ("gnarled_twig", 12, 6.2, (0.82, 1.18), -0.16, True, "slope", 0.32, "floor"),
    ("fallen_leaf", 14, 5.4, (0.78, 1.18), -0.06, True, "slope", 0.30, "floor"),
    ("acorn", 16, 3.8, (0.82, 1.18), -0.10, True, "slope", 0.34, "floor"),
    ("bottle_cap", 2, 14.0, (0.95, 1.05), -0.10, True, "slope", 0.34, "floor"),
    ("grass_ribbon", 42, 3.8, (0.80, 1.25), -0.20, False, "upright", 0.22, "soft"),
    ("micro_poppy", 32, 3.4, (0.85, 1.20), -0.20, False, "upright", 0.22, "soft"),
    ("lupine", 24, 3.4, (0.92, 1.32), -0.25, False, "upright", 0.20, "soft"),
    ("lettuce_g", 20, 3.4, (0.88, 1.48), -0.18, False, "slope", 0.20, "soft"),
    ("lettuce_r", 16, 3.4, (0.85, 1.40), -0.18, False, "slope", 0.20, "soft"),
)


def populate(field, meshes, rocks, mossy, terrain_fns):
    """Distribute climbable mossy 4K boulders + ant-scale landmarks and flora across 72m x 72m."""
    sample_fn, slope_fn = terrain_fns
    rng = random.Random(808)
    big = [(x, y, 2.8) for _, x, y, *_ in garden_scene.HERO_PLACEMENTS]
    place_boulders(rng, big, rocks, mossy, terrain_fns)
    place_trail_boulders(rng, rocks, mossy, terrain_fns)
    buckets = {"big": big, "floor": [], "soft": []}
    for spec in PLANT_SPECS:
        xfs = pick_spots(rng, buckets, sample_fn, slope_fn, spec)
        key, collide = spec[0], spec[5]
        if xfs and key in meshes:
            field.add_instances(meshes[key], xfs, collide)
            unreal.log(f"Garden flora: {len(xfs)} x {key} (collide={collide})")


def clear_of(x, y, radius, used, factor=0.55):
    if math.hypot(x + 5.6, y - 0.15) < 3.4 or math.hypot(x + 13.2, y + 0.75) < 4.8:
        return False
    return all(math.hypot(x - ux, y - uy) >= (radius + ur) * factor for ux, uy, ur in used)


def clear_layered(x, y, radius, buckets, layer):
    if layer == "big":
        return clear_of(x, y, radius, buckets["big"], 0.55)
    trunk_gap = 2.0 if layer == "floor" else 1.5
    if not clear_of(x, y, trunk_gap, buckets["big"], 0.42):
        return False
    return clear_of(x, y, radius, buckets[layer], 0.65)


def make_rot(rng, tilt_mode, slope_fn, xy):
    _, pitch, roll = slope_fn(xy[0], xy[1])
    yaw = rng.uniform(0.0, 360.0)
    if tilt_mode == "carrot":
        return unreal.Rotator(roll=rng.uniform(10.0, 20.0), pitch=rng.uniform(-6.0, 6.0), yaw=yaw)
    if tilt_mode == "slope":
        return unreal.Rotator(roll=roll * 0.65, pitch=pitch * 0.65, yaw=yaw)
    return unreal.Rotator(roll=rng.uniform(-5.0, 5.0), pitch=rng.uniform(-5.0, 5.0), yaw=yaw)


def pick_spots(rng, buckets, sample_fn, slope_fn, spec):
    _, count, min_d, sc_rng, dz_m, _, tilt_mode, max_wp, layer = spec
    out, tries = [], 0
    while len(out) < count and tries < count * 80:
        tries += 1
        x, y = rng.uniform(-32.5, 32.5), rng.uniform(-32.5, 32.5)
        z, wp, _, _ = sample_fn(x, y)
        if wp > max_wp or not clear_layered(x, y, min_d, buckets, layer):
            continue
        buckets[layer].append((x, y, min_d))
        sc = rng.uniform(*sc_rng)
        rot = make_rot(rng, tilt_mode, slope_fn, (x, y))
        out.append(unreal.Transform(unreal.Vector(x * 100.0, y * 100.0, (z + dz_m) * 100.0), rot, unreal.Vector(sc, sc, sc)))
    return out


def spawn_crawl_rock(actors, rocks, mossy, info):
    rk, pos_m, rot, scale_xyz, label = info
    actor = actors.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(*[v * 100.0 for v in pos_m]), rot)
    actor.set_actor_label(label)
    actor.set_actor_scale3d(unreal.Vector(*scale_xyz))
    actor.static_mesh_component.set_static_mesh(rocks[rk])
    actor.static_mesh_component.set_material(0, mossy[rk])
    actor.static_mesh_component.set_collision_profile_name("BlockAll")


def place_boulders(rng, used, rocks, mossy, terrain_fns):
    """Sloped crawlable mossy boulders across hills so the buggy can drive up and over them."""
    sample_fn, slope_fn = terrain_fns
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    placed, tries = 0, 0
    while placed < 18 and tries < 900:
        tries += 1
        x, y = rng.uniform(-31.0, 31.0), rng.uniform(-31.0, 31.0)
        z, wp, _, _ = sample_fn(x, y)
        if wp > 0.08 or not clear_of(x, y, 4.8, used):
            continue
        used.append((x, y, 4.8))
        rk = "Boulder" if placed % 2 == 0 else "Granite"
        sc = rng.uniform(1.75, 2.70)
        spawn_crawl_rock(actors, rocks, mossy, (rk, (x, y, z - 0.34), make_rot(rng, "slope", slope_fn, (x, y)), (sc, sc, sc * 0.54), f"Hill{rk}_{placed}"))
        placed += 1
    unreal.log(f"Garden flora: {placed} climbable hill boulders placed")


def place_trail_boulders(rng, rocks, mossy, terrain_fns):
    """Low, sloped crawlable rock slabs right along outer off-road climbs for 4x4 rock-crawling."""
    sample_fn, slope_fn = terrain_fns
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    placed, tries, spots = 0, 0, []
    while placed < 14 and tries < 800:
        tries += 1
        x, y = rng.uniform(-27.0, 27.0), rng.uniform(-27.0, 27.0)
        if math.hypot(x + 9.5, y + 0.3) < 9.0:
            continue
        z, wp, _, _ = sample_fn(x, y)
        if wp < 0.35 or any(math.hypot(x - sx, y - sy) < 6.0 for sx, sy in spots):
            continue
        spots.append((x, y))
        rk = "Boulder" if placed % 2 == 0 else "Granite"
        sc = rng.uniform(1.25, 1.95)
        spawn_crawl_rock(actors, rocks, mossy, (rk, (x, y, z - 0.24), make_rot(rng, "slope", slope_fn, (x, y)), (sc, sc, sc * 0.44), f"CrawlRock_{placed}"))
        placed += 1
    unreal.log(f"Garden flora: {placed} climbable trail rock-crawler slabs placed")
