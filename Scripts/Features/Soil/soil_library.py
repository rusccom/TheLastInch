"""Soil material shared by every map: four scanned soils graded towards dry, matte loam.
Tiles are game metres: crumbs and grit of a 2-3 m photo scan read as soil at ant scale.
Relief generators paint weights in the order of SOILS."""
import os
from Features import project
from Features.Assets.texture_import import import_texture
from Features.Landscape import layered_material
from Features.Landscape.soil_look import SoilLook

CONTENT = "/Game/Features/Soil"
ART = os.path.join(project.ART, "Soil")

# name, tile (m), linear tint, gloss
SOILS = [
    ("DriedMud", 7.0, (0.95, 0.9, 0.85), 0.45),
    ("CrackedClay", 12.0, (0.82, 0.72, 0.6), 1.0),
    ("BrownCrust", 6.0, (1.0, 1.0, 1.0), 1.0),
    ("Dust", 4.0, (0.8, 0.72, 0.6), 1.0),
]
LAYERS = [soil[0] for soil in SOILS]


def build():
    return layered_material.build(CONTENT, "M_Soil", [look(*soil) for soil in SOILS])


def look(name, tile, tint, gloss):
    source = os.path.join(ART, name)
    color = import_texture(source + "_Albedo.jpg", CONTENT, "color")
    normal = import_texture(source + "_Normal.jpg", CONTENT, "normal")
    mask = import_texture(source + "_Mask.png", CONTENT, "mask")
    return SoilLook(name, color, normal, mask, tile, tint, gloss)
