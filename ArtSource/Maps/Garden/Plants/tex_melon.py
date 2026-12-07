"""Cantaloupe textures.

MelonRind: equirectangular (u longitude, v latitude from the soil-side pole at 0 to the stem
at 1). The net is built on the sphere itself, so it has no pole pinching. A 16-bit height
(MelonRind_Height.png, metres x 1000) drives geometric displacement in Blender.
MelonLeaf: u 0-0.75 palmate blade (petiole joint at local (0.5, 0.12)), 0.75-0.875 hairy vine
skin (tiles along v), 0.875-1 yellow flower petal.
"""
import os
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree
from tex_kit import grid, mask, mix, normals, occlusion, smoothstep, spectral, strip

RADIUS = 27.0
OCHRE, OLIVE, NET, SPOT = (0.74, 0.60, 0.31), (0.50, 0.50, 0.27), (0.80, 0.76, 0.62), (0.86, 0.79, 0.52)
BLADE, VEIN, VINE, PETAL = (0.24, 0.40, 0.14), (0.44, 0.56, 0.28), (0.34, 0.47, 0.20), (0.97, 0.79, 0.12)


def sphere(h, w):
    u, v = grid(h, w)
    lat, lon = (v - 0.5) * np.pi, u * 2 * np.pi
    d = np.stack([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)], -1)
    return d.astype(np.float32), lat, lon


def cells(rng, d, count, warp):
    """Distance in metres to the nearest edge of a spherical Voronoi net."""
    p = rng.standard_normal((count, 3))
    p /= np.linalg.norm(p, axis=1, keepdims=True)
    tree = cKDTree(p)
    q = (d + warp).reshape(-1, 3)
    out = np.empty(len(q), np.float32)
    for s in range(0, len(q), 1 << 20):
        chunk = q[s:s + (1 << 20)]
        dist, idx = tree.query(chunk, k=2)
        ab = np.linalg.norm(p[idx[:, 1]] - p[idx[:, 0]], axis=1)
        out[s:s + len(chunk)] = (dist[:, 1] ** 2 - dist[:, 0] ** 2) / (2 * ab)
    return out.reshape(d.shape[:2]) * RADIUS


def net(rng, d, h, w):
    warp = np.stack([spectral(rng, h, w, (8, 90), 1.0) for _ in range(3)], -1) * 0.006
    coarse = cells(rng, d, 5200, warp)
    fine = cells(rng, d, 21000, warp * 0.5)
    width = 0.16 + 0.1 * spectral(rng, h, w, (6, 60), 1.0).clip(-1, 1)
    cover = smoothstep(-1.2, 0.4, spectral(rng, h, w, (3, 40), 1.2))
    ridge = (1 - smoothstep(width * 0.4, width, coarse)) * cover
    small = (1 - smoothstep(0.03, 0.09, fine)) * cover * 0.45
    return np.maximum(ridge, small), cover


def sutures(lat, lon):
    dd = np.abs(((lon * 10 / (2 * np.pi)) % 1) - 0.5)
    metres = (0.5 - dd) * (2 * np.pi * RADIUS / 10) * np.cos(lat)
    return np.exp(-(metres / 1.4) ** 2) * smoothstep(1.45, 1.1, np.abs(lat))


def rind_color(rng, h, w, ridge, groove, lat):
    tone = spectral(rng, h, w, (2, 40), 1.3)
    color = mix(OLIVE, OCHRE, np.clip(0.62 + 0.3 * tone, 0, 1))
    color = mix(color, (0.42, 0.47, 0.25), 0.5 * groove)
    spot = smoothstep(-0.95, -1.3, lat + 0.06 * tone)
    color = mix(color, SPOT, 0.85 * spot)
    color = mix(color, NET, ridge * (1 - 0.5 * spot))
    return mix(color, (0.33, 0.24, 0.14), smoothstep(1.47, 1.53, lat)), spot


def rind(rng, out, folder):
    h, w = 2048, 4096
    d, lat, lon = sphere(h, w)
    ridge, cover = net(rng, d, h, w)
    groove = sutures(lat, lon)
    bumps = spectral(rng, h, w, (6, 200), 1.1)
    metres = 0.22 * ridge - 0.35 * groove + 0.05 * bumps
    albedo, spot = rind_color(rng, h, w, ridge, groove, lat)
    smooth = 0.34 - 0.16 * ridge + 0.08 * spot
    out("MelonRind", albedo, normals(metres, 0.6), mask(occlusion(metres, 4, 6.0), smooth, metres))
    q = np.clip((metres + 0.5) * 1000, 0, 65535).astype(np.uint16)
    Image.fromarray(q).save(os.path.join(folder, "MelonRind_Height.png"))


def veins(x, y):
    """Palmate primary veins from the petiole joint plus pinnate secondaries."""
    dx, dy = x - 0.5, y - 0.12
    rho, phi = np.hypot(dx, dy), np.arctan2(dx, dy)
    angles = np.radians([-105, -52, 0, 52, 105])
    delta = np.min(np.abs(phi[..., None] - angles - 0.25 * rho[..., None] * np.sign(angles)), -1)
    s, t = rho * np.cos(delta), rho * np.sin(delta)
    primary = 1 - smoothstep(0.003, 0.009 * (1.2 - rho).clip(0.3, 1), np.abs(t))
    second = 1 - smoothstep(0.0, 0.12, np.abs(np.sin((s - 0.9 * np.abs(t)) * np.pi / 0.065)))
    return primary, second * smoothstep(0.02, 0.08, np.abs(t)) * (rho < 0.62)


def areoles(rng, u, v, count):
    """Fine vein net between secondaries: 1 on the veinlets, 0 inside the puckered cells."""
    p = rng.random((count, 2))
    q = np.stack([u.ravel(), v.ravel()], 1)
    dist, idx = cKDTree(p).query(q, k=2)
    ab = np.linalg.norm(p[idx[:, 1]] - p[idx[:, 0]], axis=1)
    edge = ((dist[:, 1] ** 2 - dist[:, 0] ** 2) / (2 * ab)).reshape(u.shape)
    return 1 - smoothstep(0.0012, 0.0045, edge)


def blade(rng, h, w):
    u, v = grid(h, w)
    primary, second = veins(u, v)
    areole = areoles(rng, u, v, 2600)
    tone = spectral(rng, h, w, (2, 40), 1.2)
    hairs = smoothstep(2.3, 3.0, spectral(rng, h, w, (200, 800), 0.2))
    color = mix(BLADE, (0.30, 0.45, 0.17), np.clip(0.5 + 0.3 * tone - 0.3 * areole, 0, 1))
    color = mix(color, VEIN, np.clip(primary + 0.55 * second + 0.3 * hairs, 0, 1))
    height = -1.2 * primary - 0.5 * second - 0.35 * areole + 0.5 * hairs
    return color, height, 0.30 + 0.06 * primary


def vine(rng, h, w):
    u, v = grid(h, w)
    ridge = np.abs(np.sin(u * np.pi * 5)) ** 0.5
    hairs = smoothstep(2.0, 2.9, spectral(rng, h, w, (150, 600), 0.2))
    color = mix((0.24, 0.36, 0.13), VINE, np.clip(ridge, 0, 1))
    return mix(color, (0.68, 0.72, 0.55), 0.7 * hairs), 0.8 * ridge + 1.4 * hairs, 0.28 + 0.04 * ridge


def flower(rng, h, w):
    u, v = grid(h, w)
    vein = 1 - smoothstep(0.0, 0.3, np.abs(np.sin((u - 0.5) * np.pi * 9 / (v + 0.3))))
    crepe = spectral(rng, h, w, (10, 200), 0.9, (1.0, 4.0))
    color = mix(PETAL, (0.88, 0.55, 0.06), np.clip(0.5 * vein * (1 - v) + 0.3 * smoothstep(0.3, 0.0, v), 0, 1))
    return color, 0.6 * crepe + 0.4 * vein, 0.38 + 0.0 * v


def leaf(rng, out):
    h = w = 2048
    albedo, height, smooth = np.zeros((h, w, 3), np.float32), np.zeros((h, w), np.float32), np.zeros((h, w), np.float32)
    for (u0, u1), part in (((0.0, 0.75), blade), ((0.75, 0.875), vine), ((0.875, 1.0), flower)):
        cols = strip(w, u0, u1)
        albedo[:, cols], height[:, cols], smooth[:, cols] = part(rng, h, cols.stop - cols.start)
    out("MelonLeaf", albedo, normals(height, 0.5, wrap=False), mask(occlusion(height, 4, 0.3), smooth, height))


def build(rng, out, folder):
    rind(rng, out, folder)
    leaf(rng, out)
