"""Daylight shared by every map: hot early-afternoon sun, physical sky and sky light,
light dusty haze, exposure held near a sunny-day EV."""
import unreal

# Sunlight travels 54 degrees downward, coming from 35 degrees west of north.
SUN = unreal.Rotator(roll=0.0, pitch=-54.0, yaw=145.0)


def spawn(actor_class, label, rotation=None):
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    actor = actors.spawn_actor_from_class(actor_class, unreal.Vector(0, 0, 0), rotation or unreal.Rotator())
    actor.set_actor_label(label)
    return actor


def dress(sun_rot=SUN, temp=5800.0, fog_density=0.02):
    sun(sun_rot, temp)
    spawn(unreal.SkyAtmosphere, "Sky atmosphere")
    sky_light()
    haze(fog_density)
    look()


def sun(sun_rot=SUN, temp=5800.0):
    light = spawn(unreal.DirectionalLight, "Sun", sun_rot).get_component_by_class(unreal.DirectionalLightComponent)
    light.set_editor_property("intensity", 75000.0)           # lux, clear midday sky
    light.set_editor_property("light_source_angle", 0.53)
    light.set_editor_property("use_temperature", True)
    light.set_editor_property("temperature", temp)
    light.set_editor_property("atmosphere_sun_light", True)


def sky_light():
    light = spawn(unreal.SkyLight, "Sky light").get_component_by_class(unreal.SkyLightComponent)
    light.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
    light.set_editor_property("real_time_capture", True)


def haze(fog_density=0.02):
    fog = spawn(unreal.ExponentialHeightFog, "Haze").get_component_by_class(unreal.ExponentialHeightFogComponent)
    fog.set_editor_property("fog_density", fog_density)
    fog.set_editor_property("fog_height_falloff", 0.2)


def look():
    volume = spawn(unreal.PostProcessVolume, "Daylight look")
    volume.set_editor_property("unbound", True)
    settings = volume.get_editor_property("settings")
    settings.set_editor_property("override_auto_exposure_min_brightness", True)
    settings.set_editor_property("auto_exposure_min_brightness", 13.0)
    settings.set_editor_property("override_auto_exposure_max_brightness", True)
    settings.set_editor_property("auto_exposure_max_brightness", 15.0)
    volume.set_editor_property("settings", settings)
