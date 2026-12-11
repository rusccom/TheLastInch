"""Hero placement table and summer backlit lighting/sky/volumetric fog/post-process matching Image/Map/1.png."""
import unreal
from Features.Atmosphere import daylight

# Morning backlighting streaming from upper-left-front through translucent leaves onto the sunlit trail
REF_SUN = unreal.Rotator(roll=0.0, pitch=-27.0, yaw=205.0)

# (mesh_key, x_m, y_m, dz_m, rot_deg(r,p,y), scale)
HERO_PLACEMENTS = (
    # Sculpted 6-petal silk poppy directly on trail ahead of buggy for instant 3D bend interaction
    ("micro_poppy", -8.0, 0.55, -0.08, (0, 0, 28), 0.92),
    # Production ant-scale landmarks framing the starting trail & hero vista (1 real cm = 1 UE metre)
    ("bottle_cap", -3.8, -1.65, -0.08, (7, -9, 38), 1.00),
    ("acorn", 0.4, 2.25, -0.10, (0, 6, -42), 1.05),
    ("acorn", -10.5, 2.60, -0.08, (0, -8, 125), 0.92),
    ("mushroom", 6.6, -2.95, -0.15, (0, 0, -25), 1.05),
    ("mushroom", 11.8, 1.85, -0.15, (0, 0, 140), 1.18),
    ("fallen_leaf", -6.4, 4.10, -0.16, (14, -6, -24), 0.96),
    ("fallen_leaf", 8.4, 0.65, -0.08, (-3, 4, 18), 0.92),
    ("gnarled_twig", -1.2, 4.85, -0.12, (5, -8, 16), 1.00),
    ("gnarled_twig", 12.6, -2.40, -0.18, (0, 6, 72), 0.95),
    # Towering 10-15m arching wild grass ribbons framing the embankments (true ant-scale canopy)
    ("grass_ribbon", -11.8, 5.20, -0.15, (0, 0, -35), 0.95),
    ("grass_ribbon", -4.6, -5.60, -0.15, (0, 0, 62), 1.05),
    ("grass_ribbon", 3.2, 5.80, -0.15, (0, 0, -115), 1.10),
    ("grass_ribbon", 9.4, -6.40, -0.15, (0, 0, 40), 1.15),
    ("grass_ribbon", 15.2, 3.60, -0.15, (0, 0, -155), 1.10),
    # Foreground left embankment: row of 5 giant carrots protruding out of dark soil bank
    ("carrot", -11.4, -3.55, -0.35, (18, 4, 10), 1.05),
    ("carrot", -9.6, -3.85, -0.35, (16, -5, -18), 0.96),
    ("carrot", -7.8, -4.10, -0.35, (14, 6, 28), 0.92),
    ("carrot", -6.1, -4.35, -0.35, (15, -3, -12), 0.88),
    ("carrot", -13.2, -3.80, -0.35, (20, 5, 40), 1.12),
    # Mid-left arching tomato trees with hanging glossy red & green tomato clusters over the left fork
    ("tomato", -3.2, -3.45, -0.20, (0, 0, -25), 0.95),
    ("tomato", 1.8, -4.40, -0.20, (0, 0, 18), 1.05),
    ("tomato", 6.8, -5.80, -0.20, (0, 0, -45), 1.10),
    ("tomato", 12.2, -6.20, -0.20, (0, 0, 32), 1.12),
    ("tomato", 17.5, -5.00, -0.20, (0, 0, -15), 1.18),
    # Central raised mossy island: mossy river boulders, giant ruby-stalk Swiss Chard & curly green/red lettuce
    ("boulder_a", 1.35, -0.45, -0.18, (4, -5, 22), 1.02),
    ("boulder_b", 2.40, 1.35, -0.16, (-4, 6, -35), 1.08),
    ("boulder_b", 0.65, -1.65, -0.18, (3, 4, 65), 0.72),
    ("boulder_a", 4.60, 2.05, -0.18, (-5, -3, 115), 0.88),
    ("chard", 3.95, 0.35, -0.12, (0, 0, 14), 1.08),
    ("chard", 5.20, 0.95, -0.12, (0, 0, 145), 0.86),
    ("lettuce_g", 2.15, -1.75, -0.08, (0, 0, 35), 1.15),
    ("lettuce_g", 3.20, -2.05, -0.08, (0, 0, 120), 0.92),
    ("lettuce_r", 2.95, 0.10, -0.08, (0, 0, 65), 0.95),
    ("lettuce_r", 4.35, -0.95, -0.08, (0, 0, 195), 0.85),
    # Foreground right embankment: cascading squash vines with glowing palmate canopy, golden blossom & striped gourd
    ("squash", -4.8, 3.85, -0.10, (0, 0, -18), 1.08),
    ("squash", -9.2, 4.55, -0.10, (0, 0, 12), 1.02),
    ("squash", -0.6, 5.45, -0.10, (0, 0, -35), 0.94),
    # Upper-right sunlit wildflower ridge: mossy boulders, sculpted poppies & tall purple lupine spires
    ("boulder_a", 9.6, 4.35, -0.18, (3, 6, -18), 1.25),
    ("boulder_b", 7.4, 3.65, -0.16, (-4, 4, 42), 0.95),
    ("boulder_b", 13.8, 7.60, -0.18, (2, -5, 88), 1.15),
    ("micro_poppy", 9.2, 3.25, -0.10, (0, 0, 15), 1.05),
    ("micro_poppy", 11.4, 5.20, -0.10, (0, 0, 72), 1.12),
    ("micro_poppy", 13.6, 4.40, -0.10, (0, 0, 140), 1.00),
    ("micro_poppy", 15.8, 6.80, -0.10, (0, 0, 210), 1.15),
    ("micro_poppy", 10.6, 7.60, -0.10, (0, 0, 35), 0.98),
    ("micro_poppy", 14.2, 10.2, -0.10, (0, 0, 110), 1.15),
    ("micro_poppy", 18.0, 11.8, -0.10, (0, 0, 225), 1.20),
    ("lupine", 12.2, 5.80, -0.10, (0, 0, 20), 1.08),
    ("lupine", 14.4, 6.40, -0.10, (0, 0, 95), 1.15),
    ("lupine", 16.5, 8.20, -0.10, (0, 0, 165), 1.10),
    ("lupine", 11.8, 8.80, -0.10, (0, 0, 240), 1.00),
    ("lupine", 18.2, 5.60, -0.10, (0, 0, 55), 1.18),
    ("lupine", 16.0, 11.5, -0.10, (0, 0, 145), 1.20),
    ("lettuce_g", 11.5, 9.5, -0.08, (0, 0, 40), 1.45),
    ("lettuce_g", 14.5, 11.5, -0.08, (0, 0, 160), 1.60),
    ("chard", 16.5, 9.5, -0.12, (0, 0, 60), 1.35),
    # Lush garden backdrop closing the horizon cleanly around both trail forks
    ("tomato", 21.5, -1.8, -0.20, (0, 0, 48), 1.35),
    ("tomato", 23.0, -9.5, -0.20, (0, 0, -60), 1.30),
    ("tomato", 19.5, 11.5, -0.20, (0, 0, 120), 1.25),
    ("carrot", 14.5, -9.2, -0.35, (14, 0, 35), 1.25),
    ("carrot", -14.5, -6.5, -0.35, (16, 0, -25), 1.20),
    ("squash", 22.0, 4.5, -0.10, (0, 0, 115), 1.25),
    ("chard", 16.5, -2.2, -0.12, (0, 0, 75), 1.15),
    ("micro_poppy", 19.5, 2.2, -0.10, (0, 0, 105), 1.15),
    ("micro_poppy", 22.0, 9.5, -0.10, (0, 0, 185), 1.20),
)


def dress_summer_sky():
    """Vibrant blue summer sky with volumetric cumulus clouds, god-ray volumetric fog & macro filmic post-process."""
    daylight.dress(sun_rot=REF_SUN, temp=5550.0, fog_density=0.0045)
    daylight.spawn(unreal.VolumetricCloud, "Summer clouds")
    for actor in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if isinstance(actor, unreal.DirectionalLight):
            tune_sun(actor.get_component_by_class(unreal.DirectionalLightComponent))
        elif isinstance(actor, unreal.SkyLight):
            actor.get_component_by_class(unreal.SkyLightComponent).set_editor_property("intensity", 2.35)
        elif isinstance(actor, unreal.ExponentialHeightFog):
            tune_volumetric_fog(actor.get_component_by_class(unreal.ExponentialHeightFogComponent))
        elif isinstance(actor, unreal.PostProcessVolume):
            tune_post_process(actor)


def tune_sun(comp):
    comp.set_editor_property("intensity", 66000.0)
    comp.set_volumetric_scattering_intensity(2.2)
    comp.set_editor_property("contact_shadow_length", 0.08)


def tune_volumetric_fog(fog):
    fog.set_editor_property("enable_volumetric_fog", True)
    fog.set_volumetric_fog_scattering_distribution(0.62)
    fog.set_volumetric_fog_albedo(unreal.Color(r=255, g=244, b=220, a=255))
    fog.set_volumetric_fog_extinction_scale(0.42)
    fog.set_volumetric_fog_distance(4500.0)


def tune_post_process(volume):
    s = volume.get_editor_property("settings")
    overrides = (
        ("auto_exposure_min_brightness", 12.2),
        ("auto_exposure_max_brightness", 13.8),
        ("color_saturation", unreal.Vector4(1.10, 1.12, 1.07, 1.0)),
        ("color_contrast", unreal.Vector4(1.04, 1.04, 1.04, 1.0)),
        ("film_slope", 0.88),
        ("film_toe", 0.55),
        ("bloom_intensity", 0.48),
        ("bloom_threshold", 1.15),
        ("vignette_intensity", 0.24),
        ("local_exposure_highlight_contrast_scale", 0.80),
        ("local_exposure_shadow_contrast_scale", 0.82),
    )
    for prop, val in overrides:
        s.set_editor_property("override_" + prop, True)
        s.set_editor_property(prop, val)
    volume.set_editor_property("settings", s)
