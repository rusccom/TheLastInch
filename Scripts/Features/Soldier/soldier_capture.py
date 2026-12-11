"""Look-dev and animation-pose verification stills of FieldScout in Garden (Saved/Captures/Soldier)."""
import os
import unreal
from Features import project
from Features.Editor import viewport_shot

CAPTURES = os.path.join(project.CAPTURES, "Soldier")
CAPSULE_HALF_H = 90.0

# (name, pose=(speed_cms, crouch, phase), eye_local=(fwd, right, up), tgt_local=(fwd, right, up), fov)
SHOTS = (
    ("soldier_front", (0.0, False, 0.22), (255, 65, 108), (0, 0, 94), 46),
    ("soldier_face", (0.0, False, 0.22), (82, 16, 158), (0, 0, 156), 34),
    ("soldier_side", (0.0, False, 0.22), (25, 255, 98), (0, 0, 90), 46),
    ("soldier_back", (0.0, False, 0.22), (-255, -75, 114), (0, 0, 96), 46),
    ("soldier_walk", (148.0, False, 0.0), (110, 235, 96), (0, 0, 88), 46),
    ("soldier_run", (360.0, False, 0.0), (110, 245, 96), (0, 0, 86), 46),
    ("soldier_crouch_idle", (0.0, True, 0.22), (175, 155, 86), (0, 0, 68), 46),
    ("soldier_crouch_walk", (118.0, True, 0.0), (95, 225, 80), (0, 0, 68), 46),
)


def find_scout():
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    scout = next((a for a in actors if isinstance(a, unreal.SoldierCharacter)), None)
    if not scout:
        raise RuntimeError("No ASoldierCharacter found in active level")
    return scout


def local_point(scout, offset):
    loc = scout.get_actor_location()
    feet = unreal.Vector(loc.x, loc.y, loc.z - CAPSULE_HALF_H)
    fwd = scout.get_actor_forward_vector()
    right = scout.get_actor_right_vector()
    return feet + fwd * offset[0] + right * offset[1] + unreal.Vector(0.0, 0.0, offset[2])


def prepare_capture():
    os.makedirs(CAPTURES, exist_ok=True)
    for old in os.listdir(CAPTURES):
        os.remove(os.path.join(CAPTURES, old))
    viewport_shot.prepare()
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    unreal.SystemLibrary.execute_console_command(world, "r.Streaming.FullyLoadUsedTextures 1")
    scout = find_scout()
    scout.mesh.set_update_animation_in_editor(True)
    scout.mesh.set_animation_mode(unreal.AnimationMode.ANIMATION_BLUEPRINT, True)


def stage_shot(pose, eye_off, tgt_off, fov):
    scout = find_scout()
    scout.set_preview_pose(pose[0], pose[1], pose[2])
    viewport_shot.aim(local_point(scout, eye_off), local_point(scout, tgt_off), fov)


def cleanup_preview():
    scout = find_scout()
    scout.clear_preview_pose()
    scout.mesh.set_update_animation_in_editor(False)


def steps():
    """Return ticker steps to capture all 8 Soldier look-dev and animation stills."""
    out = [prepare_capture, 20]
    for idx, (name, pose, eye, tgt, fov) in enumerate(SHOTS):
        path = os.path.join(CAPTURES, name + ".png").replace("\\", "/")
        settle = 120 if idx == 0 else 40
        out += [
            lambda p=pose, e=eye, t=tgt, f=fov: stage_shot(p, e, t, f),
            15, unreal.CompileQueue.finish_all, settle,
            lambda p=path: viewport_shot.shoot(p), 20,
        ]
    out.append(cleanup_preview)
    return out
