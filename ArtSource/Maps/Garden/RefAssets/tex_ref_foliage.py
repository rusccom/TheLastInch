"""Alpha-masked botanical foliage & flower PBR texture atlases matching Image/Map/1.png.
Run: python ArtSource/Maps/Garden/RefAssets/tex_ref_foliage.py
"""
import os
import numpy as np
from tex_ref_common import (OUT, height_to_normal, make_carrot_root, make_soils_and_stone,
                            make_squash_rind, make_tomato_skins, save_rgb, save_rgba, tile_noise, write_mask)


def make_carrot_frond(size=1024):
    """Delicate feathery pinnate fern-like carrot leaf frond with crisp alpha mask."""
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32) / (size - 1)
    u, v = (xx - 0.5) * 2.0, 1.0 - yy  # v=0 stem base, v=1 tip
    n = tile_noise(size, [(16, 0.5), (64, 0.5)], 201)
    stem = np.exp(-((u / (0.045 * (1.0 - 0.7 * v) + 0.012)) ** 2)) * (v < 0.96)
    alpha = stem.copy()
    # 7 pairs of feathery side pinnae with fine serrated sub-leaflets
    for k in range(7):
        v0 = 0.14 + k * 0.115
        span = 0.85 * np.sin((v0 + 0.08) * np.pi * 0.86)
        for s in (-1.0, 1.0):
            dx = (u * s) - 0.02
            dv = (v - v0) - dx * 0.42
            t_along = dx / max(span, 0.15)
            inside = (t_along > 0.0) & (t_along < 1.0)
            env = np.sin(np.clip(t_along, 0, 1) * np.pi) * (0.11 - 0.04 * v0)
            lobe = 0.45 + 0.55 * np.abs(np.sin(t_along * np.pi * 6.0))
            leaflet = np.clip((env * lobe - np.abs(dv)) / 0.014, 0, 1) * inside
            alpha = np.maximum(alpha, leaflet)
    alpha = np.clip((alpha - 0.25) * 2.5, 0, 1)
    col = np.stack([0.16 + 0.22 * v + 0.08 * n, 0.44 + 0.22 * v + 0.08 * n, 0.07 + 0.05 * n], axis=-1)
    save_rgba("RefCarrotFrond_Albedo.png", col, alpha)
    save_rgb("RefCarrotFrond_Normal.png", height_to_normal(alpha * 0.6 + n * 0.4, 3.5))
    write_mask("RefCarrotFrond_Mask.png", 0.70 + 0.28 * v, 0.28 + 0.14 * n)


def make_tomato_leaf(size=1024):
    """Compound serrated pinnate tomato leaf with bright veins and crisp alpha mask."""
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32) / (size - 1)
    u, v = (xx - 0.5) * 2.0, 1.0 - yy
    n = tile_noise(size, [(12, 0.5), (48, 0.5)], 202)
    alpha = (np.abs(u) < 0.028 * (1.0 - 0.5 * v)).astype(np.float32) * (v < 0.90)
    vein = alpha.copy()
    lobes = [(0.0, 0.80, 0.26, 0.22)] + [(s * (0.36 - 0.04 * k), 0.24 + k * 0.20, 0.30, 0.14) for k in range(3) for s in (-1, 1)]
    for cx, cy, rx, ry in lobes:
        dx, dy = (u - cx) / rx, (v - cy) / ry
        r = np.sqrt(dx * dx + dy * dy)
        ang = np.arctan2(dy, dx)
        serr = 1.0 + 0.14 * np.sin(ang * 11.0 + n * 2.0)
        lf = np.clip((serr - r) / 0.04, 0, 1)
        alpha = np.maximum(alpha, lf)
        vein = np.maximum(vein, np.exp(-((dy * 5.0) ** 2)) * lf * 0.7)
    col = np.stack([0.13 + 0.18 * vein + 0.06 * n, 0.36 + 0.24 * vein + 0.08 * n, 0.06 + 0.04 * n], axis=-1)
    save_rgba("RefTomatoLeaf_Albedo.png", col, alpha)
    save_rgb("RefTomatoLeaf_Normal.png", height_to_normal(vein * 0.5 + n * 0.5, 4.0))
    write_mask("RefTomatoLeaf_Mask.png", 0.68 + 0.28 * vein, 0.34 + 0.16 * n)


def make_chard_leaf(size=1024):
    """Glossy crinkled emerald Swiss Chard leaf with glowing ruby-crimson midrib & side veins."""
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32) / (size - 1)
    u, v = (xx - 0.5) * 2.0, 1.0 - yy
    savoy = tile_noise(size, [(10, 0.45), (28, 0.35), (72, 0.20)], 203)
    w_blade = 0.78 * np.maximum(np.sin(np.clip((v - 0.10) / 0.88, 0, 1) * np.pi), 0.0) ** 0.72
    w_blade *= 1.0 + 0.07 * np.sin(v * 28.0 + savoy * 4.0)
    blade = np.clip((w_blade - np.abs(u)) / 0.025, 0, 1) * (v > 0.10) * (v < 0.98)
    stalk = np.clip((0.085 * (1.0 - 0.65 * v) - np.abs(u)) / 0.015, 0, 1) * (v < 0.90)
    alpha = np.maximum(blade, stalk)
    # Branching ruby-red veins radiating outward from central crimson stalk
    side_v = np.exp(-((np.sin((v * 14.0 - np.abs(u) * 5.5) * np.pi) * 3.5) ** 2)) * np.exp(-np.abs(u) * 2.2) * blade
    red_m = np.clip(stalk + side_v * 0.75, 0, 1)[..., None]
    green = np.stack([0.08 + 0.14 * savoy, 0.34 + 0.22 * savoy, 0.05 + 0.04 * savoy], axis=-1)
    crimson = np.array([0.74, 0.07, 0.14], dtype=np.float32)
    col = green * (1.0 - red_m) + crimson * red_m
    save_rgba("RefChardLeaf_Albedo.png", col, alpha)
    save_rgb("RefChardLeaf_Normal.png", height_to_normal(savoy * 0.6 + red_m[..., 0] * 0.4, 5.5))
    write_mask("RefChardLeaf_Mask.png", 0.64 + 0.32 * savoy, 0.52 + 0.22 * savoy)


def make_squash_leaf_and_flower(size=1024):
    """Massive deeply 5-lobed palmate squash leaf + golden-orange veined 5-petal squash blossom."""
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32) / (size - 1)
    u, v = (xx - 0.5) * 2.0, (0.56 - yy) * 2.0
    r, ang = np.sqrt(u * u + v * v), np.arctan2(v, u)
    n = tile_noise(size, [(10, 0.45), (32, 0.35), (96, 0.20)], 204)
    # 5 radiating palmate lobes + heart notch at base (ang ~ -pi/2)
    lobes = 0.78 + 0.14 * np.cos((ang - np.pi * 0.5) * 5.0) + 0.045 * np.sin(ang * 32.0)
    notch = np.exp(-(((ang + np.pi * 0.5) / 0.45) ** 2)) * 0.52
    alpha = np.clip((lobes - notch - r) / 0.025, 0, 1)
    veins = np.clip(np.cos((ang - np.pi * 0.5) * 5.0) ** 14, 0, 1) * (1.0 - r * 0.5) * alpha
    veins2 = np.clip(np.sin(r * 42.0 - np.abs(np.sin(ang * 5.0)) * 6.0), 0, 1) ** 8 * 0.4 * alpha
    vm = np.clip(veins + veins2, 0, 1)[..., None]
    col = np.stack([0.16 + 0.12 * n, 0.40 + 0.16 * n, 0.07 + 0.04 * n], axis=-1) * (1 - vm) + np.array([0.48, 0.64, 0.18]) * vm
    save_rgba("RefSquashLeaf_Albedo.png", col, alpha)
    save_rgb("RefSquashLeaf_Normal.png", height_to_normal(n * 0.5 + vm[..., 0] * 0.5, 5.0))
    write_mask("RefSquashLeaf_Mask.png", 0.62 + 0.32 * n, 0.24 + 0.14 * n)
    # Golden-orange fluted squash blossom petal
    pleat = 0.5 + 0.5 * np.sin(xx * np.pi * 24.0)
    flw = np.stack([0.94 - 0.10 * yy + 0.05 * pleat, 0.54 - 0.18 * yy + 0.10 * pleat, 0.04 + 0.04 * pleat], axis=-1)
    save_rgb("RefSquashFlower_Albedo.png", flw)
    save_rgb("RefSquashFlower_Normal.png", height_to_normal(pleat * 0.7 + n * 0.3, 4.0))
    write_mask("RefSquashFlower_Mask.png", 0.74 + 0.24 * pleat, 0.34 + 0.12 * pleat)


def make_lettuce_poppy_lupine(size=512):
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32) / (size - 1)
    u, v = (xx - 0.5) * 2.0, 1.0 - yy
    n = tile_noise(size, [(10, 0.45), (32, 0.35), (84, 0.20)], 205)
    # Ruffled curly green & red-tipped lettuce
    frill = 0.76 * np.maximum(np.sin(np.clip(v, 0, 1) * np.pi), 0.0) ** 0.65 * (1.0 + 0.18 * np.sin(v * 34.0 + n * 5.0))
    la = np.clip((frill - np.abs(u)) / 0.03, 0, 1)
    green_let = np.stack([0.36 + 0.24 * v + 0.10 * n, 0.62 + 0.22 * v + 0.08 * n, 0.14 + 0.06 * n], axis=-1)
    tip = np.clip((v - 0.58) / 0.35, 0, 1)[..., None]
    red_let = green_let * (1.0 - tip * 0.75) + np.array([0.46, 0.08, 0.12]) * (tip * 0.75)
    save_rgba("RefLettuceGreen_Albedo.png", green_let, la)
    save_rgba("RefLettuceRed_Albedo.png", red_let, la)
    save_rgb("RefLettuce_Normal.png", height_to_normal(n * 0.7 + np.sin(v * 30.0) * 0.3, 4.8))
    write_mask("RefLettuce_Mask.png", 0.68 + 0.28 * n, 0.36 + 0.16 * n)
    # Scarlet poppy petal & violet lupine petal
    pop = np.stack([0.88 - 0.35 * (v < 0.18) * (0.18 - v) * 5, 0.12 + 0.08 * v + 0.04 * n, 0.04 + 0.03 * n], axis=-1)
    save_rgb("RefPoppy_Albedo.png", pop)
    lup = np.stack([0.28 + 0.18 * v + 0.08 * n, 0.14 + 0.12 * v + 0.06 * n, 0.64 + 0.22 * v + 0.08 * n], axis=-1)
    save_rgb("RefLupine_Albedo.png", lup)


def make_grass_blade(size=512):
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32) / (size - 1)
    u, v = (xx - 0.5) * 2.0, 1.0 - yy
    n = tile_noise(size, [(16, 0.5), (64, 0.5)], 206)
    w = (1.0 - v * 0.88) * 0.85
    alpha = np.clip((w - np.abs(u)) / 0.06, 0, 1) * (v < 0.99)
    vein = 0.5 + 0.5 * np.cos(u * np.pi * 10.0)
    col = np.stack([0.14 + 0.24 * v + 0.06 * n, 0.36 + 0.30 * v + 0.08 * vein, 0.05 + 0.05 * v], axis=-1)
    save_rgba("RefGrass_Albedo.png", col, alpha)
    save_rgb("RefGrass_Normal.png", height_to_normal(vein * 0.6 + n * 0.4, 3.2))
    write_mask("RefGrass_Mask.png", 0.58 + 0.38 * v, 0.26 + 0.14 * vein)


def main():
    os.makedirs(OUT, exist_ok=True)
    make_carrot_root()
    make_tomato_skins()
    make_squash_rind()
    make_soils_and_stone()
    make_carrot_frond()
    make_tomato_leaf()
    make_chard_leaf()
    make_squash_leaf_and_flower()
    make_lettuce_poppy_lupine()
    make_grass_blade()
    print("Generated all reference Garden botanical, flower, stone & soil PBR textures.")


if __name__ == "__main__":
    main()
