"""Generate every Garden plant texture set into the folder given as the first argument.

Usage: python make_textures.py <output folder>
"""
import sys
import numpy as np
import tex_carrot
import tex_melon
import tex_onion
import tex_poppy
from tex_kit import save


def main():
    folder = sys.argv[1]
    out = lambda name, albedo, normal, packed: save(folder, name, albedo, normal, packed)
    tex_carrot.build(np.random.default_rng(31), out)
    tex_poppy.build(np.random.default_rng(32), out)
    tex_melon.build(np.random.default_rng(33), out, folder)
    tex_onion.build(np.random.default_rng(34), out)


if __name__ == "__main__":
    main()
