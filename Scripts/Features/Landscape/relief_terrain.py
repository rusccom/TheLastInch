"""Landscape built from a relief generator's output: <prefix>Height.r16, <prefix>Layer_<name>.r8
and the Terrain line of <prefix>Layout.txt."""
import os
import struct
import unreal


class Relief:
    def __init__(self, folder, prefix):
        self.base = os.path.join(folder, prefix)
        self.heights = self.base + "Height.r16"
        self.layout = self.base + "Layout.txt"

    def header(self):
        """Size (m), height range (m) and resolution."""
        with open(self.layout, encoding="utf-8") as fh:
            for line in fh:
                if line.startswith("Terrain "):
                    size, height, resolution, _play = line.split()[1:]
                    return float(size), float(height), int(resolution)
        raise ValueError(self.base + "Layout.txt has no Terrain line")

    def build(self, world, material, layers, layer_folder):
        size, height, resolution = self.header()
        spec = unreal.LandscapeImportSpec()
        spec.height_file = self.heights
        spec.resolution = resolution
        spec.size_meters = size
        spec.height_meters = height
        spec.layers = [self.layer(name) for name in layers]
        spec.layer_info_folder = layer_folder
        spec.material = material
        landscape = unreal.LandscapeImporter.import_landscape(world, spec)
        if landscape is None:
            raise RuntimeError("Landscape import failed, see LogLandscapeImporter")
        return landscape

    def layer(self, name):
        source = unreal.LandscapeLayerSource()
        source.name = name
        source.file = f"{self.base}Layer_{name}.r8"
        return source

    def height_at(self, x, y):
        """Ground height (cm) under world X, Y (cm), bilinear between heightmap vertices."""
        size, height, n = self.header()
        step = size * 100 / (n - 1)
        u, v = (x + size * 50) / step, (y + size * 50) / step
        i, j = min(int(u), n - 2), min(int(v), n - 2)
        with open(self.heights, "rb") as fh:
            near, far = pair(fh, n, j, i), pair(fh, n, j + 1, i)
        a = near[0] + (near[1] - near[0]) * (u - i)
        b = far[0] + (far[1] - far[0]) * (u - i)
        return (a + (b - a) * (v - j)) / 65535 * height * 100


def pair(fh, n, row, column):
    """Two neighbouring heights along X; rows run along Y."""
    fh.seek((row * n + column) * 2)
    return struct.unpack("<2H", fh.read(4))
