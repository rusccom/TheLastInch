"""Soil crumbs and grit for the terrain detail scatter.

Real garden soil seen by an ant is a field of aggregates (0.5-3 mm -> 0.15-0.9 m) and sand
grains; these meshes are 1 m across and get scaled down per instance by the terrain.
Pivot sits a little above the base so every crumb is bedded into the soil.
"""
import math
from mathutils import Vector, noise
from plant_kit import Mesh, quads


def lump(mesh, seed, flat, rough, material_name):
    rows, cols = 7, 11
    offset = Vector((seed * 7.31, seed * 3.17, seed * 5.53))
    ids, uvs = [], []
    for i in range(rows + 1):
        lat = (i / rows - 0.5) * math.pi
        row, uv = [], []
        for j in range(cols + 1):
            lon = 2 * math.pi * (j % cols) / cols
            d = Vector((math.cos(lat) * math.cos(lon), math.cos(lat) * math.sin(lon), math.sin(lat)))
            r = 0.5 * (1 + rough * noise.noise(d * 1.7 + offset) + 0.5 * rough * noise.noise(d * 4.1 + offset))
            row.append(mesh.vert(Vector((d.x * r, d.y * r, (d.z * r + 0.5 * flat) * flat - 0.08))))
            uv.append((0.45 * j / cols + 0.1 * seed, 0.22 * i / rows + 0.07 * seed))
        ids.append(row)
        uvs.append(uv)
    quads(mesh, ids, uvs, material_name, False)


def build(rng):
    objects = []
    for k in range(5):
        mesh = Mesh(f"Clod{k}")
        lump(mesh, k + 1, rng.uniform(0.55, 0.8), rng.uniform(0.35, 0.55), "Clod")
        objects.append(mesh.build())
    for k in range(4):
        mesh = Mesh(f"Grit{k}")
        lump(mesh, k + 11, rng.uniform(0.4, 0.7), rng.uniform(0.15, 0.3), "Grit")
        objects.append(mesh.build())
    return objects
