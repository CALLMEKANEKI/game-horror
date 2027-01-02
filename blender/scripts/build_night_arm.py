"""
night_arm: the left forearm and hand of Beatrice as she sees them in the nightmare (scripts/ch1_b/nightmare.gd). Only in the dream: no other
model of her has scars. The elbow is the origin, the hand points to +Y, the inner side of the arm looks up.

Five sheets, assets/textures/night_arm/night_arm_<0..4>.png: 0 = old and new cuts, then one stitched letter more each time.

Run: "C:\\Program Files\\Blender Foundation\\Blender 5.1\\blender.exe" -b --python-exit-code 1 -P blender\\scripts\\build_night_arm.py
"""
import math
import os
import sys

import bmesh
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
ARM = 0.26                                      # metres of arm on the sheet, along u
ROWS = 96                                       # rows of the sheet that go once around the arm; the hand is painted below them
SIDES = 14
# y, half width, half thickness
ARM_RINGS = ((-0.36, 0.056, 0.053), (0.00, 0.046, 0.042), (0.05, 0.047, 0.042), (0.11, 0.043, 0.037), (0.17, 0.036, 0.030), (0.22, 0.030, 0.023), (0.26, 0.029, 0.020))
PALM_RINGS = ((0.26, 0.029, 0.020), (0.285, 0.035, 0.019), (0.32, 0.042, 0.017), (0.352, 0.041, 0.014))
# x and y of the knuckle, length, thickness, x and z drift of the tip: half closed
FINGERS = ((-0.031, 0.348, 0.062, 0.0085, -0.008, 0.030), (-0.011, 0.354, 0.072, 0.0092, -0.003, 0.034), (0.010, 0.353, 0.068, 0.0090, 0.003, 0.036), (0.030, 0.345, 0.052, 0.0078, 0.008, 0.032))
THUMB = (-0.036, 0.288, 0.066, 0.0108, -0.030, 0.022)
LETTERS = {
    "D": (((0, 0), (0, 1)), ((0, 1), (0.6, 0.85)), ((0.6, 0.85), (0.8, 0.5)), ((0.8, 0.5), (0.6, 0.15)), ((0.6, 0.15), (0, 0))),
    "E": (((0, 0), (0, 1)), ((0, 1), (0.8, 1)), ((0, 0.5), (0.65, 0.5)), ((0, 0), (0.8, 0))),
    "A": (((0, 0), (0.4, 1)), ((0.4, 1), (0.8, 0)), ((0.15, 0.38), (0.65, 0.38))),
}
WORD = "DEAD"


def line(img, a, b, width, color, alpha=1.0):
    yy, xx = np.mgrid[0:128, 0:128] + 0.5
    ax, ay, bx, by = *a, *b
    t = np.clip(((xx - ax) * (bx - ax) + (yy - ay) * (by - ay)) / max((bx - ax) ** 2 + (by - ay) ** 2, 1e-6), 0, 1)
    d = np.hypot(xx - ax - t * (bx - ax), yy - ay - t * (by - ay))
    k = (alpha * np.clip(width / 2 + 0.5 - d, 0, 1))[:, :, None]
    img[:] = img * (1 - k) + np.array(color) * k


def sheet(letters):
    r = np.random.default_rng(97)
    img = C.tex_flat((0.74, 0.56, 0.48), 971, 0.02)
    yy, xx = np.mgrid[0:128, 0:128]
    img[ROWS:] *= 1.02
    for k in range(3):                                                                          # veins at the wrist
        line(img, (78, 40 + 6 * k), (127, 43 + 5 * k), 1.0, (0.50, 0.46, 0.50), 0.30)
    mid = ROWS / 2
    for i in range(26):                                                                         # across the arm: old and pale, then new and red
        x, y, half = r.uniform(3, 124), mid + r.uniform(-20, 20), r.uniform(5, 14)
        lean = r.uniform(-3, 3)
        if i < 13:
            line(img, (x - lean, y - half), (x + lean, y + half), 1.6, (0.84, 0.69, 0.63), 0.75)
        else:
            line(img, (x - lean, y - half), (x + lean, y + half), 2.6, (0.55, 0.22, 0.19), 0.55)
            line(img, (x - lean, y - half), (x + lean, y + half), 1.0, (0.30, 0.02, 0.03), 0.95)
            if i % 2:                                                                           # blood runs down the side
                line(img, (x + lean, y + half), (x + lean + r.uniform(-2, 2), ROWS - 1), 2.0, (0.36, 0.02, 0.03), 0.9)
    for i in range(letters):
        left, top, wide, high = 14 + i * 26, mid - 13, 19, 25
        strokes = [((left + p[0] * wide, top + (1 - p[1]) * high), (left + q[0] * wide, top + (1 - q[1]) * high)) for p, q in LETTERS[WORD[i]]]
        for a, b in strokes:
            line(img, a, b, 6.0, (0.60, 0.24, 0.20), 0.65)                                      # swollen skin
        for a, b in strokes:
            line(img, a, b, 1.5, (0.07, 0.05, 0.06), 0.95)                                      # the thread, and the stitches across it
            long = math.hypot(b[0] - a[0], b[1] - a[1])
            n = max(2, int(long / 4))
            sx, sy = -(b[1] - a[1]) / long * 2.2, (b[0] - a[0]) / long * 2.2
            for k in range(n):
                t = (k + 0.5) / n
                x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
                line(img, (x - sx, y - sy), (x + sx, y + sy), 1.0, (0.09, 0.05, 0.06), 0.95)
        line(img, (left + 6, top + high), (left + 5, ROWS - 1), 2.2, (0.34, 0.02, 0.03), 0.9)
    return np.clip(img, 0, 1)


def build():
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    bm.faces.layers.int.new("keep_uv")
    keep = bm.faces.layers.int.get("keep_uv")

    def loft(rings, uvs, cap):
        for (a, ua), (b, ub) in zip(zip(rings, uvs), zip(rings[1:], uvs[1:])):
            n = len(a)
            for i in range(n):
                j = (i + 1) % n
                f = bm.faces.new((a[i], a[j], b[j], b[i]))
                f[keep] = 1
                for lp, (u, v) in zip(f.loops, (ua[i], ua[i + 1], ub[i + 1], ub[i])):
                    lp[uv].uv = (u, 1 - v)
        if cap:
            f = bm.faces.new(rings[-1])
            f[keep] = 1
            for lp in f.loops:
                lp[uv].uv = (0.5, 1 - 110 / 128)

    def ring(y, w, t, n, x=0.0, z=0.0):                                                         # begins at the back of the arm: the seam is out of sight
        return [bm.verts.new((x + w * math.sin(2 * math.pi * k / n + math.pi), y, z + t * math.cos(2 * math.pi * k / n + math.pi))) for k in range(n)]

    loft([ring(y, w, t, SIDES) for y, w, t in ARM_RINGS], [[(max(y, 0.0) / ARM * 0.998, k / SIDES * ROWS / 128) for k in range(SIDES + 1)] for y, _, _ in ARM_RINGS], False)

    def skin(rows, n):                                                                          # plain skin below the arm
        return [[(0.05 + 0.9 * i / (rows - 1), (ROWS + 3 + 26 * abs(1 - 2 * k / n)) / 128) for k in range(n + 1)] for i in range(rows)]

    loft([ring(y, w, t, SIDES) for y, w, t in PALM_RINGS], skin(len(PALM_RINGS), SIDES), True)
    for x, y, long, r, dx, dz in FINGERS + (THUMB,):
        joints = ((0.0, 1.0, 0.0), (0.45, 1.0, 0.25), (0.80, 0.9, 0.70), (1.0, 0.55, 1.0))
        loft([ring(y + long * t, r * k, r * k, 6, x + dx * t, dz * up) for t, k, up in joints], skin(len(joints), 6), True)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


if __name__ == "__main__":
    C.init(ROOT, "night_arm")
    C.make_textures({"night_arm_%d" % i: sheet(i) for i in range(5)})
    arm = C.add_bmesh("Arm", build(), (0, 0, 0), "night_arm_0", smooth=70)
    C.shade(arm, 0.0, False)
    C.stats()
    C.export_glb()
    C.save_blend()
