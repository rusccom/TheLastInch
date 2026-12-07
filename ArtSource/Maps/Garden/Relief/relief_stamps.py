"""Local relief edits: mounds, flattened pads, crack rings, soil skirts, ground probes."""
import numpy as np
from relief_fields import GRID, STEP
from relief_noise import smoothstep

X = GRID.axis()
window = GRID.window


def mound(h, x, z, radius, height):
    sl, d = window(x, z, radius * 2.4)
    h[sl] += height * np.exp(-(d / radius) ** 2)


def ring(h, x, z, radius, width, depth):
    """A crack ring where a swelling root has lifted the crust."""
    sl, d = window(x, z, radius + width * 4)
    a = np.arctan2(X[sl[0], None] - z, X[None, sl[1]] - x)
    broken = 0.55 + 0.45 * np.sin(a * 5 + 1.3) * np.sin(a * 3 - 0.4)
    h[sl] -= depth * broken * np.exp(-((d - radius) / width) ** 2)


def flatten(h, x, z, radius, keep):
    """Pull the relief towards its local median, keeping `keep` of the detail."""
    sl, d = window(x, z, radius)
    level = np.median(h[sl][d < radius])
    w = (1 - smoothstep(radius * 0.55, radius, d)) * (1 - keep)
    h[sl] += (level - h[sl]) * w


def skirt(h, mask, x, z, r, height):
    """Soil heaped against a sunken stone; also marks dust in `mask`."""
    sl, d = window(x, z, r * 1.9)
    fall = 1 - smoothstep(r * 0.65, r * 1.9, d)
    h[sl] += height * fall
    mask[sl] = np.maximum(mask[sl], fall)


def ground(h, x, z, r):
    """Low-percentile soil height under a footprint so objects never float on rims."""
    sl, d = window(x, z, max(r, STEP * 2))
    return float(np.percentile(h[sl][d <= max(r, STEP * 2)], 35))


at = GRID.at
