"""Vectorized tileable FBM noise, normal-map synthesis, and PBR mask packing for MicroProps textures."""
import os
import numpy as np
from PIL import Image

TEX_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Textures")
SIZE = 1024


def grid(size=SIZE):
    v = np.linspace(0.0, 1.0, size, endpoint=False, dtype=np.float32)
    return np.meshgrid(v, v)


def tile_noise(freq_x, freq_y, seed, size=SIZE):
    rng = np.random.default_rng(seed)
    base = rng.random((freq_y, freq_x), dtype=np.float32)
    gx, gy = grid(size)
    fx, fy = gx * freq_x, gy * freq_y
    x0 = np.floor(fx).astype(np.int32) % freq_x
    y0 = np.floor(fy).astype(np.int32) % freq_y
    x1, y1 = (x0 + 1) % freq_x, (y0 + 1) % freq_y
    tx, ty = fx - np.floor(fx), fy - np.floor(fy)
    tx = tx * tx * (3.0 - 2.0 * tx)
    ty = ty * ty * (3.0 - 2.0 * ty)
    c00, c10 = base[y0, x0], base[y0, x1]
    c01, c11 = base[y1, x0], base[y1, x1]
    return (c00 * (1 - tx) + c10 * tx) * (1 - ty) + (c01 * (1 - tx) + c11 * tx) * ty


def fbm(octaves, seed, size=SIZE):
    """octaves: sequence of (fx, fy, weight)."""
    acc = np.zeros((size, size), dtype=np.float32)
    tot = 0.0
    for i, (fx, fy, w) in enumerate(octaves):
        acc += tile_noise(fx, fy, seed + i * 37, size) * w
        tot += w
    return acc / max(tot, 1e-6)


def ridged(octaves, seed, size=SIZE):
    acc = np.zeros((size, size), dtype=np.float32)
    tot = 0.0
    for i, (fx, fy, w) in enumerate(octaves):
        n = 1.0 - np.abs(tile_noise(fx, fy, seed + i * 53, size) * 2.0 - 1.0)
        acc += (n * n) * w
        tot += w
    return acc / max(tot, 1e-6)


def mix(a, b, t):
    t = np.clip(t, 0.0, 1.0)
    return a * (1.0 - t) + b * t


def height_to_normal(height, strength=3.0):
    dx = (np.roll(height, -1, axis=1) - np.roll(height, 1, axis=1)) * strength
    dy = (np.roll(height, -1, axis=0) - np.roll(height, 1, axis=0)) * strength
    nx, ny, nz = -dx, dy, np.ones_like(height)
    inv = 1.0 / np.sqrt(nx * nx + ny * ny + nz * nz + 1e-8)
    return np.stack([nx * inv * 0.5 + 0.5, ny * inv * 0.5 + 0.5, nz * inv * 0.5 + 0.5], axis=-1)


def save_rgb(name, arr, out_dir=TEX_DIR):
    os.makedirs(out_dir, exist_ok=True)
    img = Image.fromarray(np.clip(arr * 255.0, 0, 255).astype(np.uint8), mode="RGB")
    img.save(os.path.join(out_dir, name + ".png"), optimize=True)


def save_rgba(name, arr, out_dir=TEX_DIR):
    os.makedirs(out_dir, exist_ok=True)
    img = Image.fromarray(np.clip(arr * 255.0, 0, 255).astype(np.uint8), mode="RGBA")
    img.save(os.path.join(out_dir, name + ".png"), optimize=True)


def save_pbr(prefix, albedo, height, metallic, ao, roughness, nrm_strength=4.0, alpha=None, out_dir=TEX_DIR):
    """Save Albedo (RGB or RGBA), Normal (RGB), and Mask (R=Metallic, G=AO, B=Roughness, A=Gloss)."""
    if alpha is not None:
        save_rgba(prefix + "_Albedo", np.concatenate([albedo, alpha[..., None]], axis=-1), out_dir)
    else:
        save_rgb(prefix + "_Albedo", albedo, out_dir)
    save_rgb(prefix + "_Normal", height_to_normal(height, nrm_strength), out_dir)
    mask = np.stack([metallic, ao, roughness, 1.0 - roughness], axis=-1)
    save_rgba(prefix + "_Mask", mask, out_dir)
    print(f"Generated PBR set: {prefix}")
