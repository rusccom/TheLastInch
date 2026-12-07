"""Level viewport stills: place the editor camera and save a HighResShot."""
import math
import unreal

WIDTH, HEIGHT = 1600, 900


def level_editor():
    return unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)


def prepare():
    """Realtime game view without editor icons, still drawn while another app is in front."""
    unreal.ViewportRendering.keep_drawing_in_background()
    level = level_editor()
    key = level.get_active_viewport_config_key()
    level.editor_set_viewport_realtime(True, key)
    level.editor_set_game_view(True, key)


def aim(eye, target, vertical_fov):
    """Eye and target in centimetres; vertical field of view in degrees."""
    level = level_editor()
    key = level.get_active_viewport_config_key()
    level.set_level_viewport_camera_info(eye, unreal.MathLibrary.find_look_at_rotation(eye, target), key)
    half = math.radians(vertical_fov) / 2
    level.set_level_viewport_fov(math.degrees(2 * math.atan(math.tan(half) * WIDTH / HEIGHT)), key)


def shoot(path):
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    unreal.SystemLibrary.execute_console_command(world, f"HighResShot {WIDTH}x{HEIGHT} filename={path}")
