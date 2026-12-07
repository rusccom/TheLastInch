"""Rebuild the TestGround level from ArtSource and save it to /Game/Maps/TestGround/TestGround."""
import unreal
from Features.Atmosphere import daylight
from Features.Buggy import buggy_assets
from Features.Editor import level_rebuild
from Features.Landscape.relief_terrain import Relief
from Features.Rocks import rock_library
from Features.Scatter import scatter_field
from Features.Soil import soil_library
from Maps.TestGround import test_paths as paths, test_props

RELIEF = Relief(paths.RELIEF, "TestGround")
SPAWN = (-2000.0, 0.0)     # cm: south end of the pad, facing north up the ramps
RIDE = 60.0                # cm from the soil to the buggy origin at rest (58), plus a little drop


def rebuild():
    level_rebuild.rebuild(paths.LEVEL, paths.LAYERS, dress)


def dress(world):
    RELIEF.build(world, soil_library.build(), soil_library.LAYERS, paths.LAYERS).set_actor_label("Test soil")
    daylight.dress()
    scatter_field.place(RELIEF.layout, rock_library.build(), "Stone lanes")
    test_props.place(RELIEF.height_at)
    x, y = SPAWN
    buggy_assets.place(unreal.Vector(x, y, RELIEF.height_at(x, y) + RIDE), 0.0)
