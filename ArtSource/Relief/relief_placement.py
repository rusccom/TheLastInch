"""Placement lines of <prefix>Layout.txt: kind, Unreal centimetres (X north, Y east, Z up),
rotation quaternion and mesh-axis scale. Relief generators work in metres with x east, z north."""
import math


def product(a, b):
    """Hamilton product of (x, y, z, w) quaternions."""
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return (aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
            aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz)


def quaternion(euler):
    """Pitch, yaw, roll (degrees about east, up, north; roll first, yaw last) as an Unreal
    quaternion. East, up, north map to Unreal Y, Z, X: a cyclic swap, so components permute."""
    half = [math.radians(a) / 2 for a in euler]
    turns = [tuple(math.sin(t) if i == k else 0.0 for i in range(3)) + (math.cos(t),)
             for k, t in enumerate(half)]
    x, y, z, w = product(product(turns[1], turns[0]), turns[2])
    return z, x, y, w


def line(kind, pos, euler, size):
    """pos: (east, up, north) metres; size: mesh scale along east, up, north."""
    east, up, north = pos
    nums = [north * 100, east * 100, up * 100, *quaternion(euler), size[2], size[0], size[1]]
    return kind + " " + " ".join(f"{v:.5f}" for v in nums)
