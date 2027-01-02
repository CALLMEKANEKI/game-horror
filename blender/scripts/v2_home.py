"""Group 1 of the new props: home furniture. Loaded by props_v2.py; use V.chair(...), never this file directly."""
import math
import random

import numpy as np
from mathutils import Matrix, Vector

import common as C
import props as P
import shapes as S
from props import F, light
from props_v2 import (EDGE, FACE, LOW, N, PI, TINT, UP, Quads, _bar, _bar_handle, _bend, _block, _board, _body, _cloth, _darken, _fill_books, _frame,
                      _front, _leg, _mix, _mul, _noise, _pad, _picture_uv, _planar, _px, _seam, _top, _tube, _turned, _wrap, sheet, sofa, tint)

ITEMS = ("armchair", "chair", "stool", "bench", "booth", "wardrobe", "shoe_rack", "wall_shelf", "table_lamp", "hang_lamp", "curtain", "window", "mirror", "rug", "pillow", "oval_mirror", "coat_hooks", "dome_light", "round_rug", "fireplace", "carton")
TALL_ZONE = (0, 64, 64, 128)


# ------------------------------------------------------------------ drawings
def _t_rug(base, wood=False):
    """The whole rug: fringe at both ends, a light border, three medallions, a path worn across the middle."""
    img = _cloth(base, 1001, 0.14)
    r = np.random.default_rng(1002)
    xx, yy = C.grid()
    d = np.minimum(np.minimum(xx, 127 - xx), np.minimum(yy, 127 - yy))
    light_, dark = base * 0.55 + 0.30, base * 0.45
    img = _mix(img, light_, np.where((d > 9) & (d < 17), 0.85, 0))
    img = _mix(img, dark, np.where(((d > 7) & (d < 9)) | ((d > 17) & (d < 19)), 0.8, 0))
    img = _mix(img, dark, np.where((d > 9) & (d < 17) & (((xx + yy) // 5) % 3 == 0), 0.7, 0))
    for cx in (32, 64, 96):
        k = np.abs(xx - cx) / 15 + np.abs(yy - 64) / 30
        img = _mix(img, light_, np.where((k < 1.0) & (k > 0.74), 0.85, 0))
        img = _mix(img, dark, np.where(k < 0.42, 0.75, 0))
        img = _mix(img, (0.20, 0.23, 0.27), np.where((k > 0.42) & (k < 0.74), 0.55, 0))
    path = np.exp(-((yy - 74 - 6 * np.sin(xx / 20)) / 17) ** 2)
    img = _mix(img, base * 0.55 + 0.22, path * (0.42 + 0.25 * _noise(r, 16, 4)) * (d > 4))
    return _mix(img, (0.60, 0.55, 0.44), np.where((np.minimum(xx, 127 - xx) < 4) & (yy % 4 < 3), 0.9, 0))


def _t_channel(base, wood=False):
    """Vinyl back with sewn channels: a shine on every ridge, tape over a tear, grey where shoulders rub."""
    r = np.random.default_rng(1003)
    xx, yy = C.grid()
    u = (xx % 21.34) / 21.34
    k = 0.58 + 0.62 * np.sin(PI * u) ** 0.7 + 0.35 * np.exp(-((u - 0.38) / 0.10) ** 2)
    img = _mul(np.ones((N, N, 3)) * C.col(base), k * (1 + 0.10 * _noise(r, 16, 8)))
    img = _mix(img, base * 0.7 + 0.20, 0.40 * np.exp(-((yy - 30) / 16) ** 2) * np.clip(_noise(r, 32, 8) + 0.5, 0, 1))
    img = _mix(img, base * 0.25, np.clip((yy - 100) / 28, 0, 1) * 0.6)
    tape = (np.abs(xx - 88 + (yy - 62) * 0.15) < 5) & (np.abs(yy - 62) < 17)
    img[tape] = np.array((0.34, 0.33, 0.31)) * (1 + 0.08 * ((yy // 3) % 2))[:, :, None][tape]
    return img


def _t_curtain(base, wood=False):
    """Seen once over the whole curtain: bleached streaks, dirty damp hem."""
    img = _cloth(base, 1004, 0.10)
    r = np.random.default_rng(1005)
    xx, yy = C.grid()
    streak = np.clip(np.repeat(r.normal(0, 1, N // 4), 4)[None, :], -1.5, 1.5)
    img = _mul(img, 1 + 0.09 * streak * np.ones((N, 1)))
    hem = np.clip((yy - 100 + 9 * _noise(r, 32, 16)) / 26, 0, 1)
    img = _mix(img, base * 0.35 + np.array((0.05, 0.035, 0.015)), hem * 0.75)
    return _mul(img, np.where(np.abs(yy - 119) < 1.5, 0.7, np.where(yy < 5, 0.75, 1.0)))


def _t_mirror():
    """Dim reflection of a room: light from one side, floor darker. Silver gone black along the lower edge."""
    r = np.random.default_rng(1006)
    xx, yy = C.grid()
    img = np.ones((N, N, 3)) * C.col((0.56, 0.64, 0.68))
    img = _mul(img, 1.10 - 0.45 * (yy / N) ** 2 + 0.10 * np.sin((xx + yy * 0.5) / 26))
    img = _mul(img, 1 + 0.28 * np.exp(-(((xx - yy * 0.45) - 30) / 9.0) ** 2) + 0.16 * np.exp(-(((xx - yy * 0.45) - 50) / 4.0) ** 2))
    d = np.minimum(np.minimum(xx, 127 - xx) * 1.0, np.minimum(yy * 1.6, (127 - yy) * 0.7))
    return _mix(img, (0.13, 0.12, 0.11), np.clip(0.6 - d / 6 + 0.45 * _noise(r, 16, 8, 4), 0, 0.85))


TINT.update({"rug": _t_rug, "channel": _t_channel, "curtain": _t_curtain})
P.LIB["v2_mirror"] = _t_mirror


# ------------------------------------------------------------------ seats
def armchair(x, y, yaw=0.0, mat="fabric_blue"):
    sofa(x, y, yaw, 0.95, mat)


def chair(x, y, yaw=0.0, mat="wood_dark", seat="fabric_red", back_h=0.5):
    """Kitchen chair. One back leg is a little short, the lower rail has been glued back crooked."""
    f = F((x, y, 0), yaw, "chair")
    wood = sheet(mat)
    top = 0.47 + back_h
    f.add("frame", S.move(_board(0.40, 0.39, 0.050, 0.2), (0, 0, 0.415)), (0, 0, 0), wood, smooth=0)
    o = f.add("seat", _pad(0.425, 0.415, 0.055, crown=0.016, dent=0.020, at=(0.1, -0.1), soft=0.018, bulge=0.004, seed=3), (0, -0.005, 0.466), tint("seat", seat), rot=(0, 0.006, 0), smooth=50)
    _darken(o, lambda a, b, c: 1 - 0.30 * max(0, (b - 0.10) / 0.10))
    for sx in (-1, 1):
        e = 0.006 if sx > 0 else 0.0
        f.add("post%d" % sx, _tube([(sx * 0.188, 0.250 + e, 0), (sx * 0.174, 0.182, 0.45), (sx * 0.182, 0.272, top)], 0.025, 4, 0.020), (0, 0, 0), wood, smooth=0)
        f.add("fl%d" % sx, _leg((sx * 0.186, -0.184, 0), (sx * 0.168, -0.160, 0.40), 0.026, 0.040, 0.3 * sx), (0, 0, 0), wood, smooth=0)
        f.add("st%d" % sx, S.move(_board(0.37, 0.018, 0.026, 0.4 * sx), (sx * 0.178, 0.02, 0.17 + 0.006 * sx), (0, 0, PI / 2)), (0, 0, 0), wood, smooth=0)

    def rail(z0, z1, y0, off, roll):
        bm = _bar([(-0.009, z0), (0.009, z0), (0.009, z1), (-0.009, z1)], [EDGE, FACE, EDGE, FACE], [-0.180, -0.06, 0.06, 0.180], None, off)
        bm.transform(Matrix.Rotation(-0.22, 4, "X"))
        bm = _bend(bm, lambda a, b, c: (0, 0.030 * (1 - (a / 0.18) ** 2), 0))
        bm.transform(Matrix.Rotation(roll, 4, "Y"))
        return S.move(bm, (0, y0, 0))

    f.add("r1", S.move(rail(-0.065, 0.065, 0.262, 0.1, 0.0), (0, 0, top - 0.046)), (0, 0, 0), wood, smooth=0)
    f.add("r2", S.move(rail(-0.032, 0.032, 0.212, 0.6, 0.035), (0, 0, 0.46 + back_h * 0.42)), (0, 0, 0), wood, smooth=0)
    f.hit("c", (0.40, 0.40, 0.46), (0, 0, 0.23))


def stool(x, y, mat="plastic_blue", h=0.42, r=0.17):
    f = F((x, y, 0), 0, "stool")
    if mat.startswith("plastic") and h < 0.5:            # moulded stool: one shell on four angled legs
        q = Quads()
        a, b, t = r * 0.88, r * 1.02, h + 0.018

        def ring(s, z):
            return [(-s, -s, z), (s, -s, z), (s, s, z), (-s, s, z)]
        rim, lip, foot = ring(a - 0.012, t), ring(a, t - 0.014), ring(b, 0)
        q.add(rim, [_px(2 + 56 * (p[0] / a + 1), 32 - 28 * p[1] / a) for p in rim], (0, 0, 1))
        for i, out in enumerate(((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0))):
            k = (i + 1) % 4
            q.rect([lip[i], lip[k], rim[k], rim[i]], (i * 20, 64, i * 20 + 40, 79), (*out[:2], 0.5))
            A, B, D, E = (Vector(p) for p in (foot[i], foot[k], lip[k], lip[i]))
            # an arch: legs 5 cm wide at the foot, 7 cm under the seat
            lo0, lo1 = A.lerp(B, 0.15), A.lerp(B, 0.85)
            up0, up1 = A.lerp(E, 0.66).lerp(B.lerp(D, 0.66), 0.23), A.lerp(E, 0.66).lerp(B.lerp(D, 0.66), 0.77)
            mid = A.lerp(E, 0.78).lerp(B.lerp(D, 0.78), 0.5)
            for face in ((A, lo0, up0, E), (lo1, B, D, up1), (E, up0, mid, up1, D)):
                uv = [_px((i * 31 + (p - A).dot((B - A).normalized()) * N) % 97, 111 - p.z / t * 46) for p in face]
                q.add(face, uv, out)
                q.add([p - Vector(out) * 0.006 for p in face], uv, [-c for c in out])
        f.add("s", q.done(), (0, 0, 0), sheet(mat), rot=(0, 0.004, 0), smooth=0)
    else:
        seat = sheet(mat)
        f.add("seat", _wrap(S.lathe([(r * 0.92, h - 0.030), (r, h - 0.018), (r, h + 0.010), (r * 0.88, h + 0.022)], 10), (0, 0, 128, 70)), (0, 0, 0), seat, rot=(0, 0.008, 0), smooth=0)
        for i in range(4):
            a = i * PI / 2 + PI / 4
            c, s = math.cos(a), math.sin(a)
            e = 1.10 if i == 1 else 1.05
            f.add("leg%d" % i, _tube([(c * r * 0.66, s * r * 0.66, h - 0.02), (c * r * e, s * r * e, 0)], 0.019, 4, 0.016, FACE if i % 2 else LOW), (0, 0, 0), sheet("metal_dark"), smooth=0)
        k = r * (0.66 + 0.39 * 0.66)
        pts = [(math.cos(i * PI / 2 + PI / 4) * k, math.sin(i * PI / 2 + PI / 4) * k, h * 0.34) for i in range(5)]
        for i in range(4):
            f.add("rg%d" % i, _tube([pts[i], pts[i + 1]], 0.011, 4, rows=EDGE), (0, 0, 0), sheet("metal_dark"), smooth=0)
    f.hit("c", (r * 1.7, r * 1.7, h), (0, 0, h / 2))


def bench(x, y, yaw=0.0):
    """Park bench: grey boards on a steel frame, one board of the back has come off its bolt."""
    f = F((x, y, 0), yaw, "bench")
    wood, steel = sheet("wood_light"), P.M("v2_metal")
    for i in range(4):
        f.add("s%d" % i, S.move(_board(1.5 - 0.012 * (i == 2), 0.088, 0.032, 0.23 * i, 0.006, 0.010 if i == 0 else 0), (0.006 * (i == 2), -0.165 + i * 0.105, 0.445 - 0.010 * (i in (1, 2)))), (0, 0, 0), wood, smooth=0)
    for i, (yy, zz) in enumerate(((0.235, 0.60), (0.262, 0.71), (0.290, 0.82))):
        f.add("b%d" % i, _board(1.5, 0.088, 0.028, 0.31 * i + 0.5), (0, yy, zz), wood, rot=(PI / 2 - 0.24, 0.018 if i == 1 else 0, 0), smooth=0)
    for sx in (-1, 1):
        x0 = sx * 0.60
        for n, path in (("fr", [(x0, 0.30, 0), (x0, 0.222, 0.30), (x0, 0.252, 0.55), (x0, 0.325, 0.88)]), ("ff", [(x0, -0.25, 0), (x0, -0.18, 0.41), (x0, 0.222, 0.415)]),
                        ("ar", [(x0, -0.18, 0.40), (x0, -0.225, 0.645), (x0, 0.275, 0.655)])):
            f.add("%s%d" % (n, sx), _tube(path, 0.027, 4, rows=(66, 127) if n != "ar" else FACE), (0, 0, 0), steel, smooth=0)
    f.hit("c", (1.5, 0.5, 0.46), (0, 0, 0.23))


def booth(x, y, yaw=0.0, seat="vinyl_red"):
    """Two vinyl benches (at local +X and -X) facing a formica table with a steel rim. Seats are pressed in by the aisle."""
    f = F((x, y, 0), yaw, "booth")
    L, chrome = 1.3, sheet("chrome")
    for sx in (-1, 1):
        g = F(f.w((sx * 0.92, 0, 0)), yaw - 90 * sx, "bseat")
        g.add("bx", _body(L - 0.02, 0.50, 0.0, 0.32, 0.16), (0, 0.03, 0), sheet("metal_dark"), smooth=0)
        o = g.add("pad", _pad(L, 0.58, 0.17, crown=0.022, dent=0.040 if sx < 0 else 0.028, at=(0.45 * sx, -0.1), soft=0.035, seed=4 + sx), (0, -0.01, 0.390), tint("seat", seat), smooth=50)
        _darken(o, lambda a, b, c: 1 - 0.40 * max(0, (b - 0.12) / 0.17))
        bm = _bar([(0.300, 0.44), (0.165, 0.44), (0.140, 0.62), (0.185, 0.95), (0.235, 1.165), (0.285, 1.195), (0.325, 1.165)], [LOW] * 7, [-L / 2, 0, L / 2])
        uv, dist = bm.loops.layers.uv.active, {}
        for fc in bm.faces:                              # the drawing runs once over the back, from the seat to the roll on top
            if abs(fc.normal.x) < 0.5:
                for lp in fc.loops:
                    lp[uv].uv = _px(64 + lp.vert.co.x / L * 127, 126 - (lp.vert.co.z - 0.44) / 0.755 * 124)
        g.add("bk", bm, (0, 0, 0), tint("channel", seat), smooth=35)
        g.add("shell", S.move(_board(1.16, L + 0.03, 0.035, 0.3), (0, 0.343, 0.58), (0, -PI / 2, PI / 2)), (0, 0, 0), chrome, smooth=0)
        g.hit("c", (L, 0.62, 1.15), (0, 0.05, 0.575))
    rim, cap = S.split_faces(S.loft([S.ring(0, 0, zz, rx, ry, 12, 6.0) for zz, rx, ry in ((0.720, 0.47, 0.43), (0.726, 0.50, 0.46), (0.760, 0.50, 0.46))]), lambda q: q.normal.z > 0.9)
    f.add("rim", _wrap(rim, (0, 64, 128, 80)), (0, 0, 0), chrome, smooth=0)
    f.add("top", _picture_uv(cap, (2, 2, 126, 122), (0, 1)), (0, 0, 0), tint("tabletop", "plastic_white"), smooth=0)
    f.add("post", _wrap(S.lathe([(0.24, 0), (0.24, 0.014), (0.05, 0.06), (0.045, 0.66), (0.14, 0.72)], 8), (0, 0, 128, 64)), (0, 0, 0), chrome, smooth=0)
    f.hit("t", (0.95, 0.88, 0.75), (0, 0, 0.375))
    for i, m in enumerate(("plastic_red", "wall_yellow")):
        f.add("sq%d" % i, _wrap(S.lathe([(0.028, 0), (0.028, 0.115), (0.011, 0.145), (0.004, 0.187)], 6), (0, 0, 128, 64)), (0.10 + i * 0.075, 0.34 - 0.02 * i, 0.760), sheet(m), smooth=0, ao=False)
    f.add("nap", _block(0.10, 0.09, 0.13), (-0.06, 0.34, 0.760), chrome, rot=(0, 0, 0.12), smooth=0, ao=False)


# ------------------------------------------------------------------ storage
def wardrobe(x, y, yaw=0.0, w=1.6, h=2.2, mat="wood_dark"):
    """Two or three doors. The left one hangs a little low and stands a finger open."""
    f = F((x, y, 0), yaw, "ward")
    wood = sheet(mat)
    f.add("body", _body(w, 0.56, 0.085, h - 0.085, 0.10), (0, 0.01, 0), wood, smooth=0)
    f.add("plinth", S.move(_board(w + 0.02, 0.58, 0.075, 0.2, face=LOW), (0, 0, 0.10)), (0, 0, 0), wood, smooth=0)
    f.add("cor1", S.move(_board(w + 0.05, 0.62, 0.045, 0.4), (0, 0, h - 0.072)), (0, 0, 0), wood, smooth=0)
    f.add("cor2", S.move(_board(w + 0.11, 0.66, 0.050, 0.7, 0.004, 0.020), (0, 0, h - 0.025)), (0, 0, 0), wood, smooth=0)
    for sx in (-1, 1):
        for sy in (-1, 1):
            f.add("ft%d%d" % (sx, sy), _leg((sx * (w / 2 - 0.075), sy * 0.215, 0), (sx * (w / 2 - 0.07), sy * 0.21, 0.065), 0.050, 0.075), (0, 0, 0), wood, smooth=0)
    n = 2 if w < 2.0 else 3
    dw, dh = (w - 0.05) / n, h - 0.28
    for i in range(n):
        cx, hinge = -w / 2 + 0.025 + dw * (i + 0.5), -1 if i % 2 == 0 else 1
        at = Matrix.Translation((cx + hinge * (dw / 2 - 0.006), -0.272, 0.148 + dh / 2 - 0.006 * (i == 0))) @ Matrix.Rotation(-0.035 if i == 0 else 0, 4, "Z")
        bm = S.move(_front(dw - 0.012, dh, 0.026, TALL_ZONE, hinge > 0), (-hinge * (dw / 2 - 0.006), -0.013, 0))
        bm.transform(at)
        f.add("d%d" % i, bm, (0, 0, 0), tint("front", mat), smooth=0)
        _bar_handle(f, "h%d" % i, tuple(at @ Vector((-hinge * (dw - 0.065), -0.022, -0.05))), 0.20)
    f.hit("c", (w, 0.62, h), (0, 0, h / 2))


def shoe_rack(x, y, yaw=0.0, w=1.0, d=0.34, h=0.50, mat="wood_oak"):
    """Two boards bent by the weight, scuffed by soles."""
    f = F((x, y, 0), yaw, "srack")
    wood = sheet(mat)
    for i, zz in enumerate((0.12, 0.31) if h > 0.45 else (0.10,)):
        f.add("b%d" % i, S.move(_board(w - 0.05, d - 0.02, 0.025, 0.3 * i, 0.006 * (i + 1) * w, face=LOW if i == 0 else FACE), (0, 0, zz)), (0, 0, 0), wood, smooth=0)
    f.add("top", S.move(_board(w + 0.02, d + 0.01, 0.032, 0.6, 0.003, 0.010), (0, 0, h - 0.016)), (0, 0, 0), wood, smooth=0)
    for sx in (-1, 1):
        f.add("s%d" % sx, S.move(_board(h - 0.033, d, 0.028, 0.2 * sx), (sx * (w / 2 - 0.014), 0, (h - 0.033) / 2), UP), (0, 0, 0), wood, smooth=0)
    f.add("bar", S.move(_board(w - 0.06, 0.05, 0.016, 0.9), (0, d / 2 - 0.02, h - 0.075), (PI / 2, 0, 0)), (0, 0, 0), wood, smooth=0)
    f.hit("c", (w, d, h), (0, 0, h / 2))


def wall_shelf(x, y, z, yaw=0.0, w=1.6, d=0.24, mat="wood_oak", seed=1):
    """Hanging book shelf on two steel brackets. (x, y) lies on the wall face."""
    yc = -d / 2 - 0.002
    f = F(F((x, y, z), yaw, "at").w((0, yc, 0)), yaw, "wshelf")
    wood, steel = sheet(mat), P.M("v2_metal")
    f.add("b", _board(w, d, 0.035, 0.1, 0.008, 0.010), (0, 0, 0), wood, smooth=0, ao=False)
    for sx in (-1, 1):
        f.add("e%d" % sx, S.move(_board(0.20, d - 0.02, 0.026, 0.4 * sx), (sx * (w / 2 - 0.03), 0, 0.115), UP), (0, 0, 0), wood, smooth=0, ao=False)
        g = -yc
        f.add("br%d" % sx, _planar(S.prism([(g - 0.004, -0.018), (g - d * 0.75, -0.018), (g - d * 0.75, -0.040), (g - 0.030, -0.17), (g - 0.004, -0.17)], 0.03), (66, 90)), (sx * (w / 2 - 0.22), 0, 0), steel, smooth=0, ao=False)
    _fill_books(f, "bk", 0.014, -w / 2 + 0.05, w / 2 - 0.05, 0.31, d, random.Random(seed))


# ------------------------------------------------------------------ light, cloth, glass
def table_lamp(x, y, z, mat="ceramic"):
    f = F((x, y, z), 0, "tlamp")
    f.add("base", _wrap(S.lathe([(0.056, 0), (0.052, 0.018), (0.034, 0.032), (0.064, 0.095), (0.050, 0.145), (0.014, 0.18), (0.012, 0.24)], 8), (0, 0, 128, 64)), (0, 0, 0), sheet(mat), smooth=40)
    f.add("shade", _wrap(S.lathe([(0.118, 0.235), (0.127, 0.200), (0.078, 0.365), (0.020, 0.360)], 9), (0, 0, 128, 128), (0.20, 0.365)), (0, 0, 0), P.M("v2_shade"), rot=(0.02, 0.045, 0), smooth=0, ao=False)


def hang_lamp(x, y, z_top, drop=1.0, color=(1.0, 0.8, 0.5), energy=1.2, rng=6.0):
    """Enamel dome on a cord, not quite level."""
    f = F((x, y, 0), 0, "hang")
    z = z_top - drop
    f.add("rose", _wrap(S.lathe([(0.055, -0.03), (0.030, 0)], 7), (0, 0, 64, 64)), (0, 0, z_top), P.M("v2_metal"), smooth=0, ao=False)
    f.add("cord", S.tube([(0, 0, z_top), (0.004, 0, z + 0.14)], 0.012, 4), (0, 0, 0), P.M("black"), ao=False)
    dome = S.lathe([(0.050, -0.030), (0.222, -0.118), (0.250, -0.128), (0.205, 0.012), (0.105, 0.086), (0.042, 0.105), (0.034, 0.165), (0.012, 0.175)], 10)
    skin, inside = S.split_faces(dome, lambda q: q.calc_center_median().to_2d().length < 0.24 and q.normal.z < -0.1)
    f.add("shade", _wrap(skin, (0, 16, 128, 110)), (0, 0, z), P.M("v2_metal"), rot=(0.02, 0.03, 0), smooth=35, ao=False)
    f.add("in", _wrap(inside, (0, 40, 128, 100)), (0, 0, z), P.M("v2_shade"), rot=(0.02, 0.03, 0), smooth=0, ao=False)
    f.add("bulb", S.lathe([(0.022, -0.185), (0.056, -0.155), (0.050, -0.100), (0.022, -0.05)], 7), (0, 0, z), P.M("lamp_glow"), ao=False)
    if energy:
        light((x, y, z - 0.35), color, energy, rng)


def curtain(x, y, yaw=0.0, w=2.0, z0=0.1, z1=2.2, mat="fabric_green"):
    """Pleated cloth on a rail, spans w along local X. Two hooks are missing, so the top hangs down there."""
    f = F((x, y, 0), yaw, "curtain")
    n = max(3, int(w / 0.28))
    rnd = random.Random(7)
    phase = [rnd.uniform(-0.35, 0.35) for _ in range(n * 4 + 1)]
    gap = 0.72

    def fn(u, v):
        i = round(u * n * 4)
        amp = 0.052 * (0.55 + 0.45 * (1 - v)) * (1.25 if (i // 4) % 3 == 0 else 0.9)
        drop = 0.10 * max(0, 1 - abs(u - gap) * n * 0.8) * v ** 4
        return ((u - 0.5) * w + 0.03 * phase[i] * (1 - v), amp * (0, 1, 0, -1)[i % 4] + 0.02 * phase[i] * (1 - v), z0 + (z1 - z0) * v - drop + 0.012 * phase[i] * (1 - v))
    o = f.add("c", _picture_uv(S.sheet(fn, n * 4, 3, 0.012)), (0, 0, 0), tint("curtain", mat), smooth=0, ao=False)
    _darken(o, lambda a, b, c: 1 - 0.30 * max(0, b / 0.055) - 0.15 * max(0, 1 - (c - z0) / 0.5))
    f.add("r", _tube([(-w / 2 - 0.05, 0, z1 + 0.03), (w / 2 + 0.05, 0, z1 + 0.03)], 0.018, 5), (0, 0, 0), sheet("metal"), smooth=0, ao=False)


def window(x, y, z, yaw=0.0, w=1.6, h=1.2, glow="sky_glow", trim=None):
    f = F((x, y, z), yaw, "win")
    tr = sheet(trim) if trim else P.M("v2_trim")
    if glow is None:            # clear pane: nothing drawn, the view behind it shows, but nobody climbs through
        f.hit("glass", (w, 0.10, h), (0, 0, h / 2))
    else:
        f.add("glass", S.box((w, 0.02, h)), (0, 0, h / 2), P.M(glow), ao=False, smooth=0)
    for sx in (-1, 1):
        f.add("fr%d" % sx, S.move(_board(h + 0.10, 0.15, 0.08, 0.3 * sx), (sx * w / 2, 0, h / 2), UP), (0, 0, 0), tr, smooth=0, ao=False)
    f.add("top", S.move(_board(w + 0.20, 0.17, 0.09, 0.5, cham=0.018), (0, 0, h + 0.03)), (0, 0, 0), tr, smooth=0, ao=False)
    f.add("sill", S.move(_board(w + 0.26, 0.26, 0.045, 0.2, cham=0.014), (0, 0, -0.01)), (0, 0, 0), tr, smooth=0, ao=False)
    f.add("apron", S.move(_board(w + 0.10, 0.16, 0.07, 0.8, face=LOW), (0, 0, -0.065)), (0, 0, 0), tr, smooth=0, ao=False)
    n = 2 if w < 2.4 else 3
    for i in range(1, n):
        f.add("mv%d" % i, S.move(_board(h, 0.07, 0.045, 0.3 * i), (-w / 2 + w * i / n, 0, h / 2), UP), (0, 0, 0), tr, smooth=0, ao=False)
    f.add("mh", S.move(_board(w, 0.066, 0.045, 0.6), (0, 0, h * 0.55)), (0, 0, 0), tr, smooth=0, ao=False)


def mirror(x, y, z, yaw=0.0, w=0.6, h=0.8, frame="metal_dark", lean=0.0):
    """lean: a standing mirror, tipped back against the wall."""
    _frame(F((x, y, z), yaw, "mirror"), "glass", w, h, 0.032, -0.034, -0.026, -0.018, 0.020, sheet(frame), P.M("v2_mirror"), rot=(-lean, 0, 0), cover=lean > 0)


def rug(x, y, w, d, mat="fabric_red", yaw=0.0):
    """One drawing over the whole rug; the edge is a closed strip down to the floor."""
    f = F((x, y, 0), yaw, "rug")
    q = Quads()
    a, b, t = w / 2, d / 2, 0.0155
    flip = (0, 128, 128, 0) if d > w else None
    top = [(-a, -b, t), (a, -b, t), (a, b, t), (-a, b, t)]
    uvs = [_px(0.5, 127.5), _px(127.5, 127.5), _px(127.5, 0.5), _px(0.5, 0.5)]
    q.add(top, uvs[1:] + uvs[:1] if flip else uvs, (0, 0, 1))
    for i, out in enumerate(((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0))):
        k = (i + 1) % 4
        q.rect([(top[i][0], top[i][1], 0.0005), (top[k][0], top[k][1], 0.0005), top[k], top[i]], (8, 5, 120, 7), out)
    f.add("r", q.done(), (0, 0, 0), tint("rug", mat), smooth=0, ao=False)


# ------------------------------------------------------------------ bedroom and hall pieces
def pillow(x, y, z, yaw=0.0, mat="fabric_red", w=0.40, d=0.40, t=0.15, lean=1.05):
    """Loose cushion. (x, y, z) is its middle; lean: 0 lies flat, 1.57 stands upright, front = -Y."""
    F((x, y, z), yaw, "deco").add("c", _picture_uv(S.pillow(w, d, t), (4, 4, 124, 92), (0, 1)), (0, 0, 0), tint("seat", mat), rot=(lean, 0, 0.12), ao=False)


def oval_mirror(x, y, z, yaw=0.0, w=0.64, h=0.92, frame="wood_dark"):
    """Oval wall mirror in a turned wooden ring. (x, y) on the wall."""
    f = F((x, y, z), yaw, "mirror")
    n, q = 14, Quads()
    ring = [[(math.cos(2 * PI * i / n) * (w / 2 - k), yy, math.sin(2 * PI * i / n) * (h / 2 - k)) for i in range(n)] for k, yy in ((0, 0.0), (0, -0.026), (0.016, -0.038), (0.046, -0.022))]
    for a, b, r0, r1, side in ((ring[0], ring[1], 78, 70, 1), (ring[1], ring[2], 66, 72, 1), (ring[2], ring[3], 72, 79, -0.4)):
        for i in range(n):
            k = (i + 1) % n
            mid = Vector(a[i]) + Vector(a[k])
            q.add([a[i], a[k], b[k], b[i]], [_px(i * 18, r0), _px(i * 18 + 18, r0), _px(i * 18 + 18, r1), _px(i * 18, r1)], (mid.x * side, -0.3 if side > 0 else -1, mid.z * side))
    f.add("fr", q.done(), (0, 0, 0), sheet(frame), smooth=0, ao=False)
    q = Quads()
    q.add(ring[3], [_px(64 + 126 * p[0] / w, 64 - 126 * p[2] / h) for p in ring[3]], (0, -1, 0))
    f.add("gl", q.done(), (0, 0, 0), P.M("v2_mirror"), smooth=0, ao=False)


def coat_hooks(x, y, z, yaw=0.0, mat="wood_dark", bag="fabric_red"):
    """Board with three hooks, one bag on the middle one. (x, y) on the wall, front = -Y."""
    f = F((x, y, z), yaw, "hook")
    f.add("b", _board(0.38, 0.09, 0.03, 0.2), (0, -0.016, 0), sheet(mat), rot=(PI / 2, 0.01, 0), smooth=0, ao=False)
    for i, sx in enumerate((-0.12, 0.0, 0.12)):
        f.add("h%d" % i, _tube([(sx, -0.030, 0.015), (sx, -0.082, 0.005), (sx, -0.092, 0.042)], 0.010, 4), (0, 0, 0), sheet("metal"), smooth=0, ao=False)
    if bag:
        body = S.loft([S.ring(0, 0, zz, a, b, 8, 3.0) for zz, a, b in ((0, 0.115, 0.030), (0.03, 0.135, 0.046), (0.15, 0.120, 0.044), (0.24, 0.100, 0.022))])
        f.add("bag", _picture_uv(body, (4, 4, 124, 92)), (0, -0.085, -0.37), tint("seat", bag), rot=(0, 0.05, 0), smooth=40, ao=False)
        f.add("s", _tube([(-0.085, -0.085, -0.14), (-0.01, -0.088, 0.018), (0.01, -0.088, 0.018), (0.085, -0.085, -0.13)], 0.009, 4), (0, 0, 0), sheet("leather_brown"), smooth=0, ao=False)


def dome_light(x, y, z, r=0.215):
    """Glass bowl under the ceiling, dead flies in the bottom. No light of its own."""
    f = F((x, y, z), 0, "clamp")
    f.add("r", _wrap(S.lathe([(r * 0.96, -0.030), (r, -0.026), (r, 0)], 12), (0, 64, 128, 80)), (0, 0, 0), P.M("v2_brass"), smooth=0, ao=False)
    f.add("g", _wrap(S.lathe([(r * 0.30, -0.118), (r * 0.70, -0.096), (r * 0.94, -0.050), (r * 0.94, -0.026)], 12), (0, 10, 128, 118)), (0, 0, 0), P.M("v2_shade"), smooth=40, ao=False)


def _t_hearth():
    """Inside of a fireplace, seen once: sooty bricks, ash on the floor, three burnt logs."""
    r = np.random.default_rng(1041)
    xx, yy = C.grid()
    row = yy // 12
    joint = (yy % 12 < 2) | ((xx + (row % 2) * 12) % 24 < 2)
    img = _mul(np.ones((N, N, 3)) * C.col((0.24, 0.14, 0.11)), np.where(joint, 0.45, 1.0) * (1 + 0.15 * _noise(r, 16, 8)))
    img = _mul(img, 1 - 0.80 * np.exp(-(((xx - 64) / 34) ** 2 + ((yy - 60) / 52) ** 2)))
    img = _mix(img, (0.40, 0.38, 0.36), np.clip((yy - 112) / 8, 0, 1) * 0.8)
    for cx, cy, tilt in ((56, 104, 0.10), (76, 101, -0.14), (64, 92, 0.22)):
        d = np.abs(yy - cy - (xx - cx) * tilt)
        on = (d < 6) & (np.abs(xx - cx) < 32)
        img[on] = (np.array((0.13, 0.10, 0.085)) * (1.5 - d[:, :, None] / 7))[on]
    return img


P.LIB["v2_hearth"] = _t_hearth


def fireplace(x, y, yaw=0.0, w=1.4, d=0.42, h=1.20):
    """Cold fireplace: brick body, oak shelf, sooty hole. (x, y) on the wall, front = -Y."""
    f = F((x, y, 0), yaw, "hearth")
    hw, hz0, hz1 = w * 0.29, 0.10, 0.78
    brick = P.M("wall_brick")
    for sx in (-1, 1):
        f.add("s%d" % sx, S.move(S.box((w / 2 - hw, d, h - 0.06)), (sx * (w / 2 + hw) / 2, -d / 2, (h - 0.06) / 2)), (0, 0, 0), brick, smooth=0)
    f.add("lintel", S.move(S.box((hw * 2, d, h - 0.06 - hz1)), (0, -d / 2, (h - 0.06 + hz1) / 2)), (0, 0, 0), brick, smooth=0)
    f.add("sill", S.move(_board(w + 0.16, d + 0.24, hz0, 0.2, 0, 0.02, LOW), (0, -(d + 0.24) / 2, hz0 / 2)), (0, 0, 0), P.M("wall_concrete"), smooth=0)
    q, back = Quads(), -0.06
    q.add([(-hw, back, hz0), (hw, back, hz0), (hw, back, hz1), (-hw, back, hz1)], [_px(20, 127.5), _px(108, 127.5), _px(108, 0.5), _px(20, 0.5)], (0, -1, 0))
    for sx in (-1, 1):
        q.add([(sx * hw, -d, hz0), (sx * hw, back, hz0), (sx * hw, back, hz1), (sx * hw, -d, hz1)], [_px(0.5, 110), _px(20, 110), _px(20, 0.5), _px(0.5, 0.5)], (-sx, 0, 0))
    f.add("hole", q.done(), (0, 0, 0), P.M("v2_hearth"), smooth=0, ao=False)
    for i, (py, pz, a) in enumerate(((-0.22, 0.15, 0.10), (-0.13, 0.15, -0.12), (-0.18, 0.235, 0.24))):
        f.add("log%d" % i, _tube([(-0.24, py - a * 0.24, pz), (0.24, py + a * 0.24, pz + 0.01)], 0.045, 6), (0, 0, 0), sheet("wood_dark"), smooth=0, ao=False)
    f.add("shelf", S.move(_board(w + 0.20, d + 0.10, 0.07, 0.5, 0.004, 0.02), (0, -(d + 0.10) / 2, h - 0.025)), (0, 0, 0), sheet("wood_dark"), smooth=0, ao=False)
    f.hit("c", (w, d, h), (0, -d / 2, h / 2))


def _t_carton():
    """Cardboard: brown tape down the middle, a torn label, soft dented corners."""
    r = np.random.default_rng(1043)
    xx, yy = C.grid()
    img = _mul(np.ones((N, N, 3)) * C.col((0.55, 0.40, 0.25)), 1 + 0.05 * _noise(r, 32, 8) + 0.03 * np.sin(yy * 1.6))
    d = np.minimum(np.minimum(xx, 127 - xx), np.minimum(yy, 127 - yy))
    img = _mix(img, (0.36, 0.25, 0.15), np.clip(0.7 - d / 7, 0, 1))
    img = _mix(img, (0.66, 0.54, 0.34), np.where(np.abs(xx - 64) < 8, 0.75, 0))
    img[(xx > 80) & (xx < 112) & (yy > 76 + 3 * np.sin(xx)) & (yy < 102)] = (0.72, 0.69, 0.60)
    return img


P.LIB["v2_carton"] = _t_carton


def carton(x, y, yaw=0.0, w=0.46, d=0.36, h=0.34, z=0.0, open_=False):
    """Moving box, never unpacked. open_: the flaps stand up."""
    f = F((x, y, z), yaw, "carton")
    box = S.loft([S.ring(0, 0, zz, w / 2 * k, d / 2 * k, 8, 9.0) for zz, k in ((0, 0.97), (h * 0.5, 1.02), (h, 0.98))])
    for i, zone in enumerate(((0, 2), (1, 2))):
        side, box = S.split_faces(box, lambda q, i=i: abs(q.normal[1 - i]) <= 0.7 or abs(q.normal.z) > 0.7)
        f.add("s%d" % i, _picture_uv(side, axes=zone), (0, 0, 0), P.M("v2_carton"), smooth=0)
    f.add("lid", _picture_uv(box, axes=(0, 1)), (0, 0, 0), P.M("v2_carton"), smooth=0)
    if open_:
        for sy in (-1, 1):
            f.add("fl%d" % sy, _picture_uv(S.box((w * 0.94, 0.010, d * 0.46)), axes=(0, 2)), (0, sy * (d / 2 + 0.035), h + d * 0.19), P.M("v2_carton"), rot=(-sy * 0.42, 0, 0), smooth=0, ao=False)
    f.hit("c", (w, d, h), (0, 0, h / 2))


def round_rug(x, y, rx, ry, mat="fabric_red"):
    """Round rug: the drawing of rug() under a round outline."""
    f = F((x, y, 0), 0, "rug")
    n, q, t = 18, Quads(), 0.0155
    top = [(math.cos(2 * PI * i / n) * rx, math.sin(2 * PI * i / n) * ry, t) for i in range(n)]
    q.add(top, [_px(64 + 62 * p[0] / rx, 64 - 62 * p[1] / ry) for p in top], (0, 0, 1))
    for i in range(n):
        k = (i + 1) % n
        q.rect([(*top[i][:2], 0.0005), (*top[k][:2], 0.0005), top[k], top[i]], (8, 5, 40, 7), (top[i][0], top[i][1], 0))
    f.add("r", q.done(), (0, 0, 0), tint("rug", mat), smooth=0, ao=False)
