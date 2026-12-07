"""Off-road heightfield and 3-layer soil/moss splat math across the full 72m x 72m Garden map (metres)."""
import math


def smoothstep(edge0, edge1, x):
    t = max(0.0, min(1.0, (x - edge0) / max(edge1 - edge0, 1e-6)))
    return t * t * (3.0 - 2.0 * t)


def value_noise(x, y):
    ix, iy = math.floor(x), math.floor(y)
    fx, fy = x - ix, y - iy
    ux, uy = fx * fx * (3.0 - 2.0 * fx), fy * fy * (3.0 - 2.0 * fy)
    def h(a, b):
        return (math.sin(a * 127.1 + b * 311.7) * 43758.5453) % 1.0
    a, b = h(ix, iy), h(ix + 1, iy)
    c, d = h(ix, iy + 1), h(ix + 1, iy + 1)
    return (a + (b - a) * ux) + ((c + (d - c) * ux) - (a + (b - a) * ux)) * uy


def fbm(x, y):
    return (value_noise(x * 0.11, y * 0.11) * 0.50
            + value_noise(x * 0.28 + 7.1, y * 0.28 - 3.3) * 0.30
            + value_noise(x * 0.68 - 2.4, y * 0.68 + 5.7) * 0.20 - 0.5)


def seg_dist(x, y, x_range, y_fn):
    cx = max(x_range[0], min(x_range[1], x))
    return math.hypot(x - cx, y - y_fn(cx))


def path_distance(x, y):
    """Smooth C0/C1 distance (m) to the off-road trail network: central Y-fork joined to a winding outer loop."""
    d_trunk = seg_dist(x, y, (-23.5, 1.0), lambda cx: 0.25 * math.sin(cx * 0.14))
    d_left = seg_dist(x, y, (-3.0, 23.5), lambda cx: -4.8 * smoothstep(-3.0, 6.0, cx) - 2.4 * math.sin(max(0.0, cx - 3.0) * 0.12))
    d_right = seg_dist(x, y, (-3.0, 23.5), lambda cx: 4.8 * smoothstep(-3.0, 7.0, cx) + 3.2 * smoothstep(7.0, 22.0, cx))
    r_loop = math.hypot(x / 23.5, y / 22.0)
    wobble = 0.08 * math.sin(math.atan2(y, x) * 3.0 + 0.6)
    d_loop = abs(r_loop - (1.0 + wobble)) * 22.5
    cy = max(-22.0, min(22.0, y))
    d_cross = math.hypot(x - (16.5 - 2.5 * math.sin(cy * 0.16)), y - cy)
    return min(d_trunk, d_left, d_right, d_loop, d_cross)


def macro_relief(x, y):
    """Large drivable off-road climbs, crests, bowls, and valleys across the 72m x 72m arena."""
    hill_ne = 4.2 * math.exp(-(((x - 17.0) / 13.0) ** 2 + ((y - 16.0) / 12.0) ** 2))
    hill_nw = 3.6 * math.exp(-(((x - 19.0) / 14.0) ** 2 + ((y + 18.0) / 12.5) ** 2))
    hill_sw = 3.8 * math.exp(-(((x + 19.0) / 13.0) ** 2 + ((y + 17.0) / 13.0) ** 2))
    hill_se = 3.2 * math.exp(-(((x + 17.0) / 13.5) ** 2 + ((y - 18.0) / 12.0) ** 2))
    dip_e = -2.1 * math.exp(-(((x - 2.0) / 10.5) ** 2 + ((y - 19.5) / 9.5) ** 2))
    dip_w = -1.9 * math.exp(-(((x + 4.0) / 11.0) ** 2 + ((y + 18.5) / 10.0) ** 2))
    dip_n = -1.6 * math.exp(-(((x - 24.0) / 10.0) ** 2 + ((y + 1.0) / 10.0) ** 2))
    mound = 1.05 * math.exp(-(((x - 4.0) / 3.6) ** 2 + ((y - 0.3) / 3.0) ** 2) * 1.4)
    return hill_ne + hill_nw + hill_sw + hill_se + dip_e + dip_w + dip_n + mound


def offroad_bumps(x, y, d_path):
    """Uneven cross-axle moguls, ruts, and whoops sized to flex the buggy's 2.3 m wheelbase smoothly."""
    spawn_clear = smoothstep(2.5, 8.5, math.hypot(x + 9.5, y + 0.3))
    whoops = 0.32 * math.sin(x * 0.58 + math.sin(y * 0.32) * 1.4) * math.cos(y * 0.48 - x * 0.18)
    ruts = 0.17 * math.sin(x * 0.88 - y * 0.74) * math.sin(y * 0.42 + 1.2)
    off_trail = 0.55 + 0.55 * smoothstep(1.4, 4.2, d_path)
    return spawn_clear * (whoops * off_trail + ruts * 0.85 + fbm(x, y) * (0.50 + 0.55 * smoothstep(1.5, 4.5, d_path)))


def rim_berm(x, y):
    """Gentle natural earthen berm around the outer perimeter so the buggy banks back in."""
    edge = max(abs(x), abs(y))
    return 4.6 * (smoothstep(29.0, 36.0, edge) ** 1.6)


def sample_terrain(x, y):
    """Returns (z_m, w_path, w_bank, w_moss) at world (x, y) metres."""
    d = path_distance(x, y)
    bank_rise = 0.72 * smoothstep(1.9, 5.2, d)
    z = macro_relief(x, y) + bank_rise + offroad_bumps(x, y, d) + rim_berm(x, y)
    w_path = 1.0 - smoothstep(1.5, 3.1, d)
    moss_noise = smoothstep(0.02, 0.34, fbm(x * 0.7 + 14.0, y * 0.7 - 9.0) + 0.16)
    island = 0.88 * math.exp(-(((x - 4.0) / 3.8) ** 2 + ((y - 0.3) / 3.2) ** 2) * 1.2)
    w_moss = max(island, 0.78 * moss_noise) * (1.0 - w_path * 0.88)
    w_bank = max(0.05, 1.0 - w_path - w_moss)
    tot = w_path + w_bank + w_moss
    return z, w_path / tot, w_bank / tot, w_moss / tot


def terrain_slope_deg(x, y):
    """Approximate terrain slope angle (degrees) and (pitch, roll) tilt at (x, y) metres."""
    eps = 0.45
    zx = (sample_terrain(x + eps, y)[0] - sample_terrain(x - eps, y)[0]) / (2.0 * eps)
    zy = (sample_terrain(x, y + eps)[0] - sample_terrain(x, y - eps)[0]) / (2.0 * eps)
    slope = math.degrees(math.atan(math.hypot(zx, zy)))
    return slope, math.degrees(math.atan(zx)), -math.degrees(math.atan(zy))
