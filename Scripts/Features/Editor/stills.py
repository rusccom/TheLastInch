"""Look-dev stills from the level viewport. A view is (name, eye, target, vertical fov) with
eye and target as (X north m, Y east m, metres above ground); `ground(x, y)` gives cm."""
import os
import unreal
from Features.Editor import viewport_shot


def steps(views, folder, ground):
    """Ticker steps: aim, let shaders and assets finish, let Lumen settle, then shoot."""
    os.makedirs(folder, exist_ok=True)
    for old in os.listdir(folder):
        os.remove(os.path.join(folder, old))
    def spot(x, y, lift):
        return unreal.Vector(x * 100, y * 100, ground(x * 100, y * 100) + lift * 100)

    out = [viewport_shot.prepare]
    for name, eye, target, fov in views:
        path = os.path.join(folder, name + ".png").replace("\\", "/")
        out += [lambda e=eye, t=target, f=fov: viewport_shot.aim(spot(*e), spot(*t), f), 30,
                unreal.CompileQueue.finish_all, 150, lambda p=path: viewport_shot.shoot(p), 20]
    return out
