"""Rebuild the compact reference-matched Garden diorama (/Game/Maps/Garden/Garden) from Image/Map/1.png & Image/Soldier/1."""
import os
import sys
import unreal
from Features import project
from Features.Atmosphere import fx_materials
from Features.Buggy import buggy_assets
from Features.Editor import level_rebuild
from Features.GardenPlants import plant_collision, ref_library
from Features.MicroProps import micro_library
from Features.Rocks import garden_rocks
from Features.Soldier import soldier_assets
from Maps.Garden import garden_flora, garden_paths as paths, garden_scatter, garden_scene

REF_DIR = os.path.join(project.ART, "Maps", "Garden", "RefAssets")
if REF_DIR not in sys.path:
    sys.path.insert(0, REF_DIR)
from ref_terrain_math import sample_terrain, terrain_slope_deg

SCOUT_X_M, SCOUT_Y_M, SCOUT_YAW = -5.6, 0.15, 22.0
BUGGY_X_M, BUGGY_Y_M, BUGGY_YAW = -13.2, -0.75, 12.0


def height_at(x_cm, y_cm):
    return sample_terrain(x_cm / 100.0, y_cm / 100.0)[0] * 100.0


def rebuild():
    level_rebuild.rebuild(paths.LEVEL, paths.LAYERS, dress)


def spawn_mesh(mesh, pos_m, rot_scale, label):
    """pos_m=(x, y, dz) in metres; rot_scale=(roll, pitch, yaw, scale)."""
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    z_cm = height_at(pos_m[0] * 100.0, pos_m[1] * 100.0) + pos_m[2] * 100.0
    loc = unreal.Vector(pos_m[0] * 100.0, pos_m[1] * 100.0, z_cm)
    rot = unreal.Rotator(roll=rot_scale[0], pitch=rot_scale[1], yaw=rot_scale[2])
    actor = actors.spawn_actor_from_class(unreal.StaticMeshActor, loc, rot)
    actor.set_actor_label(label)
    sc = rot_scale[3]
    actor.set_actor_scale3d(unreal.Vector(sc, sc, sc))
    actor.static_mesh_component.set_static_mesh(mesh)
    return actor


def spawn_hero(key, meshes, rocks, mossy, spec):
    x_m, y_m, dz_m, rot, sc, idx = spec
    if key in ("boulder_a", "boulder_b"):
        rk = "Boulder" if key == "boulder_a" else "Granite"
        scale = sc * (2.55 if key == "boulder_a" else 2.15)
        actor = spawn_mesh(rocks[rk], (x_m, y_m, dz_m - 0.14), (*rot, scale), f"{rk}_{idx}")
        actor.set_actor_scale3d(unreal.Vector(scale, scale, scale * 0.56))
        actor.static_mesh_component.set_material(0, mossy[rk])
        actor.static_mesh_component.set_collision_profile_name("BlockAll")
        return actor
    actor = spawn_mesh(meshes[key], (x_m, y_m, dz_m), (*rot, sc), f"{key}_{idx}")
    profile = "BlockAll" if (plant_collision.is_solid(key) or micro_library.is_solid(key)) else "NoCollision"
    actor.static_mesh_component.set_collision_profile_name(profile)
    if key in ("micro_poppy", "grass_ribbon"):
        actor.static_mesh_component.set_bounds_scale(2.0)
    return actor


def place_actors(actors):
    pollen = actors.spawn_actor_from_class(unreal.SunPollen, unreal.Vector(SCOUT_X_M * 100.0, SCOUT_Y_M * 100.0, 200.0), unreal.Rotator())
    pollen.set_actor_label("Garden pollen")
    buggy_z = height_at(BUGGY_X_M * 100.0, BUGGY_Y_M * 100.0) + 60.0
    buggy = buggy_assets.place(unreal.Vector(BUGGY_X_M * 100.0, BUGGY_Y_M * 100.0, buggy_z), BUGGY_YAW)
    buggy.set_editor_property("auto_possess_player", unreal.AutoReceiveInput.DISABLED)
    scout_z = height_at(SCOUT_X_M * 100.0, SCOUT_Y_M * 100.0)
    soldier_assets.place(soldier_assets.build(), unreal.Vector(SCOUT_X_M * 100.0, SCOUT_Y_M * 100.0, scout_z), SCOUT_YAW, auto_possess=True)


def dress(_world):
    fx_materials.build()
    meshes = ref_library.build()
    meshes.update(micro_library.build())
    rocks, mossy = garden_rocks.ensure_scanned_rocks()
    garden_scene.dress_summer_sky()
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    terrain = actors.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(0, 0, 0), unreal.Rotator())
    terrain.set_actor_label("GardenTerrain")
    terrain.static_mesh_component.set_static_mesh(meshes["terrain"])
    terrain.static_mesh_component.set_collision_profile_name("BlockAll")
    for idx, (key, x_m, y_m, dz_m, rot, sc) in enumerate(garden_scene.HERO_PLACEMENTS):
        spawn_hero(key, meshes, rocks, mossy, (x_m, y_m, dz_m, rot, sc, idx))
    field = garden_scatter.populate(meshes, rocks, sample_terrain)
    garden_flora.populate(field, meshes, rocks, mossy, (sample_terrain, terrain_slope_deg))
    place_actors(actors)
