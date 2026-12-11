"""Generate 1024x1024 PBR texture sets for all 7 detailed military weapons in ArtSource/Features/Weapons/Textures."""
import os
import sys
import numpy as np

MICRO_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "MicroProps"))
if MICRO_DIR not in sys.path:
    sys.path.insert(0, MICRO_DIR)
from tex_helpers import fbm, grid, mix, ridged, save_pbr

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Textures")


def col(r, g, b):
    return np.array([r, g, b], dtype=np.float32)


def emit(prefix, alb, height, maps, nrm_str=4.0):
    met, ao, rough = maps
    save_pbr(prefix, alb, height, met, ao, rough, nrm_strength=nrm_str, out_dir=OUT_DIR)


def make_gunmetal():
    u, _ = grid()
    brush = fbm(((96, 8, 0.55), (256, 20, 0.30), (512, 48, 0.15)), 701)
    wear = fbm(((12, 12, 0.5), (36, 36, 0.35), (96, 96, 0.15)), 709)
    scratch = np.clip((ridged(((64, 10, 0.6), (192, 24, 0.4)), 719) - 0.72) * 3.8, 0.0, 1.0)
    alb = mix(col(0.11, 0.12, 0.135), col(0.22, 0.235, 0.255), (brush * 0.55 + wear * 0.45)[..., None])
    alb = mix(alb, col(0.56, 0.58, 0.60), scratch[..., None] * 0.65)
    met = np.clip(0.84 + scratch * 0.14 - wear * 0.08, 0.65, 0.98)
    rough = np.clip(0.30 + wear * 0.24 - scratch * 0.16, 0.14, 0.65)
    ao = np.clip(0.84 + brush * 0.16, 0.65, 1.0)
    emit("WpnGunmetal", alb, np.clip(brush * 0.6 + scratch * 0.4, 0, 1), (met, ao, rough), 3.4)


def make_polymer():
    u, _ = grid()
    stipple = fbm(((96, 96, 0.45), (256, 256, 0.35), (512, 512, 0.20)), 733)
    mottle = fbm(((10, 10, 0.6), (32, 32, 0.4)), 739)
    alb = mix(col(0.065, 0.068, 0.072), col(0.135, 0.14, 0.148), (stipple * 0.5 + mottle * 0.5)[..., None])
    met = np.full_like(u, 0.04)
    rough = np.clip(0.56 + stipple * 0.22 + mottle * 0.10, 0.44, 0.88)
    ao = np.clip(0.78 + stipple * 0.22, 0.55, 1.0)
    emit("WpnPolymer", alb, stipple, (met, ao, rough), 4.6)


def make_olive_paint():
    u, _ = grid()
    mottle = fbm(((10, 10, 0.5), (32, 32, 0.35), (96, 96, 0.15)), 751)
    grain = fbm(((64, 64, 0.6), (192, 192, 0.4)), 757)
    chip = np.clip((ridged(((24, 24, 0.5), (64, 64, 0.5)), 761) - 0.78) * 4.5, 0.0, 1.0)
    alb = mix(col(0.17, 0.205, 0.125), col(0.26, 0.30, 0.185), mottle[..., None])
    alb = mix(alb, col(0.50, 0.52, 0.54), chip[..., None] * 0.72)
    met = np.clip(0.14 + chip * 0.76, 0.05, 0.92)
    rough = np.clip(0.46 + grain * 0.22 - chip * 0.20, 0.20, 0.80)
    ao = np.clip(0.80 + grain * 0.20, 0.60, 1.0)
    emit("WpnOlivePaint", alb, np.clip(grain * 0.55 + (1.0 - chip) * 0.45, 0, 1), (met, ao, rough), 3.6)


def make_wood():
    u, v = grid()
    warp = fbm(((8, 6, 0.6), (24, 16, 0.4)), 773)
    rings = 0.5 + 0.5 * np.sin((v * 18.0 + warp * 3.2) * np.pi)
    fib = fbm(((16, 128, 0.55), (48, 256, 0.45)), 787)
    alb = mix(col(0.28, 0.125, 0.055), col(0.54, 0.27, 0.12), (rings * 0.62 + fib * 0.38)[..., None])
    met = np.zeros_like(u)
    rough = np.clip(0.36 + fib * 0.24 + (1.0 - rings) * 0.10, 0.24, 0.72)
    ao = np.clip(0.76 + rings * 0.24, 0.55, 1.0)
    emit("WpnWood", alb, np.clip(rings * 0.45 + fib * 0.55, 0, 1), (met, ao, rough), 3.8)


def make_brass():
    u, _ = grid()
    lathe = fbm(((128, 12, 0.6), (320, 28, 0.4)), 809)
    patina = fbm(((12, 12, 0.55), (36, 36, 0.45)), 811)
    alb = mix(col(0.56, 0.41, 0.17), col(0.84, 0.68, 0.32), (lathe * 0.55 + patina * 0.45)[..., None])
    met = np.clip(0.86 + lathe * 0.10 - (1.0 - patina) * 0.12, 0.70, 0.98)
    rough = np.clip(0.22 + (1.0 - patina) * 0.26 + lathe * 0.10, 0.14, 0.58)
    ao = np.clip(0.82 + lathe * 0.18, 0.65, 1.0)
    emit("WpnBrass", alb, lathe, (met, ao, rough), 3.0)


def make_safety_orange():
    u, _ = grid()
    grip = fbm(((80, 80, 0.5), (220, 220, 0.5)), 821)
    wear = fbm(((14, 14, 0.6), (42, 42, 0.4)), 823)
    alb = mix(col(0.78, 0.20, 0.04), col(0.95, 0.34, 0.06), wear[..., None])
    met = np.full_like(u, 0.06)
    rough = np.clip(0.36 + grip * 0.24 + (1.0 - wear) * 0.12, 0.24, 0.74)
    ao = np.clip(0.82 + grip * 0.18, 0.60, 1.0)
    emit("WpnSafetyOrange", alb, grip, (met, ao, rough), 3.6)


def make_hazard_red():
    u, v = grid()
    mottle = fbm(((12, 12, 0.55), (36, 36, 0.45)), 827)
    chip = np.clip((ridged(((28, 28, 0.5), (72, 72, 0.5)), 829) - 0.79) * 4.5, 0.0, 1.0)
    stripe = np.exp(-((v - 0.50) / 0.055) ** 2)
    alb = mix(col(0.52, 0.08, 0.06), col(0.72, 0.14, 0.09), mottle[..., None])
    alb = mix(alb, col(0.92, 0.74, 0.12), stripe[..., None] * 0.90)
    alb = mix(alb, col(0.55, 0.57, 0.60), chip[..., None] * 0.72)
    met = np.clip(0.24 + chip * 0.68, 0.12, 0.94)
    rough = np.clip(0.32 + mottle * 0.24 - chip * 0.14, 0.16, 0.72)
    ao = np.clip(0.82 + mottle * 0.18, 0.60, 1.0)
    emit("WpnHazardRed", alb, np.clip(mottle * 0.6 + (1.0 - chip) * 0.4, 0, 1), (met, ao, rough), 3.5)


def make_smoke_body():
    u, v = grid()
    grain = fbm(((16, 16, 0.5), (64, 64, 0.35), (160, 160, 0.15)), 839)
    band = np.exp(-((v - 0.66) / 0.045) ** 2)
    alb = mix(col(0.32, 0.36, 0.32), col(0.44, 0.48, 0.43), grain[..., None])
    alb = mix(alb, col(0.92, 0.76, 0.14), band[..., None] * 0.92)
    met = np.full_like(u, 0.28)
    rough = np.clip(0.42 + grain * 0.22, 0.28, 0.72)
    ao = np.clip(0.82 + grain * 0.18, 0.65, 1.0)
    emit("WpnSmokeBody", alb, grain, (met, ao, rough), 3.2)


def make_optic_lens():
    u, v = grid()
    rad = np.sqrt((u - 0.5) ** 2 + (v - 0.5) ** 2) * 2.0
    alb = mix(col(0.05, 0.26, 0.22), col(0.18, 0.08, 0.30), np.clip(rad, 0.0, 1.0)[..., None])
    met = np.full_like(u, 0.22)
    rough = np.full_like(u, 0.08)
    ao = np.ones_like(u)
    emit("WpnOpticLens", alb, np.full_like(u, 0.5), (met, ao, rough), 0.5)


def main():
    for fn in (make_gunmetal, make_polymer, make_olive_paint, make_wood,
               make_brass, make_safety_orange, make_hazard_red, make_smoke_body, make_optic_lens):
        fn()


if __name__ == "__main__":
    main()
