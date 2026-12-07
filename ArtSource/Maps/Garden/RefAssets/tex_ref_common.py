"""Shared procedural noise/normal helpers and solid PBR textures (soil, moss, boulders, carrot root, tomato, squash rind)
matched to Image/Map/1.png.
"""
import os
import numpy as np
from PIL import Image

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Textures")


def save_rgb(name, arr):
    Image.fromarray(np.clip(arr * 255.0, 0, 255).astype(np.uint8), "RGB").save(os.path.join(OUT, name))


def save_rgba(name, rgb, alpha):
    arr = np.concatenate([rgb, alpha[..., None]], axis=-1)
    Image.fromarray(np.clip(arr * 255.0, 0, 255).astype(np.uint8), "RGBA").save(os.path.join(OUT, name))


def tile_noise(size, freqs, seed):
    rng = np.random.default_rng(seed)
    acc, total = np.zeros((size, size), dtype=np.float32), 0.0
    for f, amp in freqs:
        g = rng.random((f, f), dtype=np.float32)
        up = np.array(Image.fromarray((g * 255).astype(np.uint8)).resize((size, size), Image.BICUBIC), dtype=np.float32) / 255.0
        acc += up * amp
        total += amp
    return acc / max(total, 1e-6)


def height_to_normal(h, strength):
    dx = (np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) * strength
    dy = (np.roll(h, -1, axis=0) - np.roll(h, 1, axis=0)) * strength
    z = np.ones_like(h)
    inv = 1.0 / np.sqrt(dx * dx + dy * dy + z * z)
    return np.stack([-dx * inv * 0.5 + 0.5, dy * inv * 0.5 + 0.5, z * inv * 0.5 + 0.5], axis=-1)


def write_mask(name, ao, gloss, metal=None):
    m = np.zeros_like(ao) if metal is None else metal
    save_rgba(name, np.stack([m, np.clip(ao, 0.2, 1.0), np.zeros_like(ao)], axis=-1), np.clip(gloss, 0.04, 0.96))


def make_carrot_root(size=1024):
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32) / (size - 1)
    n1 = tile_noise(size, [(10, 0.45), (32, 0.35), (96, 0.20)], 101)
    rings = np.sin(yy * 145.0 + n1 * 6.5) * 0.5 + 0.5
    groove = np.clip((0.18 - rings) / 0.18, 0, 1) ** 1.6 * (0.45 + 0.55 * n1)
    h = rings * 0.40 + n1 * 0.60
    orange = np.stack([0.88 - 0.12 * n1, 0.34 - 0.07 * n1, 0.055 + 0.03 * n1], axis=-1)
    dirt = np.array([0.28, 0.14, 0.06], dtype=np.float32)
    crown = np.clip((0.10 - yy) / 0.10, 0, 1)[..., None]
    col = orange * (1.0 - groove[..., None] * 0.48) + dirt * (groove[..., None] * 0.48)
    col = col * (1.0 - crown * 0.65) + np.array([0.24, 0.38, 0.10]) * (crown * 0.65)
    save_rgb("RefCarrotRoot_Albedo.png", col)
    save_rgb("RefCarrotRoot_Normal.png", height_to_normal(h, 4.0))
    write_mask("RefCarrotRoot_Mask.png", 1.0 - groove * 0.35, 0.34 - groove * 0.16)


def make_tomato_skins(size=512):
    n = tile_noise(size, [(8, 0.5), (32, 0.3), (96, 0.2)], 102)
    yy = np.linspace(0, 1, size, dtype=np.float32)[:, None]
    ripe = np.stack([0.74 + 0.12 * n - 0.18 * (yy < 0.15) * (0.15 - yy) * 4,
                     0.09 + 0.06 * n + 0.24 * np.clip(0.16 - yy, 0, 1) * 3,
                     0.04 + 0.03 * n], axis=-1)
    unripe = np.stack([0.26 + 0.26 * np.clip(yy - 0.35, 0, 1) + 0.06 * n,
                       0.40 - 0.08 * np.clip(yy - 0.55, 0, 1) + 0.06 * n,
                       0.10 + 0.04 * n], axis=-1)
    save_rgb("RefTomatoRipe_Albedo.png", ripe)
    save_rgb("RefTomatoGreen_Albedo.png", unripe)
    save_rgb("RefTomato_Normal.png", height_to_normal(n, 1.8))
    write_mask("RefTomato_Mask.png", 0.88 + 0.10 * n, 0.76 + 0.14 * n)


def make_squash_rind(size=1024):
    """Dark forest-green & cream-yellow mottled striped squash/gourd matching right foreground of Image/Map/1.png."""
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32) / (size - 1)
    n1 = tile_noise(size, [(10, 0.45), (32, 0.35), (96, 0.20)], 103)
    rib = 0.5 + 0.5 * np.sin(xx * 2.0 * np.pi * 10.0)
    stripe = np.clip((np.sin(xx * 2.0 * np.pi * 10.0 + n1 * 1.4) + 0.25 + (n1 - 0.5) * 1.3) * 2.6, 0, 1)
    fleck = np.clip((n1 - 0.58) * 5.0, 0, 1) * 0.65
    m = np.clip(stripe + fleck, 0, 1)[..., None]
    dark_g = np.array([0.07, 0.18, 0.07], dtype=np.float32)
    cream = np.array([0.74, 0.66, 0.34], dtype=np.float32)
    col = dark_g * (1.0 - m) + cream * m
    h = rib * 0.55 + n1 * 0.45
    save_rgb("RefSquashRind_Albedo.png", col)
    save_rgb("RefSquashRind_Normal.png", height_to_normal(h, 4.5))
    write_mask("RefSquashRind_Mask.png", 0.72 + 0.24 * rib, 0.42 + 0.18 * n1)


def make_soils_and_stone(size=1024):
    # 1. Warm sunlit packed reddish-ochre path dirt (center trail of Image/Map/1.png)
    n1 = tile_noise(size, [(6, 0.4), (20, 0.3), (72, 0.2), (220, 0.1)], 104)
    peb = tile_noise(size, [(36, 0.5), (120, 0.5)], 105)
    path_col = np.stack([0.46 + 0.16 * n1 + 0.08 * peb, 0.27 + 0.11 * n1 + 0.05 * peb, 0.14 + 0.06 * n1 + 0.03 * peb], axis=-1)
    save_rgb("RefSoilPath_Albedo.png", path_col)
    save_rgb("RefSoilPath_Normal.png", height_to_normal(n1 * 0.5 + peb * 0.5, 6.0))
    write_mask("RefSoilPath_Mask.png", 0.62 + 0.34 * peb, 0.14 + 0.12 * peb)
    # 2. Rich dark crumbly chocolate topsoil embankment
    n2 = tile_noise(size, [(10, 0.35), (36, 0.35), (128, 0.30)], 106)
    clod = np.clip((n2 - 0.32) * 1.8, 0, 1)
    bank_col = np.stack([0.21 + 0.14 * clod, 0.12 + 0.09 * clod, 0.06 + 0.05 * clod], axis=-1)
    save_rgb("RefSoilBank_Albedo.png", bank_col)
    save_rgb("RefSoilBank_Normal.png", height_to_normal(clod, 7.5))
    write_mask("RefSoilBank_Mask.png", 0.48 + 0.48 * clod, 0.10 + 0.10 * clod)
    # 3. Velvety emerald garden moss
    nm = tile_noise(size, [(12, 0.35), (48, 0.35), (180, 0.30)], 107)
    moss_col = np.stack([0.14 + 0.16 * nm, 0.28 + 0.24 * nm, 0.06 + 0.06 * nm], axis=-1)
    save_rgb("RefMoss_Albedo.png", moss_col)
    save_rgb("RefMoss_Normal.png", height_to_normal(nm, 6.5))
    write_mask("RefMoss_Mask.png", 0.55 + 0.42 * nm, 0.14 + 0.12 * nm)
    # 4. Speckled grey-brown smooth river boulder with warm moss flecks
    ns = tile_noise(size, [(6, 0.45), (24, 0.30), (96, 0.25)], 108)
    sp = tile_noise(size, [(64, 0.5), (192, 0.5)], 109)
    st = np.stack([0.38 + 0.14 * ns + 0.08 * sp, 0.34 + 0.13 * ns + 0.07 * sp, 0.27 + 0.10 * ns + 0.05 * sp], axis=-1)
    save_rgb("RefBoulder_Albedo.png", st)
    save_rgb("RefBoulder_Normal.png", height_to_normal(ns * 0.65 + sp * 0.35, 4.8))
    write_mask("RefBoulder_Mask.png", 0.65 + 0.32 * ns, 0.20 + 0.16 * sp)
