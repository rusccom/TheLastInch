"""Loose physics props for proving grounds: engine primitives (1 m, centred) with real masses that
the buggy can push, topple and roll."""
from dataclasses import dataclass
import unreal
from Features.Props import prop_material

CONTENT = "/Game/Features/Props"
SHAPES = {"Cube": "/Engine/BasicShapes/Cube", "Cylinder": "/Engine/BasicShapes/Cylinder",
          "Sphere": "/Engine/BasicShapes/Sphere"}
# paint: linear r, g, b, roughness
PAINTS = {"Crate": (0.32, 0.2, 0.09, 0.8), "Drum": (0.45, 0.04, 0.02, 0.45),
          "Log": (0.11, 0.065, 0.035, 0.9), "Ball": (0.04, 0.12, 0.45, 0.35)}


@dataclass(frozen=True)
class Prop:
    paint: str              # key of PAINTS
    shape: str              # key of SHAPES
    size: tuple             # scale = metres along the primitive's X, Y, Z
    mass: float             # kg
    rotation: tuple = (0.0, 0.0, 0.0)   # roll, pitch, yaw (degrees)


def paints():
    """Rebuilds the prop materials; instances by paint name."""
    if unreal.EditorAssetLibrary.does_directory_exist(CONTENT):
        unreal.EditorAssetLibrary.delete_directory(CONTENT)
    parent = prop_material.master(CONTENT)
    return {name: prop_material.paint(CONTENT, name, finish, parent) for name, finish in PAINTS.items()}


def spawn(prop, location, surfaces, label):
    """location: centre of the prop in cm."""
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    roll, pitch, yaw = prop.rotation
    actor = actors.spawn_actor_from_class(unreal.StaticMeshActor, location, unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw))
    actor.set_actor_label(label)
    actor.set_actor_scale3d(unreal.Vector(*prop.size))
    body = actor.static_mesh_component
    body.set_mobility(unreal.ComponentMobility.MOVABLE)
    body.set_static_mesh(unreal.load_asset(SHAPES[prop.shape]))
    body.set_material(0, surfaces[prop.paint])
    body.set_collision_profile_name("PhysicsActor")
    body.set_simulate_physics(True)
    body.set_mass_override_in_kg("", prop.mass, True)
    return actor
