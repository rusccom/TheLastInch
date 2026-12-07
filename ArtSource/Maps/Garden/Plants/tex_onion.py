"""Garden onion (Allium cepa) textures: papery copper-gold bulb (OnionBulb) and hollow green stalks (OnionLeaf).

OnionBulb: u wraps the bulb three times, v runs bottom (0, buried root) to top (1, neck).
Soil line sits at v = 0.45 (z = 0 on a bulb modelled from z = -10 to z = 12.2).
OnionLeaf: u wraps stalk circumference, v runs base sheath (0) to sun-dried tip (1).
"""
import numpy as np
from tex_kit import grid, mask, mix, normals, occlusion, smoothstep, spectral

GOLD, COPPER, DARK = (0.78, 0.50, 0.20), (0.64, 0.34, 0.11), (0.38, 0.19, 0.06)
PEEL, NECK, SOIL = (0.88, 0.72, 0.44), (0.56, 0.62, 0.30), (0.38, 0.29, 0.20)
STALK, BLOOM, BASE = (0.24, 0.44, 0.20), (0.42, 0.58, 0.42), (0.82, 0.85, 0.72)
DRY_TIP = (0.72, 0.59, 0.30)
SOIL_LINE = 0.45


def bulb_height(rng, h, w):
    u, v = grid(h, w)
    ribs = np.abs(np.sin(u * np.pi * 16 + 0.35 * spectral(rng, h, w, (4, 40), 1.2))) ** 0.55
    fibres = spectral(rng, h, w, (30, 420), 0.7, (8.0, 1.0))
    crinkle = spectral(rng, h, w, (6, 90), 1.3)
    peel = smoothstep(0.6, 1.6, spectral(rng, h, w, (10, 120), 1.0)) * smoothstep(0.35, 0.75, v)
    return 0.7 * ribs + 0.35 * fibres + 0.3 * crinkle + 0.6 * peel, ribs, peel


def bulb_color(rng, h, w, ribs, peel):
    _, v = grid(h, w)
    tone = spectral(rng, h, w, (3, 60), 1.2)
    color = mix(COPPER, GOLD, np.clip(0.55 + 0.25 * tone + 0.2 * ribs, 0, 1))
    color = mix(color, DARK, (1.0 - ribs) * 0.48)
    color = mix(color, PEEL, 0.42 * peel)
    color = mix(color, NECK, 0.75 * smoothstep(0.84, 0.98, v + 0.02 * tone))
    blots = smoothstep(0.1, 1.3, spectral(rng, h, w, (18, 240), 0.9))
    dirt = np.maximum(smoothstep(SOIL_LINE + 0.05, SOIL_LINE - 0.05, v), 0.3 * blots * (v < 0.72))
    return mix(color, SOIL, np.clip(dirt * (0.55 + 0.45 * blots), 0, 1)), dirt


def bulb(rng, out):
    h = w = 2048
    height, ribs, peel = bulb_height(rng, h, w)
    albedo, dirt = bulb_color(rng, h, w, ribs, peel)
    ao = occlusion(height, 5, 0.38)
    smooth = np.clip(0.46 + 0.08 * ribs - 0.14 * peel - 0.26 * dirt, 0.08, 0.65)
    out("OnionBulb", albedo, normals(height, 0.55), mask(ao, smooth, height))


def leaf(rng, out):
    h = w = 2048
    u, v = grid(h, w)
    rib = np.abs(np.sin(u * np.pi * 24)) ** 0.7
    streak = spectral(rng, h, w, (18, 300), 0.7, (9.0, 1.0))
    wax = smoothstep(-0.3, 1.1, spectral(rng, h, w, (4, 50), 1.2))
    color = mix(STALK, BLOOM, np.clip(0.28 + 0.35 * wax + 0.12 * rib, 0, 1))
    color = mix(color, BASE, smoothstep(0.14, 0.0, v))
    color = mix(color, DRY_TIP, smoothstep(0.88, 0.99, v + 0.03 * streak))
    height = 0.5 * rib + 0.25 * streak
    smooth = np.clip(0.42 - 0.12 * wax + 0.05 * rib - 0.2 * smoothstep(0.88, 0.99, v), 0.12, 0.55)
    out("OnionLeaf", color, normals(height, 0.35, wrap=False), mask(occlusion(height, 4, 0.25), smooth, height))


def build(rng, out):
    bulb(rng, out)
    leaf(rng, out)
