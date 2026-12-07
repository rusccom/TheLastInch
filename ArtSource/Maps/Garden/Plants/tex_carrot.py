"""Carrot textures: root skin (CarrotRoot) and the leaf atlas (CarrotLeaf).

CarrotRoot: u wraps the root four times, v runs bottom (0, buried tip) to top (1, crown).
The soil line sits at v = 0.757 (z = 0 on a root modelled from z = -14 to z = 4.5).
CarrotLeaf: u 0-0.5 one leaf segment (midrib at 0.25, base v = 0, tip v = 1),
u 0.5-1 grooved petiole / rachis skin that tiles along v.
"""
import numpy as np
from tex_kit import grid, mask, mix, normals, occlusion, smoothstep, spectral, strip

ORANGE, DEEP, PALE = (0.88, 0.44, 0.13), (0.74, 0.30, 0.07), (0.95, 0.60, 0.30)
CROWN, SOIL = (0.40, 0.38, 0.16), (0.40, 0.30, 0.21)
SHOULDER, DUST = (0.52, 0.47, 0.20), (0.62, 0.53, 0.40)
LEAF, EDGE, RIB = (0.23, 0.41, 0.12), (0.17, 0.33, 0.09), (0.47, 0.63, 0.30)
STALK, FURROW = (0.36, 0.53, 0.21), (0.21, 0.37, 0.11)
SOIL_LINE = 0.757


def lenticels(rng, h, w):
    """Horizontal lenticel dashes: a dark groove with paler raised lips."""
    n = spectral(rng, h, w, (30, 700), 0.5, (1.0, 9.0))
    groove = smoothstep(1.7, 2.6, n)
    lips = smoothstep(1.1, 1.7, n) - groove
    return groove, lips


def root_height(rng, h, w):
    groove, lips = lenticels(rng, h, w)
    streak = spectral(rng, h, w, (40, 500), 0.7, (7.0, 1.0))
    bumps = spectral(rng, h, w, (4, 60), 1.4)
    return 0.35 * streak + 0.5 * bumps - 1.6 * groove + 0.5 * lips, groove, lips


def root_color(rng, h, w, groove, lips):
    u, v = grid(h, w)
    tone = spectral(rng, h, w, (3, 80), 1.2)
    color = mix(DEEP, ORANGE, np.clip(0.6 + 0.22 * tone, 0, 1))
    color = mix(color, PALE, 0.35 * lips)
    color = mix(color, (0.55, 0.24, 0.06), 0.6 * groove)
    green = smoothstep(0.80, 0.95, v + 0.02 * tone) * np.clip(0.7 + 0.3 * tone, 0, 1)
    color = mix(color, SHOULDER, 0.6 * green)
    crown = smoothstep(0.93, 0.99, v + 0.012 * tone)
    color = mix(color, CROWN, 0.85 * crown)
    blots = smoothstep(0.2, 1.4, spectral(rng, h, w, (20, 300), 0.9))
    dirt = np.maximum(smoothstep(SOIL_LINE + 0.02, SOIL_LINE - 0.04, v), 0.25 * blots * (v < 0.9))
    color = mix(color, SOIL, np.clip(dirt * (0.6 + 0.4 * blots), 0, 1))
    dust = 0.4 * smoothstep(0.3, 1.3, spectral(rng, h, w, (10, 200), 1.0)) * (v > SOIL_LINE)
    return mix(color, DUST, dust), np.maximum(dirt, dust)


def root(rng, out):
    h, w = 4096, 2048
    height, groove, lips = root_height(rng, h, w)
    albedo, dirt = root_color(rng, h, w, groove, lips)
    ao = occlusion(height, 6, 0.35)
    smooth = 0.36 - 0.12 * groove - 0.2 * dirt
    out("CarrotRoot", albedo, normals(height, 0.55), mask(ao, smooth, height))


def segment(rng, h, w):
    """Leaf segment: midrib groove, darker margins, waxy cell grain."""
    u, v = grid(h, w)
    d = np.abs(u - 0.5) * 2
    rib = 1 - smoothstep(0.0, 0.08, d)
    grain = spectral(rng, h, w, (60, 500), 0.6)
    tone = spectral(rng, h, w, (2, 30), 1.3)
    color = mix(LEAF, EDGE, smoothstep(0.55, 1.0, d) * 0.8)
    color = mix(color, (0.33, 0.44, 0.13), np.clip(0.2 * tone + 0.15 * smoothstep(0.85, 1.0, v), 0, 1))
    color = mix(color, RIB, rib * 0.85)
    height = -1.0 * rib + 0.25 * grain - 0.4 * d ** 2
    return color, height, 0.46 - 0.06 * d + 0.03 * grain


def stalk(rng, h, w):
    u, v = grid(h, w)
    ridge = np.abs(np.sin(u * np.pi * 9)) ** 0.6
    streak = spectral(rng, h, w, (20, 300), 0.7, (8.0, 1.0))
    color = mix(FURROW, STALK, np.clip(ridge + 0.12 * streak, 0, 1))
    return color, 1.2 * ridge + 0.25 * streak, 0.40 + 0.05 * ridge


def leaf(rng, out):
    h, w = 2048, 2048
    albedo, height, smooth = np.zeros((h, w, 3), np.float32), np.zeros((h, w), np.float32), np.zeros((h, w), np.float32)
    for (u0, u1), part in (((0.0, 0.5), segment), ((0.5, 1.0), stalk)):
        cols = strip(w, u0, u1)
        albedo[:, cols], height[:, cols], smooth[:, cols] = part(rng, h, cols.stop - cols.start)
    ao = occlusion(height, 4, 0.3)
    out("CarrotLeaf", albedo, normals(height, 0.45, wrap=False), mask(ao, smooth, height))


def build(rng, out):
    root(rng, out)
    leaf(rng, out)
