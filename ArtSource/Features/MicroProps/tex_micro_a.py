"""Generate 1024x1024 PBR texture sets part A: Acorn (nut & cap), Weathered BottleCap, Parasol Mushroom."""
import numpy as np
from tex_helpers import SIZE, fbm, grid, mix, ridged, save_pbr


def col(r, g, b):
    return np.array([r, g, b], dtype=np.float32)


def make_acorn_nut():
    u, v = grid()
    stripes = fbm(((64, 4, 0.55), (128, 8, 0.30), (256, 16, 0.15)), 101)
    grain = fbm(((16, 16, 0.5), (48, 48, 0.3), (128, 128, 0.2)), 107)
    band = np.clip((np.sin(u * np.pi * 24.0 + grain * 2.2) * 0.5 + 0.5) * 0.55 + stripes * 0.45, 0.0, 1.0)
    tip_dark = np.clip((v - 0.72) / 0.28, 0.0, 1.0)
    base_pale = np.clip((0.18 - v) / 0.18, 0.0, 1.0)
    alb = mix(col(0.32, 0.15, 0.055), col(0.54, 0.28, 0.10), band[..., None])
    alb = mix(alb, col(0.16, 0.075, 0.03), tip_dark[..., None] * 0.7)
    alb = mix(alb, col(0.62, 0.46, 0.26), base_pale[..., None] * 0.65)
    height = stripes * 0.55 + grain * 0.35 + (1.0 - tip_dark) * 0.10
    ao = np.clip(0.75 + stripes * 0.25 - tip_dark * 0.15, 0.35, 1.0)
    rough = np.clip(0.24 + grain * 0.22 + base_pale * 0.45 + tip_dark * 0.25, 0.16, 0.90)
    save_pbr("MicroAcornNut", alb, height, np.zeros_like(u), ao, rough, nrm_strength=3.6)


def make_acorn_cap():
    u, v = grid()
    fib = ridged(((18, 18, 0.45), (48, 48, 0.35), (128, 128, 0.20)), 211)
    mottle = fbm(((8, 8, 0.5), (24, 24, 0.35), (64, 64, 0.15)), 223)
    scales = np.abs(np.sin(u * np.pi * 16.0 + v * np.pi * 8.0) * np.sin(u * np.pi * 16.0 - v * np.pi * 8.0))
    height = np.clip(scales * 0.52 + fib * 0.36 + mottle * 0.12, 0.0, 1.0)
    alb = mix(col(0.24, 0.17, 0.11), col(0.52, 0.40, 0.27), (height * 0.72 + mottle * 0.28)[..., None])
    moss = np.clip((mottle - 0.64) * 3.2, 0.0, 0.45)
    alb = mix(alb, col(0.26, 0.40, 0.14), moss[..., None])
    ao = np.clip(0.52 + height * 0.48, 0.35, 1.0)
    rough = np.clip(0.74 + (1.0 - height) * 0.20, 0.65, 0.96)
    save_pbr("MicroAcornCap", alb, height, np.zeros_like(u), ao, rough, nrm_strength=7.5)


def make_bottle_cap():
    u, v = grid()
    cx, cy = u - 0.5, v - 0.5
    rad = np.sqrt(cx * cx + cy * cy) * 2.0
    ang = np.arctan2(cy, cx)
    scuff = fbm(((10, 10, 0.45), (32, 32, 0.35), (96, 96, 0.20)), 307)
    fine = fbm(((64, 64, 0.6), (192, 192, 0.4)), 313)
    crimp = np.clip((rad - 0.68) / 0.32, 0.0, 1.0)
    flute = 0.5 + 0.5 * np.cos(ang * 21.0)
    chip = np.clip((crimp * 0.65 + (1.0 - flute) * crimp * 0.35 + scuff * 0.72) - 0.76, 0.0, 1.0)
    steel_mask = np.clip(chip * 4.5, 0.0, 1.0)
    rust_mask = np.clip(((crimp * (1.0 - flute) * 0.8 + scuff * 0.85) - 0.72) * 3.8, 0.0, 1.0) * (1.0 - steel_mask * 0.5)
    ring = np.exp(-((rad - 0.56) / 0.026) ** 2) * (1.0 - steel_mask)
    inner = np.exp(-((rad - 0.44) / 0.014) ** 2) * (1.0 - steel_mask)
    paint = mix(col(0.54, 0.07, 0.06), col(0.76, 0.14, 0.09), scuff[..., None])
    paint = mix(paint, col(0.92, 0.87, 0.74), np.clip(ring + inner * 0.65, 0.0, 1.0)[..., None] * 0.88)
    alb = mix(paint, col(0.76, 0.78, 0.80), steel_mask[..., None])
    alb = mix(alb, col(0.38, 0.16, 0.06), rust_mask[..., None])
    metallic = np.clip(0.24 + steel_mask * 0.72 - rust_mask * 0.85, 0.0, 0.96)
    rough = np.clip(0.28 + scuff * 0.22 - steel_mask * 0.14 + rust_mask * 0.54, 0.14, 0.94)
    height = np.clip(0.62 - steel_mask * 0.18 + rust_mask * (fine * 0.32) + fine * 0.10 + ring * 0.14, 0.0, 1.0)
    ao = np.clip(0.76 + flute * 0.18 - rust_mask * 0.22, 0.35, 1.0)
    save_pbr("MicroBottleCap", alb, height, metallic, ao, rough, nrm_strength=5.2)


def make_mushroom_cap():
    u, v = grid()
    cx, cy = u - 0.5, v - 0.5
    rad = np.clip(np.sqrt(cx * cx + cy * cy) * 2.0, 0.0, 1.0)
    n1 = fbm(((8, 8, 0.50), (24, 24, 0.32), (64, 64, 0.18)), 401)
    scales = ridged(((12, 12, 0.55), (36, 36, 0.30), (96, 96, 0.15)), 409)
    speck = np.clip((scales - 0.56) * 3.4, 0.0, 1.0) * (1.0 - rad * 0.35)
    base = mix(col(0.46, 0.22, 0.10), col(0.76, 0.56, 0.34), (rad ** 1.3)[..., None])
    base = mix(base, col(0.88, 0.80, 0.66), (np.clip((rad - 0.65) / 0.35, 0.0, 1.0))[..., None] * 0.65)
    alb = mix(base, col(0.24, 0.11, 0.05), speck[..., None] * 0.72)
    alb = mix(alb, col(0.92, 0.86, 0.74), np.clip((n1 - 0.68) * 3.5, 0.0, 0.35)[..., None])
    height = np.clip(0.5 + n1 * 0.28 + speck * 0.32, 0.0, 1.0)
    ao = np.clip(0.72 + n1 * 0.22 - speck * 0.18, 0.38, 1.0)
    rough = np.clip(0.32 + n1 * 0.26 + speck * 0.24, 0.22, 0.85)
    save_pbr("MicroMushroomCap", alb, height, np.zeros_like(u), ao, rough, nrm_strength=4.5)


def make_mushroom_gills():
    u, v = grid()
    ribs = 0.5 + 0.5 * np.sin(u * np.pi * 120.0)
    n = fbm(((16, 16, 0.6), (48, 48, 0.4)), 431)
    height = np.clip(ribs * 0.75 + n * 0.25, 0.0, 1.0)
    alb = mix(col(0.52, 0.39, 0.25), col(0.90, 0.82, 0.66), height[..., None])
    ao = np.clip(0.45 + height * 0.55, 0.30, 1.0)
    rough = np.clip(0.58 + (1.0 - height) * 0.24, 0.45, 0.88)
    save_pbr("MicroMushroomGills", alb, height, np.zeros_like(u), ao, rough, nrm_strength=6.0)


def make_mushroom_stalk():
    u, v = grid()
    fib = fbm(((48, 6, 0.55), (128, 16, 0.30), (256, 32, 0.15)), 461)
    fleck = fbm(((16, 12, 0.6), (48, 32, 0.4)), 467)
    alb = mix(col(0.76, 0.69, 0.56), col(0.94, 0.89, 0.80), fib[..., None])
    alb = mix(alb, col(0.56, 0.44, 0.30), np.clip((fleck - 0.62) * 2.4, 0.0, 0.42)[..., None])
    height = np.clip(fib * 0.75 + fleck * 0.25, 0.0, 1.0)
    ao = np.clip(0.76 + fib * 0.24, 0.45, 1.0)
    rough = np.clip(0.54 + fib * 0.22 + fleck * 0.14, 0.42, 0.90)
    save_pbr("MicroMushroomStalk", alb, height, np.zeros_like(u), ao, rough, nrm_strength=4.2)


def main():
    make_acorn_nut()
    make_acorn_cap()
    make_bottle_cap()
    make_mushroom_cap()
    make_mushroom_gills()
    make_mushroom_stalk()


if __name__ == "__main__":
    main()
