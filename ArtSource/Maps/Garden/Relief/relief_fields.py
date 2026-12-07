"""Garden relief grid: 768 m, 16 x 16 landscape components of 2 x 2 sections, 127 quads each."""
from relief_grid import Grid

GRID = Grid(768.0, 4065)
HALF, N, STEP = GRID.half, GRID.n, GRID.step
