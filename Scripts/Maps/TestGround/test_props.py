"""Loose props on the pad north and east of the spawn: drums to bowl over, a crate pyramid,
logs lying across a lane of their own and big light balls."""
import unreal
from Features.Props.physics_props import Prop, paints, spawn

CRATE = Prop("Crate", "Cube", (1.0, 1.0, 1.0), 60.0)
DRUM = Prop("Drum", "Cylinder", (0.7, 0.7, 1.0), 40.0)
LOG = Prop("Log", "Cylinder", (0.5, 0.5, 5.0), 400.0, (90.0, 0.0, 0.0))
BALL = Prop("Ball", "Sphere", (1.5, 1.5, 1.5), 25.0)


def layout():
    """(prop, X north m, Y east m, centre height above the soil m)."""
    out = [(DRUM, -5.0, 12.0 + 2.4 * k, 0.5) for k in range(6)]
    out += [(LOG, 20.0 + 6.0 * k, -15.0, 0.25) for k in range(3)]
    out += [(BALL, 0.0, 30.0 + 2.0 * k, 0.75) for k in range(4)]
    for row in range(4):
        out += [(CRATE, 10.0, 14.0 + 0.55 * row + 1.1 * k, 0.5 + row) for k in range(4 - row)]
    return out


def place(height_at):
    surfaces = paints()
    for index, (prop, x, y, lift) in enumerate(layout()):
        centre = unreal.Vector(x * 100, y * 100, height_at(x * 100, y * 100) + lift * 100 + 1.0)
        spawn(prop, centre, surfaces, f"{prop.paint} {index + 1:02d}")
