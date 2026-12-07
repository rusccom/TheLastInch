"""Square heightmap grid in metres: arrays are [z, x], world runs from -half to +half."""
from dataclasses import dataclass
import numpy as np


@dataclass(frozen=True)
class Grid:
    size: float
    n: int

    @property
    def half(self):
        return self.size / 2

    @property
    def step(self):
        return self.size / (self.n - 1)

    def axis(self, n=None):
        return np.linspace(-self.half, self.half, n or self.n, dtype=np.float32)

    def at(self, x, z, n=None):
        """Grid index (row, column) of a world position, clamped to the grid."""
        n = n or self.n
        i = int(round((x + self.half) / self.size * (n - 1)))
        j = int(round((z + self.half) / self.size * (n - 1)))
        return min(max(j, 0), n - 1), min(max(i, 0), n - 1)

    def window(self, x, z, r):
        """Grid slices around (x, z) and the distance of every cell in them."""
        i0, i1 = self.span(x, r)
        j0, j1 = self.span(z, r)
        a = self.axis()
        d = np.hypot(a[None, i0:i1] - x, a[j0:j1, None] - z)
        return (slice(j0, j1), slice(i0, i1)), d

    def span(self, c, r):
        return max(int((c - r + self.half) / self.step), 0), min(int((c + r + self.half) / self.step) + 2, self.n)
