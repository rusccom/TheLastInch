"""Warped Voronoi edges for crust cracks over a relief grid."""
import numpy as np
from scipy.spatial import cKDTree


def seeds(rng, cell, grid):
    """Jittered-grid crack centres covering the grid plus a margin."""
    k = int(np.ceil(grid.size / cell)) + 4
    gx, gz = np.meshgrid(np.arange(k), np.arange(k))
    p = np.stack([gx.ravel(), gz.ravel()], 1) + rng.uniform(0.1, 0.9, (k * k, 2))
    return (p - 2) * cell - grid.half


def bisector(points, tree, qx, qz):
    """Distance to the nearest Voronoi edge and the owning cell index."""
    q = np.stack([qx.ravel(), qz.ravel()], 1)
    _, idx = tree.query(q, k=2)
    a, b = points[idx[:, 0]], points[idx[:, 1]]
    ab = b - a
    edge = -np.einsum("ij,ij->i", q - (a + b) / 2, ab) / np.linalg.norm(ab, axis=1)
    return edge.reshape(qx.shape).astype(np.float32), idx[:, 0].reshape(qx.shape)


def voronoi(rng, cell, warp, grid, rows=256):
    """Edge distance and cell id over the grid for coordinates warped by (wx, wz)."""
    points = seeds(rng, cell, grid)
    tree = cKDTree(points)
    x, n = grid.axis(), grid.n
    edge = np.empty((n, n), np.float32)
    owner = np.empty((n, n), np.int32)
    for r in range(0, n, rows):
        qx = x[None, :] + warp[0][r:r + rows]
        qz = x[r:r + rows, None] + warp[1][r:r + rows]
        edge[r:r + rows], owner[r:r + rows] = bisector(points, tree, qx, qz)
    return edge, owner, points
