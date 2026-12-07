"""Smooth lattice noise, fractal sums and crack profiles (numpy, float32, metres)."""
import numpy as np


def catmull(n, cells):
    """n x (cells + 3) Catmull-Rom weights sampling a lattice of `cells` spans."""
    t = np.linspace(0.0, cells, n, dtype=np.float64)
    i = np.minimum(t.astype(int), cells - 1)
    f = t - i
    w = np.stack([(-f ** 3 + 2 * f ** 2 - f) / 2, (3 * f ** 3 - 5 * f ** 2 + 2) / 2,
                  (-3 * f ** 3 + 4 * f ** 2 + f) / 2, (f ** 3 - f ** 2) / 2], 1)
    m = np.zeros((n, cells + 3))
    for k in range(4):
        m[np.arange(n), i + k] += w[:, k]
    return m


def lattice(rng, cells, n):
    """n x n smooth noise in about [-1, 1] with `cells` features across the grid."""
    g = rng.standard_normal((cells + 3, cells + 3))
    m = catmull(n, cells)
    return (m @ g @ m.T).astype(np.float32) * 0.55


def fbm(rng, cells, octaves, n, gain=0.5):
    out = np.zeros((n, n), np.float32)
    amp = 1.0
    for o in range(octaves):
        out += lattice(rng, cells * 2 ** o, n) * amp
        amp *= gain
    return out


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def crack(edge, width, depth, curl):
    """Crack trench with drying plates that curl up along their rims."""
    inside = smoothstep(0.0, width, edge)
    rim = np.exp(-np.maximum(edge - width, 0.0) / (2.2 * width))
    return -depth * (1.0 - inside) + curl * inside * rim
