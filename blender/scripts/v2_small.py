"""Group 6 of the new props: posters and small things, at most 120 triangles each. Loaded by props_v2.py."""
import math
import random

import bmesh
import numpy as np

import common as C
import props as P
import shapes as S
from props import F
from props_v2 import EDGE, FACE, LOW, N, PI, TINT, Quads, _bend, _frame, _mix, _mul, _noise, _picture_uv, _plain, _planar, _px, _tube, _uvl, _wrap, _write, sheet, tint

ITEMS = ("cup", "bottle", "can", "tumbler", "shoes", "clothes", "trash_bin", "trash_bag", "paper", "crumpled", "poster", "cable", "ashtray", "photo", "phone", "desk_phone", "pay_phone", "knife", "jewel_box", "perfume", "splat")


# ------------------------------------------------------------------ drawings
def _t_mug(base, wood=False):
    """Wrapped: a band of colour, a coffee drip below the rim; the last rows are the coffee inside."""
    xx, yy = C.grid()
    img = _plain(base, 1501, 0.04)
    img = _mul(img, 0.84 + 0.22 * np.sin(xx / N * 2 * PI))
    img[(yy > 62) & (yy < 78)] = base * 0.45 if base.mean() > 0.5 else np.array((0.62, 0.58, 0.50))
    img[(np.abs(xx - 74) < 3) & (yy > 16) & (yy < 56)] = (0.32, 0.19, 0.10)
    img[yy < 18] = (0.13, 0.075, 0.045)
    return img


def _t_bottle(base, wood=False):
    """Wrapped: black cap, neck, shoulder with a streak of light, liquid level, cream label with a frame."""
    xx, yy = C.grid()
    img = _plain(base * 0.75, 1502, 0.05)
    img = _mul(img, 0.72 + 0.50 * np.exp(-((xx % 64 - 20) / 6.0) ** 2))
    img[yy > 58] *= 0.66
    img[yy < 13] = (0.06, 0.055, 0.05)
    lab = (yy > 66) & (yy < 104)
    img[lab] = np.array((0.66, 0.59, 0.43))
    img[lab & ((yy < 69) | (yy > 101))] = (0.34, 0.10, 0.07)
    for x0 in (8, 72):
        img[(yy > 75) & (yy < 83) & (xx > x0) & (xx < x0 + 44) & ((xx - x0) % 9 < 6)] = (0.20, 0.13, 0.09)
        img[(yy > 89) & (yy < 92) & (xx > x0 + 6) & (xx < x0 + 36)] = (0.34, 0.25, 0.17)
    return img


def _t_can(base, wood=False):
    """Wrapped: steel rims, colour with a slanted white band and an oval."""
    xx, yy = C.grid()
    img = _plain(base, 1503, 0.04)
    img[(np.abs(yy - 64 + 14 * np.sin(xx / N * 2 * PI)) < 9)] = (0.68, 0.66, 0.60)
    for cx in (32, 96):
        d = np.hypot((xx - cx) / 15, (yy - 62) / 24)
        img[d < 1.0] = (0.68, 0.66, 0.60)
        img[d < 0.78] = base * 0.55
    img = _mul(img, 0.74 + 0.42 * np.exp(-((xx % 64 - 18) / 9.0) ** 2))
    img[(yy < 12) | (yy > 117)] = (0.50, 0.50, 0.50)
    return img


def _t_tumbler():
    """Wrapped: pale glass above, whisky in the lower half, thick foot, fingerprints."""
    r = np.random.default_rng(1504)
    xx, yy = C.grid()
    img = np.ones((N, N, 3)) * C.col((0.42, 0.47, 0.49))
    img[yy < 9] = (0.66, 0.71, 0.72)
    img[yy > 66] = (0.48, 0.26, 0.09)
    img[(yy > 66) & (yy < 72)] = (0.66, 0.42, 0.18)
    img[yy > 113] = (0.56, 0.60, 0.60)
    img = _mul(img, 0.80 + 0.42 * np.exp(-((xx % 42 - 12) / 4.5) ** 2))
    return _mix(img, (0.60, 0.64, 0.64), np.where(yy < 62, np.clip(_noise(r, 16, 8) - 0.1, 0, 1) * 0.5, 0))


def _t_shoe(base, wood=False):
    """Seen from the side, toe on the left: sole, welt, toe cap seam, laces; the last rows are plain leather for the top."""
    r = np.random.default_rng(1505)
    xx, yy = C.grid()
    b = np.maximum(base, 0.07)
    img = _plain(b, 1505, 0.14)
    img[yy > 104] = (0.045, 0.040, 0.038)
    img[(yy > 100) & (yy <= 104)] = (0.33, 0.28, 0.21)
    img[(np.abs(xx - 34 - 5 * np.sin(yy / 16)) < 2) & (yy < 100)] = b * 0.35
    img[(np.abs(xx - 104) < 2) & (yy < 100)] = b * 0.35
    img = _mix(img, b * 2.4 + 0.05, np.exp(-(((xx - 20) / 9) ** 2 + ((yy - 66) / 8) ** 2)) * 0.8)
    img = _mix(img, (0.30, 0.25, 0.19), np.clip((yy - 78) / 24 + 0.5 * _noise(r, 16, 8), 0, 1) * 0.45 * (yy < 101))
    return img


def _t_laces(base=None, wood=False):
    """Shoe from above, toe on top."""
    xx, yy = C.grid()
    img = _plain((0.085, 0.075, 0.07), 1506, 0.12)
    for k in range(4):
        img[(np.abs(yy - 52 - k * 11 - np.abs(xx - 64) * 0.18) < 2.5) & (np.abs(xx - 64) < 30)] = (0.44, 0.40, 0.33)
    img[(np.hypot((xx - 64) / 34, (yy - 112) / 17) < 1)] = (0.02, 0.02, 0.02)
    return img


def _t_rag(base, wood=False):
    """Crumpled cloth: folds as soft bands, a hem, damp patch."""
    r = np.random.default_rng(1507)
    xx, yy = C.grid()
    w = xx * 0.9 + yy * 0.45 + 14 * np.sin(yy / 15.0) + 9 * np.sin(xx / 11.0)
    img = _mul(np.ones((N, N, 3)) * base, 0.92 + 0.26 * np.sin(w / 7.5) + r.normal(0, 0.03, (N, N)))
    img[np.abs((w % 94) - 4) < 1.6] *= 0.55
    return _mix(img, base * 0.35, np.exp(-(((xx - 84) / 20) ** 2 + ((yy - 50) / 15) ** 2)) * 0.7)


def _t_bin(base, wood=False):
    """Waste bin: punched holes in a grid, a dented shiny edge, a bag folded over the rim."""
    xx, yy = C.grid()
    img = _plain(base, 1508, 0.08)
    img[(yy > 34) & (yy < 108) & ((xx % 8 - 3.5) ** 2 + (yy % 9 - 4) ** 2 < 5.5)] = base * 0.22
    rim = yy < 20 + 4 * np.sin(xx / 5.0)
    img[rim] = (np.array((0.105, 0.105, 0.11)) * (1 + 0.5 * np.sin(xx / 2.6))[:, :, None])[rim]
    img[yy > 118] = base * 0.45
    return img


def _t_bag():
    """Black bin liner: sharp glints along the folds that run to the knot."""
    r = np.random.default_rng(1509)
    xx, yy = C.grid()
    img = np.ones((N, N, 3)) * C.col((0.060, 0.060, 0.064))
    w = xx + 10 * np.sin(yy / 17.0) + 6 * _noise(r, 16, 8)
    img += (0.17 * np.clip(np.sin(w / 4.2) - 0.72, 0, 1) * (1.3 - yy / N))[:, :, None] * 2.2
    return _mix(img, (0.16, 0.14, 0.11), np.clip((yy - 104) / 24, 0, 1) * 0.6)


def _t_paper():
    """Top sheet: heading, paragraphs, a stamp, coffee ring. The four outer pixels are the plain edge of the stack."""
    xx, yy = C.grid()
    img = _plain((0.72, 0.70, 0.64), 1510, 0.03)
    img[14:20, 18:70] = (0.16, 0.16, 0.18)
    for k, w in enumerate((88, 92, 80, 90, 46, 0, 90, 84, 92, 60)):
        img[30 + k * 8:33 + k * 8, 18:18 + w] = (0.42, 0.42, 0.44)
    img[(np.abs(np.hypot(xx - 92, yy - 96) - 15) < 1.8)] = (0.46, 0.30, 0.17)
    img[104:116, 22:50] = (0.56, 0.22, 0.20)
    img[107:113, 25:47] = (0.72, 0.66, 0.60)
    return img


def _t_waste():
    """Crumpled sheet: facets of light and shadow, bits of text."""
    r = np.random.default_rng(1511)
    xx, yy = C.grid()
    tone = np.sign(np.sin((xx + yy * 0.6) / 7.0) + np.sin((yy - xx * 0.5) / 9.0)) * 0.10
    img = _mul(np.ones((N, N, 3)) * C.col((0.66, 0.64, 0.58)), 1 + tone + 0.08 * _noise(r, 16, 8))
    img[(yy % 14 < 2) & (_noise(r, 16, 8) > 0.05)] = (0.34, 0.34, 0.36)
    return img


def _frame_dirt(img, seed):
    """Sun-bleached print with a worn white edge and one crease."""
    r = np.random.default_rng(seed)
    xx, yy = C.grid()
    edge = np.minimum(np.minimum(xx, 127 - xx), np.minimum(yy, 127 - yy))
    img = np.where((edge < 5)[:, :, None], np.array((0.64, 0.60, 0.50)), img)
    img = _mix(img, (0.40, 0.31, 0.20), np.clip(1 - edge / 10, 0, 1) * np.clip(_noise(r, 32, 8) + 0.3, 0, 1) * 0.6)
    crease = np.abs(yy - 66 - 2 * np.sin(xx / 20)) < 0.8
    return _mul(img, np.where(crease, 1.28, 1.0) + r.normal(0, 0.02, (N, N)))


def _t_poster_a():
    """Sailing boat at sea under an evening sun."""
    xx, yy = C.grid()
    k = np.clip(yy / 74, 0, 1)[:, :, None]
    img = np.array((0.30, 0.34, 0.40)) * (1 - k) + np.array((0.72, 0.52, 0.34)) * k
    img[np.hypot(xx - 92, yy - 50) < 10] = (0.88, 0.74, 0.46)
    sea = yy > 74
    img[sea] = (np.array((0.14, 0.25, 0.30)) * (1.3 - 0.4 * yy / N)[:, :, None])[sea]
    img[sea & (np.sin(yy * 0.55 + 1.2 * np.sin(xx / 12)) > 0.45) & (np.abs(xx - 92) < 6 + (yy - 74) * 0.4)] = (0.74, 0.58, 0.38)
    img[(yy > 20) & (yy < 76) & (xx < 50) & (xx > 50 - (yy - 20) * 0.60)] = (0.80, 0.75, 0.64)
    img[(yy > 28) & (yy < 76) & (xx > 54) & (xx < 54 + (yy - 28) * 0.42)] = (0.62, 0.27, 0.20)
    img[(np.abs(xx - 52) < 1.5) & (yy > 16) & (yy < 80)] = (0.16, 0.11, 0.08)
    img[(yy >= 79) & (yy < 90) & (xx > 18 + (yy - 79) * 0.9) & (xx < 84 - (yy - 79) * 1.3)] = (0.20, 0.11, 0.08)
    return _frame_dirt(img, 1520)


def _t_poster_b():
    """City skyline at night with a big moon, lit windows and their reflection in a river."""
    r = np.random.default_rng(1521)
    xx, yy = C.grid()
    img = np.array((0.10, 0.12, 0.24))[None, None, :] + np.array((0.32, 0.17, 0.14))[None, None, :] * np.clip(yy / 84, 0, 1)[:, :, None]
    img[np.hypot(xx - 30, (yy - 28) * 1.4) < 13] = (0.80, 0.77, 0.64)
    x = 0
    while x < N:
        w, h = int(r.integers(2, 4)) * 8 + 2, int(r.integers(24, 62))
        img[88 - h:88, x:x + w] = np.array((0.050, 0.055, 0.085)) * r.uniform(0.8, 1.6)
        for a in range(x + 3, min(N, x + w) - 4, 8):            # few big windows: small ones blink from 2 m on
            for b in range(93 - h, 82, 9):
                if r.random() < 0.45:
                    img[b:b + 5, a:a + 4] = (0.66, 0.50, 0.25)
        x += w
    water = yy >= 88
    img[88:] = img[87:47:-1] * np.array((0.55, 0.60, 0.72))
    img[water & (yy % 12 < 4)] *= 0.72
    return _frame_dirt(img, 1522)


def _t_poster_c():
    """A music cassette on a striped ground."""
    xx, yy = C.grid()
    img = np.where((((xx + yy) // 14) % 2 == 0)[:, :, None], (0.60, 0.33, 0.19), (0.66, 0.46, 0.26)).astype(float)
    body = (xx > 20) & (xx < 108) & (yy > 30) & (yy < 98)
    img[(xx > 24) & (xx < 112) & (yy > 35) & (yy < 103)] *= 0.55
    img[body] = (0.11, 0.11, 0.12)
    lab = (xx > 27) & (xx < 101) & (yy > 37) & (yy < 80)
    img[lab] = (0.72, 0.67, 0.54)
    img[lab & (yy > 49) & (yy < 54)] = (0.58, 0.16, 0.12)
    img[lab & (yy >= 54) & (yy < 58)] = (0.18, 0.32, 0.34)
    img[(xx > 40) & (xx < 88) & (yy > 60) & (yy < 76)] = (0.15, 0.13, 0.12)
    for cx in (50, 78):
        d = np.hypot(xx - cx, yy - 68)
        img[d < 6.5] = (0.76, 0.73, 0.65)
        img[d < 3] = (0.10, 0.10, 0.10)
    img[(yy > 84) & (yy < 98) & (np.abs(xx - 64) < 22 + (yy - 84) * 0.4)] = (0.19, 0.19, 0.20)
    return _frame_dirt(img, 1523)


def _t_ash():
    """Ashtray filling, top 96 rows: grey ash, burnt spots, old butts. Below: cigarette paper, then filter."""
    r = np.random.default_rng(1530)
    xx, yy = C.grid()
    img = _mul(np.ones((N, N, 3)) * C.col((0.30, 0.29, 0.28)), 1 + 0.5 * _noise(r, 16, 8) + r.normal(0, 0.08, (N, N)))
    for cx, cy, a in ((40, 30, 0.5), (84, 40, 2.2), (60, 68, 1.2)):
        along = (xx - cx) * np.cos(a) + (yy - cy) * 1.33 * np.sin(a)
        off = np.abs((yy - cy) * 1.33 * np.cos(a) - (xx - cx) * np.sin(a))
        img[(np.abs(along) < 20) & (off < 7)] = (0.66, 0.64, 0.58)
        img[(along > 2) & (along < 20) & (off < 7)] = (0.62, 0.38, 0.18)
        img[(along < -15) & (along > -22) & (off < 7)] = (0.06, 0.06, 0.06)
    img[96:112] = (0.72, 0.70, 0.64)
    img[112:] = (0.62, 0.38, 0.18)
    return img


def _t_photo():
    """Old photograph: two people side by side at the water, far enough away that no face can be read."""
    xx, yy = C.grid()
    k = np.clip(yy / 60, 0, 1)[:, :, None]
    img = np.array((0.62, 0.54, 0.40)) * (1 - k) + np.array((0.78, 0.68, 0.48)) * k
    img[yy > 58] = (0.42, 0.42, 0.36)
    img[(yy > 58) & (yy % 7 < 2) & (yy < 88)] = (0.56, 0.53, 0.43)
    img[yy > 88 + 2 * np.sin(xx / 12)] = (0.46, 0.38, 0.26)
    for cx, top, coat, hair in ((48, 30, (0.12, 0.11, 0.11), (0.09, 0.07, 0.06)), (80, 38, (0.62, 0.56, 0.47), (0.19, 0.12, 0.08))):
        img[(np.abs(xx - cx) < 7) & (yy > top + 50) & (yy < 112)] = (0.15, 0.14, 0.14)
        img[(np.abs(xx - cx) < 10 + (yy - top - 18) * 0.10) & (yy > top + 18) & (yy < top + 56)] = coat
        img[((xx - cx) / 9) ** 2 + ((yy - top - 9) / 10) ** 2 < 1] = hair
        img[((xx - cx) / 6) ** 2 + ((yy - top - 12) / 7) ** 2 < 1] = (0.60, 0.45, 0.33)
    return _frame_dirt(img, 1531)


def _family(people, ground=(0.34, 0.42, 0.24), sky=(0.66, 0.66, 0.60), seed=1540):
    """Colour photograph of people in front of a garden: (x, top, size, coat, hair, tail). No readable face, a smile at most."""
    xx, yy = C.grid()
    img = np.ones((N, N, 3)) * C.col(sky) * (0.86 + 0.2 * yy / N)[:, :, None]
    img[yy > 78 + 3 * np.sin(xx / 9)] = ground
    img[(yy < 78) & (yy > 48 + 8 * np.sin(xx / 7 + 1) + 5 * np.sin(xx / 3.1))] = np.array(ground) * 0.72
    for cx, top, k, coat, hair, tail in people:
        u, v = (xx - cx) / k, (yy - top) / k
        img[(np.abs(u) < 15 + (v - 30) * 0.16) & (v > 30)] = coat
        if tail:
            img[(((u - 13) / 5) ** 2 + ((v - 16) / 12) ** 2) < 1] = hair
        img[(u / 13) ** 2 + ((v - 13) / 14) ** 2 < 1] = hair
        img[(np.abs(u) < 4) & (v > 24) & (v < 33)] = (0.66, 0.47, 0.36)
        img[(u / 9.5) ** 2 + ((v - 17) / 11) ** 2 < 1] = (0.78, 0.58, 0.45)
        img[(np.abs(np.abs(u) - 4) < 1.5) & (np.abs(v - 15) < 1.2)] = (0.16, 0.11, 0.09)
        img[(np.abs(u) < 4) & (np.abs(v - 23 + (u / 4) ** 2 * 1.6) < 0.9)] = (0.55, 0.22, 0.20)
    return _frame_dirt(img, seed)


_BLACK, _PINK, _MUM, _DAD, _WHITE = (0.07, 0.06, 0.065), (0.80, 0.42, 0.52), (0.58, 0.30, 0.30), (0.24, 0.27, 0.22), (0.84, 0.82, 0.76)


def _t_award():
    """School certificate: red border, a ribbon, lines of writing nobody can read from here."""
    xx, yy = C.grid()
    img = np.ones((N, N, 3)) * C.col((0.86, 0.80, 0.62))
    d = np.minimum(np.minimum(xx, 127 - xx), np.minimum(yy, 127 - yy))
    img[(d > 5) & (d < 11)] = (0.62, 0.16, 0.13)
    img[(d > 13) & (d < 15)] = (0.66, 0.50, 0.20)
    img[(np.abs(yy - 32) < 5) & (np.abs(xx - 64) < 36)] = (0.58, 0.14, 0.12)
    for y, w in ((52, 38), (64, 30), (76, 34)):
        img[(np.abs(yy - y) < 1.6) & (np.abs(xx - 64) < w)] = (0.30, 0.26, 0.22)
    img[np.hypot(xx - 94, yy - 96) < 10] = (0.74, 0.17, 0.13)
    img[np.hypot(xx - 94, yy - 96) < 5] = (0.84, 0.64, 0.24)
    return _frame_dirt(img, 1549)


# the family of Alice and Beatrice. Beatrice is in every one, Alice only at the edge of the last, half cut off
P.LIB.update({"v2_bea_child": lambda: _family([(64, 30, 1.5, _PINK, _BLACK, True)], seed=1541),
              "v2_bea_school": lambda: _family([(64, 26, 1.6, _WHITE, _BLACK, True)], (0.45, 0.40, 0.34), (0.50, 0.60, 0.70), 1542),
              "v2_bea_parents": lambda: _family([(28, 22, 1.25, _MUM, _BLACK, False), (100, 14, 1.3, _DAD, _BLACK, False), (64, 46, 1.2, _PINK, _BLACK, True)], seed=1543),
              "v2_bea_birthday": lambda: _family([(38, 20, 1.3, _MUM, _BLACK, False), (82, 36, 1.35, (0.86, 0.72, 0.36), _BLACK, True)], (0.44, 0.24, 0.18), (0.56, 0.40, 0.30), 1544),
              "v2_family": lambda: _family([(30, 26, 1.1, _MUM, _BLACK, False), (82, 18, 1.2, _DAD, _BLACK, False), (56, 50, 1.0, _PINK, _BLACK, True), (126, 46, 1.05, (0.36, 0.42, 0.50), _BLACK, False)], seed=1545),
              "v2_award": _t_award})


TINT.update({"mug": _t_mug, "bottle": _t_bottle, "can": _t_can, "shoe": _t_shoe, "rag": _t_rag, "bin": _t_bin})
P.LIB.update({"v2_tumbler": _t_tumbler, "v2_laces": _t_laces, "v2_bag": _t_bag, "v2_paper": _t_paper, "v2_waste": _t_waste,
              "v2_poster_a": _t_poster_a, "v2_poster_b": _t_poster_b, "v2_poster_c": _t_poster_c,
              "v2_ash": _t_ash, "v2_photo": _t_photo})


# ------------------------------------------------------------------ tableware
def cup(x, y, z, mat="plastic_white"):
    f = F((x, y, z), (x * 97 + y * 53) % 360, "cup")
    f.add("c", _wrap(S.lathe([(0.031, 0), (0.040, 0.045), (0.041, 0.092), (0.035, 0.092), (0.033, 0.074)], 7), (0, 18, 128, 128)), (0, 0, 0), tint("mug", mat), smooth=0, ao=False)
    f.add("h", _wrap(_tube([(0.037, 0, 0.076), (0.066, 0, 0.066), (0.060, 0, 0.034), (0.037, 0, 0.028)], 0.0075, 3), (0, 90, 128, 120)), (0, 0, 0), tint("mug", mat), smooth=0, ao=False)
    f.add("k", _picture_uv(S.loft([S.ring(0, 0, 0.070, 0.033, 0.033, 7), S.ring(0, 0, 0.076, 0.033, 0.033, 7)]), (0, 2, 128, 14), (0, 1)), (0, 0, 0), tint("mug", mat), smooth=0, ao=False)


def bottle(x, y, z, mat="leather_brown", h=0.29, r=0.038):
    """Liquor bottle, label drawn on."""
    f = F((x, y, z), (x * 97 + y * 53) % 360, "bottle")
    prof = [(r * 0.94, 0), (r, 0.012), (r, h * 0.56), (r * 0.44, h * 0.74), (r * 0.38, h * 0.90), (r * 0.48, h * 0.90), (r * 0.46, h)]
    f.add("b", _wrap(S.lathe(prof, 8), (0, 0, 128, 128)), (0, 0, 0), tint("bottle", mat), smooth=40, ao=False)


def can(x, y, z, mat="plastic_red", lying=False, yaw=0.0):
    """Beer can, 0.33 l. A lying one has been squeezed."""
    f = F((x, y, z + (0.033 if lying else 0)), yaw, "can")
    bm = S.lathe([(0.026, 0), (0.033, 0.010), (0.033, 0.060), (0.033, 0.108), (0.027, 0.120)], 8)
    if lying:
        _bend(bm, lambda a, b, c: (-a * 0.30 * (abs(c - 0.060) < 0.01), -b * 0.22 * (abs(c - 0.060) < 0.01), 0))
    f.add("b", _wrap(bm, (0, 0, 128, 128)), (0, 0, 0), tint("can", mat), rot=(PI / 2, 0, 0) if lying else (0, 0, 0), smooth=0, ao=False)


def tumbler(x, y, z):
    """Small drinking glass, half full."""
    f = F((x, y, z), 0, "glass")
    f.add("g", _wrap(S.lathe([(0.027, 0), (0.034, 0.078), (0.030, 0.078), (0.028, 0.040)], 8), (0, 0, 128, 128)), (0, 0, 0), P.M("v2_tumbler"), smooth=0, ao=False)
    f.add("w", _picture_uv(S.loft([S.ring(0, 0, zz, 0.028, 0.028, 8) for zz in (0.036, 0.042)]), (0, 74, 128, 108), (0, 1)), (0, 0, 0), P.M("v2_tumbler"), smooth=0, ao=False)


# ------------------------------------------------------------------ clothes and waste
def shoes(x, y, yaw=0.0, mat="leather_black", z=0.0):
    """One shoe, toe at -Y: waisted sole, heel, drawn laces."""
    f = F((x, y, z), yaw, "shoe")
    prof = [(-0.145, 0.0), (0.135, 0.0), (0.140, 0.055), (0.125, 0.095), (0.040, 0.098), (-0.010, 0.066), (-0.095, 0.052), (-0.140, 0.030)]
    rings = []
    for sx, k in ((-1, 0), (-1, 1), (1, 1), (1, 0)):
        ring = []
        for a, b in prof:
            wide = 0.047 - 0.010 * math.exp(-((a - 0.02) / 0.045) ** 2) - (0.014 if b > 0.03 else 0) * (1 - k) - 0.017 * (a < -0.12)
            ring.append((sx * wide * (1.0 if k == 0 else 0.62), a, b + (0.004 if k and b > 0.03 else 0)))
        rings.append(ring)
    bm = S.loft(rings)
    bm.normal_update()
    side, top = S.split_faces(bm, lambda q: q.normal.z > 0.35)
    f.add("s", _picture_uv(side, (0, 0, 128, 128), (1, 2)), (0, 0, 0), tint("shoe", mat), smooth=0, ao=False)
    f.add("t", _picture_uv(top, (0, 0, 128, 128), (0, 1), False), (0, 0, 0), _flip_v(top, "v2_laces"), smooth=0, ao=False)


def _flip_v(bm, mat):
    """Turn the drawing upside down (toe at -Y is the top of the sheet)."""
    uv = _uvl(bm)
    for fc in bm.faces:
        for lp in fc.loops:
            lp[uv].uv = (lp[uv].uv[0], 1 - lp[uv].uv[1])
    return P.M(mat)


def clothes(x, y, mat="fabric_blue", s=0.32, z=0.0):
    """Dropped shirt: a flat heap with one sleeve thrown out."""
    f = F((x, y, z), (x * 91 + y * 47) % 360, "cloth")
    rnd = random.Random(int(abs(x * 17 + y * 29)) + 2)
    m = 9
    rings = []
    for rad, zz in ((1.0, 0.0), (0.92, 0.08), (0.55, 0.25), (0.20, 0.29)):
        rings.append([(math.cos(a) * s * rad * k, math.sin(a) * s * 0.75 * rad * k, max(0.0, zz * s * (1 + 0.5 * math.sin(3 * a + rad * 4))))
                      for a, k in ((2 * PI * i / m, 1 + 0.16 * math.sin(2 * PI * i / m * 2 + 1) + rnd.uniform(-0.07, 0.07)) for i in range(m))])
    f.add("a", _picture_uv(S.loft(rings), (0, 0, 128, 128), (0, 1)), (0, 0, 0), tint("rag", mat), smooth=0, ao=False)
    path = [(s * 0.72, s * 0.10, 0.045), (s * 1.02, s * 0.36, 0.050), (s * 1.32, s * 0.16, 0.030)]
    bm = S.tube(path, s * 0.17, 5, s * 0.13)
    for v in bm.verts:
        v.co.z = max(0.0, v.co.z * 0.62)
    f.add("b", _picture_uv(bm, (20, 20, 100, 80), (0, 1)), (0, 0, 0), tint("rag", mat), smooth=0, ao=False)


def trash_bin(x, y, h=0.5, r=0.17, mat="metal_dark", z=0.0):
    f = F((x, y, z), 0, "bin")
    f.add("b", _wrap(S.lathe([(r * 0.79, 0), (r * 1.0, h - 0.03), (r * 1.05, h), (r * 0.94, h), (r * 0.86, h - 0.12)], 9), (0, 0, 128, 128)), (0, 0, 0), tint("bin", mat), rot=(0, 0.008, 0), smooth=0)
    f.add("junk", _ball(S.blob((r * 0.72, r * 0.72, 0.07), int(x * 13 + y * 7) % 97 + 1, 0.35, 1)), (0, 0, h - 0.06), P.M("v2_waste"), smooth=0)
    f.hit("c", (r * 1.7, r * 1.7, h), (0, 0, h / 2))


def _ball(bm, size=0.12):
    """Box-projected drawing, `size` metres per sheet."""
    uv, keep = _uvl(bm), bm.faces.layers.int.get("keep_uv") or bm.faces.layers.int.new("keep_uv")
    bm.normal_update()
    for fc in bm.faces:
        fc[keep] = 1
        ax = max(range(3), key=lambda i: abs(fc.normal[i]))
        a, b = ((1, 2), (0, 2), (0, 1))[ax]
        for lp in fc.loops:
            lp[uv].uv = (lp.vert.co[a] / size + 0.3, lp.vert.co[b] / size + 0.3)
    return bm


def trash_bag(x, y, s=0.32, z=0.0):
    """Tied bin liner that has sagged onto the floor."""
    f = F((x, y, z), (x * 71 + y * 37) % 360, "bag")
    rnd = random.Random(int(abs(x * 19 + y * 11)) + 3)
    m, rings = 8, []
    for rad, zz in ((0.80, 0.0), (1.0, 0.24), (0.93, 0.68), (0.58, 1.08), (0.13, 1.28), (0.10, 1.38), (0.24, 1.60)):
        rings.append([(math.cos(a) * s * rad * k + 0.02 * zz, math.sin(a) * s * 0.88 * rad * k, zz * s)
                      for a, k in ((2 * PI * i / m + 0.10 * zz, 1 + 0.06 * (i % 2) * (zz > 0) + rnd.uniform(-0.05, 0.05)) for i in range(m))])
    f.add("b", _wrap(S.loft(rings), (0, 0, 128, 128)), (0, 0, 0), P.M("v2_bag"), smooth=0)


def paper(x, y, z, yaw=0.0, n=3, seed=1):
    """Untidy stack of A4 sheets, one closed shape, never thinner than 24 mm (thinner ones flicker)."""
    rr = random.Random(seed)
    layers = max(3, n)
    t, rings = 0.008 * layers, []
    for i in range(layers + 1):
        a = math.radians(rr.uniform(-9, 9))
        dx, dy = rr.uniform(-0.008, 0.008), rr.uniform(-0.008, 0.008)
        rings.append([(dx + sx * 0.105 * math.cos(a) - sy * 0.148 * math.sin(a), dy + sx * 0.105 * math.sin(a) + sy * 0.148 * math.cos(a), t * i / layers)
                      for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    bm = S.loft(rings)
    if bm.calc_volume(signed=True) < 0:      # so flat that recalc_face_normals sometimes turns it inside out
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.normal_update()
    side, top = S.split_faces(bm, lambda q: q.normal.z > 0.9 and q.calc_center_median().z > t * 0.9)
    f = F((x, y, z), yaw + rr.uniform(-12, 12), "paper")
    f.add("s", _picture_uv(side, (2, 0, 126, 8), (0, 2)), (0, 0, 0), P.M("v2_paper"), smooth=0, ao=False)
    f.add("p", _picture_uv(top, (0, 0, 128, 128), (0, 1)), (0, 0, 0), P.M("v2_paper"), smooth=0, ao=False)


def crumpled(x, y, z=0.0, seed=1):
    """Ball of waste paper."""
    r = 0.035 + 0.004 * (seed % 5)
    F((x, y, z), seed * 47 % 360, "waste").add("p", _ball(S.blob((r, r * 0.9, r * 0.8), seed, 0.35, 1)), (0, 0, r * 0.7), P.M("v2_waste"), smooth=0, ao=False)


def cable(x0, y0, x1, y1, z=0.0, mat="black", w=0.02):
    """Lies in a slack curve between its ends."""
    ln = math.hypot(x1 - x0, y1 - y0)
    d, n = ((x1 - x0) / ln, (y1 - y0) / ln), 8
    r = w / 2
    pts = []
    for i in range(n + 1):
        k = i / n
        s = 0.012 * math.sin(k * PI * 3) * min(1, ln)
        pts.append((x0 + d[0] * ln * k - d[1] * s, y0 + d[1] * ln * k + d[0] * s, z + r * 0.75))
    C.add_bmesh(P.uid("Cable"), _tube(pts, r, 4), (0, 0, 0), sheet(mat), smooth=0)


def poster(x, y, z, yaw=0.0, w=0.6, h=0.8, mat="poster_a"):
    """Framed print, hangs a little out of true."""
    f = F((x, y, z), yaw, "poster")
    art = "v2_" + mat if "v2_" + mat in P.LIB else mat
    _frame(f, "art", w + 0.06, h + 0.06, 0.035, -0.030, -0.014, -0.008, 0.016, sheet("wood_dark"), P.M(art), rot=(0, 0.008, 0))


def ashtray(x, y, z):
    """Steel ashtray full of ash, two butts left on the rim."""
    f = F((x, y, z), 0, "ash")
    f.add("tray", _wrap(S.lathe([(0.055, 0), (0.075, 0.035), (0.066, 0.035), (0.050, 0.012)], 8), (0, 0, 128, 64)), (0, 0, 0), sheet("metal"), smooth=0, ao=False)
    f.add("ash", _picture_uv(S.loft([S.ring(0, 0, zz, r, r, 8) for zz, r in ((0.013, 0.050), (0.019, 0.055))]), (0, 0, 128, 96), (0, 1)), (0, 0, 0), P.M("v2_ash"), smooth=0, ao=False)
    for i, a in enumerate((0.6, 3.3)):
        at = [(c * math.cos(a), c * math.sin(a), h) for c, h in ((0.030, 0.027), (0.052, 0.036), (0.082, 0.046))]
        f.add("p%d" % i, _tube(at[:2], 0.005, 4, rows=(96, 112)), (0, 0, 0), P.M("v2_ash"), smooth=0, ao=False)
        f.add("f%d" % i, _tube(at[1:], 0.005, 4, rows=(112, 128)), (0, 0, 0), P.M("v2_ash"), smooth=0, ao=False)


def photo(x, y, z, yaw=0.0):
    """Small framed photograph on a table, leaning on its strut. Front = -Y."""
    f = F((x, y, z), yaw, "photo")
    _frame(f, "p", 0.17, 0.22, 0.018, -0.012, -0.008, -0.004, 0.010, sheet("wood_dark"), P.M("v2_photo"), (0, 0, 0.111), (-0.12, 0, 0), cover=True)
    f.add("strut", _tube([(0, 0.020, 0.135), (0, 0.072, 0.003)], 0.006, 4), (0, 0, 0), sheet("wood_dark"), smooth=0, ao=False)


# ------------------------------------------------------------------ things on tables and in hands
def _t_phone():
    """Columns 0-63: lit screen with a clock and a message. Columns 64-127: black back and edges."""
    xx, yy = C.grid()
    img = np.ones((N, N, 3)) * C.col((0.16, 0.30, 0.42)) * (1.2 - 0.5 * yy / N)[:, :, None]
    _write(img, "1:07", 10, 20, 2, (0.86, 0.92, 0.94))
    img[52:74, 8:56] = (0.70, 0.76, 0.78)
    img[58:61, 13:44] = img[65:68, 13:36] = (0.24, 0.28, 0.32)
    img[:, 64:] = (0.03, 0.03, 0.035)
    img[:, :4] = img[:, 60:64] = img[:6, :64] = img[122:, :64] = (0.02, 0.02, 0.025)
    return img


def _t_deskphone():
    """Columns 0-63 key pad of a wall or desk phone, 64-127 plain black plastic with a paper label."""
    img = _plain((0.085, 0.085, 0.09), 1521, 0.06)
    for a in range(4):
        for b in range(3):
            img[36 + a * 21:50 + a * 21, 10 + b * 17:22 + b * 17] = (0.56, 0.55, 0.51)
    img[8:26, 10:54] = (0.50, 0.47, 0.38)
    img[14:17, 15:48] = (0.16, 0.14, 0.12)
    img[20:40, 78:114] = (0.55, 0.52, 0.42)
    return img


P.LIB.update({"v2_phone": _t_phone, "v2_deskphone": _t_deskphone})
P.EMIT["v2_phone"] = 1.3


def phone(x, y, z, yaw=0.0):
    """Smartphone lying face up, screen on. (x, y, z): on the table."""
    f = F((x, y, z), yaw, "Phone")
    bm = S.box((0.076, 0.155, 0.012))
    bm.normal_update()
    face, rest = S.split_faces(bm, lambda q: q.normal.z < 0.9)
    f.add("s", _picture_uv(face, (0, 0, 64, 128), (0, 1)), (0, 0, 0.0065), P.M("v2_phone"), smooth=0, ao=False)
    f.add("b", _picture_uv(rest, (70, 50, 120, 120), (0, 1)), (0, 0, 0.0065), P.M("v2_deskphone"), smooth=0, ao=False)


def _handset(f, n, p, rot=(0, 0, 0)):
    path = [(0, -0.105, 0.0), (0, -0.088, 0.026), (0, 0.0, 0.036), (0, 0.088, 0.026), (0, 0.105, 0.0)]
    f.add(n, _picture_uv(S.tube(path, 0.020, 6), (70, 50, 120, 120), (0, 1)), p, P.M("v2_deskphone"), rot=rot, smooth=0, ao=False)


def desk_phone(x, y, z, yaw=0.0):
    """Push-button phone with its receiver on the cradle. Keys face -Y."""
    f = F((x, y, z), yaw, "Phone")
    bm = S.prism([(-0.095, 0), (0.095, 0), (0.095, 0.072), (0.055, 0.076), (-0.095, 0.026)], 0.17)
    bm.normal_update()
    keys, rest = S.split_faces(bm, lambda q: not (0.5 < q.normal.z < 0.985 and q.normal.y < -0.1))
    f.add("k", _picture_uv(keys, (0, 0, 64, 128), (0, 1)), (0, 0, 0), P.M("v2_deskphone"), smooth=0, ao=False)
    f.add("b", _picture_uv(rest, (70, 50, 120, 120), (0, 1)), (0, 0, 0), P.M("v2_deskphone"), smooth=0, ao=False)
    _handset(f, "h", (0, 0.070, 0.078), (0, 0, PI / 2))


def pay_phone(x, y, z, yaw=0.0):
    """Wall telephone: steel box, key pad, receiver on a hook, cord. (x, y) on the wall, z = middle, front = -Y."""
    f = F((x, y, z), yaw, "Phone")
    bm = S.prism([(0.0, -0.27), (-0.13, -0.27), (-0.15, -0.20), (-0.11, 0.27), (0.0, 0.27)], 0.30)
    bm.normal_update()
    f.add("b", _planar(bm, FACE), (0, 0, 0), sheet("metal"), smooth=0, ao=False)
    q = Quads()
    slope = lambda zz: -0.15 + 0.04 * (zz + 0.20) / 0.47 - 0.006
    q.rect([(-0.03, slope(-0.17), -0.17), (0.13, slope(-0.17), -0.17), (0.13, slope(0.15), 0.15), (-0.03, slope(0.15), 0.15)], (0, 0, 64, 128), (0, -1, 0))
    f.add("k", q.done(), (0, 0, 0), P.M("v2_deskphone"), smooth=0, ao=False)
    q = Quads()
    q.rect([(-0.13, slope(0.18), 0.18), (0.13, slope(0.18), 0.18), (0.13, slope(0.25), 0.25), (-0.13, slope(0.25), 0.25)], (4, 4, 60, 30), (0, -1, 0))
    f.add("l", q.done(), (0, 0, 0), P.M("screen_glow"), smooth=0, ao=False)
    _handset(f, "h", (-0.088, -0.145, 0.03), (PI / 2, 0, 0))
    f.add("c", _tube([(-0.088, -0.16, -0.085), (-0.10, -0.17, -0.30), (-0.03, -0.14, -0.44), (0.05, -0.10, -0.35), (0.06, -0.07, -0.26)], 0.009, 4), (0, 0, 0), sheet("metal_dark"), smooth=0, ao=False)


def knife(x, y, z, yaw=0.0):
    """Kitchen knife, point to -Y. (x, y, z): middle of the handle."""
    f = F((x, y, z), yaw, "Knife")
    f.add("h", _planar(S.prism([(-0.055, -0.014), (0.060, -0.018), (0.065, 0.012), (-0.055, 0.014)], 0.022), EDGE), (0, 0, 0), sheet("wood_dark"), smooth=0, ao=False)
    f.add("b", _planar(S.prism([(-0.055, 0.014), (-0.055, -0.026), (-0.20, -0.022), (-0.29, 0.014)], 0.005), FACE), (0, 0, 0), sheet("metal"), smooth=0, ao=False)


def jewel_box(x, y, z, yaw=0.0, mat="fabric_red"):
    """Small velvet box with a brass clasp."""
    f = F((x, y, z), yaw, "jewel")
    f.add("b", _picture_uv(S.box((0.14, 0.10, 0.038)), (4, 96, 124, 126)), (0, 0, 0.019), tint("seat", mat), smooth=0, ao=False)
    f.add("l", _picture_uv(S.box((0.146, 0.106, 0.022), 0.0, (0.90, 0.86)), (4, 4, 124, 92), (0, 1)), (0, 0, 0.0495), tint("seat", mat), smooth=0, ao=False)
    f.add("c", S.box((0.022, 0.010, 0.020)), (0, -0.053, 0.040), P.M("v2_brass"), smooth=0, ao=False)


def perfume(x, y, z, h=0.12, mat="plastic_red"):
    """Scent bottle: square flask, gold cap."""
    f = F((x, y, z), (x * 310 + y * 170) % 60 - 30, "bottle")
    f.add("b", _picture_uv(S.loft([S.ring(0, 0, zz, r, r * 0.7, 8, 4.0) for zz, r in ((0, 0.026), (h * 0.55, 0.030), (h * 0.68, 0.010))])), (0, 0, 0), tint("soap", mat), smooth=0, ao=False)
    f.add("c", _wrap(S.lathe([(0.013, h * 0.68), (0.012, h)], 6), (0, 64, 64, 80)), (0, 0, 0), P.M("v2_brass"), smooth=0, ao=False)


def splat(x, y, z, yaw=0.0, w=0.8, h=0.5, seed=1):
    """Dried stain on a wall: ragged edge, three runs downwards. (x, y) on the wall, front = -Y."""
    f, r = F((x, y, z), yaw, "Splat"), random.Random(seed)
    n, q = 30, Quads()
    runs = {r.randint(18, 19): 0.55, r.randint(21, 23): 1.0, r.randint(25, 26): 0.75}
    pts = []
    for i in range(n):
        a = 2 * PI * i / n
        k = r.uniform(0.62, 1.0)
        pts.append((math.cos(a) * w / 2 * k, math.sin(a) * h / 2 * k - runs.get(i, 0) * h * 0.6))
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        q.add([(0, -0.014, 0), (a[0], -0.014, a[1]), (b[0], -0.014, b[1])], [_px(64 + 90 * p[0], 64 - 90 * p[1]) for p in ((0, 0), a, b)], (0, -1, 0))
        q.add([(a[0], -0.014, a[1]), (b[0], -0.014, b[1]), (b[0] * 1.02, 0, b[1] * 1.02), (a[0] * 1.02, 0, a[1] * 1.02)], [_px(4, 4), _px(20, 4), _px(20, 8), _px(4, 8)], (a[0] + b[0], -0.1, a[1] + b[1]))
    f.add("s", q.done(), (0, 0, 0), P.M("blood"), smooth=0, ao=False)
