"""Write a relief for the Unreal landscape importer: <prefix>Height.r16, <prefix>Layer_<name>.r8
and <prefix>Layout.txt (Terrain header plus placements)."""
import os
from dataclasses import dataclass
import numpy as np
from PIL import Image

PALETTE = np.array([[150, 112, 78], [170, 160, 150], [120, 80, 55], [210, 190, 160]], np.float32)
COLUMNS = "# placements: kind X Y Z (cm, X north, Y east) qx qy qz qw sx sy sz"


@dataclass(frozen=True)
class Terrain:
    folder: str
    prefix: str
    layers: tuple
    height: float       # vertical range of the 16-bit heights, metres
    play: float         # half-size of the drivable area, metres


def weights(channels):
    """Per-vertex layer weights from raw channel strengths, summing to exactly 255."""
    w = np.stack(channels, -1).clip(0, None)
    w /= w.sum(-1, keepdims=True)
    out = (w * 255 + 0.5).astype(np.int16)
    out[..., 0] += 255 - out.sum(-1, dtype=np.int16)
    return out.astype(np.uint8)


def write(terrain, grid, h, splat, lines):
    """Grids are [z, x] (north, east); Unreal rows run along Y (east), so they are transposed."""
    base = os.path.join(terrain.folder, terrain.prefix)
    q = np.clip(h / terrain.height, 0, 1) * 65535 + 0.5
    q.astype("<u2").T.tofile(base + "Height.r16")
    for i, name in enumerate(terrain.layers):
        splat[..., i].T.tofile(f"{base}Layer_{name}.r8")
    head = [COLUMNS, "# terrain size(m) height(m) resolution play(m)",
            f"Terrain {grid.size} {terrain.height} {grid.n} {terrain.play}"]
    with open(base + "Layout.txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(head + lines) + "\n")


def preview(h, splat, step, path):
    """Shaded top view (north up) tinted by the four soil weights, every 4th vertex."""
    small = h[::4, ::4]
    gz, gx = np.gradient(small, step * 4)
    shade = np.clip(0.55 + (gx * -0.6 + gz * 0.5) * 0.9, 0, 1)
    color = (splat[::4, ::4].astype(np.float32) / 255) @ PALETTE
    img = color * shade[..., None]
    Image.fromarray(np.flipud(img.clip(0, 255).astype(np.uint8))).save(path)
