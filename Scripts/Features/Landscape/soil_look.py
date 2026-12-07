"""One painted landscape layer: tiling PBR textures and how to grade them."""
from dataclasses import dataclass


@dataclass
class SoilLook:
    name: str          # layer name, shared with the landscape's painted weights
    color: object      # Texture2D, sRGB albedo
    normal: object     # Texture2D, tangent-space normal
    mask: object       # Texture2D packed like Unity: G occlusion, B height, A smoothness
    tile: float        # metres covered by one texture repeat
    tint: tuple        # linear RGB multiplier on the albedo
    gloss: float       # scale on the scanned smoothness
