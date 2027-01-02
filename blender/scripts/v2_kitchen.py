"""Group 2 of the new props: kitchen and bathroom. Loaded by props_v2.py."""
import math

import numpy as np
from mathutils import Matrix, Vector

import common as C
import furniture as OLD
import props as P
import props_v2 as V2
import shapes as S
from props import F
from props_v2 import (DOOR_ZONE, DRAWER_ZONE, EDGE, FACE, LOW, N, PI, TINT, UP, Quads, _base, _block, _board, _body, _darken, _frame, _front, _mix, _mul, _noise,
                      _picture_uv, _plain, _planar, _px, _tube, _uv_cells, _wrap, sheet, tint)

ITEMS = ("counter", "fridge", "stove", "wall_cabinet", "hood", "sink", "toilet", "bathtub", "shower", "towel_rail", "paper_roll", "stalls", "hand_dryer", "coffee_machine", "tap", "soap", "hob", "griddle", "duct", "shake_mixer", "pie_case", "ledge")
TALL_ZONE = (0, 64, 64, 128)


# ------------------------------------------------------------------ drawings
def _t_fridge(base, wood=False):
    """Both doors of a fridge. Rows 0-40 freezer, 43-127 fridge. Hands at the handles (left), a shopping list and a postcard
    held by magnets, yellowed rubber, rust at the lower corners of painted steel."""
    r = np.random.default_rng(1101)
    xx, yy = C.grid()
    pale = base.mean() > 0.6
    img = _plain(base, 1101, 0.05)
    img = _mul(img, 1.05 - 0.16 * np.abs(xx - 52) / 76)
    for y0, y1 in ((0, 40), (43, 127)):
        d = np.minimum(np.minimum(xx, 127 - xx), np.minimum(yy - y0, y1 - yy) * 1.15)
        on = (yy >= y0) & (yy <= y1)
        img = _mul(img, np.where(on & (d < 1.5), 0.55, np.where(on & (d < 4), 1.07, 1.0)))
    img[(yy > 40) & (yy < 43)] = (0.06, 0.06, 0.06)
    for cy, sy in ((28, 9), (62, 16)):
        img = _mix(img, (0.34, 0.27, 0.19), (0.42 if pale else 0.25) * np.exp(-(((xx - 20) / 9) ** 2 + ((yy - cy) / sy) ** 2)) * (1 + 0.5 * _noise(r, 8, 4)))
    creep = np.clip((yy - 112) / 16 + np.abs(xx - 64) / 64 * 0.5 - 0.5 + 0.4 * _noise(r, 16, 4), 0, 1) * (yy > 100)
    img = _mix(img, (0.36, 0.19, 0.10) if pale else base * 0.45, creep * 0.8)
    note = (xx > 64) & (xx < 88) & (yy > 52) & (yy < 82 + 2 * np.sin(xx / 4))
    img[note] = (0.74, 0.70, 0.56)
    for k in range(5):
        img[56 + k * 5:58 + k * 5, 67:67 + (19, 14, 17, 11, 16)[k]] = (0.28, 0.28, 0.34)
    img[(np.hypot(xx - 76, yy - 52) < 2.6)] = (0.52, 0.12, 0.10)
    card = (xx > 92) & (xx < 114) & (yy > 58) & (yy < 74)
    img[card] = np.where((yy < 67)[:, :, None], (0.42, 0.52, 0.56), (0.20, 0.30, 0.36))[card]
    img[card & (np.hypot(xx - 107, yy - 65) < 3)] = (0.78, 0.66, 0.40)
    img[(np.hypot(xx - 103, yy - 58) < 2.4)] = (0.16, 0.16, 0.17)
    return img


def _t_stove(base=None, wood=False):
    """Front of the stove, rows from the top: control strip, oven door with a window (bars of the rack behind it), drawer.
    Grease has run down below the knobs and is burnt on around the window."""
    r = np.random.default_rng(1102)
    xx, yy = C.grid()
    img = _plain((0.56, 0.56, 0.55), 1102, 0.10)
    img[yy < 20] *= 0.72
    for y in (20, 102):
        img[y:y + 2] = (0.07, 0.07, 0.07)
    win = (xx > 24) & (xx < 104) & (yy > 44) & (yy < 84)
    img[win] = (0.055, 0.050, 0.050)
    glow = win & (yy % 11 < 2)
    img[glow] = (0.17, 0.15, 0.13)
    img[win & (np.abs((xx - yy * 0.7) - 20) < 4)] += 0.07
    rim = np.maximum(np.maximum(24 - xx, xx - 104), np.maximum(44 - yy, yy - 84))
    img = _mix(img, (0.20, 0.13, 0.07), np.where((rim >= 0) & (yy > 22) & (yy < 102), np.clip(0.75 - rim / 9 + 0.5 * _noise(r, 8, 4), 0, 0.8), 0))
    run = np.repeat(np.clip(r.normal(-0.2, 0.7, N // 2), 0, 1), 2)[None, :] * np.clip(1 - (yy - 8) / 46, 0, 1)
    img = _mix(img, (0.25, 0.17, 0.09), 0.65 * run * (yy > 8) * ~win)
    return _mix(img, (0.16, 0.13, 0.10), np.clip((yy - 112) / 16, 0, 1) * 0.6)


def _t_hob():
    """Black enamel seen from above with four rings of spilt, burnt food."""
    r = np.random.default_rng(1103)
    xx, yy = C.grid()
    img = _plain((0.095, 0.095, 0.10), 1103, 0.12)
    for cx, cy, rad in ((33, 86, 17), (95, 86, 14), (33, 40, 14), (95, 40, 17)):
        d = np.hypot(xx - cx, (yy - cy) * 0.81)
        img = _mix(img, (0.28, 0.19, 0.11), np.exp(-((d - rad - 2) / 3.5) ** 2) * np.clip(0.45 + 0.6 * _noise(r, 16, 4), 0, 1))
        img[d < 7] = (0.20, 0.20, 0.21)
        img[np.abs(d - 7) < 1.2] = (0.34, 0.33, 0.32)
    return img


def _t_coffee():
    """Front of the coffee maker: steel band with brand plate, buttons and a red lamp; dark recess with dried drips."""
    r = np.random.default_rng(1104)
    xx, yy = C.grid()
    img = _plain((0.115, 0.115, 0.12), 1104, 0.10)
    band = (yy > 8) & (yy < 44)
    img[band] = _plain((0.46, 0.46, 0.46), 1105, 0.12)[band]
    img[(yy > 14) & (yy < 24) & (xx > 12) & (xx < 62)] = (0.12, 0.11, 0.11)
    img[(yy > 17) & (yy < 21) & (xx > 18) & (xx < 56)] = (0.66, 0.62, 0.52)
    for k, c in enumerate(((0.14, 0.14, 0.15), (0.14, 0.14, 0.15), (0.62, 0.10, 0.07))):
        img[np.hypot(xx - 78 - k * 17, yy - 20) < 5.2] = c
    img = _mix(img, (0.24, 0.16, 0.10), np.repeat(np.clip(r.normal(-0.3, 0.7, N // 8), 0, 1), 8)[None, :] * np.clip((yy - 60) / 50, 0, 1) * 0.8)
    return _mix(img, (0.30, 0.20, 0.12), np.where(yy > 112, 0.5 * np.clip(_noise(r, 8, 4) + 0.5, 0, 1), 0))


def _t_stall(base, wood=False):
    """Cubicle panel, 2 m across: laminate chipped along the edges, damp climbing from the floor. Pen marks at hand height in
    columns 20-60 only, so that doors cut from the other half stay clean."""
    r = np.random.default_rng(1106)
    xx, yy = C.grid()
    img = _plain(base, 1106, 0.05)
    img = _mix(img, base * 0.35 + 0.03, np.clip((yy - 104) / 24 + 0.35 * _noise(r, 16, 8), 0, 1) * 0.7 * (yy > 92))
    img = _mix(img, (0.60, 0.56, 0.48), np.where((yy < 3) | (yy > 125), np.clip(_noise(r, 8, 4) + 0.2, 0, 1), 0))
    for x0, y0, n, a in ((22, 52, 16, 0.5), (27, 58, 11, -0.9), (40, 60, 18, 0.2)):
        for t in range(n):
            img[int(y0 + 3 * math.sin(t * 0.9 + a)), int(x0 + t * math.cos(a)) % N] *= 0.45
    return img


def _t_ceramic():
    """Glazed china. Rows 0-95 clean with faint shine, 96-127 foot: yellow lime line at the floor."""
    r = np.random.default_rng(1107)
    xx, yy = C.grid()
    img = _plain((0.74, 0.74, 0.70), 1107, 0.04)
    img = _mul(img, 1 + 0.10 * np.exp(-((xx % 64 - 22) / 7.0) ** 2))
    img = _mix(img, (0.44, 0.36, 0.20), np.clip((yy - 104) / 24 + 0.35 * _noise(r, 16, 8), 0, 1) * 0.65 * (yy > 92))
    return img


def _t_bowl():
    """Basin seen from above (centre = drain): rust and lime run from the overflow into the drain."""
    r = np.random.default_rng(1108)
    xx, yy = C.grid()
    d = np.hypot(xx - 64, yy - 64) / 64
    img = _mul(_plain((0.70, 0.70, 0.66), 1108, 0.04), 0.72 + 0.34 * np.clip(d, 0, 1))
    img = _mix(img, (0.46, 0.33, 0.17), np.exp(-((xx - 64 + 2 * np.sin(yy / 5)) / 5.0) ** 2) * (yy < 66) * np.clip((yy - 14) / 50, 0, 1) * 0.65)
    img = _mix(img, (0.42, 0.34, 0.20), np.exp(-((d - 0.20) / 0.09) ** 2) * (0.55 + 0.3 * _noise(r, 8, 4)))
    img[d < 0.13] = (0.12, 0.12, 0.12)
    return img


def _t_soap(base, wood=False):
    """Soap bottle seen from the front: paper label with a drop, soap scum at the foot."""
    xx, yy = C.grid()
    img = _plain(base, 1109, 0.05)
    img[(xx > 22) & (xx < 106) & (yy > 40) & (yy < 104)] = (0.72, 0.70, 0.62)
    img[(np.hypot(xx - 64, yy - 78) < 14) | ((np.abs(xx - 64) < (yy - 48) * 0.5) & (yy > 48) & (yy < 76))] = base * 0.7
    return _mix(img, (0.62, 0.60, 0.52), np.clip((yy - 114) / 14, 0, 1) * 0.6)


TINT.update({"fridge": _t_fridge, "stall": _t_stall, "soap": _t_soap})
P.LIB.update({"v2_stove": _t_stove, "v2_hob": _t_hob, "v2_coffee": _t_coffee, "v2_ceramic": _t_ceramic, "v2_bowl": _t_bowl})


# ------------------------------------------------------------------ helpers
def _steel_bar(f, n, p, length, vertical=False, thick=0.018, out=0.040, mat="metal"):
    """Bar handle on two feet: a flat bridge, one closed shape."""
    a = length / 2
    prof = [(-a, 0), (-a, -out), (a, -out), (a, 0), (a - thick, 0), (a - thick, -out + thick * 0.8), (-a + thick, -out + thick * 0.8), (-a + thick, 0)]
    q, t = Quads(), thick / 2

    def at(u, v, s):
        return (s * t, v, u) if vertical else (u, v, s * t)
    for i in range(8):
        k = (i + 1) % 8
        (u0, v0), (u1, v1) = prof[i], prof[k]
        out_ = (0, u0 - u1, v1 - v0) if vertical else (v1 - v0, u0 - u1, 0)
        row = 66 if i == 1 else 20
        q.add([at(u0, v0, -1), at(u1, v1, -1), at(u1, v1, 1), at(u0, v0, 1)], [_px(u0 * N + 40, row), _px(u1 * N + 40, row), _px(u1 * N + 40, row + 6), _px(u0 * N + 40, row + 6)], out_)
    for s in (-1, 1):
        for c in ((0, 1, 6, 7), (1, 2, 5, 6), (2, 3, 4, 5)):
            q.add([at(*prof[i], s) for i in c], [_px(20 + prof[i][0] * 90, 30 + prof[i][1] * 90) for i in c], (s, 0, 0) if vertical else (0, 0, s))
    f.add(n, q.done(), p, sheet(mat), smooth=0, ao=False)


def _basin(f, n, cx, cy, h, rx, ry, power, rim, steps=((0.10, 0.84), (0.14, 0.50))):
    """Bowl hanging on the ring of points `rim` (hole of the worktop). steps: (depth, scale) of the rings below it."""
    rings = [rim] + [S.ring(cx, cy, h - dz, rx * k, ry * k, len(rim), power) for dz, k in steps]
    bowl = S.loft(rings, cap=False)
    bm = S.join(bowl)
    fc = bm.faces.new([next(v for v in bm.verts if (v.co - Vector(p)).length < 1e-4) for p in rings[-1]])
    bm.normal_update()
    for q in bm.faces:                       # seen from inside
        m = q.calc_center_median()
        want = Vector((cx - m.x, cy - m.y, 0.05)) if q is not fc else Vector((0, 0, 1))
        if q.normal.dot(want) < 0:
            q.normal_flip()
    f.add(n, _picture_uv(bm, (0, 0, 128, 128), (0, 1)), (0, 0, 0), P.M("v2_bowl"), smooth=40, ao=False)


def _tap(f, n, p, high=0.24, mat="chrome"):
    x, y, z = p
    f.add(n, _tube([(x, y, z), (x, y, z + high), (x, y - 0.085, z + high + 0.035), (x, y - 0.125, z + high - 0.015)], 0.015, 5), (0, 0, 0), sheet(mat), smooth=0, ao=False)
    f.add(n + "l", _tube([(x + 0.012, y, z + 0.11), (x + 0.075, y - 0.01, z + 0.14)], 0.010, 4), (0, 0, 0), sheet(mat), smooth=0, ao=False)


def tap(x, y, z, yaw=0.0):
    """Mixer tap of a kitchen basin. (x, y, z): foot on the worktop, the spout points to -Y."""
    _tap(F((x, y, z), yaw, "tap"), "t", (0, 0, 0), 0.18)


def soap(x, y, z, yaw=0.0, mat="plastic_teal"):
    """Pump bottle of hand soap; label and spout to -Y."""
    f = F((x, y, z), yaw, "soap")
    prof = [S.ring(0, 0, zz, r, r, 8, 4.0) for zz, r in ((0, 0.032), (0.078, 0.032), (0.092, 0.014))]
    f.add("b", _picture_uv(S.loft(prof)), (0, 0, 0), tint("soap", mat), smooth=0, ao=False)
    f.add("p", _tube([(0, 0, 0.088), (0, 0, 0.124), (0, -0.042, 0.118)], 0.007, 4), (0, 0, 0), sheet("plastic_white"), smooth=0, ao=False)


# ------------------------------------------------------------------ kitchen
def counter(x, y, yaw=0.0, length=2.4, d=0.62, h=0.9, mat="wood_light", top="metal", basins=()):
    """Row of cupboards. One door hangs low, one drawer is not pushed home. basins: local x of the wash basins."""
    f = F((x, y, 0), yaw, "counter")
    kick = 0.08 if h > 0.6 else 0.05
    body = _body(length - 0.02, d - 0.05, kick, h - 0.04, 0.10)
    if basins:
        body, lid = S.split_faces(body, lambda q: q.normal.z > 0.9)
        lid.free()
    f.add("base", body, (0, 0.02, 0), sheet(mat), smooth=0)
    f.add("kick", _block(length - 0.06, d - 0.12, kick), (0, 0.04, 0), P.M("black"), smooth=0)
    if basins:
        holes = [S.ring(cx, -0.03, h, 0.205, 0.145, 10, 3.0) for cx in basins]
        f.add("top", _planar(OLD._worktop(length + 0.04, d + 0.03, h, 0.045, holes), FACE), (0, 0, 0), sheet(top), smooth=0)
        for i, (cx, hole) in enumerate(zip(basins, holes)):
            _basin(f, "bowl%d" % i, cx, -0.03, h, 0.205, 0.145, 3.0, hole)
    else:
        f.add("top", S.move(_board(length + 0.04, d + 0.03, 0.045, 0.15, 0.0, 0.014), (0, 0, h - 0.0225)), (0, 0, 0), sheet(top), smooth=0)
    n = max(1, int(round(length / 0.62)))
    pw, face_h, yf = (length - 0.03) / n, h - 0.05 - kick, -d / 2 + 0.032
    knob = "chrome" if top in ("chrome", "white") else "metal"
    for i in range(n):
        cx, left = -length / 2 + 0.015 + pw * (i + 0.5), i % 2 == 1
        if h > 0.7:
            dr, pull = 0.15, 0.014 if i == n - 2 else 0.0
            f.add("w%d" % i, _front(pw - 0.014, dr, 0.022, DRAWER_ZONE), (cx, yf - pull, h - 0.055 - dr / 2), tint("front", mat), rot=(0, 0, 0.02 if pull else 0), smooth=0)
            _steel_bar(f, "hw%d" % i, (cx, yf - 0.010 - pull, h - 0.055 - dr / 2), 0.14, mat=knob)
            dh, roll = face_h - dr - 0.02, 0.008 if i == 0 else 0.0
            f.add("d%d" % i, _front(pw - 0.014, dh, 0.022, TALL_ZONE, left), (cx, yf, kick + dh / 2 - 0.002 * (i == 0)), tint("front", mat), rot=(0, roll, 0), smooth=0)
            _steel_bar(f, "hd%d" % i, (cx + (-1 if left else 1) * (pw / 2 - 0.055), yf - 0.010, kick + dh * 0.80), 0.14, True, mat=knob)
        else:
            f.add("d%d" % i, _front(pw - 0.014, face_h - 0.02, 0.022, DOOR_ZONE, left), (cx, yf, kick + face_h / 2), tint("front", mat), rot=(0, 0.006 * (i == 0), 0), smooth=0)
            _steel_bar(f, "hd%d" % i, (cx + (-1 if left else 1) * (pw / 2 - 0.055), yf - 0.010, kick + face_h / 2), 0.12, True, mat=knob)
    f.hit("c", (length, d, h), (0, 0, h / 2))


def fridge(x, y, yaw=0.0, mat="plastic_white", h=1.8):
    """Two doors; the lower one sags on its hinge."""
    f = F((x, y, 0), yaw, "fridge")
    split = h * 0.68
    f.add("body", _body(0.62, 0.575, 0.05, h, 0.20), (0, 0.037, 0), sheet(mat), smooth=0)
    art = tint("fridge", mat)
    for n, z0, z1, zone, roll in (("dt", split + 0.006, h - 0.003, (0, 0, 128, 41), 0.0), ("db", 0.072, split - 0.008, (0, 43, 128, 128), 0.004)):
        bm = _front(0.612, z1 - z0, 0.060, zone)
        f.add(n, bm, (0, -0.285, (z0 + z1) / 2), art, rot=(0, roll, 0), smooth=0)
    _steel_bar(f, "h1", (-0.240, -0.312, split + 0.20), 0.28, True, 0.028, 0.045, "chrome" if mat != "metal" else "metal_dark")
    _steel_bar(f, "h2", (-0.240, -0.312, split - 0.30), 0.44, True, 0.028, 0.045, "chrome" if mat != "metal" else "metal_dark")
    f.add("kick", _block(0.57, 0.50, 0.052), (0, 0.045, 0), P.M("black"), smooth=0)
    f.hit("c", (0.62, 0.65, h), (0, 0, h / 2))


def stove(x, y, yaw=0.0):
    """Gas stove: cast iron crosses over the burners, one knob turned on, a grease-stained front."""
    f = F((x, y, 0), yaw, "stove")
    steel, iron = sheet("metal"), sheet("metal_dark")
    f.add("body", _body(0.76, 0.57, 0.06, 0.872, 0.14), (0, 0.025, 0), steel, smooth=0)
    f.add("kick", _block(0.70, 0.50, 0.062), (0, 0.03, 0), P.M("black"), smooth=0)
    bm = S.move(S.box((0.78, 0.63, 0.030)), (0, 0, 0.885))
    bm.normal_update()
    lid, rest = S.split_faces(bm, lambda q: q.normal.z < 0.9)
    f.add("top", _picture_uv(lid, axes=(0, 1)), (0, 0, 0), P.M("v2_hob"), smooth=0)
    f.add("topr", _planar(rest, EDGE), (0, 0, 0), iron, smooth=0)
    f.add("bs", _planar(S.prism([(0.285, 0.895), (0.315, 0.895), (0.315, 1.06), (0.298, 1.06)], 0.78), FACE), (0, 0, 0), steel, smooth=0)
    for i, (dx, dy, r) in enumerate(((-0.19, -0.13, 0.115), (0.19, -0.13, 0.100), (-0.19, 0.14, 0.100), (0.19, 0.14, 0.115))):
        turn = 0.10 if i == 1 else 0.0
        for k in range(2):
            a = k * PI / 2 + turn
            c, s = math.cos(a) * r, math.sin(a) * r
            f.add("gr%d%d" % (i, k), _tube([(dx - c, dy - s, 0.900), (dx - c, dy - s, 0.924 + 0.001 * k), (dx + c, dy + s, 0.924 + 0.001 * k), (dx + c, dy + s, 0.900)], 0.010, 4, rows=EDGE), (0, 0, 0), iron, smooth=0, ao=False)
    front = _front(0.755, 0.80, 0.030, (0, 0, 128, 128))
    f.add("front", front, (0, -0.277, 0.468), P.M("v2_stove"), smooth=0)
    for i in range(5):
        k = S.lathe([(0.026, 0), (0.024, 0.014), (0.016, 0.030)], 6)
        k.transform(Matrix.Rotation(PI / 2, 4, "X") @ Matrix.Rotation(0.5 if i == 3 else 0.0, 4, "Z"))
        f.add("kn%d" % i, _wrap(k, (0, 0, 64, 64)), (-0.26 + i * 0.13, -0.291, 0.810), P.M("black"), smooth=0, ao=False)
    _steel_bar(f, "dh", (0, -0.291, 0.690), 0.58, False, 0.024, 0.045, "chrome")
    f.hit("c", (0.78, 0.62, 0.9), (0, 0, 0.45))


def wall_cabinet(x, y, z, yaw=0.0, w=1.2, h=0.7, d=0.35, mat="wood_light"):
    f = F((x, y, z), yaw, "wcab")
    f.add("b", _body(w, d - 0.03, 0, h, 0.08), (0, 0.015, 0), sheet(mat), smooth=0, ao=False)
    f.add("c", S.move(_board(w + 0.05, d + 0.03, 0.040, 0.3, 0, 0.014), (0, 0, h + 0.015)), (0, 0, 0), sheet(mat), smooth=0, ao=False)
    n = max(1, int(round(w / 0.48)))
    for i in range(n):
        left = i % 2 == 1
        cx = -w / 2 + w / n * (i + 0.5)
        f.add("d%d" % i, _front(w / n - 0.012, h - 0.02, 0.022, TALL_ZONE, left), (cx, -d / 2 + 0.008, h / 2 - 0.004 * (i == n - 1)), tint("front", mat), rot=(0, 0.008 * (i == n - 1), 0), smooth=0, ao=False)
        _steel_bar(f, "h%d" % i, (cx + (-1 if left else 1) * (w / n / 2 - 0.05), -d / 2 - 0.002, 0.14), 0.13, True, mat="metal_dark" if _base(mat).mean() > 0.5 else "metal")


def hood(x, y, z, yaw=0.0, w=2.0, d=0.9, mat="chrome"):
    """Sloped canopy on a rim; filters underneath, grease gathers on the rim."""
    f = F((x, y, z), yaw, "hood")
    f.add("c", _body(w, d, 0.08, 0.58, 0.12, (0.80, 0.55)), (0, 0, 0), sheet(mat), smooth=0, ao=False)
    f.add("r", _block(w + 0.04, d + 0.04, 0.10, 0.2), (0, 0, 0), sheet(mat), smooth=0, ao=False)
    f.add("g", S.move(_board(w - 0.12, d - 0.12, 0.02, face=LOW), (0, 0, -0.005)), (0, 0, 0), sheet("metal_dark"), smooth=0, ao=False)


def coffee_machine(x, y, z, yaw=0.0):
    f = F((x, y, z), yaw, "coffee")
    prof = [(-0.17, 0), (0.17, 0), (0.17, 0.42), (-0.15, 0.42), (-0.165, 0.27), (0.02, 0.25), (0.02, 0.06), (-0.17, 0.05)]
    bm = S.prism(prof, 0.36)
    front, rest = S.split_faces(bm, lambda q: not (q.normal.y < -0.5 and q.calc_area() > 0.03))
    rest = _planar(rest, FACE)
    f.add("b", rest, (0, 0, 0), sheet("black"), smooth=0, ao=False)
    f.add("f", _uv_cells(front, [(-0.18, 0.25, 0.18, 0.43, (0, 0, 128, 52)), (-0.18, 0.04, 0.18, 0.25, (0, 56, 128, 128))]), (0, 0, 0), P.M("v2_coffee"), smooth=0, ao=False)
    f.add("t", S.move(_board(0.35, 0.33, 0.025, 0.1), (0, 0.005, 0.432)), (0, 0, 0), sheet("chrome"), smooth=0, ao=False)
    f.add("g", S.move(_board(0.28, 0.13, 0.014, 0.4, face=LOW), (0, -0.095, 0.060)), (0, 0, 0), sheet("chrome"), smooth=0, ao=False)
    f.add("n", _block(0.16, 0.045, 0.05), (0, -0.08, 0.208), sheet("chrome"), smooth=0, ao=False)
    f.add("j", _wrap(S.lathe([(0.046, 0), (0.050, 0.05), (0.036, 0.095)], 7), (0, 0, 128, 64)), (-0.05, -0.09, 0.067), sheet("glass_dark"), smooth=0, ao=False)


# ------------------------------------------------------------------ bathroom
def sink(x, y, yaw=0.0, mirror=True):
    """Wash stand: a basin set on top, doors swollen by water. mirror: cabinet mirror on the wall behind."""
    f = F((x, y, 0), yaw, "sink")
    f.add("cab", _body(0.58, 0.42, 0.08, 0.752, 0.16), (0, 0.015, 0), sheet("plastic_white"), smooth=0)
    f.add("kick", _block(0.52, 0.36, 0.082), (0, 0.03, 0), P.M("black"), smooth=0)
    for sx in (-1, 1):
        f.add("d%d" % sx, _front(0.278, 0.62, 0.022, TALL_ZONE, sx > 0), (sx * 0.143, -0.204, 0.42), tint("front", "plastic_white"), rot=(0, 0.007 * (sx > 0), 0), smooth=0)
        _steel_bar(f, "h%d" % sx, (sx * 0.040, -0.214, 0.60), 0.12, True)
    hole = S.ring(0, -0.03, 0.7975, 0.176, 0.130, 10)
    f.add("top", _planar(OLD._worktop(0.64, 0.48, 0.7975, 0.045, [hole]), (4, 60)), (0, 0, 0), P.M("v2_ceramic"), smooth=0)
    bowl = S.loft([hole, S.ring(0, -0.03, 0.872, 0.226, 0.166, 10), S.ring(0, -0.03, 0.868, 0.200, 0.142, 10)], cap=False)
    f.add("bowl", _wrap(bowl, (0, 8, 128, 92)), (0, 0, 0), P.M("v2_ceramic"), smooth=35)
    _basin(f, "in", 0, -0.03, 0.868, 0.200, 0.142, 2.0, S.ring(0, -0.03, 0.868, 0.200, 0.142, 10))
    _tap(f, "tap", (0, 0.17, 0.795), 0.19)
    if mirror:
        _frame(f, "mir", 0.60, 0.76, 0.034, -0.022, -0.016, -0.008, 0.030, sheet("metal_dark"), P.M("v2_mirror"), (0, 0.20, 1.52))
    f.hit("c", (0.62, 0.46, 0.8), (0, 0, 0.4))


def toilet(x, y, yaw=0.0):
    """China bowl and tank; the lid sits crooked on its hinges."""
    f = F((x, y, 0), yaw, "toilet")
    china = P.M("v2_ceramic")
    foot = [S.ring(0, 0.06, 0.00, 0.125, 0.215, 10, 2.6), S.ring(0, 0.05, 0.06, 0.108, 0.198, 10, 2.4), S.ring(0, 0.02, 0.20, 0.110, 0.185, 10, 2.2),
            S.ring(0, -0.03, 0.350, 0.186, 0.250, 10), S.ring(0, -0.03, 0.387, 0.186, 0.250, 10)]
    f.add("bowl", _wrap(S.loft(foot), (0, 0, 128, 128)), (0, 0, 0), china, smooth=50)
    lid = S.loft([S.ring(0, -0.03, 0.388, 0.190, 0.252, 10), S.ring(0, -0.03, 0.412, 0.192, 0.254, 10), S.ring(0, -0.022, 0.432, 0.160, 0.215, 10)])
    f.add("lid", _wrap(lid, (0, 66, 128, 78)), (0, 0, 0), sheet("plastic_white"), rot=(0, 0.006, 0.02), smooth=0)
    f.add("tank", _body(0.39, 0.175, 0.395, 0.755, 0.05, (1.05, 1.05)), (0, 0.275, 0), china, smooth=0)
    f.add("tl", S.move(_board(0.43, 0.205, 0.036, 0.2, 0, 0.012), (0, 0, 0.772), (0, 0, 0.012)), (0, 0.272, 0), sheet("ceramic"), smooth=0)
    f.add("fl", _block(0.050, 0.030, 0.012), (0.03, 0.262, 0.789), sheet("chrome"), smooth=0)
    f.hit("c", (0.40, 0.66, 0.42), (0, 0.05, 0.21))


def bathtub(x, y, yaw=0.0, length=1.7, d=0.75, h=0.56, curtain_mat="fabric_beige"):
    """Built-in tub, back (+Y) and right end (+X) against a wall: taps and shower pipe at +X, a curtain pushed to the other end."""
    f = F((x, y, 0), yaw, "tub")
    china = P.M("v2_ceramic")
    body, lid = S.split_faces(_body(length - 0.03, d - 0.03, 0, h - 0.02, 0.12), lambda q: q.normal.z > 0.9)
    lid.free()
    f.add("body", body, (0, 0, 0), china, smooth=0)
    rx, ry = length / 2 - 0.075, d / 2 - 0.075
    rim = S.ring(0, 0, h, rx, ry, 16, 4.0)
    f.add("top", _planar(OLD._worktop(length, d, h, 0.045, [rim]), (4, 60)), (0, 0, 0), china, smooth=0)
    _basin(f, "in", 0, 0, h, rx, ry, 4.0, rim, ((0.12, 0.95), (0.34, 0.86), (0.40, 0.74)))
    steel, wall_x = sheet("chrome"), length / 2
    f.add("mix", _tube([(wall_x - 0.01, 0, h + 0.20), (wall_x - 0.09, 0, h + 0.20), (wall_x - 0.15, 0, h + 0.15)], 0.022, 6), (0, 0, 0), steel, smooth=0, ao=False)
    for sy in (-1, 1):
        f.add("kn%d" % sy, _block(0.05, 0.045, 0.045), (wall_x - 0.03, sy * 0.10, h + 0.18), steel, smooth=0, ao=False)
    f.add("pipe", _tube([(wall_x - 0.03, 0, h + 0.22), (wall_x - 0.03, 0, 1.98), (wall_x - 0.16, 0, 2.03), (wall_x - 0.22, 0, 1.97)], 0.011, 5), (0, 0, 0), steel, smooth=0, ao=False)
    f.add("head", _wrap(S.lathe([(0.058, 0), (0.054, 0.018), (0.016, 0.045)], 8), (0, 0, 128, 64)), (wall_x - 0.225, 0, 1.925), steel, rot=(0, 0.35, 0), smooth=0, ao=False)
    w, yf = 0.62, -d / 2 - 0.075
    cx, cy, _ = f.w((-length / 2 + w / 2 + 0.06, yf, 0))
    V2.curtain(cx, cy, yaw, w, 0.22, 1.95, curtain_mat)
    f.add("rail", _tube([(-length / 2 + w + 0.11, yf, 1.98), (length / 2, yf, 1.98)], 0.018, 5), (0, 0, 0), sheet("metal"), smooth=0, ao=False)
    f.add("rail2", _tube([(-length / 2 + 0.01, yf, 1.98), (-length / 2 + 0.01, d / 2, 1.98)], 0.018, 5), (0, 0, 0), sheet("metal"), smooth=0, ao=False)
    f.hit("c", (length, d, h), (0, 0, h / 2))


def shower(x, y, yaw=0.0, w=0.9, d=0.9, h=1.95):
    """Shower corner: walls behind (+Y) and on the left (-X), frosted glass on the other two sides, the sliding door half open."""
    f = F((x, y, 0), yaw, "shower")
    china, steel, dark = P.M("v2_ceramic"), sheet("chrome"), sheet("metal_dark")
    rim = S.ring(0, 0, 0.12, w / 2 - 0.07, d / 2 - 0.07, 12, 5.0)
    f.add("top", _planar(OLD._worktop(w, d, 0.12, 0.12, [rim]), (4, 60)), (0, 0, 0), china, smooth=0)
    _basin(f, "in", 0, 0, 0.12, w / 2 - 0.07, d / 2 - 0.07, 5.0, rim, ((0.04, 0.96), (0.05, 0.50)))

    def pane(n, width, p, turned):
        bm = _uv_cells(S.move(S.box((width, 0.014, h - 0.12)), (0, 0, h / 2 + 0.06)), [(-width / 2, 0.12, width / 2, h, (0, 0, 64, 128))])
        f.add(n, bm, p, P.M("glass_wall"), rot=(0, 0, PI / 2 if turned else 0), smooth=0, ao=False)
    half = w / 2
    pane("g1", d - 0.03, (half - 0.02, 0, 0), True)
    pane("g2", half, (half / 2 - 0.02, -d / 2 + 0.018, 0), False)
    pane("g3", half, (half / 2 - 0.09, -d / 2 + 0.048, 0), False)
    f.add("bar", _block(w, 0.055, 0.040), (0, -d / 2 + 0.032, h), dark, smooth=0, ao=False)
    f.add("bar2", _block(0.045, d - 0.06, 0.040), (half - 0.022, 0.03, h), dark, smooth=0, ao=False)
    f.add("post", _block(0.045, 0.055, h - 0.12), (half - 0.022, -d / 2 + 0.032, 0.12), dark, smooth=0, ao=False)
    f.add("post2", _block(0.030, 0.055, h - 0.12), (-half + 0.015, -d / 2 + 0.032, 0.12), dark, smooth=0, ao=False)
    _steel_bar(f, "h", (-0.055, -d / 2 + 0.010, 1.05), 0.22, True)
    yb = d / 2
    f.add("mix", _block(0.16, 0.06, 0.05), (-0.10, yb - 0.03, 1.05), steel, smooth=0, ao=False)
    f.add("pipe", _tube([(-0.10, yb - 0.03, 1.10), (-0.10, yb - 0.03, 1.98), (-0.10, yb - 0.16, 2.03), (-0.10, yb - 0.24, 1.97)], 0.011, 5), (0, 0, 0), steel, smooth=0, ao=False)
    f.add("head", _wrap(S.lathe([(0.075, 0), (0.070, 0.018), (0.016, 0.045)], 8), (0, 0, 128, 64)), (-0.10, yb - 0.245, 1.925), steel, rot=(0.35, 0, 0), smooth=0, ao=False)
    f.hit("c", (w, d, h), (0, 0, h / 2))


def towel_rail(x, y, z, yaw=0.0, mat="fabric_blue", w=0.60, drop=0.52):
    """Rail on the wall with one towel, pulled down further on the left. (x, y) on the wall, front = -Y."""
    f = F((x, y, z), yaw, "towel")
    f.add("r", _tube([(-w / 2, 0, 0), (-w / 2, -0.075, 0), (w / 2, -0.075, 0), (w / 2, 0, 0)], 0.011, 5), (0, 0, 0), sheet("chrome"), smooth=0, ao=False)
    prof = [(-0.098, -drop), (-0.098, 0.006), (-0.075, 0.024), (-0.052, 0.006), (-0.052, -drop * 0.7), (-0.064, -drop * 0.7), (-0.064, -0.012), (-0.086, -0.012), (-0.086, -drop)]
    f.add("t", _planar(S.prism(prof, w * 0.66), FACE), (-0.04, 0, 0), sheet(mat), rot=(0, 0.02, 0), smooth=0, ao=False)


def paper_roll(x, y, z, yaw=0.0):
    """Toilet paper on a hook, one sheet hanging. (x, y) on the wall, front = -Y."""
    f = F((x, y, z), yaw, "roll")
    f.add("h", _tube([(0.085, 0, 0.05), (0.085, -0.07, 0), (-0.07, -0.07, 0)], 0.008, 4), (0, 0, 0), sheet("chrome"), smooth=0, ao=False)
    roll = S.lathe([(0.052, -0.05), (0.052, 0.05)], 8)
    roll.transform(Matrix.Rotation(PI / 2, 4, "Y"))
    f.add("r", _planar(roll, FACE), (0, -0.07, 0), sheet("plastic_white"), smooth=0, ao=False)
    f.add("s", _block(0.095, 0.004, 0.13), (0, -0.120, -0.13), sheet("plastic_white"), smooth=0, ao=False)


def _panel(w, h, t, at=7.0):
    """Cubicle wall standing on z = 0: one drawing over the height, 2 m of it across. at: where in the drawing, in metres."""
    bm = S.move(S.box((w, t, h)), (0, 0, h / 2))
    q = Quads()
    for fc in bm.faces:
        n = tuple(round(c) for c in fc.normal)
        pts = [v.co.copy() for v in fc.verts]
        if n[1]:
            uv = [_px((p.x + at) * 64, 127 - p.z / h * 126) for p in pts]
        elif n[0]:
            uv = [_px(2 + (p.y / t + 0.5) * 3, 127 - p.z / h * 126) for p in pts]
        else:
            uv = [_px((p.x + at) * 64, 1 + (p.y / t + 0.5) * 1.5) for p in pts]
        q.add(pts, uv, n)
    bm.free()
    return q.done()


def stalls(x0, x1, front, back, n=4, pitch=1.1, w=0.9, mat="plastic_teal", ident="stall"):
    """Same layout, door markers and settings as furniture.stalls(); new drawings, square fittings."""
    f = F((0, 0, 0), 0, "stall")
    z0, z1, t = 0.15, 2.0, 0.036
    hz, skin, steel = z1 - z0, tint("stall", mat), sheet("metal")
    edges = [x0 - 0.01]
    for i in range(n):
        c = x0 + pitch * (i + 0.5)
        edges += [c - w / 2, c + w / 2]
    edges.append(x1 + 0.01)
    for i, (a, b) in enumerate(zip(edges[::2], edges[1::2])):
        f.add("f%d" % i, _panel(b - a, hz, t), ((a + b) / 2, front, z0), skin, smooth=0)
        f.hit("f%d" % i, (b - a, t, z1), ((a + b) / 2, front, z1 / 2))
        f.add("ft%d" % i, _body(0.055, 0.050, 0, z0 + 0.004, 0.06, (0.6, 0.6)), (min(max((a + b) / 2, a + 0.05), a + 0.12), front, 0), steel, smooth=0)
    for i in range(1, n + 1):
        px, d = x0 + pitch * i, back - front
        f.add("s%d" % i, _panel(d, hz, t), (px, front + d / 2 + 0.005, z0), skin, rot=(0, 0, PI / 2), smooth=0)
        f.hit("s%d" % i, (t, d, z1), (px, front + d / 2, z1 / 2))
    f.add("rail", S.move(_board(x1 - x0 + 0.02, 0.05, 0.045), ((x0 + x1) / 2, front, z1 + 0.018)), (0, 0, 0), steel, smooth=0)
    lw = w + 0.01                       # the leaf ends 5 mm inside the steel posts and the head rail: no slit to see through
    for i in range(n):
        c = x0 + pitch * (i + 0.5)
        for sx in (-1, 1):
            f.add("p%d%d" % (i, sx), S.move(_board(hz + 0.01, 0.056, 0.04, 0.2 * sx), (c + sx * (w / 2 + 0.02), front, (z0 + z1) / 2), UP), (0, 0, 0), steel, smooth=0)
        g = F((c, front, 0), 0, "door")
        leaf = [g.add("slab", _panel(lw, hz, 0.030, 6.55 if i % 4 == 1 else 7.5 + 0.05 * i), (0, 0, z0), skin, smooth=0)]
        for sy in (-1, 1):
            leaf.append(g.add("knob%d" % sy, S.move(S.box((0.050, 0.040, 0.075)), (lw / 2 - 0.07, sy * 0.034, 1.0)), (0, 0, 0), steel, smooth=0))
        name = "door_%s%d" % (ident, i + 1)
        OLD._hang(name, leaf, (c - lw / 2, front, 0), 0.0)
        P.CFG["doors"][name] = {"locked": False, "angle": -90.0, "to_scene": "", "prompt": "[E] Mở cửa", "hinge": -1, "width": round(lw, 3), "height": z1}


def hand_dryer(x, y, z, yaw=0.0):
    """(x, y) on the wall, z = middle of the body, front = -Y. The paint is gone where palms hit the button."""
    f = F((x, y, z), yaw, "dryer")
    f.add("b", _planar(S.prism([(0.01, -0.13), (0.01, 0.15), (-0.12, 0.15), (-0.165, 0.10), (-0.165, -0.06), (-0.13, -0.13)], 0.27), FACE), (0, 0, 0), sheet("metal"), smooth=0, ao=False)
    f.add("n", _wrap(S.lathe([(0.046, -0.055), (0.038, 0.02)], 7), (0, 0, 128, 64)), (0, -0.085, -0.130), sheet("metal_dark"), smooth=0, ao=False)
    f.add("p", _wrap(S.move(S.lathe([(0.036, 0), (0.030, 0.016)], 8), rot=(PI / 2, 0, 0)), (0, 0, 64, 64)), (0, -0.163, 0.03), P.M("black"), smooth=0, ao=False)


# ------------------------------------------------------------------ cooking line and bar
def hob(x, y, z, yaw=0.0):
    """Built-in gas hob on a worktop, four iron crosses."""
    f = F((x, y, z), yaw, "hob")
    bm = S.move(S.box((0.56, 0.48, 0.020)), (0, 0, 0.010))
    bm.normal_update()
    lid, rest = S.split_faces(bm, lambda q: q.normal.z < 0.9)
    f.add("t", _picture_uv(lid, axes=(0, 1)), (0, 0, 0), P.M("v2_hob"), smooth=0, ao=False)
    f.add("e", _planar(rest, EDGE), (0, 0, 0), sheet("metal_dark"), smooth=0, ao=False)
    for i, (dx, dy, r) in enumerate(((-0.14, -0.10, 0.085), (0.14, -0.10, 0.072), (-0.14, 0.11, 0.072), (0.14, 0.11, 0.085))):
        for k in range(2):
            a = k * PI / 2 + 0.08 * (i == 1)
            c, s = math.cos(a) * r, math.sin(a) * r
            f.add("g%d%d" % (i, k), _tube([(dx - c, dy - s, 0.020), (dx - c, dy - s, 0.042 + 0.001 * k), (dx + c, dy + s, 0.042 + 0.001 * k), (dx + c, dy + s, 0.020)], 0.009, 4, rows=EDGE), (0, 0, 0), sheet("metal_dark"), smooth=0, ao=False)


def _t_griddle():
    """Steel plate from above: burnt ring in the middle, scraper marks, grease channel in front."""
    r = np.random.default_rng(1310)
    xx, yy = C.grid()
    img = _plain((0.20, 0.195, 0.19), 1310, 0.10)
    img = _mix(img, (0.055, 0.045, 0.04), np.exp(-(((xx - 52) / 34) ** 2 + ((yy - 56) / 26) ** 2)) * np.clip(0.85 + 0.5 * _noise(r, 16, 8), 0, 1))
    img = _mix(img, (0.34, 0.33, 0.31), np.exp(-(((xx - 100) / 16) ** 2 + ((yy - 50) / 30) ** 2)) * 0.5)
    img[112:122, 6:122] = (0.05, 0.04, 0.03)
    return img


P.LIB["v2_griddle"] = _t_griddle


def griddle(x, y, yaw=0.0, w=1.5, d=0.75, h=0.9):
    """Flat-top grill of a diner kitchen on a steel cabinet, splash guard, five knobs."""
    f = F((x, y, 0), yaw, "Grill")
    f.add("b", _body(w - 0.02, d - 0.05, 0.10, h - 0.03, 0.16), (0, 0.02, 0), sheet("metal"), smooth=0)
    f.add("k", _block(w - 0.10, d - 0.14, 0.10), (0, 0.03, 0), P.M("black"), smooth=0)
    bm = S.move(S.box((w, d, 0.045)), (0, 0, h - 0.0075))
    bm.normal_update()
    lid, rest = S.split_faces(bm, lambda q: q.normal.z < 0.9)
    f.add("t", _picture_uv(lid, axes=(0, 1)), (0, 0, 0), P.M("v2_griddle"), smooth=0)
    f.add("e", _planar(rest, EDGE), (0, 0, 0), sheet("metal"), smooth=0)
    f.add("s", _planar(S.prism([(d / 2 - 0.03, h + 0.01), (d / 2, h + 0.01), (d / 2, h + 0.20), (d / 2 - 0.015, h + 0.20)], w), FACE), (0, 0, 0), sheet("metal"), smooth=0)
    for i in range(5):
        k = S.lathe([(0.028, 0), (0.026, 0.016), (0.017, 0.032)], 6)
        k.transform(Matrix.Rotation(PI / 2, 4, "X") @ Matrix.Rotation(0.6 if i == 1 else 0.0, 4, "Z"))
        f.add("n%d" % i, _wrap(k, (0, 0, 64, 64)), (-w / 2 + w * (i + 0.5) / 5, -d / 2 + 0.045, h - 0.11), P.M("black"), smooth=0, ao=False)
    for sx in (-1, 1):
        f.add("d%d" % sx, _front(w / 2 - 0.05, 0.50, 0.022, DOOR_ZONE, sx > 0), (sx * w / 4, -d / 2 + 0.036, 0.40), tint("front", "metal"), smooth=0)
        _steel_bar(f, "h%d" % sx, (sx * 0.06, -d / 2 + 0.026, 0.52), 0.16, True)
    f.hit("c", (w, d, h), (0, 0, h / 2))


def duct(x, y, z0, z1, s=0.4, mat="metal"):
    """Square air duct with two flanges."""
    f = F((x, y, 0), 0, "Vent")
    f.add("d", _body(s, s, z0, z1, 0.10), (0, 0, 0), sheet(mat), smooth=0, ao=False)
    for i, k in enumerate((0.25, 0.75)):
        f.add("f%d" % i, _block(s + 0.05, s + 0.05, 0.035), (0, 0, z0 + (z1 - z0) * k), sheet(mat), smooth=0, ao=False)


def shake_mixer(x, y, z, yaw=0.0):
    """Milkshake mixer: weighted foot, post, motor head, steel cup."""
    f = F((x, y, z), yaw, "shake")
    f.add("b", _planar(S.loft([S.ring(0, 0, zz, a, b, 8, 4.0) for zz, a, b in ((0, 0.095, 0.115), (0.022, 0.095, 0.115), (0.035, 0.075, 0.095))]), FACE), (0, 0, 0), sheet("plastic_teal"), smooth=0, ao=False)
    f.add("p", _tube([(0, 0.075, 0.03), (0, 0.070, 0.40)], 0.022, 5), (0, 0, 0), sheet("chrome"), smooth=0, ao=False)
    f.add("m", _planar(S.loft([S.ring(0, 0, zz, a, b, 8, 3.0) for zz, a, b in ((0.37, 0.050, 0.085), (0.40, 0.065, 0.105), (0.49, 0.060, 0.100), (0.53, 0.035, 0.070))]), FACE), (0, 0.01, 0), sheet("plastic_teal"), smooth=35, ao=False)
    f.add("s", _tube([(0, -0.045, 0.37), (0, -0.045, 0.20)], 0.008, 4), (0, 0, 0), sheet("chrome"), smooth=0, ao=False)
    f.add("c", _wrap(S.lathe([(0.038, 0.036), (0.050, 0.20), (0.046, 0.20), (0.040, 0.12)], 8), (0, 0, 128, 64)), (0, -0.045, 0), sheet("chrome"), smooth=0, ao=False)


def _t_pie():
    """From above: lattice crust, cherry filling, a darker rim."""
    r = np.random.default_rng(1311)
    xx, yy = C.grid()
    img = _plain((0.42, 0.08, 0.07), 1311, 0.12)
    img[((xx + yy) % 26 < 11) | ((xx - yy) % 26 < 11)] = (0.68, 0.46, 0.23)
    d = np.hypot(xx - 64, yy - 64)
    img[d > 50] = (0.60, 0.38, 0.18)
    return _mix(img, (0.30, 0.16, 0.08), np.clip(0.3 + 0.8 * _noise(r, 16, 8), 0, 0.5))


P.LIB["v2_pie"] = _t_pie


def pie_case(x, y, z, yaw=0.0, w=1.1, d=0.5, h=0.5):
    """Cake display on a counter, open to the front: chrome posts, glass shelf edge, five pies, one with a piece missing."""
    f = F((x, y, z), yaw, "PieCase")
    f.add("b", _block(w + 0.02, d + 0.02, 0.05), (0, 0, 0), sheet("chrome"), smooth=0, ao=False)
    f.add("t", _block(w, d, 0.035, 0.3, 0.012), (0, 0, h - 0.035), sheet("chrome"), smooth=0, ao=False)
    f.add("k", S.move(_board(w - 0.04, h - 0.08, 0.016, 0.1), (0, d / 2 - 0.02, h / 2 + 0.005), (PI / 2, 0, 0)), (0, 0, 0), sheet("plastic_white"), smooth=0, ao=False)
    f.add("s", S.move(_board(w - 0.04, d - 0.10, 0.018), (0, 0.02, 0.255)), (0, 0, 0), sheet("plastic_white"), smooth=0, ao=False)
    for sx in (-1, 1):
        for sy in (-1, 1):
            f.add("p%d%d" % (sx, sy), _tube([(sx * (w / 2 - 0.02), sy * (d / 2 - 0.02), 0.04), (sx * (w / 2 - 0.02), sy * (d / 2 - 0.02), h - 0.02)], 0.014, 4), (0, 0, 0), sheet("chrome"), smooth=0, ao=False)
    for i, (px, pz, cut) in enumerate(((-0.34, 0.05, 0), (0.0, 0.05, 2), (0.34, 0.05, 0), (-0.20, 0.264, 0), (0.24, 0.264, 3))):
        n, q = 10, Quads()
        for j in range(n - cut):
            a, b = 2 * PI * j / n - 2.0, 2 * PI * (j + 1) / n - 2.0
            A, B = (math.cos(a), math.sin(a)), (math.cos(b), math.sin(b))
            q.add([(0, 0, 0.058), (A[0] * 0.13, A[1] * 0.13, 0.050), (B[0] * 0.13, B[1] * 0.13, 0.050)], [_px(64, 64), _px(64 + 62 * A[0], 64 - 62 * A[1]), _px(64 + 62 * B[0], 64 - 62 * B[1])], (0, 0, 1))
            q.add([(A[0] * 0.13, A[1] * 0.13, 0.050), (B[0] * 0.13, B[1] * 0.13, 0.050), (B[0] * 0.105, B[1] * 0.105, 0.0), (A[0] * 0.105, A[1] * 0.105, 0.0)], [_px(2, 2), _px(20, 2), _px(20, 8), _px(2, 8)], (A[0] + B[0], A[1] + B[1], 0))
        if cut:
            for a, s in ((-2.0, 1), (2 * PI * (n - cut) / n - 2.0, -1)):
                q.add([(0, 0, 0), (math.cos(a) * 0.105, math.sin(a) * 0.105, 0), (math.cos(a) * 0.13, math.sin(a) * 0.13, 0.050), (0, 0, 0.058)], [_px(64, 64), _px(74, 64), _px(76, 56), _px(64, 56)], (math.sin(a) * s, -math.cos(a) * s, 0))
        f.add("pie%d" % i, q.done(), (px, 0.0, pz), P.M("v2_pie"), smooth=0, ao=False)


def ledge(x, y, z, yaw=0.0, w=2.0, d=0.35, mat="chrome"):
    """Serving board in a wall opening. z = middle of the board."""
    F((x, y, z), yaw, "Sill").add("b", _board(w, d, 0.05, 0.1, 0.0, 0.014), (0, 0, 0), sheet(mat), smooth=0, ao=False)
