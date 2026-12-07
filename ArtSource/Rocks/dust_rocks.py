"""Dust-coat the scanned garden stones for a hot, dry day.

Fine soil dust settles in the crevices of dry stones and dulls their colour, so scans shot
clean and damp read as dark lumps on sun-baked soil. At ant scale these stones are 2-20 mm
grains of garden gravel, so each scan is also recoloured to a mineral: pale quartz, tan
sandstone, grey-pink granite, rusty ironstone. Reads the original Poly Haven albedo
scans from ./Scans plus the packed masks (G = cavity AO) and writes the dusted albedo to
./Textures/<Name>_Albedo.jpg.
Usage: python dust_rocks.py
"""
import os
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
TEXTURES = os.path.join(HERE, "Textures")
DUST = np.array([0.30, 0.22, 0.12], np.float32)    # linear colour of pale garden dust
# stone -> mean linear colour after dusting (dried soil around them has luminance 0.11-0.15)
STONES = {"FlatPebble": (0.30, 0.27, 0.22), "Cobble": (0.26, 0.19, 0.12),
          "Granite": (0.30, 0.25, 0.21), "Boulder": (0.22, 0.13, 0.07)}


def linear(img):
    a = np.asarray(img, np.float32) / 255
    return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)


def srgb(lin):
    a = np.clip(lin, 0, 1)
    a = np.where(a <= 0.0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - 0.055)
    return Image.fromarray((a * 255 + 0.5).astype(np.uint8))


def patches(rng, size, cells):
    """Soft blotches in [0, 1] about size / cells pixels across."""
    small = Image.fromarray((rng.random((cells, cells)) * 255).astype(np.uint8))
    return np.asarray(small.resize((size, size), Image.BICUBIC), np.float32) / 255


def dust(name, rng):
    albedo = linear(Image.open(os.path.join(HERE, "Scans", f"{name}_Albedo.jpg")).convert("RGB"))
    size = albedo.shape[0]
    mask = Image.open(os.path.join(TEXTURES, f"{name}_Mask.png")).convert("RGBA").resize((size, size))
    ao = np.asarray(mask, np.float32)[..., 1] / 255
    cavity = np.clip((0.9 - ao) / 0.6, 0, 1)
    amount = np.clip(0.18 + 0.5 * cavity + 0.25 * patches(rng, size, 24), 0, 0.85)[..., None]
    mean = albedo.mean((0, 1))
    out = (mean + (albedo - mean) * 0.7) * (1 - amount) + DUST * amount
    out *= np.array(STONES[name], np.float32) / out.mean((0, 1))
    srgb(out).save(os.path.join(TEXTURES, f"{name}_Albedo.jpg"), quality=95)
    print(f"{name}: dust {float(amount.mean()):.2f}, mean linear {out.mean((0, 1)).round(3)}")


def main():
    rng = np.random.default_rng(55)
    for name in STONES:
        dust(name, rng)


if __name__ == "__main__":
    main()
