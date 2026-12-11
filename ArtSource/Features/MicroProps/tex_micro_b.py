"""Generate 1024x1024 PBR texture sets part B: FallenLeaf, Bark, WoodCore, GiantGrassBlade, PoppySilk, DetailNormal."""
import numpy as np
from tex_helpers import fbm, grid, height_to_normal, mix, ridged, save_pbr, save_rgb


def col(r, g, b):
    return np.array([r, g, b], dtype=np.float32)


def make_fallen_leaf():
    u, v = grid()
    dx = np.abs(u - 0.5) * 2.0
    midrib = np.exp(-((dx / 0.028) ** 2)) * np.clip(1.15 - v * 0.7, 0.0, 1.0)
    lat = np.exp(-((np.sin((v * 8.5 - dx * 2.6) * np.pi) / 0.16) ** 2)) * np.clip(1.0 - dx * 0.65, 0.0, 1.0) * 0.65
    veins = np.clip(midrib + lat, 0.0, 1.0)
    mottle = fbm(((6, 6, 0.45), (18, 18, 0.35), (64, 64, 0.20)), 503)
    spots = np.clip((fbm(((24, 24, 0.6), (72, 72, 0.4)), 509) - 0.66) * 3.8, 0.0, 1.0)
    cells = ridged(((48, 48, 0.6), (128, 128, 0.4)), 521)
    edge = np.clip((dx - 0.55) / 0.45 + (v - 0.72) * 0.6, 0.0, 1.0)
    alb = mix(col(0.36, 0.40, 0.12), col(0.62, 0.36, 0.11), np.clip(mottle * 0.8 + edge * 0.55, 0.0, 1.0)[..., None])
    alb = mix(alb, col(0.28, 0.14, 0.05), spots[..., None] * 0.72)
    alb = mix(alb, col(0.56, 0.48, 0.20), veins[..., None] * 0.65)
    height = np.clip(0.35 + veins * 0.45 + cells * 0.14 + mottle * 0.06, 0.0, 1.0)
    ao = np.clip(0.62 + veins * 0.25 + cells * 0.15 - spots * 0.18, 0.32, 1.0)
    rough = np.clip(0.46 + edge * 0.28 + mottle * 0.18, 0.34, 0.90)
    save_pbr("MicroFallenLeaf", alb, height, np.zeros_like(u), ao, rough, nrm_strength=6.2)


def make_bark():
    u, v = grid()
    furrow = ridged(((16, 4, 0.48), (44, 10, 0.32), (112, 24, 0.20)), 601)
    knots = fbm(((8, 8, 0.5), (24, 24, 0.35), (72, 72, 0.15)), 607)
    height = np.clip(furrow * 0.76 + knots * 0.24, 0.0, 1.0)
    alb = mix(col(0.11, 0.08, 0.055), col(0.33, 0.26, 0.19), height[..., None])
    moss = np.clip(((1.0 - furrow) * 0.65 + knots * 0.55 - 0.68) * 3.8, 0.0, 0.75)
    lichen = np.clip((fbm(((20, 20, 0.6), (64, 64, 0.4)), 613) - 0.73) * 4.5, 0.0, 0.45)
    alb = mix(alb, col(0.17, 0.30, 0.09), moss[..., None])
    alb = mix(alb, col(0.56, 0.60, 0.46), lichen[..., None])
    ao = np.clip(0.28 + height * 0.72, 0.20, 1.0)
    rough = np.clip(0.76 + (1.0 - height) * 0.18 - moss * 0.08, 0.62, 0.96)
    save_pbr("MicroBark", alb, height, np.zeros_like(u), ao, rough, nrm_strength=9.5)


def make_wood_core():
    u, v = grid()
    grain = fbm(((64, 8, 0.55), (160, 18, 0.30), (256, 36, 0.15)), 641)
    splinter = ridged(((32, 6, 0.6), (96, 12, 0.4)), 647)
    height = np.clip(grain * 0.55 + splinter * 0.45, 0.0, 1.0)
    alb = mix(col(0.54, 0.39, 0.21), col(0.84, 0.70, 0.46), height[..., None])
    ao = np.clip(0.60 + height * 0.40, 0.35, 1.0)
    rough = np.clip(0.68 + (1.0 - height) * 0.20, 0.58, 0.92)
    save_pbr("MicroWoodCore", alb, height, np.zeros_like(u), ao, rough, nrm_strength=6.0)


def make_grass_blade():
    u, v = grid()
    dx = np.abs(u - 0.5) * 2.0
    keel = np.exp(-((dx / 0.065) ** 2))
    ribs = 0.5 + 0.5 * np.sin(u * np.pi * 46.0)
    mottle = fbm(((8, 4, 0.5), (24, 12, 0.35), (64, 32, 0.15)), 701)
    tip_gold = np.clip((v - 0.78) / 0.22, 0.0, 1.0)
    base_deep = np.clip((0.20 - v) / 0.20, 0.0, 1.0)
    alb = mix(col(0.11, 0.34, 0.06), col(0.32, 0.56, 0.11), (ribs * 0.35 + mottle * 0.45 + v * 0.20)[..., None])
    alb = mix(alb, col(0.56, 0.74, 0.26), keel[..., None] * 0.65)
    alb = mix(alb, col(0.58, 0.54, 0.16), tip_gold[..., None] * 0.55)
    alb = mix(alb, col(0.08, 0.20, 0.04), base_deep[..., None] * 0.60)
    height = np.clip(0.30 + keel * 0.40 + ribs * 0.22 + mottle * 0.08, 0.0, 1.0)
    ao = np.clip(0.66 + ribs * 0.22 + keel * 0.12 - base_deep * 0.25, 0.35, 1.0)
    rough = np.clip(0.32 + mottle * 0.18 + tip_gold * 0.28, 0.22, 0.82)
    save_pbr("MicroGrassBlade", alb, height, np.zeros_like(u), ao, rough, nrm_strength=5.0)


def make_poppy_petal():
    u, v = grid()
    cx = (u - 0.5) * 2.0
    crepe = ridged(((28, 8, 0.48), (68, 16, 0.32), (160, 32, 0.20)), 809)
    vein = np.exp(-((np.sin((cx * 7.5 + np.sin(v * 3.0) * 0.2) * np.pi) / 0.22) ** 2)) * 0.45
    blotch = np.exp(-(((v - 0.12) / 0.16) ** 2 + (cx / 0.48) ** 2))
    rim_light = np.clip((v - 0.68) / 0.32, 0.0, 1.0)
    alb = mix(col(0.76, 0.055, 0.025), col(0.96, 0.22, 0.045), (crepe * 0.55 + rim_light * 0.45)[..., None])
    alb = mix(alb, col(0.55, 0.03, 0.015), vein[..., None] * 0.35)
    alb = mix(alb, col(0.04, 0.015, 0.035), np.clip(blotch * 1.35, 0.0, 1.0)[..., None])
    height = np.clip(0.35 + crepe * 0.45 + vein * 0.20, 0.0, 1.0)
    ao = np.clip(0.70 + crepe * 0.25 - blotch * 0.22, 0.35, 1.0)
    rough = np.clip(0.36 + crepe * 0.20 + blotch * 0.18, 0.26, 0.78)
    save_pbr("MicroPoppyPetal", alb, height, np.zeros_like(u), ao, rough, nrm_strength=4.6)


def make_poppy_stem():
    u, v = grid()
    ribs = 0.5 + 0.5 * np.sin(u * np.pi * 26.0)
    hairs = ridged(((96, 96, 0.55), (224, 224, 0.45)), 829)
    mottle = fbm(((12, 6, 0.6), (36, 18, 0.4)), 839)
    alb = mix(col(0.16, 0.34, 0.09), col(0.36, 0.52, 0.18), (ribs * 0.40 + mottle * 0.40 + hairs * 0.20)[..., None])
    height = np.clip(ribs * 0.45 + hairs * 0.45 + mottle * 0.10, 0.0, 1.0)
    ao = np.clip(0.66 + ribs * 0.22 + hairs * 0.12, 0.40, 1.0)
    rough = np.clip(0.54 + hairs * 0.28, 0.44, 0.90)
    save_pbr("MicroPoppyStem", alb, height, np.zeros_like(u), ao, rough, nrm_strength=5.8)


def make_detail_normal():
    h = fbm(((48, 48, 0.45), (128, 128, 0.35), (256, 256, 0.20)), 907)
    r = ridged(((64, 64, 0.6), (192, 192, 0.4)), 919)
    save_rgb("MicroDetail_Normal", height_to_normal(h * 0.55 + r * 0.45, strength=3.4))
    print("Generated MicroDetail_Normal")


def main():
    make_fallen_leaf()
    make_bark()
    make_wood_core()
    make_grass_blade()
    make_poppy_petal()
    make_poppy_stem()
    make_detail_normal()


if __name__ == "__main__":
    main()
