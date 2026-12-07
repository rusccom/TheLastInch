"""Generate reference-matched Soldier PBR textures from Image/Soldier/1 palette and 4K HumanScanColor.
Run: python ArtSource/Soldier/tex_soldier.py
"""
import os
import numpy as np
from PIL import Image

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Surfaces")


def save_rgb(name, arr):
    Image.fromarray(np.clip(arr * 255.0, 0, 255).astype(np.uint8), "RGB").save(os.path.join(OUT, name))


def save_rgba(name, r, g, b, a):
    rgba = np.stack([r, g, b, a], axis=-1)
    Image.fromarray(np.clip(rgba * 255.0, 0, 255).astype(np.uint8), "RGBA").save(os.path.join(OUT, name))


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


def enhance_operator_face():
    """Enhance 4K HumanScanColor with rugged operator stubble/beard & darker eyebrows matching Image/Soldier/1."""
    src = np.array(Image.open(os.path.join(OUT, "HumanScanColor.jpg")).convert("RGB"), dtype=np.float32) / 255.0
    h, w, _ = src.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u, v = xx / (w - 1), yy / (h - 1)  # v=0 top, v=1 bottom
    grain = tile_noise(1024, [(64, 0.4), (192, 0.35), (512, 0.25)], 91)
    grain = np.array(Image.fromarray((grain * 255).astype(np.uint8)).resize((w, h), Image.BILINEAR), dtype=np.float32) / 255.0
    # Lower jaw, chin, upper-lip & cheeks beard/stubble mask aligned to HumanScanColor UV layout
    beard_jaw = np.exp(-(((u - 0.50) / 0.165) ** 2 + ((v - 0.575) / 0.125) ** 2) ** 1.5)
    mouth_cut = np.exp(-(((u - 0.50) / 0.058) ** 2 + ((v - 0.468) / 0.024) ** 2) ** 2.0)
    mustache = np.exp(-(((u - 0.50) / 0.072) ** 2 + ((v - 0.440) / 0.022) ** 2) ** 1.6)
    beard_m = np.clip((beard_jaw * 0.72 + mustache * 0.55) * (1.0 - mouth_cut * 0.92) * (0.45 + 0.95 * grain), 0, 0.72)
    # Crisp darker masculine eyebrows (u=0.42 & 0.58, v=0.258)
    brow_l = np.exp(-(((u - 0.425) / 0.052) ** 2 + ((v - 0.256) / 0.015) ** 2) ** 1.6)
    brow_r = np.exp(-(((u - 0.575) / 0.052) ** 2 + ((v - 0.256) / 0.015) ** 2) ** 1.6)
    brow_m = np.clip((brow_l + brow_r) * (0.55 + 0.75 * grain), 0, 0.78)
    # Short dark operator buzzed hair at temples, upper crown & nape under the helmet rim
    scalp_top = np.clip((0.18 - v) / 0.06, 0, 1)
    nape = np.clip((np.abs(u - 0.50) - 0.30) / 0.07, 0, 1) * np.clip((0.52 - v) / 0.09, 0, 1)
    hair_m = np.clip(np.maximum(scalp_top, nape) * (0.65 + 0.55 * grain), 0, 0.85)
    hair_col = np.array([0.095, 0.082, 0.072], dtype=np.float32)
    out = src * np.array([0.92, 0.88, 0.84], dtype=np.float32)
    for mask in (beard_m, brow_m, hair_m):
        out = out * (1.0 - mask[..., None]) + hair_col * mask[..., None]
    Image.fromarray(np.clip(out * 255.0, 0, 255).astype(np.uint8), "RGB").save(os.path.join(OUT, "SoldierFace_Albedo.jpg"), quality=94)


def make_forearm_skin(size=1024):
    n_pore = tile_noise(size, [(48, 0.4), (128, 0.35), (320, 0.25)], 81)
    n_tone = tile_noise(size, [(6, 0.6), (18, 0.4)], 82)
    col = np.stack([0.62 + 0.06 * n_tone - 0.04 * n_pore, 0.45 + 0.05 * n_tone - 0.04 * n_pore,
                    0.36 + 0.04 * n_tone - 0.03 * n_pore], axis=-1)
    save_rgb("SoldierArmSkin_Albedo.png", col)
    save_rgb("SoldierArmSkin_Normal.png", height_to_normal(n_pore * 0.6 + n_tone * 0.4, 2.2))
    save_rgba("SoldierArmSkin_Mask.png", np.zeros_like(n_pore), np.clip(0.84 + 0.14 * n_tone, 0.7, 1.0),
              np.zeros_like(n_pore), np.clip(0.32 + 0.14 * n_pore, 0.20, 0.50))


def make_ripstop_twill(size=1024):
    """Weathered matte Ranger Green / Olive Drab tactical twill-ripstop matching Image/Soldier/1 palette."""
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    twill = 0.5 + 0.25 * np.sin((xx + yy) * (2 * np.pi / 5.0)) + 0.15 * np.cos((xx - yy) * (2 * np.pi / 5.0))
    grid = ((xx % 22 < 2) | (yy % 22 < 2)).astype(np.float32) * 0.45
    n_mac = tile_noise(size, [(5, 0.5), (16, 0.3), (48, 0.2)], 21)
    h = twill * 0.45 + grid * 0.45 + n_mac * 0.25
    val = 0.62 + 0.16 * n_mac + 0.06 * twill - 0.06 * grid
    save_rgb("SoldierRipstop_Albedo.png", np.stack([val * 0.96, val * 1.02, val * 0.90], axis=-1))
    save_rgb("SoldierRipstop_Normal.png", height_to_normal(h, 4.2))
    save_rgba("SoldierRipstop_Mask.png", np.zeros_like(h), np.clip(0.68 + 0.28 * twill - 0.10 * grid, 0.50, 1.0),
              np.zeros_like(h), np.clip(0.11 + 0.08 * n_mac, 0.05, 0.22))


def make_cordura_and_leather(size=1024):
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    cx, cy = xx / 5.0, yy / 5.0
    chk = ((np.floor(cx) + np.floor(cy)) % 2 == 0).astype(np.float32)
    u = np.sin((cx % 1.0) * np.pi) * np.sin((cy % 1.0) * np.pi)
    n1 = tile_noise(size, [(8, 0.5), (24, 0.3), (96, 0.2)], 31)
    h = u * (0.60 + 0.25 * chk) + n1 * 0.18
    val = 0.58 + 0.18 * n1 + 0.08 * u - 0.05 * (1 - chk)
    save_rgb("SoldierCordura_Albedo.png", np.stack([val * 1.02, val * 0.99, val * 0.90], axis=-1))
    save_rgb("SoldierCordura_Normal.png", height_to_normal(h, 4.8))
    save_rgba("SoldierCordura_Mask.png", np.zeros_like(h), np.clip(0.60 + 0.36 * u, 0.46, 1.0),
              np.zeros_like(h), np.clip(0.14 + 0.09 * n1, 0.06, 0.28))
    # Weathered dark olive-brown boot leather + suede scuffs
    g = tile_noise(size, [(96, 0.45), (192, 0.35), (384, 0.20)], 41)
    cr = tile_noise(size, [(6, 0.5), (16, 0.3), (40, 0.2)], 42)
    peb = np.abs(g - 0.5) * 2.0
    hl = (1.0 - peb) * 0.48 + cr * 0.52
    vl = 0.50 + 0.22 * cr + 0.06 * (1 - peb)
    save_rgb("SoldierLeather_Albedo.png", np.stack([vl * 1.04, vl * 0.96, vl * 0.84], axis=-1))
    save_rgb("SoldierLeather_Normal.png", height_to_normal(hl, 4.0))
    save_rgba("SoldierLeather_Mask.png", np.zeros_like(hl), np.clip(0.68 + 0.28 * hl, 0.52, 1.0),
              np.zeros_like(hl), np.clip(0.20 + 0.22 * cr - 0.08 * peb, 0.08, 0.46))


def main():
    os.makedirs(OUT, exist_ok=True)
    enhance_operator_face()
    make_forearm_skin()
    make_ripstop_twill()
    make_cordura_and_leather()
    print("Generated reference-matched operator SoldierFace, ArmSkin, Ripstop, Cordura & Leather textures.")


if __name__ == "__main__":
    main()
