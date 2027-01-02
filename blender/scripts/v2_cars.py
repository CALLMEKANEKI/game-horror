"""Group 5 of the new props: the eighties sedan. Loaded by props_v2.py."""
import math

import numpy as np

import common as C
import props as P
import shapes as S
from props import F
from props_v2 import (EDGE, FACE, LOW, N, PI, TINT, UP, Quads, _block, _board, _body, _darken, _frame, _mix, _mul, _noise, _pad, _picture_uv, _plain, _planar, _px, _tube, _uvl,
                      _wrap, _write, sheet, tint)

ITEMS = ("car_ext", "car_seat", "car_bench", "car_dash", "car_wheel", "car_roof_trim", "car_console", "car_door_trim")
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


# ------------------------------------------------------------------ inside the car (L04). Car coordinates: +Y = front, floor z = 0. The driver of L04 sits at -X (left-hand drive)
def _t_dials():
    """Lights up. Rows 0-63: speedometer and rev counter. Rows 64-99: radio. Rows 100-127: warning lamps, all off but one."""
    xx, yy = C.grid()
    img = np.ones((N, N, 3)) * C.col((0.025, 0.030, 0.032))
    pale, red = np.array((0.50, 0.80, 0.62)), (0.85, 0.20, 0.10)
    for k, turn in enumerate((0.9, -1.9)):
        u, v = xx - 31.5 - 64 * k, yy - 31.5
        d, a = np.hypot(u, v), np.arctan2(u, -v)
        here = (xx // 64 == k) & (yy < 64)
        img[here & (d < 30)] = (0.045, 0.075, 0.065)
        img[here & (d > 27.5) & (d < 30)] = pale * 0.55
        tick = np.abs((a + PI / 10) % (PI / 5) - PI / 10) * d < 1.6
        img[here & (d > 19) & (d < 27) & tick & (np.abs(a) < 2.5)] = pale
        if k:
            img[here & (d > 24) & (d < 27) & (a > 1.3) & (a < 2.4)] = red
        along, side = u * math.sin(turn) - v * math.cos(turn), u * math.cos(turn) + v * math.sin(turn)
        img[here & (along > -5) & (along < 22) & (np.abs(side) < 1.5)] = red
        img[here & (d < 4)] = (0.02, 0.02, 0.02)
    img[64:100] = (0.03, 0.03, 0.035)
    img[68:83, 30:98] = (0.05, 0.15, 0.10)
    _write(img, "FM 98:1", 34, 71, 2, pale)
    for i in range(5):
        img[87:95, 31 + i * 14:42 + i * 14] = (0.20, 0.20, 0.19)
    for i, c in enumerate(((0.12, 0.03, 0.02), (0.75, 0.42, 0.08), (0.03, 0.10, 0.05), (0.03, 0.05, 0.12))):
        img[106:118, 10 + i * 30:28 + i * 30] = c
    return img


def _t_vent():
    """Four slats, light from above; one hangs crooked."""
    xx, yy = C.grid()
    y = yy + np.where((yy > 64) & (yy < 96), (xx - 64) * 0.10, 0)
    k = np.select([y % 32 < 5, y % 32 < 15], [0.25, 0.16], 0.050)
    img = np.ones((N, N, 3)) * np.array((1.0, 0.98, 1.02)) * k[:, :, None]
    img[:, 61:67] = 0.10
    return img


def _t_speaker():
    """Round grille: coarse holes, a dent, dust at the lower edge."""
    xx, yy = C.grid()
    img = _plain((0.16, 0.16, 0.17), 1611, 0.10)
    img[((xx // 7 + yy // 7) % 2 == 0) & (np.hypot(xx - 64, yy - 64) < 54)] = (0.03, 0.03, 0.03)
    return _mix(img, (0.34, 0.31, 0.27), np.clip((yy - 88) / 50, 0, 1) * 0.6)


P.LIB.update({"v2_dials": _t_dials, "v2_vent": _t_vent, "v2_speaker": _t_speaker,
              "fabric_car": lambda: C.tex_fabric((0.30, 0.33, 0.42), 1, 0.03), "plastic_dash": lambda: C.tex_flat((0.28, 0.27, 0.31), 2, 0.015),
              "plastic_trim": lambda: C.tex_flat((0.40, 0.38, 0.42), 3, 0.02), "plastic_liner": lambda: C.tex_paint((0.74, 0.69, 0.60), 6, 0.04)})
P.EMIT["v2_dials"] = 1.5
FLAT = dict(smooth=0, ao=False)


def _knob(r, h, seg=7):
    return _wrap(S.lathe([(r, 0), (r * 0.94, h * 0.7), (r * 0.7, h)], seg), (0, 0, 64, 64))


def car_seat(x, y, yaw=0.0, w=0.50, mat="fabric_car", worn=1.0):
    """Front seat on rails, reclined back, side rolls, headrest on two rods. worn: 1 = sat in every day."""
    f = F((x, y, 0), yaw, "seat")
    seat = tint("seat", mat)
    for sx in (-1, 1):
        f.add("rl%d" % sx, _block(0.035, 0.50, 0.05), (sx * 0.15, 0, 0), sheet("metal_dark"), smooth=0)
    f.add("box", _body(w - 0.10, 0.44, 0.05, 0.285, 0.10), (0, 0.01, 0), sheet("plastic_dash"), smooth=0)
    o = f.add("base", _pad(w - 0.145, 0.50, 0.14, crown=0.020, dent=0.034 * worn, at=(0.05, 0.05), soft=0.028, slump=0.006, seed=2), (0, -0.01, 0.348), seat, smooth=45)
    _darken(o, lambda a, b, c: 1 - 0.35 * max(0, (b - 0.13) / 0.12))
    o = f.add("back", _pad(w - 0.160, 0.59, 0.125, top=(5, 5, 123, 91), crown=0.026, dent=0.030 * worn, at=(-0.05, -0.30), soft=0.030, seed=6), (0, 0.285, 0.715), seat, rot=(PI / 2 - 0.20, 0, 0.008 * worn), smooth=45)
    _darken(o, lambda a, b, c: 1 - 0.35 * max(0, (-b - 0.16) / 0.13))
    for sx in (-1, 1):
        f.add("sr%d" % sx, _pad(0.100, 0.50, 0.165, top=(6, 6, 60, 90), crown=0.012, dent=0.0, soft=0.030, seed=3 + sx), (sx * (w / 2 - 0.050), -0.01, 0.362 - 0.008 * worn * (sx < 0)), seat, rot=(0, 0.10 * sx, 0), smooth=45)
        f.add("br%d" % sx, _pad(0.098, 0.48, 0.165, top=(66, 6, 120, 90), crown=0.012, dent=0.0, soft=0.030, seed=8 + sx), (sx * (w / 2 - 0.058), 0.262, 0.665), seat, rot=(PI / 2 - 0.20, 0.05 * sx, 0), smooth=45)
        f.add("hp%d" % sx, _tube([(sx * 0.055, 0.345, 0.98), (sx * 0.055, 0.362, 1.10)], 0.008, 4), (0, 0, 0), sheet("chrome"), **FLAT)
    f.add("bk", _board(0.34, 0.50, 0.018, 0.2), (0, 0.352, 0.690), sheet("plastic_dash"), rot=(PI / 2 - 0.20, 0, 0), smooth=0)
    f.add("head", _pad(0.26, 0.165, 0.105, top=(20, 14, 108, 84), crown=0.014, dent=0.008 * worn, soft=0.030, seed=11), (0, 0.358, 1.125), seat, rot=(PI / 2 - 0.14, 0.015 * worn, 0), smooth=45)
    f.hit("c", (w, 0.52, 0.42), (0, 0, 0.21))


def car_bench(x, y, yaw=0.0, w=1.70, mat="fabric_car"):
    """Rear bench: three places, the middle one hardly used, two headrests."""
    f = F((x, y, 0), yaw, "rear")
    seat = tint("seat", mat)
    f.add("box", _body(w - 0.08, 0.48, 0.02, 0.285, 0.12), (0, 0.02, 0), sheet("plastic_dash"), smooth=0)
    cw = (w - 0.01) / 3
    for i in range(3):
        used = (1.0, 0.25, 0.7)[i]
        o = f.add("b%d" % i, _pad(cw - 0.004, 0.56, 0.15, crown=0.022, dent=0.036 * used, at=(0.05, 0.05), soft=0.030, slump=0.006 * used, seed=20 + i), ((i - 1) * cw, 0, 0.350), seat, rot=(0, 0.008 * (i - 1), 0), smooth=45)
        _darken(o, lambda a, b, c: 1 - 0.40 * max(0, (b - 0.14) / 0.14))
        o = f.add("k%d" % i, _pad(cw - 0.004, 0.58, 0.13, top=(5, 5, 123, 91), crown=0.030, dent=0.026 * used, at=(0.0, -0.3), soft=0.032, seed=24 + i), ((i - 1) * cw, 0.300, 0.700), seat, rot=(PI / 2 - 0.17, 0, 0), smooth=45)
        _darken(o, lambda a, b, c: 1 - 0.40 * max(0, (-b - 0.15) / 0.14))
    for sx in (-1, 1):
        f.add("h%d" % sx, _pad(0.26, 0.150, 0.100, top=(20, 14, 108, 84), crown=0.014, dent=0.006, soft=0.028, seed=30 + sx), (sx * 0.45, 0.365, 1.065), seat, rot=(PI / 2 - 0.14, 0.02 * (sx > 0), 0), smooth=45)
    f.hit("c", (w, 0.56, 0.42), (0, 0, 0.21))


def car_dash(x=0.0, y=0.0, yaw=0.0, driver=1):
    """Dashboard of the eighties sedan: padded shelf, dial hood at the driver, centre stack with radio and heater, glove box, pedals.
    driver: side of the steering wheel, 1 = +X, -1 = -X."""
    f = F((x, y, 0), yaw, "dash")
    dash, trim, black, chrome = sheet("plastic_dash"), sheet("plastic_trim"), sheet("black"), sheet("chrome")
    f.add("d", _planar(S.prism([(1.44, 0.10), (1.40, 0.88), (1.10, 0.890), (0.84, 0.862), (0.772, 0.820), (0.762, 0.775), (0.835, 0.735), (0.870, 0.60), (0.850, 0.46), (0.900, 0.36), (1.10, 0.26)], 1.80), FACE, 2.0), (0, 0, 0), dash, **FLAT)
    f.add("pad", _planar(S.prism([(0.775, 0.768), (0.752, 0.776), (0.750, 0.818), (0.790, 0.846), (0.800, 0.820)], 1.79), EDGE, 2.0), (0, 0, 0), dash, **FLAT)       # rubbed front roll
    f.add("hood", _planar(S.prism([(0.765, 0.86), (0.785, 0.972), (0.718, 0.980), (0.715, 0.998), (0.86, 1.012), (1.02, 0.965), (1.12, 0.86)], 0.46), FACE, 2.0), (0.45 * driver, 0, 0), black, **FLAT)
    for k, sx in enumerate((-1, 1)):
        q = Quads()
        q.rect([(-0.052, 0, -0.052), (0.052, 0, -0.052), (0.052, 0, 0.052), (-0.052, 0, 0.052)], (k * 64, 0, k * 64 + 64, 64), (0, -1, 0))
        f.add("g%d" % k, q.done(), (0.45 * driver + sx * 0.108, 0.768, 0.917), P.M("v2_dials"), rot=(-0.176, 0, 0), **FLAT)
    q = Quads()
    q.rect([(-0.040, 0, -0.009), (0.040, 0, -0.009), (0.040, 0, 0.009), (-0.040, 0, 0.009)], (4, 102, 124, 122), (0, -1, 0))
    f.add("gw", q.done(), (0.45 * driver, 0.771, 0.900), P.M("v2_dials"), rot=(-0.176, 0, 0), **FLAT)
    f.add("st", _planar(S.prism([(0.90, 0.40), (0.900, 0.745), (0.797, 0.738), (0.775, 0.44)], 0.36), FACE, 2.0), (0, 0, 0), trim, **FLAT)
    for sx in (-1, 1):
        _frame(f, "v%d" % sx, 0.155, 0.080, 0.011, -0.014, -0.010, -0.002, 0.010, black, P.M("v2_vent"), (sx * 0.084, 0.794, 0.690), rot=(-0.07, 0, 0))
        _frame(f, "w%d" % sx, 0.130, 0.080, 0.011, -0.016, -0.012, -0.004, 0.010, black, P.M("v2_vent"), (sx * 0.805, 0.852, 0.675), rot=(0.25, 0, 0))
    bm = S.box((0.30, 0.03, 0.085))
    bm.normal_update()
    rest, front = S.split_faces(bm, lambda q: q.normal.y < -0.9)
    f.add("r", _planar(rest, EDGE), (0, 0.782, 0.592), black, rot=(-0.07, 0, 0), **FLAT)
    f.add("rf", _picture_uv(front, (0, 64, 128, 100)), (0, 0.782, 0.592), P.M("v2_dials"), rot=(-0.07, 0, 0), **FLAT)
    for i, (kx, kz, r, m, turn) in enumerate(((-0.122, 0.592, 0.019, chrome, 0.3), (0.122, 0.592, 0.019, chrome, 1.0), (-0.09, 0.492, 0.025, black, -0.5), (0.0, 0.492, 0.025, black, 0.2), (0.09, 0.492, 0.025, black, 0.9))):
        yy = 0.768 if i < 2 else 0.781
        f.add("k%d" % i, _knob(r, 0.026), (kx, yy, kz), m, rot=(PI / 2, 0, 0), **FLAT)
        if i > 1:
            f.add("km%d" % i, S.box((0.005, 0.006, 0.020)), (kx + 0.010 * math.sin(turn), yy - 0.027, kz + 0.010 * math.cos(turn)), sheet("white"), rot=(0, turn, 0), **FLAT)
    f.add("gl", S.move(_board(0.52, 0.185, 0.030, 0.35, 0.0, 0.006), (0, 0, 0), (PI / 2, 0, 0)), (-0.465 * driver, 0.848, 0.600), trim, rot=(0, 0.004, 0), **FLAT)
    f.add("gt", _block(0.075, 0.016, 0.022), (-0.465 * driver, 0.826, 0.655), chrome, **FLAT)
    for n, px, pw, h in (("gas", 0.53, 0.055, 0.14), ("brk", 0.40, 0.085, 0.075), ("clt", 0.28, 0.080, 0.075)):
        px += 0.45 * (driver - 1)               # the accelerator is always on the right
        f.add("p" + n, S.move(_board(h, pw, 0.018, px), (0, 0, 0), UP), (px, 1.02, 0.17), sheet("rubber"), rot=(0.5, 0, PI / 2), **FLAT)
        f.add("a" + n, _tube([(px, 1.03, 0.18), (px, 1.14, 0.34)], 0.011, 4), (0, 0, 0), sheet("metal_dark"), **FLAT)
    f.hit("dash", (1.80, 0.60, 0.80), (0, 1.13, 0.45))


def car_wheel(x, y, z, yaw=0.0, tilt=-0.39, r=0.185):
    """Two-spoke steering wheel, rim polished where the hands lie, horn pad, column with two stalks. (x, y, z) = hub."""
    f = F((x, y, z), yaw, "wheel")
    n, rot = 18, dict(rot=(tilt, 0, 0), smooth=0, ao=False)
    rim = [(r * math.cos(2 * PI * i / n), 0, r * math.sin(2 * PI * i / n)) for i in range(n + 1)]
    f.add("rim", _tube(rim[:5], 0.016, 6, rows=EDGE), (0, 0, 0), sheet("leather_black"), **rot)
    f.add("rim2", _tube(rim[4:], 0.016, 6, rows=FACE), (0, 0, 0), sheet("leather_black"), **rot)
    for i, a in enumerate((-0.30, PI + 0.30)):
        c, s = math.cos(a), math.sin(a)
        f.add("sp%d" % i, _tube([(c * 0.030, 0.012, s * 0.030 - 0.010), (c * 0.11, 0.016, s * 0.11 - 0.004), (c * 0.180, 0.0, s * 0.180)], 0.022, 4, 0.014, rows=FACE), (0, 0, 0), sheet("plastic_dash"), **rot)
    hub = S.prism([(0.030, -0.062), (-0.014, -0.056), (-0.022, -0.030), (-0.018, 0.030), (0.030, 0.036)], 0.125)
    f.add("hub", _planar(hub, FACE, 2.0), (0, 0, 0), sheet("black"), **rot)
    f.add("bdg", S.move(_knob(0.016, 0.006, 8), (0, -0.021, -0.006), (PI / 2, 0, 0)), (0, 0, 0), sheet("chrome"), **rot)
    f.add("col", S.move(_wrap(S.lathe([(0.046, 0), (0.042, 0.10), (0.052, 0.34)], 8), (0, 0, 128, 64)), (0, 0.03, -0.01), (-PI / 2, 0, 0)), (0, 0, 0), sheet("plastic_dash"), **rot)
    for sx in (-1, 1):
        f.add("st%d" % sx, _tube([(sx * 0.03, 0.10, 0.0), (sx * 0.160, 0.085, 0.022 - 0.012 * sx)], 0.008, 4, 0.012), (0, 0, 0), sheet("black"), **rot)


def car_roof_trim(x=0.0, y=0.0, yaw=0.0):
    """Inside mirror, two sun visors (the left one hangs a little), dome lamp. No light of its own."""
    f = F((x, y, 0), yaw, "trim")
    f.add("s", _tube([(0, 0.60, 1.275), (0, 0.615, 1.20), (0, 0.61, 1.165)], 0.013, 5), (0, 0, 0), sheet("black"), **FLAT)
    _frame(f, "m", 0.30, 0.088, 0.012, -0.024, -0.018, -0.012, 0.014, sheet("black"), P.M("v2_mirror"), (0, 0.600, 1.155), cover=True, zone=(4, 40, 124, 76))
    for sx in (-1, 1):
        f.add("v%d" % sx, _board(0.44, 0.16, 0.022, 0.3 + sx * 0.1, 0.0, 0.005), (sx * 0.45, 0.45, 1.238 - 0.006 * (sx < 0)), sheet("plastic_liner"), rot=(-0.10 - 0.07 * (sx < 0), 0, 0), **FLAT)
        f.add("c%d" % sx, _block(0.030, 0.030, 0.030), (sx * 0.235, 0.515, 1.238), sheet("black"), **FLAT)
    f.add("dr", _wrap(S.loft([S.ring(0, -0.4, zz, a, b, 8, 4.0) for zz, a, b in ((0.0, 0.122, 0.086), (-0.012, 0.118, 0.082))]), (0, 64, 128, 80)), (0, 0, 1.272), sheet("chrome"), **FLAT)
    f.add("dl", _wrap(S.loft([S.ring(0, -0.4, zz, a, b, 8, 4.0) for zz, a, b in ((-0.010, 0.106, 0.070), (-0.030, 0.082, 0.050))]), (0, 10, 128, 118)), (0, 0, 1.272), P.M("v2_shade"), **FLAT)


def car_console(x=0.0, y=0.0, yaw=0.0):
    """Centre console, gear stick in a leather boot, handbrake."""
    f = F((x, y, 0), yaw, "cons")
    f.add("c", _planar(S.prism([(-0.28, 0.08), (0.82, 0.08), (0.80, 0.46), (0.55, 0.40), (0.10, 0.365), (-0.05, 0.43), (-0.27, 0.43)], 0.21), FACE, 2.0), (0, 0, 0), sheet("plastic_trim"), **FLAT)
    f.add("boot", _wrap(S.loft([S.ring(0, 0.56, zz, a, a, 6, 3.0) for zz, a in ((0.400, 0.066), (0.432, 0.046), (0.446, 0.050), (0.472, 0.026), (0.492, 0.018))]), (0, 0, 128, 64)), (0, 0, 0), sheet("leather_black"), **FLAT)
    f.add("rod", _tube([(0, 0.56, 0.47), (0, 0.55, 0.60)], 0.010, 5), (0, 0, 0), sheet("chrome"), **FLAT)
    f.add("knob", _wrap(S.lathe([(0.014, -0.012), (0.027, 0.006), (0.031, 0.028), (0.022, 0.050)], 7), (0, 0, 64, 64)), (0, 0.55, 0.60), sheet("black"), **FLAT)
    f.add("hb", _tube([(0.055, 0.02, 0.395), (0.055, 0.16, 0.455), (0.055, 0.33, 0.475)], 0.015, 5, 0.019), (0, 0, 0), sheet("black"), **FLAT)
    f.add("hn", _knob(0.009, 0.016, 5), (0.055, 0.33, 0.475), sheet("chrome"), rot=(-PI / 2, 0, 0), **FLAT)
    f.hit("cons", (0.2, 1.0, 0.36), (0, 0.27, 0.22))


def car_door_trim(x=0.0, y=0.0, yaw=0.0):
    """Arm rests, pull handles, window cranks, map pockets and two speakers on the four door panels."""
    f = F((x, y, 0), yaw, "door")
    trim, black, chrome = sheet("plastic_trim"), sheet("black"), sheet("chrome")
    for sx in (-1, 1):
        for k, yy in (("f", 0.12), ("b", -0.98)):
            turn = {(-1, "f"): 0.5, (1, "f"): -0.3, (-1, "b"): 1.1, (1, "b"): 0.1}[sx, k]
            f.add("ar%d%s" % (sx, k), _planar(S.box((0.105, 0.52, 0.065), 0.0, (0.80, 0.94)), EDGE), (sx * 0.860, yy, 0.60), sheet("leather_black"), **FLAT)
            f.add("dh%d%s" % (sx, k), _tube([(sx * 0.895, yy + 0.30, 0.69), (sx * 0.855, yy + 0.32, 0.695), (sx * 0.855, yy + 0.42, 0.695), (sx * 0.895, yy + 0.44, 0.69)], 0.012, 4), (0, 0, 0), chrome, **FLAT)
            f.add("wc%d%s" % (sx, k), _knob(0.026, 0.022), (sx * 0.900, yy + 0.06, 0.46), black, rot=(0, -sx * PI / 2, 0), **FLAT)
            ty, tz = yy + 0.06 + 0.085 * math.cos(turn), 0.46 + 0.085 * math.sin(turn)
            f.add("wa%d%s" % (sx, k), _tube([(sx * 0.878, yy + 0.06, 0.46), (sx * 0.870, ty, tz)], 0.010, 4), (0, 0, 0), chrome, **FLAT)
            f.add("wk%d%s" % (sx, k), _knob(0.014, 0.030, 6), (sx * 0.874, ty, tz), black, rot=(0, -sx * PI / 2, 0), **FLAT)
            f.add("mp%d%s" % (sx, k), _planar(S.prism([(-0.30, 0.10), (0.34, 0.10), (0.34, 0.26), (-0.30, 0.21)], 0.055), LOW, 2.0), (sx * 0.885, yy, 0), trim, **FLAT)
        disc = S.lathe([(0.092, 0), (0.088, 0.014)], 10)
        disc.normal_update()
        rim, face = S.split_faces(disc, lambda q: q.normal.z > 0.9)
        f.add("sr%d" % sx, _wrap(rim, (0, 64, 128, 80)), (sx * 0.900, 0.52, 0.36), black, rot=(0, -sx * PI / 2, 0), **FLAT)
        f.add("sf%d" % sx, _picture_uv(face, (0, 0, 128, 128), (1, 0)), (sx * 0.900, 0.52, 0.36), P.M("v2_speaker"), rot=(0, -sx * PI / 2, 0), **FLAT)
