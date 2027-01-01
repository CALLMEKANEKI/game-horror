"""Group 5 of the new props: the eighties sedan. Loaded by props_v2.py."""
import math

import numpy as np

import common as C
import props as P
import shapes as S
from props import F
from props_v2 import EDGE, FACE, LOW, N, PI, TINT, Quads, _board, _mix, _mul, _noise, _plain, _planar, _px, _uvl, _wrap, sheet, tint

ITEMS = ("car_ext",)
WHEELS, GAPS = (-1.28, 1.32), (-0.98, -0.22, 0.86)       # axles; door gaps along the car (+Y = front)
Z0, Z1 = 0.22, 0.95                                      # height range of the side drawing


def _t_car(base, wood=False):
    """Rows 0-63 side (4.26 m, rear on the left): door gaps, handles, rubbing strip, rust around the arches, mud on the sill.
    Rows 64-119 from above (rear on the left): boot and bonnet gaps, dust. Rows 120-127 black underside."""
    r = np.random.default_rng(1401 + int(base[0] * 50))
    xx, yy = C.grid()
    img = _plain(base, 1401, 0.05)
    py, pz = xx / 127 * 4.26 - 2.13, Z1 - (yy / 63) * (Z1 - Z0)
    side = yy < 64
    img = _mul(img, np.where(side, 0.86 + 0.34 * np.clip((pz - 0.45) / 0.45, 0, 1), 1.0))
    for g in GAPS:
        img[side & (np.abs(py - g) < 0.020) & (pz > 0.34)] = base * 0.16
    img[side & (np.abs(pz - 0.56) < 0.024)] = (0.07, 0.07, 0.075)
    img[side & (np.abs(pz - 0.592) < 0.008)] = (0.50, 0.50, 0.48)
    for h in (-0.84, 0.0):
        img[side & (np.abs(py - h) < 0.085) & (np.abs(pz - 0.80) < 0.020)] = (0.56, 0.56, 0.55)
        img[side & (np.abs(py - h) < 0.085) & (np.abs(pz - 0.774) < 0.008)] = base * 0.25
    for w in WHEELS:
        d = np.hypot(py - w, pz - 0.325)
        img = _mix(img, (0.33, 0.17, 0.09), side * np.clip(1 - (d - 0.36) / 0.085 + 0.9 * _noise(r, 16, 8, 4), 0, 1) * (d < 0.47) * 0.85)
        img[side & (d < 0.375)] = base * 0.20
    mud = np.clip(1 - (pz - 0.24) / 0.17 + 0.5 * _noise(r, 32, 8), 0, 1) * side
    img = _mix(img, (0.25, 0.215, 0.165), mud * 0.75)
    top = (yy >= 64) & (yy < 120)
    for g in (-1.36, 0.92):
        img[top & (np.abs(py - g) < 0.022)] = base * 0.18
    for e in (67, 116):
        img[top & (np.abs(yy - e) < 1) & ((py > 0.92) | (py < -1.36))] = base * 0.18
    img = _mix(img, (0.36, 0.33, 0.27), np.where(top, np.clip(0.25 + 0.5 * _noise(r, 32, 16), 0, 1) * 0.34, 0))
    chips = top & (py > 1.95) & (r.random((N, N)) < 0.10)
    img[chips] = (0.33, 0.20, 0.13)
    img[yy >= 120] = (0.030, 0.030, 0.032)
    return img


def _t_cabin(base, wood=False):
    """Rows 0-63 side windows with pillars, seats and a headrest behind dark glass; left below windscreen, right rear window."""
    r = np.random.default_rng(1402)
    xx, yy = C.grid()
    img = _plain(base, 1402, 0.04)
    glass = np.array((0.060, 0.072, 0.085))
    u = xx / 127
    v = yy / 63
    side = yy < 64
    for a, b in ((0.10, 0.475), (0.53, 0.90)):
        lo, hi = a + 0.03 * (1 - v), b - 0.03 * (1 - v)
        pane = side & (u > lo) & (u < hi) & (yy > 7) & (yy < 58)
        rim = side & (u > lo - 0.018) & (u < hi + 0.018) & (yy > 4) & (yy < 61)
        img[rim] = (0.04, 0.04, 0.042)
        img[pane] = glass
        s0 = (a + b) / 2 - 0.09
        img[pane & (u > s0) & (u < s0 + 0.10) & (yy > 28)] = glass * 0.45
        img[pane & (u > s0 + 0.015) & (u < s0 + 0.075) & (yy > 14) & (yy < 26)] = glass * 0.45
        k = xx + yy * 0.7
        img[pane & (((k > a * 127 + 28) & (k < a * 127 + 37)) | ((k > a * 127 + 41) & (k < a * 127 + 44)))] += (0.075, 0.085, 0.095)
    for x0, front in ((0, True), (64, False)):
        cx, cy = xx - x0, yy - 64
        cell = (yy >= 64) & (cx >= 0) & (cx < 64)
        rim = cell & (cx > 3) & (cx < 60) & (cy > 4) & (cy < 60)
        pane = cell & (cx > 6) & (cx < 57) & (cy > 7) & (cy < 57)
        img[rim] = (0.04, 0.04, 0.042)
        img[pane] = glass
        for c in (20, 44):
            img[pane & (np.abs(cx - c) < 7) & (cy > 26)] = glass * 0.45
            img[pane & (np.abs(cx - c) < 4) & (cy > 16) & (cy <= 27)] = glass * 0.45
        k = cx + cy * 0.8
        img[pane & (((k > 30) & (k < 42)) | ((k > 47) & (k < 50)))] += (0.075, 0.085, 0.095)
        if front:                                  # half-moons left by the wipers in the dust
            dust = pane & (np.hypot(cx - 20, cy - 60) > 33) & (np.hypot(cx - 46, cy - 60) > 30) & (cy > 20)
            img = _mix(img, (0.24, 0.22, 0.18), np.where(dust, 0.45 + 0.3 * _noise(r, 16, 4), 0))
        else:
            for w in range(5):
                img[pane & (np.abs(cy - 18 - w * 8) < 0.6)] += 0.05
    return img


def _t_wheel():
    """Hub cap in the middle of the sheet, tyre with ribs around it. Edge rows are used for the tread."""
    r = np.random.default_rng(1403)
    xx, yy = C.grid()
    dx, dy = xx - 63.5, yy - 63.5
    d, a = np.hypot(dx, dy) / 63.5, np.arctan2(dy, dx)
    img = np.ones((N, N, 3)) * C.col((0.062, 0.060, 0.060))
    img[(d > 0.80) & (np.abs((a * 20 / PI) % 1 - 0.5) < 0.18)] = (0.035, 0.035, 0.035)
    hub = d < 0.62
    img[hub] = (np.array((0.46, 0.46, 0.46)) * (0.86 + 0.20 * np.sin(a - 0.9))[:, :, None])[hub]
    img[(d > 0.58) & hub] = (0.17, 0.17, 0.17)
    img[(d > 0.34) & (d < 0.50) & (np.abs((a * 5 / PI) % 1 - 0.5) < 0.24)] = (0.045, 0.045, 0.045)
    img[(d > 0.19) & (d < 0.215)] = (0.20, 0.20, 0.20)
    return _mix(img, (0.28, 0.22, 0.16), np.clip(0.28 + 0.55 * _noise(r, 32, 8) + 0.25 * (d > 0.62), 0, 1) * 0.55)


def _t_lamps():
    """Left half: headlight with ribbed glass and the turn signal. Right half: rear light in three fields."""
    xx, yy = C.grid()
    img = np.ones((N, N, 3)) * C.col((0.05, 0.05, 0.05))
    in_ = (yy > 6) & (yy < 121)
    a = in_ & (xx > 3) & (xx < 46)
    img[a] = (np.array((1.0, 0.90, 0.66)) * (1.05 - 0.5 * np.hypot(xx - 24, (yy - 64) * 0.5) / 40)[:, :, None])[a]
    img[a & (xx % 8 < 2)] *= 0.80
    img[in_ & (xx >= 49) & (xx < 61)] = (0.80, 0.38, 0.06)
    b = in_ & (xx > 66) & (xx < 125)
    img[b] = (0.72, 0.055, 0.040)
    img[b & (yy % 20 < 3)] *= 0.55
    img[in_ & (xx > 82) & (xx < 98) & (yy > 66)] = (0.80, 0.74, 0.66)
    img[in_ & (np.abs(xx - 81) < 1.5) | in_ & (np.abs(xx - 99) < 1.5)] = (0.06, 0.03, 0.03)
    return img


def _t_grille():
    """Rows 0-63 grille with slats and a badge; rows 64-127 number plate, unreadable under dried mud."""
    r = np.random.default_rng(1404)
    xx, yy = C.grid()
    img = np.ones((N, N, 3)) * C.col((0.035, 0.035, 0.037))
    img[(yy < 64) & (yy % 12 < 4)] = (0.40, 0.40, 0.39)
    img[(yy < 64) & ((xx < 4) | (xx > 123) | (np.abs(xx - 64) < 3))] = (0.46, 0.46, 0.45)
    img[(yy < 64) & (np.hypot(xx - 64, (yy - 30) * 1.4) < 12)] = (0.56, 0.54, 0.48)
    pl = yy >= 64
    img[pl] = (0.66, 0.64, 0.57)
    img[pl & ((xx < 4) | (xx > 123) | (yy < 68) | (yy > 123))] = (0.20, 0.20, 0.22)
    for k in range(6):
        x = 14 + k * 17 + (6 if k > 2 else 0)
        m = pl & (xx >= x) & (xx < x + 11) & (yy > 80) & (yy < 112)
        img[m & (_noise(r, 4) > -0.35)] = (0.14, 0.14, 0.17)
    return _mix(img, (0.30, 0.25, 0.18), np.where(pl, np.clip((yy - 84) / 40 + 0.6 * _noise(r, 32, 8), 0, 1) * 0.8, 0.0))


TINT.update({"car": _t_car, "cabin": _t_cabin})
P.LIB.update({"v2_wheel": _t_wheel, "v2_lamps": _t_lamps, "v2_lamps_off": lambda: _t_lamps() * np.array((0.50, 0.50, 0.52)), "v2_grille": _t_grille})
P.EMIT["v2_lamps"] = 1.8


def _car_uv(bm):
    uv, keep = _uvl(bm), bm.faces.layers.int.get("keep_uv") or bm.faces.layers.int.new("keep_uv")
    bm.normal_update()
    for fc in bm.faces:
        fc[keep] = 1
        m = fc.calc_center_median()
        for lp in fc.loops:
            c = lp.vert.co
            x = (c.y + 2.13) / 4.26 * 127 + 0.5
            if fc.normal.z < -0.6 or (fc.normal.z < 0 and abs(m.x) < 0.7):
                lp[uv].uv = _px(x, 124)
            elif abs(fc.normal.x) > 0.55:
                lp[uv].uv = _px(x, 0.5 + 63 * (Z1 - c.z) / (Z1 - Z0))
            else:
                lp[uv].uv = _px(x, 65 + (c.x + 0.9) / 1.8 * 53)
    return bm


def car_ext(x, y, yaw=0.0, body="car_red", lights=True):
    """Boxy eighties sedan. Front is local +Y. Same outline, wheels and colliders as before; seams and windows are drawn."""
    f = F((x, y, 0), yaw, "car")
    paint = tint("car", body)

    def ring(yy, hw, z0, zs, zt, crown):
        r = [(-hw * 0.90, z0), (-hw * 0.985, min(z0 + 0.10, zs - 0.15)), (-hw, zs - 0.085), (-hw * 0.975, zs), (-hw * 0.90, zt), (-hw * 0.45, zt + crown)]
        r += [(-a, b) for a, b in reversed(r)]
        return [(a, yy, b) for a, b in r]

    st = [(-2.13, 0.76, 0.40, 0.76, 0.80, 0.005), (-2.08, 0.83, 0.32, 0.82, 0.88, 0.012), (-1.75, 0.875, 0.25, 0.86, 0.925, 0.02), (-1.05, 0.89, 0.22, 0.88, 0.945, 0.02),
          (0.0, 0.895, 0.22, 0.87, 0.93, 0.015), (0.90, 0.89, 0.22, 0.85, 0.915, 0.025), (1.70, 0.87, 0.25, 0.80, 0.855, 0.03), (2.06, 0.83, 0.32, 0.74, 0.790, 0.02), (2.13, 0.77, 0.40, 0.68, 0.725, 0.005)]

    def at(yy):
        """Section at yy. The sill rises over the wheels: the arches are real openings."""
        i = min(max(k for k in range(len(st)) if st[k][0] <= yy + 1e-6), len(st) - 2)
        k = (yy - st[i][0]) / (st[i + 1][0] - st[i][0])
        s = [p + (q - p) * k for p, q in zip(st[i], st[i + 1])]
        for wy in WHEELS:
            if abs(yy - wy) < 0.36:
                s[2] = max(s[2], 0.325 + math.sqrt(0.36 ** 2 - (yy - wy) ** 2))
        return s

    ys = {round(s[0], 3) for s in st} | {round(wy + 0.36 * math.cos(PI * i / 6), 3) for wy in WHEELS for i in range(7)} | {round(wy + e, 3) for wy in WHEELS for e in (-0.37, 0.37)}
    shell = S.loft([ring(*at(yy)) for yy in sorted(ys)])
    shell, ends = S.split_faces(shell, lambda q: len(q.verts) > 4)
    ends.free()
    f.add("body", _car_uv(shell), (0, 0, 0), paint, smooth=32)
    # nose and tail: lamps, grille and plate are cut into the end faces
    lamp = P.M("v2_lamps" if lights else "v2_lamps_off")
    grille = P.M("v2_grille")
    nose = [((sx * 0.42, 0.555, sx * 0.71, 0.680), lamp, (0, 0, 64, 128)) for sx in (-1, 1)] + [((-0.38, 0.55, 0.38, 0.685), grille, (0, 0, 128, 64))]
    rear = [((sx * 0.31, 0.60, sx * 0.72, 0.72), lamp, (64, 0, 128, 128)) for sx in (-1, 1)] + [((-0.21, 0.60, 0.21, 0.72), grille, (0, 64, 128, 128))]
    for n, yy, parts in (("no", 2.13, nose), ("ta", -2.13, rear)):
        shapes = [(S.rect(min(a, c), b, max(a, c), d), "hole") for (a, b, c, d), _, _ in parts]
        for m, bm in S.inlay([(p[0], p[2]) for p in ring(*at(yy))], "paint", shapes, lambda u, v, yy=yy: (u, yy, v), (0, yy, 0)).items():
            if m == "hole":
                bm.free()
            else:
                f.add(n + "p", _plain_uv(bm), (0, 0, 0), paint, smooth=0, ao=False)
        for i, ((a, b, c, d), mat, zone) in enumerate(parts):
            q = Quads()
            q.rect([(a, yy, b), (c, yy, b), (c, yy, d), (a, yy, d)], zone, (0, yy, 0))      # the outer end of a lamp is the same on both sides
            f.add("%s%d" % (n, i), q.done(), (0, 0, 0), mat, smooth=0, ao=False)
    # cabin: one shell, windows drawn
    q = Quads()
    levels = [(0.90, 0.790, 0.760, -1.42, 0.98), (1.12, 0.732, 0.695, -1.20, 0.64), (1.345, 0.645, 0.600, -0.98, 0.30)]
    rings = [[(-e, yb, z), (-c, -0.22, z), (-e, yf, z), (e, yf, z), (c, -0.22, z), (e, yb, z)] for z, c, e, yb, yf in levels]
    for k in range(2):
        a, b = rings[k], rings[k + 1]
        v0, v1 = 63 - k * 31.5, 63 - (k + 1) * 31.5
        for i, j in ((0, 1), (1, 2), (3, 4), (4, 5)):
            def su(p):
                yb, yf = (levels[k][3], levels[k][4]) if p in a else (levels[k + 1][3], levels[k + 1][4])
                return 1 + (p[1] - yb) / (yf - yb) * 125
            pts = [a[i], a[j], b[j], b[i]]
            q.add(pts, [_px(su(p), v0 if p in a else max(v1, 0.5)) for p in pts], (a[i][0], 0, 0.3))
        for (i, j), x0, out in (((2, 3), 0, 1), ((5, 0), 64, -1)):
            pts = [a[i], a[j], b[j], b[i]]
            q.add(pts, [_px(x0 + 0.5, 64.5 + v0), _px(x0 + 63.5, 64.5 + v0), _px(x0 + 63.5, 64.5 + max(v1, 0)), _px(x0 + 0.5, 64.5 + max(v1, 0))], (0, out, 0.5))
    f.add("cab", q.done(), (0, 0, 0), tint("cabin", body), smooth=0, ao=False)
    roof = S.loft([S.ring(0, -0.34, zz, rx, ry, 8, 7.0) for zz, rx, ry in ((1.336, 0.660, 0.695), (1.362, 0.668, 0.710), (1.388, 0.600, 0.640))])
    f.add("roof", _car_uv(roof), (0, 0, 0), paint, smooth=0, ao=False)
    for sx in (-1, 1):
        f.add("mr%d" % sx, _plain_uv(S.box((0.15, 0.085, 0.105), 0.0, (0.8, 0.85))), (sx * 0.93, 0.80, 0.985), paint, rot=(0, 0, 0.30 if sx < 0 else 0), smooth=0)
        for sy, wy in zip((-1, 1), WHEELS):
            bm = S.lathe([(0.27, -0.095), (0.325, -0.070), (0.325, 0.070), (0.300, 0.098), (0.205, 0.095), (0.185, 0.058)], 11)
            uv, keep = _uvl(bm), bm.faces.layers.int.get("keep_uv")
            for fc in bm.faces:
                fc[keep] = 1
                tread = all(math.hypot(v.co.x, v.co.y) > 0.26 for v in fc.verts) and fc.calc_center_median().z < 0.08
                for lp in fc.loops:
                    c = lp.vert.co
                    k = 63 / 0.325 * (1.0 if not tread else 0.96)
                    lp[uv].uv = _px(63.5 + c.x * k, 63.5 + c.y * k)
            f.add("wh%d%d" % (sx, sy), bm, (sx * 0.790, wy, 0.325), P.M("v2_wheel"), rot=(0, sx * PI / 2, 0), smooth=0)
    for i, wy in enumerate(WHEELS):
        f.add("well%d" % i, _planar(S.box((1.36, 0.80, 0.42)), (116, 126)), (0, wy, 0.47), sheet("black"), smooth=0, ao=False)
    dark = sheet("metal_dark")
    f.add("bp-1", S.move(_board(1.74, 0.16, 0.16, 0.2, 0, 0.035), (0, -2.12, 0.44)), (0, 0, 0), dark, rot=(0, 0, 0), smooth=0)
    for sx in (-1, 1):          # the front bumper is in two halves with the plate between them; the right one hangs
        f.add("bp%d1" % sx, S.move(_board(0.71, 0.16, 0.16, 0.3 * sx, 0, 0.035), (-sx * 0.515, -2.12, 0), (0, 0, 0)), (0, 0, 0.44), dark, rot=(0, 0.012 * (sx > 0), PI), smooth=0)
    bm = S.box((0.30, 0.18, 0.15))
    bm.normal_update()
    bm, plate = S.split_faces(bm, lambda q: q.normal.y > 0.9)
    f.add("plb", _planar(bm, EDGE), (0, 2.11, 0.44), dark, smooth=0, ao=False)
    uv, keep = _uvl(plate), plate.faces.layers.int.get("keep_uv") or plate.faces.layers.int.new("keep_uv")
    for fc in plate.faces:
        fc[keep] = 1
        for lp in fc.loops:
            lp[uv].uv = _px(64 - lp.vert.co.x / 0.15 * 63, 96 - lp.vert.co.z / 0.075 * 31)
    f.add("pl1", plate, (0, 2.11, 0.44), grille, smooth=0, ao=False)
    f.hit("c", (1.8, 4.25, 0.95), (0, 0, 0.475))
    f.hit("r", (1.4, 1.9, 1.4), (0, -0.3, 0.7))


def _plain_uv(bm):
    """Plain paint (the middle of the roof in the drawing) on every face."""
    uv, keep = _uvl(bm), bm.faces.layers.int.get("keep_uv") or bm.faces.layers.int.new("keep_uv")
    for fc in bm.faces:
        fc[keep] = 1
        for lp in fc.loops:
            c = lp.vert.co
            lp[uv].uv = _px(45 + (c.x + 0.8) / 1.6 * 40, 84 + c.z * 12)
    return bm
