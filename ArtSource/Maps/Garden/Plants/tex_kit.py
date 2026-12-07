"""Texture helpers for the Garden plant kit: tileable noise, normal and mask packing, PNG output.

Arrays are [row, column] with row 0 at the top of the image (v = 1 in UV space).
Mask layout for URP Lit: R metallic, G occlusion, B height, A smoothness.
"""
import os
import numpy as np
from PIL import Image
from scipy import ndimage


def spectral(rng, h, w, band, beta=1.0, stretch=(1.0, 1.0)):
    """Tileable band-limited noise with zero mean and unit deviation.

    band: (low, high) in cycles per image; stretch > 1 on an axis elongates features across it.
    """
    fy = np.fft.fftfreq(h)[:, None] * h * stretch[0]
    fx = np.fft.rfftfreq(w)[None, :] * w * stretch[1]
    f = np.hypot(fx, fy)
    amp = np.where((f >= band[0]) & (f <= band[1]), (f + 1e-6) ** -beta, 0.0)
    spec = (rng.standard_normal(amp.shape) + 1j * rng.standard_normal(amp.shape)) * amp
    out = np.fft.irfft2(spec, s=(h, w))
    return ((out - out.mean()) / (out.std() + 1e-9)).astype(np.float32)


def grid(h, w):
    """u, v in [0, 1) per texel; v = 1 at the top row."""
    u = (np.arange(w, dtype=np.float32) + 0.5) / w
    v = 1.0 - (np.arange(h, dtype=np.float32) + 0.5) / h
    return np.broadcast_to(u[None, :], (h, w)), np.broadcast_to(v[:, None], (h, w))


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    """Blend two sRGB colours (tuples or arrays) by t (array)."""
    a, b = np.asarray(a, np.float32), np.asarray(b, np.float32)
    return a + (b - a) * t[..., None]


def normals(height, tilt, wrap=True):
    """Tangent-space normal map (OpenGL, +v up); the 90th-percentile slope maps to `tilt`."""
    mode = "wrap" if wrap else "nearest"
    dx = ndimage.correlate1d(height, [-0.5, 0, 0.5], axis=1, mode=mode)
    dy = ndimage.correlate1d(height, [0.5, 0, -0.5], axis=0, mode=mode)
    strength = tilt / (np.percentile(np.hypot(dx, dy), 90) + 1e-9)
    n = np.dstack([-dx * strength, -dy * strength, np.ones_like(height)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    return (n * 0.5 + 0.5).clip(0, 1)


def occlusion(height, radius, depth):
    around = ndimage.gaussian_filter(height, radius, mode="wrap")
    return np.clip(1.0 - depth * np.maximum(around - height, 0), 0.35, 1.0)


def mask(ao, smooth, height):
    zero = np.zeros_like(ao)
    span = height.max() - height.min() + 1e-6
    return np.dstack([zero, ao, (height - height.min()) / span, smooth])


def save(folder, name, albedo, normal, packed):
    os.makedirs(folder, exist_ok=True)
    for suffix, img in (("_Albedo", albedo), ("_Normal", normal), ("_Mask", packed)):
        data = (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)
        Image.fromarray(data).save(os.path.join(folder, name + suffix + ".png"), optimize=False)
    print("saved", name)


def strip(width, u0, u1):
    """Column slice of an atlas region [u0, u1)."""
    return slice(int(round(u0 * width)), int(round(u1 * width)))
