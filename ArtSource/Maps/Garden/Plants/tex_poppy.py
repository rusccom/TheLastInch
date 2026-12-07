"""Corn poppy textures.

PoppyPetal: one petal, u across (0-1), v from the claw (0) to the rim (1).
PoppyGreen: u 0-0.5 bristly stem skin (tiles along v), u 0.5-1 leaf / sepal (midrib at 0.75).
PoppyCenter: u 0-0.5 capsule skin, 0.5-0.75 stigmatic disc rays, 0.75-1 stamens and anthers.
"""
import numpy as np
from scipy import ndimage
from tex_kit import grid, mask, mix, normals, occlusion, smoothstep, spectral, strip

SCARLET, ORANGE, CRIMSON = (0.86, 0.07, 0.035), (0.93, 0.20, 0.06), (0.56, 0.02, 0.03)
BLOTCH, RIM = (0.045, 0.018, 0.03), (0.86, 0.80, 0.74)
STEM, STREAK = (0.37, 0.49, 0.24), (0.27, 0.39, 0.16)
BLADE, VEIN = (0.30, 0.45, 0.17), (0.50, 0.61, 0.33)


def polar(u, v):
    """Angle and distance from the petal claw just below the bottom edge."""
    dx, dy = u - 0.5, v + 0.05
    return np.arctan2(dx, dy), np.hypot(dx, dy)


def radial(rng, theta, r, size=1024):
    """Noise sampled in polar space so crepe wrinkles fan out from the claw."""
    field = spectral(rng, size, size, (6, 160), 0.9, (1.0, 5.0))
    rows = (r / 1.2) * size % size
    cols = (theta / np.pi + 0.5) * size * 3 % size
    return ndimage.map_coordinates(field, [rows, cols], order=1, mode="wrap").astype(np.float32)


def petal_marks(rng, theta, r):
    wobble = radial(rng, theta, r, 512)
    vein = 1 - smoothstep(0.0, 0.35, np.abs(np.sin(theta * 52 + 1.3 * wobble)))
    reach = 0.23 + 0.035 * radial(rng, theta, r * 0.1, 256)
    blotch = smoothstep(reach + 0.012, reach - 0.012, r) * smoothstep(1.25, 0.9, np.abs(theta))
    rim = smoothstep(reach + 0.04, reach + 0.012, r) * (1 - blotch) * smoothstep(1.2, 0.8, np.abs(theta))
    return vein * smoothstep(0.98, 0.3, r), blotch, rim


def petal(rng, out):
    h = w = 2048
    u, v = grid(h, w)
    theta, r = polar(u, v)
    crepe = radial(rng, theta, r) + 0.35 * spectral(rng, h, w, (80, 600), 0.6)
    vein, blotch, rim = petal_marks(rng, theta, r)
    color = mix(CRIMSON, SCARLET, smoothstep(0.12, 0.5, r))
    color = mix(color, ORANGE, 0.35 * smoothstep(0.75, 1.1, r) + 0.06 * crepe.clip(0, None))
    color = mix(color, CRIMSON, 0.45 * vein)
    color = mix(color, RIM, 0.55 * rim)
    color = mix(color, BLOTCH, blotch)
    height = 0.9 * crepe + 0.5 * vein
    smooth = 0.44 - 0.08 * blotch + 0.04 * crepe
    out("PoppyPetal", color, normals(height, 0.5, wrap=False), mask(occlusion(height, 5, 0.25), smooth, height))


def stem_skin(rng, h, w):
    u, v = grid(h, w)
    streak = spectral(rng, h, w, (10, 260), 0.7, (9.0, 1.0))
    hairs = smoothstep(2.2, 3.0, spectral(rng, h, w, (200, 900), 0.2))
    color = mix(STREAK, STEM, np.clip(0.6 + 0.25 * streak, 0, 1))
    color = mix(color, (0.62, 0.68, 0.48), 0.8 * hairs)
    return color, 0.4 * streak + 1.5 * hairs, 0.32 + 0.06 * streak


def blade_skin(rng, h, w):
    u, v = grid(h, w)
    d = np.abs(u - 0.5) * 2
    rib = 1 - smoothstep(0.0, 0.06, d)
    lateral = 1 - smoothstep(0.0, 0.22, np.abs(np.sin((v - 0.55 * d) * np.pi * 14)))
    lateral *= smoothstep(0.95, 0.2, d) * (1 - rib)
    hairs = smoothstep(2.3, 3.0, spectral(rng, h, w, (200, 900), 0.2))
    tone = spectral(rng, h, w, (2, 40), 1.2)
    color = mix(BLADE, (0.25, 0.38, 0.13), np.clip(0.4 + 0.3 * tone, 0, 1))
    color = mix(color, VEIN, np.clip(0.9 * rib + 0.45 * lateral + 0.5 * hairs, 0, 1))
    return color, -1.0 * rib - 0.45 * lateral + 1.2 * hairs + 0.2 * tone, 0.30 + 0.05 * rib


def green(rng, out):
    h = w = 2048
    albedo, height, smooth = np.zeros((h, w, 3), np.float32), np.zeros((h, w), np.float32), np.zeros((h, w), np.float32)
    for (u0, u1), part in (((0.0, 0.5), stem_skin), ((0.5, 1.0), blade_skin)):
        cols = strip(w, u0, u1)
        albedo[:, cols], height[:, cols], smooth[:, cols] = part(rng, h, cols.stop - cols.start)
    out("PoppyGreen", albedo, normals(height, 0.45, wrap=False), mask(occlusion(height, 4, 0.3), smooth, height))


def capsule(rng, h, w):
    u, v = grid(h, w)
    ridge = np.abs(np.sin(u * np.pi * 4)) ** 0.5
    bloom = spectral(rng, h, w, (4, 120), 1.0)
    color = mix((0.36, 0.46, 0.30), (0.56, 0.64, 0.50), np.clip(0.55 + 0.2 * bloom + 0.2 * ridge, 0, 1))
    return color, 0.8 * ridge + 0.2 * bloom, 0.30 + 0.06 * ridge


def stigma(rng, h, w):
    u, v = grid(h, w)
    ray = 1 - smoothstep(0.0, 0.55, np.abs(np.sin(u * np.pi * 10)))
    velvet = spectral(rng, h, w, (60, 400), 0.5)
    color = mix((0.36, 0.38, 0.30), (0.10, 0.03, 0.08), np.clip(ray + 0.08 * velvet, 0, 1))
    return color, 1.2 * ray + 0.2 * velvet, 0.22 + 0.04 * ray


def stamens(rng, h, w):
    pollen = smoothstep(1.4, 2.4, spectral(rng, h, w, (100, 500), 0.3))
    color = mix((0.07, 0.05, 0.10), (0.36, 0.38, 0.46), 0.7 * pollen)
    return color, 0.8 * pollen, 0.28 - 0.1 * pollen


def center(rng, out):
    h = w = 1024
    albedo, height, smooth = np.zeros((h, w, 3), np.float32), np.zeros((h, w), np.float32), np.zeros((h, w), np.float32)
    for (u0, u1), part in (((0.0, 0.5), capsule), ((0.5, 0.75), stigma), ((0.75, 1.0), stamens)):
        cols = strip(w, u0, u1)
        albedo[:, cols], height[:, cols], smooth[:, cols] = part(rng, h, cols.stop - cols.start)
    out("PoppyCenter", albedo, normals(height, 0.4, wrap=False), mask(occlusion(height, 3, 0.3), smooth, height))


def build(rng, out):
    petal(rng, out)
    green(rng, out)
    center(rng, out)
