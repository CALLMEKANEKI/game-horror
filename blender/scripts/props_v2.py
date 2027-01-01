"""
Props in the new style (docs/STYLE-OVERHAUL.md): hard edges, controlled asymmetry, wear with a cause.
Signatures follow furniture.py, so a location can swap P.sofa(...) for V.sofa(...) without moving anything.

UVs are placed by hand on 128 x 128 sheets that are cut into zones (clean face, worn edge, dirty foot ...).
Pixel rows count from the top of the image.
"""
import math
import random

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

import common as C
import props as P
import shapes as S
import furniture as OLD
from props import F

PI = math.pi
N = 128


# ------------------------------------------------------------------ texture tools
def _mul(img, k):
    return img * (k[:, :, None] if k.ndim == 2 else k)


def _mix(img, colour, k):
    k = np.clip(k, 0, 1)[:, :, None]
    return img * (1 - k) + np.array(colour)[None, None, :] * k


def _noise(r, *scales):
    """Tileable noise around 0, strongest at the first scale."""
    out = np.zeros((N, N))
    for i, s in enumerate(scales):
        out += (C.smooth(r, s) - 0.5) * 2 / (i + 1)
    return out


def _wood(base, seed, depth=0.20, knots=1):
    """Grain along x: streaks of uneven width, a few pores and knots. No regular waves."""
    r = np.random.default_rng(seed)
    xx, yy = C.grid()
    shift = (C.smooth(r, 32) - 0.5) * 9
    for _ in range(knots):
        kx, ky = r.uniform(20, 108), r.uniform(12, 52)
        shift += 7 * np.exp(-(((xx - kx) / 15) ** 2 + ((yy - ky) / 7) ** 2)) * np.sign(yy - ky + 0.01)
    line = np.convolve(np.tile(r.normal(0, 1, N), 3), (0.25, 0.5, 0.25), "same")[N:2 * N]
    wide = np.repeat(r.normal(0, 1, N // 8), 8)
    at = (yy + shift).astype(int) % N
    k = 1 + depth * (0.45 * line[at] + 0.35 * wide[at]) + 0.09 * _noise(r, 32, 8)
    for _ in range(70):
        x, y, ln = int(r.integers(0, N)), int(r.integers(0, N)), int(r.integers(4, 14))
        k[y, np.arange(x, x + ln) % N] *= 0.80
    return _mul(np.ones((N, N, 3)) * C.col(base), np.clip(k, 0.45, 1.5))


FONT = {"A": "0110100111111001", "B": "1110101110011110", "C": "0111100010000111", "D": "1110100110011110", "E": "1111111010001111", "F": "1111100011101000",
        "G": "0111100010110111", "H": "1001111110011001", "I": "1110010001001110", "K": "1010110010101001", "L": "1000100010001111", "M": "1001111111111001",
        "N": "1001110110111001", "O": "0110100110010110", "P": "1110100111101000", "R": "1110100111101001", "S": "0111100001101110"[:16], "T": "1111010001000100",
        "U": "1001100110010110", "V": "1001100101100110", "W": "1001111111111001"[::-1], "X": "1001011001101001", "Y": "1001011000100010", "0": "0110101111010110",
        "1": "0100110001001110", "2": "1110001001001111", "3": "1110011000011110", "4": "1010111100100010", "5": "1111110000111110", "7": "1111001001000100",
        "8": "0110111110010110", "9": "0110011100010110", ":": "0000010000000100", "%": "1001001001001001", "-": "0000111100000000", " ": "0" * 16}


def _write(img, text, x, y, k, colour):
    """Letters of 4 x 4 cells, k pixels per cell. A cell narrower than 2.5 cm in the game will not be readable."""
    for ch in text:
        for i, bit in enumerate(FONT[ch]):
            if bit == "1":
                img[y + (i // 4) * k:y + (i // 4 + 1) * k, x + (i % 4) * k:x + (i % 4 + 1) * k] = colour
        x += k * (5 if ch != " " else 3)
    return img


def _plain(base, seed, amp=0.05):
    """Paint, plastic, enamel: nearly even, faint wiping marks along x. Soft and wide: lines of 1-2 px flicker from 3 m on."""
    r = np.random.default_rng(seed)
    wipe = np.interp(np.arange(N), np.arange(0, N + 1, 8), r.normal(0, 1, N // 8 + 1))[:, None] * 0.4
    return _mul(np.ones((N, N, 3)) * C.col(base), 1 + amp * (_noise(r, 32, 16) + wipe) + r.normal(0, 0.008, (N, N)))


# zones of a wood sheet: rows
FACE, EDGE, LOW, END = (0, 64), (64, 80), (80, 112), (112, 128)


def _board_sheet(base, seed, worn, dark=(0.10, 0.07, 0.05)):
    """FACE: board with both long edges rubbed. EDGE: narrow side, rubbed most. LOW: dirty towards the floor. END: cut end."""
    r = np.random.default_rng(seed + 1)
    img = _wood(base, seed)
    xx, yy = C.grid()
    chip = np.clip(_noise(r, 16, 8, 4) + 0.35, 0, 1)
    d = np.minimum(yy, 63 - yy)
    img = _mix(img, worn, np.where(yy < 64, np.clip(1 - d / 5, 0, 1) * chip * 0.9, 0))
    img = _mix(img, worn, np.where((yy >= 64) & (yy < 80), 0.25 + 0.55 * chip, 0))
    img = _mix(img, dark, np.where((yy >= 80) & (yy < 112), ((yy - 80) / 32) ** 1.6 * (0.75 + 0.4 * chip), 0))
    img = _mix(img, dark, np.where(yy >= 112, 0.45, 0))
    return img


def _hard_sheet(base, seed, metal=False, rust=0.0):
    """Same zones for paint, plastic and steel. EDGE: paint knocked off. LOW: scuffs, dirt, and rust on steel."""
    r = np.random.default_rng(seed)
    base = np.array(base)
    img = _plain(base, seed, 0.06 if metal else 0.05)
    xx, yy = C.grid()
    chip = np.clip(_noise(r, 16, 8) + 0.2, 0, 1)
    d = np.minimum(yy, 63 - yy)
    bare = base * 1.25 + 0.06 if base.mean() < 0.5 else base * 0.72
    brown = np.array((0.36, 0.19, 0.10)) if metal else np.array((0.17, 0.15, 0.13))
    img = _mix(img, bare, np.where(yy < 64, np.clip(1 - d / 3, 0, 1) * chip * 0.7, 0))
    img = _mix(img, bare, np.where((yy >= 64) & (yy < 80), 0.15 + 0.45 * chip, 0))
    creep = ((yy - 80) / 32) ** 1.5 * (0.7 + 0.5 * _noise(r, 16, 4))
    img = _mix(img, brown, np.where((yy >= 80) & (yy < 112), creep * (0.75 if metal else 0.55), 0))
    if rust:
        img = _mix(img, (0.36, 0.19, 0.10), np.where(yy < 80, rust * np.clip(1.1 - d / 14 + 0.9 * _noise(r, 16, 8, 4), 0, 1), 0))
    return _mul(img, np.where(yy >= 112, 0.55, 1.0))


def _soft_sheet(base, seed):
    """Same zones for cloth and leather. FACE: seam along both edges. EDGE: threadbare."""
    r = np.random.default_rng(seed)
    base = np.array(base)
    img = _cloth(base, seed)
    xx, yy = C.grid()
    img = np.where((yy < 64)[:, :, None], _seam(img, np.minimum(yy, 63 - yy) - 3), img)
    img = _mix(img, base * 1.3 + 0.08, np.where((yy >= 64) & (yy < 80), 0.25 + 0.5 * np.clip(_noise(r, 16, 4) + 0.3, 0, 1), 0))
    img = _mix(img, base * 0.35 + 0.02, np.where((yy >= 80) & (yy < 112), ((yy - 80) / 32) ** 1.5 * 0.7, 0))
    return _mul(img, np.where(yy >= 112, 0.6, 1.0))


def _family(mat):
    for key, names in (("wood", ("wood", "cardboard")), ("metal", ("metal", "chrome", "car_")), ("cloth", ("fabric", "cloth", "leather", "vinyl"))):
        if mat.startswith(names):
            return key
    return "hard"


def _base(mat):
    """Mean colour of an old material, a little less saturated."""
    c = np.clip(P.LIB[mat](), 0, 1).reshape(-1, 3).mean(0)
    k = {"wood": 0.78, "hard": 0.72, "cloth": 0.80, "metal": 0.90}[_family(mat)]
    c = c.mean() + (c - c.mean()) * k
    return c * {"wood_oak": 0.88, "wood_light": 0.88, "wood_dark": 0.95, "chrome": 0.96}.get(mat, 0.92)


def sheet(mat):
    """Board sheet (FACE, EDGE, LOW, END) in the colour of an old material name, so locations keep their colours."""
    if mat.startswith("v2_") or mat in P.EMIT or mat.startswith(("glass", "mirror")):
        return P.M(mat)
    name = "v2_s_" + mat
    if name not in P.LIB:
        seed, fam = 2000 + sum(map(ord, mat)) * 7, _family(mat)

        def make():
            b = _base(mat)
            if fam == "wood":
                return _board_sheet(b, seed, b * 1.25 + 0.08)
            if fam == "cloth":
                return _soft_sheet(b, seed)
            return _hard_sheet(b, seed, fam == "metal", 0.55 if mat == "metal_rust" else 0.0)
        P.LIB[name] = make
    return P.M(name)


def tint(kind, mat=None):
    """A drawn sheet (seat, body, quilt, linen, front, tabletop) in the colour of an old material; None = the sample colour."""
    if mat is None or mat.startswith("v2_"):
        return P.M(mat or "v2_" + kind)
    name = "v2_%s_%s" % (kind, mat)
    if name not in P.LIB:
        P.LIB[name] = lambda: TINT[kind](_base(mat), _family(mat) == "wood")
    return P.M(name)


def _cloth(base, seed, depth=0.10):
    r = np.random.default_rng(seed)
    xx, yy = C.grid()
    weave = 0.03 * (((xx // 2 + yy // 2) % 2) * 2 - 1) + r.normal(0, 0.02, (N, N))        # stronger weave blinks when the camera moves
    return _mul(np.ones((N, N, 3)) * C.col(base), 1 + weave + depth * _noise(r, 32, 16, 8))


def _seam(img, dist, width=2.0):
    """Piping: a dark groove with a lighter cord beside it. dist: pixels from the seam."""
    img = _mul(img, np.where(np.abs(dist) < width / 2 + 0.5, 0.62, 1.0))
    return _mul(img, np.where((dist > width / 2 + 0.5) & (dist < width / 2 + 2.5), 1.18, 1.0))


def _t_seat(base=(0.27, 0.275, 0.30), wood=False):
    """Rows 0-95: cushion top, sat flat and faded in the middle, creased. Rows 96-127: its side."""
    base = np.array(base)
    img = _cloth(base, 901)
    r = np.random.default_rng(902)
    xx, yy = C.grid()
    top = yy < 96
    fade = np.exp(-(((xx - 60) / 34) ** 2 + ((yy - 52) / 26) ** 2))
    img = _mix(img, base * 1.25 + 0.07, np.where(top, fade * (0.50 + 0.25 * _noise(r, 16, 8)), 0))
    for i in range(7):                      # creases run from the seat towards the corners
        a = r.uniform(0, 2 * PI)
        x0, y0 = 60 + 26 * math.cos(a), 50 + 22 * math.sin(a)
        for t in np.linspace(0, 1, 40):
            x, y = int(x0 + 26 * t * math.cos(a + 0.5 * t)), int(y0 + 24 * t * math.sin(a + 0.5 * t))
            if 3 < x < 124 and 3 < y < 91:
                img[y:y + 2, x:x + 2] *= 0.93
                img[y - 1, x:x + 2] *= 1.04
    edge = np.minimum(np.minimum(xx, 127 - xx), np.minimum(yy, 95 - yy))
    img = np.where(top[:, :, None], _seam(img, edge - 2), img)
    img = _mix(img, base * 1.3 + 0.08, np.where(top & (yy > 84), 0.40 * np.clip(_noise(r, 16, 8) + 0.4, 0, 1), 0))      # front lip
    side = np.clip((yy - 96) / 31, 0, 1)
    return np.where(top[:, :, None], img, _mul(_seam(img, yy - 99), 0.92 - 0.30 * side))


BROAD, ARM, SKIRT = (0, 48), (48, 80), (80, 128)


def _t_body(base=(0.27, 0.275, 0.30), wood=False):
    """BROAD: big panel. ARM: top of the arm rest, rubbed bare along the middle. SKIRT: dirty at the floor."""
    base = np.array(base)
    img = _cloth(base * 0.93, 903)
    r = np.random.default_rng(904)
    xx, yy = C.grid()
    rub = np.exp(-((yy - 64) / 8.0) ** 2) * np.clip(0.55 + 0.6 * _noise(r, 32, 8), 0, 1)
    img = _mix(img, base * 1.35 + 0.09, np.where((yy >= 48) & (yy < 80), rub * 0.85, 0))
    for row in (1, 79, 82):
        img = _seam(img, yy - row)
    dirt = np.clip((yy - 96) / 31, 0, 1) ** 1.3 * (0.75 + 0.5 * _noise(r, 16, 8))
    return _mix(img, (0.13, 0.11, 0.09), np.where(yy >= 80, dirt * 0.8, 0))


def _t_quilt(base=(0.22, 0.25, 0.31), wood=False):
    """Faded plaid, washed thin along the folds."""
    base = np.array(base)
    img = _cloth(base, 905, 0.14)
    r = np.random.default_rng(906)
    xx, yy = C.grid()
    for a in (xx, yy):
        img = _mix(img, base * 0.6 + 0.25, np.where((a % 64) < 10, 0.50, 0))
        img = _mix(img, (0.42, 0.22, 0.18), np.where(np.abs(a % 64 - 34) < 2.5, 0.55, 0))
    return _mul(img, 1 + 0.14 * _noise(r, 32, 16))


def _t_linen(base=(0.66, 0.63, 0.57), wood=False):
    """Rows 0-95 pillow and sheet, yellowed where a head lies. Rows 96-127 mattress side with quilting."""
    base = np.array(base) * 0.5 + np.array((0.33, 0.315, 0.285))
    img = _cloth(base, 907, 0.07)
    r = np.random.default_rng(908)
    xx, yy = C.grid()
    img = _mix(img, base * np.array((0.85, 0.75, 0.58)), np.where(yy < 96, 0.55 * np.exp(-(((xx - 66) / 30) ** 2 + ((yy - 50) / 24) ** 2)) * (0.9 + 0.4 * _noise(r, 16, 8)), 0))
    fold = np.sin((xx + 10 * _noise(r, 32)) / 9 + yy / 15)
    img = _mul(img, 1 + np.where(yy < 96, 0.09 * np.sign(fold) * np.abs(fold) ** 3, 0))
    img = _mul(img, np.where(yy >= 96, 0.74, 1.0))
    return np.where((yy >= 96)[:, :, None], _seam(_seam(img, yy - 100), yy - 122), img)


def _t_table(base=(0.51, 0.38, 0.25), wood=True):
    """Table top of three boards, seen from above: glass rings near the sitting side, knife marks, rubbed front edge."""
    base = np.array(base)
    img = _wood(base, 909, 0.20, 0) if wood else _plain(base, 909)
    if wood:                    # one row is 5 mm on a low table: grain of single rows flickers, so blur it across
        img = sum(np.roll(img, k, 0) for k in range(-3, 4)) / 7
    r = np.random.default_rng(910)
    xx, yy = C.grid()
    for i, k in enumerate((1.04, 0.90, 1.0) if wood else ()):
        img[int(i * 42.7):int((i + 1) * 42.7)] *= k
    for row in (42, 85) if wood else ():
        img[row:row + 3] *= np.array((0.62, 0.45, 0.66))[:, None, None]
    for cx, cy, rad, k in ((30, 98, 7.5, 0.60), (38, 105, 7.5, 0.72), (92, 92, 7.0, 0.62), (70, 30, 9.0, 0.78)):
        d = np.hypot(xx - cx, (yy - cy) / 1.66)
        gap = 0.5 + 0.5 * np.cos(np.arctan2(yy - cy, xx - cx) - cx)        # a ring is never closed
        img = _mul(img, 1 - (1 - k) * np.where(np.abs(d - rad) < 1.2, np.clip(0.35 + gap, 0, 1), 0))
    for _ in range(9):
        x, y = r.integers(10, 100), r.integers(50, 118)
        for t in range(int(r.integers(6, 18))):
            img[int(y + t * 0.5) % N, (x + t) % N] *= 1.15
    edge = np.minimum(np.minimum(xx, 127 - xx), np.minimum(yy, 127 - yy))
    return _mix(img, base * 1.2 + 0.07, np.clip(1 - edge / 5, 0, 1) * np.clip(_noise(r, 16, 8) + 0.5, 0, 1))


def _t_front(base=(0.49, 0.365, 0.245), wood=True):
    """Cupboard fronts. Columns 0-63, rows 0-63: wide door with a framed panel, handle on the right; rows 64-127: tall door,
    handle on the right. Columns 64-127, rows 0-47: drawer. Rows 48-79: appliance front. Rows 80-127: back board."""
    base = np.array(base)
    img = _wood(base, 911, 0.20) if wood else _plain(base, 911)
    img[64:, :64] = np.transpose(img[:64, 64:], (1, 0, 2))          # the grain of a tall door runs upwards
    r = np.random.default_rng(912)
    xx, yy = C.grid()

    def frame(img, x0, y0, x1, y1, cx, cy, rail):
        """cx, cy: size of one pixel in cm on the finished front."""
        d = np.minimum(np.minimum(xx - x0, x1 - xx) * cx, np.minimum(yy - y0, y1 - yy) * cy)
        on = (xx >= x0) & (xx <= x1) & (yy >= y0) & (yy <= y1)
        img = _mul(img, np.where(on & (d < 0.7), 0.62, 1))
        img = _mul(img, np.where(on & (np.abs(d - rail) < max(0.7, cx * 0.6)), 0.58 if wood else 0.74, 1))
        img = _mul(img, np.where(on & (d > rail + 0.7) & (d < rail + 2.0) & (yy > (y0 + y1) / 2), 1.22, 1))
        img = _mul(img, np.where(on & (d > rail), 0.92, 1))
        return _mix(img, base * 1.2 + 0.05, np.where(on & (d > 0.7) & (d < 1.8), 0.6 * np.clip(_noise(r, 16, 8) + 0.1, 0, 1), 0))

    img = frame(img, 0, 0, 63, 63, 1.2, 0.47, 4.5)
    img = frame(img, 64, 0, 127, 47, 0.55, 0.30, 2.6)
    img = frame(img, 0, 64, 63, 127, 0.75, 1.1, 5.0)
    for cx, cy, sx, sy in ((57, 32, 5, 17), (96, 23, 12, 9), (57, 96, 6, 12)):       # hands have darkened the wood around the handle
        img = _mix(img, base * 0.35, (0.50 if wood else 0.28) * np.exp(-(((xx - cx) / sx) ** 2 + ((yy - cy) / sy) ** 2)))
    box = (xx >= 64) & (yy >= 48) & (yy < 80)
    img[box] = C.col((0.13, 0.13, 0.14))
    img[(xx > 70) & (xx < 100) & (yy > 56) & (yy < 62)] = (0.05, 0.05, 0.06)
    img[(xx > 106) & (xx < 120) & (yy > 56) & (yy < 64)] = (0.12, 0.30, 0.20)
    img[box & (yy < 51)] = (0.24, 0.24, 0.25)
    img[80:, 64:] = _mul(_plain(base * 0.55, 913), 1 + 0.05 * np.sin(yy / 2.0))[80:, 64:]
    return img


BOOK = [(0.58, 0.20, 0.17), (0.23, 0.33, 0.48), (0.62, 0.54, 0.40), (0.24, 0.42, 0.29), (0.46, 0.29, 0.17), (0.20, 0.20, 0.22), (0.54, 0.43, 0.28), (0.40, 0.33, 0.47)]


def _t_books():
    """16 spines of 8 x 80 px. Rows 80-95: page block. Rows 96-127: covers in the colour of the spine above."""
    r = np.random.default_rng(913)
    img = np.zeros((N, N, 3))
    xx, yy = C.grid()
    for i in range(16):
        c = np.array(BOOK[i % 8]) * r.uniform(0.8, 1.2)
        x = slice(i * 8, i * 8 + 8)
        img[:80, x] = c
        img[96:, x] = c * 0.9
        ink = np.array((0.66, 0.58, 0.40)) if c.mean() < 0.3 else c * 0.35
        t0, t1 = int(r.integers(10, 20)), int(r.integers(38, 56))
        img[t0:t1, i * 8 + 3:i * 8 + 5] = c * 0.45 + ink * 0.55
        for b in r.choice((5, 7, 60, 66, 72), 2, replace=False):
            img[b:b + 2, x] = ink * 0.9
        img[:80, i * 8] *= 0.55
        img[:80, i * 8 + 7] *= 0.75
        img[:3, x] = img[:3, x] * 0.65 + np.array((0.55, 0.50, 0.42)) * 0.35        # pulled out by the head of the spine
    img[80:96] = (0.56, 0.50, 0.38)
    img[80:96, ::3] *= 0.72
    return _mul(img, 1 + 0.14 * _noise(r, 16, 4) + r.normal(0, 0.04, (N, N)))


def _t_metal():
    """Dark painted steel. Rows 96-127: rust that eats in from the lower rim."""
    r = np.random.default_rng(914)
    xx, yy = C.grid()
    img = _mul(np.ones((N, N, 3)) * C.col((0.20, 0.20, 0.21)), 1 + 0.16 * _noise(r, 16, 8) + r.normal(0, 0.05, (N, N)))
    rust = np.clip((yy - 92) / 24 + 0.55 * _noise(r, 16, 8, 4), 0, 1) * (yy > 90)
    img = _mix(img, (0.38, 0.19, 0.09), rust)
    return _mix(img, (0.48, 0.46, 0.42), np.where((yy % 64) < 3, 0.5 * np.clip(_noise(r, 8, 4) + 0.3, 0, 1), 0))


def _t_brass():
    r = np.random.default_rng(915)
    return _mul(np.ones((N, N, 3)) * C.col((0.70, 0.59, 0.37)), 1 + 0.22 * _noise(r, 16, 8) + r.normal(0, 0.05, (N, N)))


def _t_shade():
    """Paper lamp shade, glowing: brightest around the bulb, ribs, stained rims."""
    r = np.random.default_rng(916)
    xx, yy = C.grid()
    glow = 0.66 + 0.34 * np.exp(-((yy - 74) / 34.0) ** 2)
    k = glow * (1 - 0.14 * (xx % 16 < 2)) * (1 + 0.06 * _noise(r, 16, 8))
    img = _mul(np.ones((N, N, 3)) * C.col((1.0, 0.80, 0.50)), k)
    return _mix(img, (0.34, 0.24, 0.14), np.where((yy < 8) | (yy > 118), 0.75, 0))


def _t_pot():
    """Terracotta: lime crust under the rim and where water runs out at the foot."""
    r = np.random.default_rng(917)
    xx, yy = C.grid()
    img = _mul(np.ones((N, N, 3)) * C.col((0.42, 0.22, 0.15)), 1 + 0.16 * _noise(r, 32, 8) + r.normal(0, 0.05, (N, N)))
    run = np.repeat(np.clip(r.normal(0.1, 0.5, N // 4), 0, 1), 4)[None, :] * np.clip(1 - np.abs(yy - 44) / 40, 0, 1)
    img = _mix(img, (0.62, 0.55, 0.47), 0.75 * run)
    return _mix(img, (0.60, 0.54, 0.46), np.clip((yy - 104) / 24 + 0.4 * _noise(r, 16, 8), 0, 0.7) * (yy > 98))


DOOR_X = (0.0, 0.14, 0.45, 0.55, 0.86, 1.0)
DOOR_Z = (0.0, 0.10, 0.43, 0.505, 0.935, 1.0)


def _t_door():
    """A whole door leaf. Knob on the right: varnish gone and dark hand marks there, scuffs along the bottom."""
    r = np.random.default_rng(918)
    xx, yy = C.grid()
    img = np.transpose(_wood((0.33, 0.20, 0.13), 919, 0.24), (1, 0, 2)).copy()        # grain runs upwards
    u, z = xx / N, 1 - yy / N
    for a, b in ((1, 2), (3, 4)):
        for c, d in ((1, 2), (3, 4)):
            inside = (u > DOOR_X[a]) & (u < DOOR_X[b]) & (z > DOOR_Z[c]) & (z < DOOR_Z[d])
            dx, dz = np.minimum(u - DOOR_X[a], DOOR_X[b] - u) * 0.95, np.minimum(z - DOOR_Z[c], DOOR_Z[d] - z) * 2.1
            m = np.minimum(dx, dz)
            img = _mul(img, np.where(inside, 0.86, 1.0))
            img = _mul(img, np.where(inside & (m < 0.022), np.where(z > (DOOR_Z[c] + DOOR_Z[d]) / 2, 0.55, 1.25), 1.0))
    hand = np.exp(-(((u - 0.90) / 0.10) ** 2 + ((z - 0.48) / 0.085) ** 2))
    img = _mix(img, (0.50, 0.37, 0.24), np.clip(hand * 0.42 + 0.10 * hand * _noise(r, 8, 4), 0, 0.45))
    img = _mix(img, (0.12, 0.08, 0.06), 0.45 * np.exp(-(((u - 0.90) / 0.06) ** 2 + ((z - 0.60) / 0.08) ** 2)))
    img = _mix(img, (0.50, 0.38, 0.26), np.where((z < 0.05) | (u > 0.975) | (u < 0.02), np.clip(_noise(r, 16, 8, 4) + 0.15, 0, 0.8), 0))
    return _mix(img, (0.10, 0.08, 0.06), np.clip(0.11 - z, 0, 1) * 6 * (0.8 + 0.5 * _noise(r, 16, 8)))


def _t_lake():
    """Old print of a mountain lake in a mount: a picture one can read from across the room."""
    r = np.random.default_rng(920)
    xx, yy = C.grid()
    img = _mul(np.ones((N, N, 3)) * C.col((0.66, 0.62, 0.52)), 1.02 - 0.20 * yy / N)
    ridge = 52 - 24 * np.exp(-((xx - 40) / 17) ** 2) - 15 * np.exp(-((xx - 88) / 22) ** 2) + 2 * np.sin(xx / 4)
    img[yy > ridge] = (0.35, 0.38, 0.41)
    snow = (yy > ridge) & (yy < ridge + 7 + 3 * np.sin(xx / 3)) & (ridge < 42)
    img[snow] = (0.70, 0.69, 0.64)
    hill = 62 + 5 * np.sin(xx / 17 + 1)
    img[yy > hill] = (0.24, 0.27, 0.23)
    lake = yy > 72
    img[lake] = (np.array((0.36, 0.40, 0.42)) * (1.08 - 0.22 * (yy - 72) / 56 + 0.07 * np.sin(yy * 1.1 + 2 * np.sin(xx / 9)))[:, :, None])[lake]
    for tx, h in ((20, 50), (29, 38), (104, 56), (113, 44)):
        for y in range(108 - h, 108):
            w = (y - 108 + h) * 0.17 * (0.65 + 0.35 * ((y // 5) % 2))
            img[y, max(0, int(tx - w)):int(tx + w) + 1] = (0.13, 0.16, 0.13)
    img[yy > 106 + 3 * np.sin(xx / 11)] = (0.19, 0.18, 0.14)
    edge = np.minimum(np.minimum(xx, 127 - xx) * 1.33, np.minimum(yy, 127 - yy))
    img[edge < 11] = (0.66, 0.60, 0.48)
    img[(edge >= 11) & (edge < 12.5)] = (0.30, 0.26, 0.20)
    img = _mix(img, (0.44, 0.33, 0.19), 0.6 * np.clip(1 - edge / 9, 0, 1) * np.clip(_noise(r, 32, 8) + 0.5, 0, 1))         # foxing from the frame inwards
    return _mul(img, 1 + 0.06 * _noise(r, 16, 4) + r.normal(0, 0.025, (N, N)))


TINT = {"seat": _t_seat, "body": _t_body, "quilt": _t_quilt, "linen": _t_linen, "front": _t_front, "tabletop": _t_table}
P.LIB.update({
    "v2_oak": lambda: _board_sheet((0.50, 0.375, 0.25), 930, (0.64, 0.52, 0.37)),
    "v2_dark": lambda: _board_sheet((0.27, 0.175, 0.12), 932, (0.46, 0.33, 0.22)),
    "v2_trim": lambda: _board_sheet((0.36, 0.245, 0.165), 934, (0.56, 0.44, 0.31)),
    "v2_seat": _t_seat, "v2_body": _t_body, "v2_quilt": _t_quilt, "v2_linen": _t_linen, "v2_tabletop": _t_table,
    "v2_front": _t_front, "v2_books": _t_books, "v2_metal": _t_metal, "v2_brass": _t_brass, "v2_shade": _t_shade,
    "v2_pot": _t_pot, "v2_door": _t_door, "v2_lake": _t_lake,
})
P.EMIT["v2_shade"] = 1.8


def _leaf_material():
    """Four long leaves side by side on a transparent sheet (tip at the top). The name ends in _cut: the PS1 shader then
    drops the empty pixels (scripts/core/ps1_material.gd)."""
    name = "v2_leaf_cut"
    if name in C.ctx.materials:
        return name
    r = np.random.default_rng(921)
    rgba = np.zeros((N, N, 4))
    for k in range(4):
        base = np.array(((0.23, 0.35, 0.18), (0.18, 0.29, 0.15), (0.28, 0.36, 0.18), (0.38, 0.31, 0.15))[k])
        bite = [(int(r.integers(30, 90)), r.choice((-1, 1)))]
        for y in range(N):
            t = 1 - y / (N - 1)                 # 0 at the stem, 1 at the tip
            half = 14.5 * math.sin(PI * min(1, 0.16 + 0.84 * t)) ** 0.75 * (1.0 if t < 0.97 else 0.4)
            for x in range(32):
                d = x - 15.5
                h = half
                for by, side in bite:
                    if d * side > 0:
                        h -= max(0, 4 - abs(y - by))
                if abs(d) > h:
                    continue
                c = base * (1 + 0.07 * math.sin(d * 1.6) + r.normal(0, 0.06) - 0.16 * (d > 0))
                if abs(d) < 1.1:
                    c = c * 1.45
                dry = max(0.0, (t - 0.74) / 0.26, (abs(d) - h + 3) / 4 * (0.4 if k < 3 else 0.9))
                c = c * (1 - min(1, dry) * 0.8) + np.array((0.42, 0.33, 0.17)) * min(1, dry) * 0.8
                rgba[y, k * 32 + x] = (*np.clip(c, 0, 1), 1)
    return _cut_sheet(name, rgba, (0.20, 0.28, 0.14))


def _cut_sheet(name, rgba, empty):
    """Material with holes from an N x N x 4 array (row 0 on top). name must end in _cut."""
    rgba[rgba[:, :, 3] == 0, :3] = empty
    img = bpy.data.images.new(name, N, N, alpha=True)
    img.pixels = rgba[::-1].flatten().tolist()
    img.filepath_raw = C.ctx.tex_dir + "/" + name + ".png"
    img.file_format = "PNG"
    img.save()
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image, tex.interpolation = img, "Closest"
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    bsdf.inputs["Roughness"].default_value = 1.0
    C.ctx.images[name], C.ctx.materials[name] = img, mat
    return name


# ------------------------------------------------------------------ mesh tools
def _uvl(bm):
    """The UV layer, always named UVMap: meshes of one material are merged by layer name, any other name loses its UVs."""
    return bm.loops.layers.uv.get("UVMap") or bm.loops.layers.uv.active or bm.loops.layers.uv.new("UVMap")


def _px(x, y):
    return (x / N, 1 - y / N)


class Quads:
    """Collects faces with hand-placed UVs. out: a direction the face must look to."""

    def __init__(self):
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new("UVMap")
        self.keep = self.bm.faces.layers.int.new("keep_uv")

    def add(self, pts, uvs, out):
        fc = self.bm.faces.new([self.bm.verts.new(p) for p in pts])
        fc[self.keep] = 1
        for lp, uv in zip(fc.loops, uvs):
            lp[self.uv].uv = uv
        fc.normal_update()
        if fc.normal.dot(Vector(out)) < 0:
            fc.normal_flip()

    def rect(self, pts, zone, out):
        """pts: lower left, lower right, upper right, upper left as seen from outside. zone: (x0, y0, x1, y1) in pixels."""
        x0, y0, x1, y1 = zone[0] + 0.5, zone[1] + 0.5, zone[2] - 0.5, zone[3] - 0.5
        self.add(pts, [_px(x0, y1), _px(x1, y1), _px(x1, y0), _px(x0, y0)], out)

    def done(self):
        bmesh.ops.remove_doubles(self.bm, verts=self.bm.verts, dist=1e-5)
        self.bm.normal_update()
        return self.bm


def _bar(profile, rows, xs, dz=None, off=0.0, end=END, scale=1.0):
    """Straight piece along X with the cross-section profile [(y, z), ...]. rows[i]: texture rows of the face between corner
    i and i + 1. xs: stations. dz(x): sag. off: shifts the grain, so two pieces never show the same stretch of wood."""
    q = Quads()
    n = len(profile)
    cy, cz = sum(p[0] for p in profile) / n, sum(p[1] for p in profile) / n
    at = [[(x, y, z + (dz(x) if dz else 0.0)) for y, z in profile] for x in xs]
    for i in range(n):
        k = (i + 1) % n
        (ya, za), (yb, zb) = profile[i], profile[k]
        out = (0, zb - za, ya - yb)
        if out[1] * ((ya + yb) / 2 - cy) + out[2] * ((za + zb) / 2 - cz) < 0:
            out = (0, -out[1], -out[2])
        r0, r1 = rows[i][0] + 0.5, rows[i][1] - 0.5
        for a, b, xa, xb in zip(at, at[1:], xs, xs[1:]):
            ua, ub = (xa * scale + off) * N, (xb * scale + off) * N
            q.add([a[i], b[i], b[k], a[k]], [_px(ua, r0), _px(ub, r0), _px(ub, r1), _px(ua, r1)], out)
    lo_y, hi_y = min(p[0] for p in profile), max(p[0] for p in profile)
    lo_z, hi_z = min(p[1] for p in profile), max(p[1] for p in profile)
    for ring, sx in ((at[0], -1), (at[-1], 1)):
        uvs = [_px(((y - lo_y) / max(hi_y - lo_y, 1e-3) * 0.25 + off) * N, end[0] + 1 + (hi_z - z) / max(hi_z - lo_z, 1e-3) * (end[1] - end[0] - 2)) for y, z in profile]
        q.add(ring, uvs, (sx, 0, 0))
    return q.done()


def _board(length, width, thick, off=0.0, sag=0.0, cham=0.0, face=FACE, cuts=1):
    """Flat board centred on the origin: length along X, width along Y. cham: one chamfer on the upper front (-Y) edge."""
    w, t, h = width / 2, thick / 2, length / 2
    prof, rows = [(w, t), (w, -t), (-w, -t)], [EDGE, face, EDGE]
    if cham:
        prof += [(-w, t - cham), (-w + cham, t)]
        rows += [(64, 70), face]
    else:
        prof, rows = prof + [(-w, t)], rows + [face]
    n = max(cuts, 4 if sag else 1)
    xs = [-h + length * i / n for i in range(n + 1)]
    return _bar(prof, rows, xs, (lambda x: -sag * (1 - (x / h) ** 2)) if sag else None, off)


UP = (0, -PI / 2, 0)            # turns a board lying along X so that it stands along Z (its width stays along Y)


def _leg(p0, p1, a, b, off=0.0):
    """Square leg from the foot p0 to the top p1, side a at the foot and b at the top."""
    q = Quads()
    ring = [[(p[0] + sx * s / 2, p[1] + sy * s / 2, p[2]) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for p, s in ((p0, a), (p1, b))]
    ln = abs(p1[2] - p0[2])
    for i, out in enumerate(((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0))):
        k = (i + 1) % 4
        u0, u1 = off * N + i * 17, off * N + i * 17 + ln * N
        q.add([ring[0][i], ring[0][k], ring[1][k], ring[1][i]], [_px(u0, 79), _px(u0, 65), _px(u1, 65), _px(u1, 79)], out)
    q.rect(ring[0], (0, 112, 16, 128), (0, 0, -1))
    return q.done()


def _wrap(bm, zone, zs=None):
    """Wrap a turned shape: angle across the zone, height down it."""
    uv = _uvl(bm)
    keep = bm.faces.layers.int.get("keep_uv") or bm.faces.layers.int.new("keep_uv")
    lo, hi = zs or (min(v.co.z for v in bm.verts), max(v.co.z for v in bm.verts))
    for fc in bm.faces:
        fc[keep] = 1
        mid = fc.calc_center_median()
        am = math.atan2(mid.y, mid.x)
        flat = abs(fc.normal.z) > 0.99 and len(fc.verts) > 4
        for lp in fc.loops:
            c = lp.vert.co
            da = (math.atan2(c.y, c.x) - am + PI) % (2 * PI) - PI
            x = zone[0] + (zone[2] - zone[0]) * (((am + da) / (2 * PI) + 0.5) if not flat else 0.5 + c.x)
            y = zone[3] - 0.5 - (zone[3] - zone[1] - 1) * (c.z - lo) / max(hi - lo, 1e-4)
            lp[uv].uv = _px(x, y)
    return bm


def _pad(w, d, h, top=(0, 0, 128, 96), side=(0, 96, 128, 128), crown=0.03, dent=0.03, at=(0.0, 0.0), soft=0.03, bulge=0.015, slump=0.0, seed=1):
    """Stuffed cushion: soft shoulder, one dent where somebody sits. slump: the filling has sunk towards -Y."""
    r = random.Random(seed)
    q = Quads()
    m = (-1.0, -0.5, 0.0, 0.5, 1.0)

    def top_pt(i, j):
        u, v = m[i], m[j]
        rim = max(abs(u), abs(v)) > 0.99
        k = 1 - soft / max(w, d) if rim else 1.0
        if rim and abs(u) + abs(v) > 1.9:
            k -= 0.02
        z = h / 2 - soft * 0.7 if rim else h / 2 + crown * (1 - u * u * 0.6) * (1 - v * v * 0.6) - dent * math.exp(-((u - at[0]) ** 2 + (v - at[1]) ** 2) / 0.28) + r.uniform(-0.004, 0.004)
        return (u * w / 2 * k, v * d / 2 * k - slump * (1 if v < 0 else 0.3), z)

    grid = [[top_pt(i, j) for j in range(5)] for i in range(5)]

    def uv(i, j):
        return _px(top[0] + 1 + (top[2] - top[0] - 2) * (m[i] + 1) / 2, top[3] - 1 - (top[3] - top[1] - 2) * (m[j] + 1) / 2)
    for i in range(4):
        for j in range(4):
            c = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
            q.add([grid[a][b] for a, b in c], [uv(a, b) for a, b in c], (0, 0, 1))
    loop = [(i, 0) for i in range(4)] + [(4, j) for j in range(4)] + [(i, 4) for i in range(4, 0, -1)] + [(0, j) for j in range(4, 0, -1)]
    for n, (i, j) in enumerate(loop):
        i2, j2 = loop[(n + 1) % 16]
        rows = []
        for a, b in ((i, j), (i2, j2)):
            u, v = m[a], m[b]
            g = 1 + 2 * bulge / max(w, d)
            rows.append((grid[a][b], (u * w / 2 * g, v * d / 2 * g - slump * (1.6 if v < 0 else 0.3), -h * 0.06), (u * (w / 2 - 0.012), v * (d / 2 - 0.012), -h / 2)))
        u, v = (m[i] + m[i2]) / 2, (m[j] + m[j2]) / 2
        out = (u if abs(u) > 0.99 else 0, v if abs(v) > 0.99 else 0, 0)
        x0, x1 = side[0] + (n % 4) * (side[2] - side[0]) / 4, side[0] + (n % 4 + 1) * (side[2] - side[0]) / 4
        ys = (side[1] + 0.5, (side[1] + side[3]) / 2, side[3] - 0.5)
        for s in (0, 1):
            q.add([rows[0][s], rows[1][s], rows[1][s + 1], rows[0][s + 1]], [_px(x0, ys[s]), _px(x1, ys[s]), _px(x1, ys[s + 1]), _px(x0, ys[s + 1])], out)
    # uses every point of the rim: a plain rectangle would leave cracks once the shader rounds the points
    q.add([(m[i] * (w / 2 - 0.012), m[j] * (d / 2 - 0.012), -h / 2) for i, j in loop],
          [_px(side[0] + 1 + (side[2] - side[0] - 2) * (m[i] + 1) / 2, side[3] - 1 - (side[3] - side[1] - 2) * (m[j] + 1) / 2) for i, j in loop], (0, 0, -1))
    return q.done()


def _body(w, d, z0, z1, low=0.14, k=(1.0, 1.0), off=0.0):
    """Carcass of a cupboard or machine: grain upwards and rubbed corners, a dirty strip at the foot. k: scale at the top."""
    q = Quads()
    low = min(low, (z1 - z0) * 0.4)
    rings = [[(sx * w / 2 * a, sy * d / 2 * b, z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z, a, b in ((z0, 1, 1), (z0 + low, 1, 1), (z1, k[0], k[1]))]
    for i, out in enumerate(((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0))):
        j, ln = (i + 1) % 4, (w, d)[i % 2] * N
        a, b, c = rings
        x = off * N + i * 31
        q.add([a[i], a[j], b[j], b[i]], [_px(x, 111), _px(x + ln, 111), _px(x + ln, 81), _px(x, 81)], out)
        x0, x1 = x + (z0 + low) * N, x + z1 * N
        q.add([b[i], b[j], c[j], c[i]], [_px(x0, 1), _px(x0, 63), _px(x1, 63), _px(x1, 1)], out)
    for ring, sz, r0, r1 in ((rings[2], 1, 1, 63), (rings[0], -1, 113, 127)):
        q.add(ring, [_px(0, r1), _px(w * N, r1), _px(w * N, r0), _px(0, r0)], (0, 0, sz))
    return q.done()


def _block(w, d, h, off=0.0, cham=0.0):
    """Box lying on z = 0 with the zones of a board."""
    return S.move(_board(w, d, h, off, 0.0, cham), (0, 0, h / 2))


def _planar(bm, rows=FACE, scale=1.0, off=0.0):
    """UVs for free shapes: length along the texture, the other direction fitted into the given rows."""
    uv = _uvl(bm)
    keep = bm.faces.layers.int.get("keep_uv") or bm.faces.layers.int.new("keep_uv")
    bm.normal_update()
    lo = [min(v.co[i] for v in bm.verts) for i in range(3)]
    sz = [max(max(v.co[i] for v in bm.verts) - lo[i], 1e-4) for i in range(3)]
    for fc in bm.faces:
        fc[keep] = 1
        ax = max(range(3), key=lambda i: abs(fc.normal[i]))
        a, b = [i for i in range(3) if i != ax]
        if sz[b] > sz[a] * 1.5:
            a, b = b, a
        for lp in fc.loops:
            c = lp.vert.co
            lp[uv].uv = _px((c[a] * scale + off) * N, rows[1] - 1 - (c[b] - lo[b]) / sz[b] * (rows[1] - rows[0] - 2))
    return bm


def _picture_uv(bm, zone=(0, 0, 128, 128), axes=(0, 2), flip=False):
    """Stretch one drawing over the whole shape, seen from the front."""
    uv = _uvl(bm)
    keep = bm.faces.layers.int.get("keep_uv") or bm.faces.layers.int.new("keep_uv")
    a, b = axes
    lo = [min(v.co[i] for v in bm.verts) for i in axes]
    sz = [max(max(v.co[i] for v in bm.verts) - l, 1e-4) for i, l in zip(axes, lo)]
    for fc in bm.faces:
        fc[keep] = 1
        for lp in fc.loops:
            u, w = (lp.vert.co[a] - lo[0]) / sz[0], (lp.vert.co[b] - lo[1]) / sz[1]
            lp[uv].uv = _px(zone[0] + 0.5 + (1 - u if flip else u) * (zone[2] - zone[0] - 1), zone[3] - 0.5 - w * (zone[3] - zone[1] - 1))
    return bm


def _tube(path, r, seg=4, r2=None, rows=FACE):
    """Rod with the grain along it. Four sides read as a square bar."""
    bm = S.tube(path, r, seg, r2)
    uv = bm.loops.layers.uv.active
    keep = bm.faces.layers.int.get("keep_uv")
    for fc in bm.faces:
        for lp in fc.loops:
            u, w = lp[uv].uv if fc[keep] else (0.5, 0.0)
            lp[uv].uv = _px(w * 0.6 * N, rows[0] + 2 + u * (rows[1] - rows[0] - 4))
        fc[keep] = 1
    return bm


def _turned(profile, seg=8, zone=(0, 0, 128, 64), cap=True):
    return _wrap(S.lathe(profile, seg, cap), zone)


def _frame(f, n, w, h, bar, front, inner, art, back, mat, pic, p=(0, 0, 0), rot=(0, 0, 0), cover=False, zone=(0, 0, 128, 128)):
    """Mitred bars around a recessed picture, screen or mirror (front = -Y). All parts share their corner points."""
    def ring(a, b, yy):
        return [(-a / 2, yy, -b / 2), (a / 2, yy, -b / 2), (a / 2, yy, b / 2), (-a / 2, yy, b / 2)]
    bk, out, inn, pc = ring(w, h, back), ring(w, h, front), ring(w - 2 * bar, h - 2 * bar, inner), ring(w - 2 * bar, h - 2 * bar, art)
    q = Quads()
    for i, nrm in enumerate(((0, 0, -1), (1, 0, 0), (0, 0, 1), (-1, 0, 0))):
        k = (i + 1) % 4
        ln = (w, h)[i % 2] * N
        for a, b, r0, r1, o in ((bk, out, 78, 70, nrm), (out, inn, 65, 79, (0, -1, 0)), (inn, pc, 113, 126, tuple(-c for c in nrm))):
            if (Vector(a[i]) - Vector(b[i])).length > 1e-5:
                q.add([a[i], a[k], b[k], b[i]], [_px(i * 23, r0), _px(i * 23 + ln, r0), _px(i * 23 + ln - 5, r1), _px(i * 23 + 5, r1)], o)
    if cover:
        q.add(bk, [_px(0, 62), _px(w * N, 62), _px(w * N, 2), _px(0, 2)], (0, 1, 0))
    f.add(n, q.done(), p, mat, rot=rot, smooth=0, ao=False)
    q = Quads()
    q.rect(pc, zone, (0, -1, 0))
    f.add(n + "in", q.done(), p, pic, rot=rot, smooth=0, ao=False)


def _bend(bm, fn):
    """Move every point by fn(x, y, z)."""
    for v in bm.verts:
        v.co += Vector(fn(*v.co))
    bm.normal_update()
    return bm


def _uv_cells(bm, cells, axes=(0, 2)):
    """Faces whose middle lies in a cell (u0, v0, u1, v1, zone) show that part of the drawing."""
    uv = _uvl(bm)
    keep = bm.faces.layers.int.get("keep_uv") or bm.faces.layers.int.new("keep_uv")
    a, b = axes
    for fc in bm.faces:
        m = fc.calc_center_median()
        for u0, v0, u1, v1, z in cells:
            if u0 < m[a] < u1 and v0 < m[b] < v1:
                fc[keep] = 1
                for lp in fc.loops:
                    u, w = (lp.vert.co[a] - u0) / (u1 - u0), (lp.vert.co[b] - v0) / (v1 - v0)
                    lp[uv].uv = _px(z[0] + 0.5 + u * (z[2] - z[0] - 1), z[3] - 0.5 - w * (z[3] - z[1] - 1))
                break
    return bm


def _darken(obj, fn):
    """Extra baked shade. fn(x, y, z) in the coordinates of the mesh, never below 0.45 in total."""
    layer = obj.data.color_attributes.get("Shade")
    if layer is None:       # tools/check_overlap.py builds without vertex colours
        return obj
    for lp in obj.data.loops:
        k = layer.data[lp.index].color[0] * fn(*obj.data.vertices[lp.vertex_index].co)
        k = max(0.45, min(1.0, k))
        layer.data[lp.index].color = (k, k, k, 1.0)


# ------------------------------------------------------------------ living room
def sofa(x, y, yaw=0.0, w=1.9, mat=None):
    """Reference: the sagging, sat-in furniture of images (68). Left seat is used more than the right one."""
    f = F((x, y, 0), yaw, "sofa")
    body, seat = tint("body", mat), tint("seat", mat)
    aw = 0.19
    inner = w - 2 * aw
    hw = w / 2 - 0.03
    f.add("base", _bar([(0.40, 0.09), (-0.385, 0.09), (-0.395, 0.335), (0.40, 0.335)], [SKIRT[::-1], SKIRT[::-1], BROAD, BROAD], [-hw, hw], scale=0.8), (0, 0, 0), body, smooth=0)
    # back: leans, its top edge has sunk in the middle
    back = (4, 44)                                   # plain cloth, no piping
    xs = [-w / 2 + 0.10 + (w - 0.20) * i / 4 for i in range(5)]
    f.add("back", _bar([(0.25, 0.12), (0.43, 0.12), (0.455, 0.70), (0.440, 0.800), (0.385, 0.825), (0.330, 0.74)], [SKIRT, SKIRT[::-1], back, back, back, back],
                       xs, lambda v: -0.018 * (1 - (v / (w / 2)) ** 2) - 0.008 * (v > 0), 0.13, back, 0.8), (0, 0, 0), body, smooth=35)
    for sx, sink in ((-1, 0.014), (1, 0.0)):             # the left arm is pressed down where the elbow rests
        q = Quads()
        st = [(-0.400, 0.555, 0.0), (-0.385, 0.600, 0.0), (-0.10, 0.628 - sink, 0.006), (0.20, 0.655 - sink * 0.4, 0.0), (0.40, 0.672, 0.0)]
        rings = [[(-aw / 2, yy, 0.095), (-aw / 2 - b, yy, top - 0.045), (-aw / 2 + 0.035, yy, top), (aw / 2 - 0.035, yy, top), (aw / 2 + b, yy, top - 0.045), (aw / 2, yy, 0.095)] for yy, top, b in st]
        for (a, sa), (b, sb) in zip(zip(rings, st), zip(rings[1:], st[1:])):
            ua, ub = 64 + sa[0] * 110, 64 + sb[0] * 110
            for i, (r0, r1, out) in enumerate(((127, 82, (-1, 0, 0)), (50, 55, (-1, 0, 1)), (55, 73, (0, 0, 1)), (73, 78, (1, 0, 1)), (82, 127, (1, 0, 0)))):
                q.add([a[i], b[i], b[i + 1], a[i + 1]], [_px(ua, r0), _px(ub, r0), _px(ub, r1), _px(ua, r1)], out)
        for ring, out in ((rings[0], (0, -1, 0)), (rings[-1], (0, 1, 0))):
            q.add(ring, [_px(64 + c[0] * 200, 127 - (c[2] - 0.095) * 78) for c in ring], out)
        f.add("arm%d" % sx, q.done(), (sx * (w / 2 - aw / 2 - 0.006), 0, 0), body, smooth=35)
    n = 3 if inner > 1.75 else 2 if inner > 0.8 else 1
    cw = inner / n
    for i in range(n):
        cx = -inner / 2 + cw * (i + 0.5)
        used = 1.0 if i == 0 else 0.45
        o = f.add("sc%d" % i, _pad(cw - 0.012, 0.63, 0.165, crown=0.028, dent=0.050 * used, at=(0.10 - 0.25 * i, -0.05), slump=0.008 * used, seed=i + 1),
                  (cx, -0.095, 0.410), seat, rot=(0.0, 0.010 * (1 - 2 * i), 0.008 * (1 - i)), smooth=50)
        _darken(o, lambda a, b, c, cw=cw: 1 - 0.28 * max(0, abs(a) / (cw / 2) - 0.8) / 0.2 - 0.30 * max(0, (b - 0.20) / 0.11))
        # the back cushions have slipped: one leans sideways, the filling hangs low
        o = f.add("bc%d" % i, _pad(cw + 0.004, 0.44 - 0.015 * i, 0.20, top=(7, 7, 121, 89), crown=0.10, dent=0.030, at=(0.1, 0.30), slump=0.016, bulge=0.030, soft=0.060, seed=i + 5),
              (cx, 0.190, 0.680 - 0.008 * i), seat, rot=(PI / 2 - 0.19, 0, 0) if i == 0 else (PI / 2 - 0.23, 0.030, 0.015), smooth=70)
        _darken(o, lambda a, b, c, cw=cw: 1 - 0.35 * max(0, abs(a) / (cw / 2) - 0.75) / 0.25 - 0.35 * max(0, (-b - 0.10) / 0.12))
    for sx in (-1, 1):
        for sy in (-1, 1):
            f.add("ft%d%d" % (sx, sy), _leg((sx * (w / 2 - 0.11), sy * 0.33, 0), (sx * (w / 2 - 0.12), sy * 0.33, 0.10), 0.040, 0.060), (0, 0, 0), P.M("v2_dark"), smooth=0)
    f.hit("s", (w, 0.80, 0.46), (0, 0, 0.23))
    f.hit("b", (w, 0.24, 0.85), (0, 0.32, 0.425))


def _top(f, w, d, h, top, t=0.036, c=0.014):
    """Table top with the drawing of `tabletop`; sags 5 mm, front edge chamfered."""
    q = Quads()
    xs = [-w / 2 + w * i / 4 for i in range(5)]

    def at(a, b, k):
        return (a, b, h - t + k * t - 0.005 * (1 - (2 * a / w) ** 2))
    for xa, xb in zip(xs, xs[1:]):
        uv = [_px(2 + 124 * (a / w + 0.5), 126 - 124 * (b / d + 0.5)) for a, b in ((xa, -d / 2 + c), (xb, -d / 2 + c), (xb, d / 2), (xa, d / 2))]
        q.add([at(xa, -d / 2 + c, 1), at(xb, -d / 2 + c, 1), at(xb, d / 2, 1), at(xa, d / 2, 1)], uv, (0, 0, 1))
        for yy, k0, yy2, k1, out in ((-d / 2, 0, -d / 2, 1 - c / t, (0, -1, 0)), (-d / 2, 1 - c / t, -d / 2 + c, 1, (0, -1, 1)), (d / 2, 0, d / 2, 1, (0, 1, 0))):
            q.add([at(xa, yy, k0), at(xb, yy, k0), at(xb, yy2, k1), at(xa, yy2, k1)], [_px(xa / w * 124 + 64, 127), _px(xb / w * 124 + 64, 127), _px(xb / w * 124 + 64, 122), _px(xa / w * 124 + 64, 122)], out)
    for xx, sx in ((-w / 2, -1), (w / 2, 1)):
        prof = [(-d / 2, 0), (d / 2, 0), (d / 2, 1), (-d / 2 + c, 1), (-d / 2, 1 - c / t)]
        q.add([at(xx, b, k) for b, k in prof], [_px(125 if sx > 0 else 3 + 3 * k, 126 - 124 * (b / d + 0.5)) for b, k in prof], (sx, 0, 0))
    q.add([at(a, b, 0) for a, b in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))], [_px(4, 44), _px(124, 44), _px(124, 84), _px(4, 84)], (0, 0, -1))
    f.add("top", q.done(), (0, 0, 0), top, smooth=0)


def _round_table(f, w, h, top, leg):
    R, seg = w / 2, 14
    q = Quads()
    a = [2 * PI * i / seg for i in range(seg)]
    rim = [[(rr * math.cos(k), rr * math.sin(k), z) for k in a] for rr, z in ((R - 0.012, h), (R, h - 0.012), (R - 0.01, h - 0.040))]
    q.add(rim[0], [_px(64 + 62 * math.cos(k), 64 - 62 * math.sin(k)) for k in a], (0, 0, 1))
    for u, v, r0, r1 in ((rim[0], rim[1], 124, 126), (rim[1], rim[2], 122, 127)):
        for i in range(seg):
            k = (i + 1) % seg
            out = (math.cos(a[i] + PI / seg), math.sin(a[i] + PI / seg), 0.1)
            q.add([u[i], u[k], v[k], v[i]], [_px(i * 9, r0), _px(i * 9 + 9, r0), _px(i * 9 + 9, r1), _px(i * 9, r1)], out)
    q.add(rim[2], [_px(64 + 30 * math.cos(k), 64 - 30 * math.sin(k)) for k in a], (0, 0, -1))
    f.add("top", q.done(), (0, 0, 0), top, rot=(0.004, 0.006, 0), smooth=0)
    f.add("stem", _turned([(0.055, 0.06), (0.062, 0.12), (0.034, 0.17), (0.032, h * 0.72), (0.060, h * 0.82), (R * 0.36, h - 0.040)], 7), (0, 0, 0), leg, smooth=0)
    b = min(0.36, R * 0.62)
    for i in range(4):
        an = i * PI / 2 + PI / 4
        c, s = math.cos(an), math.sin(an)
        f.add("ft%d" % i, _tube([(c * 0.03, s * 0.03, 0.13), (c * b * 0.55, s * b * 0.55, 0.075), (c * b, s * b, 0.022 + 0.004 * (i == 2))], 0.034, 4, 0.022), (0, 0, 0), leg, smooth=0)
    f.hit("c", (w * 0.8, w * 0.8, h), (0, 0, h / 2))


def table(x, y, yaw=0.0, w=1.2, d=0.7, h=0.75, mat=None, leg=None, rnd=False):
    """Three boards on a frame; the drinkers sit on the -Y side."""
    f = F((x, y, 0), yaw, "table")
    wood = sheet(leg) if leg else P.M("v2_oak")
    if rnd:
        return _round_table(f, w, h, tint("tabletop", mat), wood)
    _top(f, w, d, h, tint("tabletop", mat))
    t = 0.036
    ap = 0.075 if h > 0.55 else 0.055
    for sy in (-1, 1):
        f.add("ax%d" % sy, S.move(_board(w - 0.16, ap, 0.022, 0.3 * sy), (0, sy * (d / 2 - 0.075), h - t - ap / 2 - 0.004), (PI / 2, 0, 0)), (0, 0, 0), wood, smooth=0)
    for sx in (-1, 1):
        f.add("ay%d" % sx, S.move(_board(d - 0.16, ap, 0.022, 0.1 * sx), (sx * (w / 2 - 0.085), 0, h - t - ap / 2 - 0.004), (PI / 2, 0, PI / 2)), (0, 0, 0), wood, smooth=0)
    off = random.Random(int(abs(x * 31 + y * 17) * 10) + 3)
    for sx in (-1, 1):
        for sy in (-1, 1):
            e = [off.uniform(-0.008, 0.008) for _ in range(2)]
            a, b = sx * (w / 2 - 0.075), sy * (d / 2 - 0.075)
            f.add("leg%d%d" % (sx, sy), _leg((a + sx * 0.022 + e[0], b + sy * 0.018 + e[1], 0), (a, b, h - t - 0.001), 0.032, 0.052, 0.2 * sx + 0.1 * sy), (0, 0, 0), wood, smooth=0)
    f.hit("c", (w, d, h), (0, 0, h / 2))


def _fill_books(f, tag, z, x0, x1, hmax, d, rnd):
    """A row of books drawn from one sheet: spine, covers and page edge. The backs are never seen and are left out."""
    q = Quads()

    def book(cx, bw, bd, bh, i, lean=0.0, zz=0.0, flat=False, turn=0.0, front=None):
        col = (i % 16) * 8
        fy = (-d / 2 + 0.035) if front is None else front
        m = Matrix.Translation((cx, 0, z + zz)) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Rotation(lean, 4, "Y")
        if flat:
            m = m @ Matrix.Translation((-bh / 2, 0, bw / 2)) @ Matrix.Rotation(PI / 2, 4, "Y")
        a, b = -bw / 2, bw / 2

        def at(u, v, t):
            return tuple(m @ Vector((u, v, t)))
        r3 = m.to_3x3()
        for pts, zone, out in (([(a, fy, 0), (b, fy, 0), (b, fy, bh), (a, fy, bh)], (col, 0, col + 8, 80), (0, -1, 0)),
                               ([(a, fy + bd, 0), (a, fy, 0), (a, fy, bh), (a, fy + bd, bh)], (col, 96, col + 8, 128), (-1, 0, 0)),
                               ([(b, fy, 0), (b, fy + bd, 0), (b, fy + bd, bh), (b, fy, bh)], (col, 96, col + 8, 128), (1, 0, 0)),
                               ([(a, fy, bh), (b, fy, bh), (b, fy + bd, bh), (a, fy + bd, bh)], (col * 2 % 96, 80, col * 2 % 96 + 20, 96), (0, 0, 1))):
            q.rect([at(*p) for p in pts], zone, r3 @ Vector(out))

    cx = x0
    while cx < x1 - 0.05:
        pick = rnd.random()
        if pick < 0.13 and x1 - cx > 0.26:
            zz = 0.0
            for k in range(rnd.randint(2, 4)):
                t = rnd.uniform(0.022, 0.042)
                book(cx + 0.12, t, 0.15, rnd.uniform(0.19, 0.23), rnd.randrange(16), 0, zz, True, rnd.uniform(-0.12, 0.12))
                zz += t
            cx += 0.255
        elif pick < 0.26 and x1 - cx > 0.20:
            cx += rnd.uniform(0.06, 0.15)                 # a gap: something was taken out
        else:
            count = rnd.randint(3, 7)
            size = rnd.uniform(0.19, min(hmax - 0.05, 0.28))
            for k in range(count):
                bw = rnd.uniform(0.030, 0.062)
                if cx + bw > x1:
                    break
                book(cx + bw / 2, bw, rnd.uniform(0.15, 0.20), size * rnd.uniform(0.86, 1.06), rnd.randrange(16), 0, 0, False, 0, -d / 2 + rnd.uniform(0.025, 0.055))
                cx += bw + 0.0015
            if cx + 0.12 < x1 and rnd.random() < 0.55:    # the last one leans on its neighbours
                lean = rnd.uniform(0.16, 0.26)
                bw = 0.032
                book(cx + bw / 2 + 0.004 + size * 0.9 * math.sin(lean) - bw * 0.1, bw, 0.16, size * 0.9, rnd.randrange(16), -lean, bw / 2 * math.sin(lean) + 0.001)
                cx += bw + size * 0.9 * math.sin(lean) + 0.02
    f.add(tag, q.done(), (0, 0, 0), P.M("v2_books"), smooth=0)


def shelf(x, y, yaw=0.0, w=1.0, h=1.9, d=0.32, mat=None, books=True, seed=1):
    """Cheap bookcase: boards bend under the books, the cornice has come loose at one end."""
    f = F((x, y, 0), yaw, "shelf")
    oak = sheet(mat) if mat else P.M("v2_oak")
    for sx in (-1, 1):
        f.add("s%d" % sx, S.move(_board(h - 0.05, d, 0.030, 0.37 * sx), (sx * w / 2, 0, (h - 0.05) / 2), UP), (0, 0, 0), oak, smooth=0)
    f.add("cor", S.move(_board(w + 0.10, d + 0.05, 0.042, 0.2, cham=0.016), (0, -0.01, h - 0.030), (0, 0.006, 0)), (0, 0, 0), oak, smooth=0)
    f.add("kick", S.move(_board(w - 0.03, 0.07, 0.018, 0.5, face=LOW), (0, -d / 2 + 0.035, 0.035), (PI / 2, 0, 0)), (0, 0, 0), oak, smooth=0)
    q = Quads()
    q.rect([(-w / 2, d / 2 - 0.012, 0.02), (w / 2, d / 2 - 0.012, 0.02), (w / 2, d / 2 - 0.012, h - 0.05), (-w / 2, d / 2 - 0.012, h - 0.05)], (64, 80, 128, 128), (0, -1, 0))
    q.rect([(w / 2, d / 2, 0.02), (-w / 2, d / 2, 0.02), (-w / 2, d / 2, h - 0.05), (w / 2, d / 2, h - 0.05)], (64, 80, 128, 128), (0, 1, 0))
    f.add("back", q.done(), (0, 0, 0), tint("front", mat), smooth=0)
    rnd = random.Random(seed)
    gap = (h - 0.13) / 4
    for i in range(4):
        z, sag = 0.08 + i * gap, (0.0, 0.010, 0.015, 0.007)[i]
        o = f.add("b%d" % i, S.move(_board(w - 0.028, d - 0.03, 0.026, 0.23 * i, sag), (0, 0, z)), (0, 0, 0), oak, smooth=0)
        _darken(o, lambda a, b, c: 1 - 0.40 * max(0, (b + 0.05) / (d / 2)))
        if books:
            _fill_books(f, "bk%d" % i, z + 0.013 - sag * 0.75, -w / 2 + 0.03, w / 2 - 0.03, gap, d, rnd)
    f.hit("c", (w, d, h), (0, 0, h / 2))


def _bar_handle(f, n, p, length, vertical=True):
    """Square bar handle, thick enough to stay visible at 3 m."""
    hx, hz = (0.010, length / 2) if vertical else (length / 2, 0.010)
    f.add(n, S.box((hx * 2, 0.014, hz * 2)), (p[0], p[1] - 0.028, p[2]), P.M("v2_brass"), smooth=0)
    for s in (-1, 1):
        f.add(n + "f%d" % s, S.box((0.014, 0.030, 0.014)), (p[0] + (0 if vertical else s * (hx - 0.015)), p[1] - 0.013, p[2] + (s * (hz - 0.015) if vertical else 0)), P.M("v2_brass"), smooth=0)


def _front(w, h, t, zone, mirror=False):
    """Cupboard door or drawer: the painted front, plain edges. Front = -Y, centred."""
    q = Quads()
    a, b, c = w / 2, t / 2, h / 2
    z = (zone[2], zone[1], zone[0], zone[3]) if mirror else zone
    x0, x1 = (z[0] - 0.5, z[2] + 0.5) if mirror else (z[0] + 0.5, z[2] - 0.5)
    q.add([(-a, -b, -c), (a, -b, -c), (a, -b, c), (-a, -b, c)], [_px(x0, z[3] - 0.5), _px(x1, z[3] - 0.5), _px(x1, z[1] + 0.5), _px(x0, z[1] + 0.5)], (0, -1, 0))
    strip = (min(z[0], z[2]) + 2, z[1] + 1, min(z[0], z[2]) + 6, z[3] - 1)
    for s in (-1, 1):
        q.rect([(s * a, -b, -c), (s * a, b, -c), (s * a, b, c), (s * a, -b, c)], strip, (s, 0, 0))
        q.rect([(-a, -b, s * c), (a, -b, s * c), (a, b, s * c), (-a, b, s * c)], strip, (0, 0, s))
    q.rect([(a, b, -c), (-a, b, -c), (-a, b, c), (a, b, c)], (64, 80, 128, 128), (0, 1, 0))
    return q.done()


DOOR_ZONE, DRAWER_ZONE, DEVICE_ZONE = (0, 0, 64, 64), (64, 0, 128, 48), (64, 48, 128, 80)


def media_unit(x, y, yaw=0.0, w=2.4, d=0.4, h=0.45, mat=None):
    """Low TV bench. The long top hangs a little, the left door no longer closes."""
    f = F((x, y, 0), yaw, "media")
    oak, lg, t = sheet(mat) if mat else P.M("v2_oak"), 0.12, 0.024
    f.add("top", S.move(_board(w, d, 0.032, 0.1, 0.009, 0.012), (0, 0, h - 0.016)), (0, 0, 0), oak, smooth=0)
    f.add("bot", S.move(_board(w - 0.03, d - 0.02, t, 0.6), (0, 0, lg + t / 2)), (0, 0, 0), oak, smooth=0)
    q = Quads()
    for yy, s in ((d / 2 - 0.02, -1), (d / 2 - 0.006, 1)):
        q.rect([(s * -w / 2 * 0.985, yy, lg), (s * w / 2 * 0.985, yy, lg), (s * w / 2 * 0.985, yy, h - 0.03), (s * -w / 2 * 0.985, yy, h - 0.03)], (64, 80, 128, 128), (0, s, 0))
    f.add("back", q.done(), (0, 0, 0), tint("front", mat), smooth=0)
    iw, top = (w - 0.05) / 3, h - 0.036
    mid = (lg + t + top) / 2
    for i, sx in enumerate((-1.5, -0.5, 0.5, 1.5)):
        f.add("dv%d" % i, S.move(_board(top - lg - 0.004, d - 0.03, t, 0.3 * i), (sx * iw, 0, (top + lg) / 2 - 0.002), UP), (0, 0, 0), oak, smooth=0)
    dh = top - lg - t - 0.012
    for sx in (-1, 1):
        o = (0.020 if sx < 0 else 0.0)               # open angle
        hinge = Vector((sx * (1.5 * iw - 0.014), -d / 2 + 0.014, mid))
        turn = Matrix.Rotation(-sx * -o, 4, "Z")
        bm = S.move(_front(iw - 0.030, dh, 0.020, DOOR_ZONE, sx > 0), (-sx * (iw - 0.030) / 2, 0, -0.004 if sx < 0 else 0))
        bm.transform(Matrix.Translation(hinge) @ turn)
        f.add("d%d" % sx, bm, (0, 0, 0), tint("front", mat), smooth=0)
        g = Matrix.Translation(hinge) @ turn @ Vector((-sx * (iw - 0.085), -0.010, 0))
        _bar_handle(f, "h%d" % sx, tuple(g), 0.12)
    o = f.add("mid", S.move(_board(iw - 0.024, d - 0.05, 0.018, 0.8, 0.004), (0, 0.005, mid)), (0, 0, 0), oak, smooth=0)
    _darken(o, lambda a, b, c: 1 - 0.35 * max(0, (b + 0.05) / (d / 2)))
    f.add("player", _front(0.40, 0.055, 0.24, DEVICE_ZONE), (0.05, -0.03, mid + 0.033), P.M("v2_front"), rot=(0, 0, 0.05), smooth=0)
    for sx in (-1, 1):
        for sy in (-1, 1):
            f.add("leg%d%d" % (sx, sy), _leg((sx * (w / 2 - 0.05), sy * (d / 2 - 0.05), 0), (sx * (w / 2 - 0.08), sy * (d / 2 - 0.07), lg + 0.002), 0.028, 0.044, 0.2 * sx), (0, 0, 0), P.M("v2_dark"), smooth=0)
    f.hit("c", (w, d, h), (0, 0, h / 2))


def floor_lamp(x, y, h=1.65, mat=None):
    """Bent a little by years of moving it, the shade sits crooked. The light itself is set by the location."""
    f = F((x, y, 0), 0, "flamp")
    metal = P.M("v2_metal")
    f.add("base", _wrap(S.lathe([(0.150, 0), (0.148, 0.022), (0.060, 0.034), (0.026, 0.060)], 8), (0, 0, 128, 128)), (0, 0, 0), metal, smooth=30)
    lean = 0.018
    pole = S.tube([(0, 0, 0.05), (0.004, 0, h * 0.45), (lean, 0.004, h - 0.13)], 0.016, 5)
    f.add("pole", _wrap(pole, (0, 0, 64, 90)), (0, 0, 0), metal)
    f.add("joint", _wrap(S.lathe([(0.018, 0), (0.026, 0.012), (0.026, 0.035), (0.018, 0.047)], 6), (0, 0, 64, 90)), (0.004, 0, h * 0.45), P.M("v2_brass"), smooth=0)
    shade = _wrap(S.lathe([(0.190, -0.06), (0.212, -0.14), (0.140, 0.14), (0.030, 0.135)], 9), (0, 0, 128, 128), (-0.14, 0.14))
    f.add("shade", shade, (lean * 0.4, 0, h + 0.005), P.M("v2_shade"), rot=(0.035, 0.055, 0), smooth=0, ao=False)
    f.add("cord", S.tube([(lean + 0.10, -0.05, h - 0.09), (lean + 0.10, -0.05, h - 0.30)], 0.008, 3), (0, 0, 0), P.M("v2_brass"), ao=False)
    f.add("knob", S.box((0.024, 0.024, 0.030)), (lean + 0.10, -0.05, h - 0.31), P.M("v2_brass"), ao=False, smooth=0)


def plant(x, y, h=0.9, pot=None, spread=None):
    """A neglected house plant. Leaves are bent cards with a cut-out leaf painted on, both sides drawn."""
    f = F((x, y, 0), (x * 83 + y * 41) % 360, "plant")
    clay = P.M("v2_pot") if pot in (None, "wood_red") else sheet(pot)
    f.add("dish", _wrap(S.lathe([(0.150, 0), (0.176, 0.022), (0.160, 0.022), (0.150, 0.010)], 10), (0, 96, 128, 128)), (0, 0, 0), clay, smooth=0)
    f.add("pot", _wrap(S.lathe([(0.138, 0.010), (0.166, 0.235), (0.190, 0.240), (0.187, 0.300), (0.158, 0.298), (0.150, 0.255)], 10), (0, 0, 128, 128)), (0, 0, 0), clay, rot=(0.0, 0.012, 0), smooth=0)
    f.add("soil", S.lathe([(0.156, 0.250), (0.05, 0.276)], 8), (0, 0, 0), "dirt", smooth=0)
    rnd = random.Random(int(abs(x * 100 + y * 10)))
    reach_max = (h * 0.5 if spread is None else spread) - 0.08
    q = Quads()
    n = 11
    top = h * 0.93                                   # the same height as the plant it replaces
    for i in range(n):
        a = i * 2.399 + rnd.uniform(-0.3, 0.3)
        k = i / (n - 1)                              # 0: young upright leaf in the middle, 1: old one that hangs out over the rim
        dry = i in (7, 10)
        rise = (top - 0.25) * (1.0 - 0.62 * k) * rnd.uniform(0.92, 1.0)
        reach = reach_max * (0.34 + 0.66 * min(1, k * 1.6)) * rnd.uniform(0.92, 1.0)
        wd = (0.040 + 0.030 * h) * rnd.uniform(0.9, 1.1)
        reach *= 0.8 if dry else 1
        droop = 0.95 if dry else 0.05 + 0.62 * k
        c, s = math.cos(a), math.sin(a)
        twist = rnd.uniform(-0.25, 0.25)
        col = 3 if dry else rnd.choice((0, 0, 1, 2))
        pts = []
        for t in (0.0, 0.40, 0.72, 1.0):
            out, z = 0.02 + reach * t ** 1.35, 0.25 + rise * (t - droop * t ** 3) / (1 - 0.30 * droop)
            tw = twist * t
            side = (-s * math.cos(tw), c * math.cos(tw), math.sin(tw))
            row = [(c * out + e * side[0] * wd, s * out + e * side[1] * wd, max(0.05, z + e * side[2] * wd + 0.38 * wd)) for e in (-1, 1)]
            pts.append((row[0], (c * out, s * out, max(0.05, z)), row[1], 126.5 - 126 * t))
        for p0, p1 in zip(pts, pts[1:]):
            for e in (0, 1):                         # two halves, folded up along the rib
                x0, x1 = col * 32 + 0.5 + 15.5 * e, col * 32 + 16.0 + 15.5 * e
                quad = [p0[e], p0[e + 1], p1[e + 1], p1[e]]
                uvs = [_px(x0, p0[3]), _px(x1, p0[3]), _px(x1, p1[3]), _px(x0, p1[3])]
                nrm = (Vector(quad[1]) - Vector(quad[0])).cross(Vector(quad[3]) - Vector(quad[0]))
                q.add(quad, uvs, nrm)
                q.add(quad, uvs, -nrm)
    bm = q.bm                                       # not merged: the two sides of a leaf must stay separate
    bm.normal_update()
    leaves = f.add("leaves", bm, (0, 0, 0), _leaf_material(), smooth=0, ao=False)
    _darken(leaves, lambda a, b, c: 0.60 + 0.40 * min(1, math.hypot(a, b) / (reach_max * 0.7)) if c < h * 0.75 else 1.0)


# ------------------------------------------------------------------ bedroom
def bed(x, y, yaw=0.0, w=1.6, l=2.0, sheet_=None, quilt=None, frame=None, made=False):
    """Reference: images (68). Board headboard, quilt thrown back on one side. Head = +Y."""
    f = F((x, y, 0), yaw, "bed")
    oak, linen, cover = sheet(frame) if frame else P.M("v2_oak"), tint("linen", sheet_), tint("quilt", quilt)
    for sx in (-1, 1):
        f.add("rail%d" % sx, S.move(_board(l + 0.10, 0.17, 0.034, 0.4 * sx), (sx * (w / 2 + 0.022), 0.05, 0.255), (PI / 2, 0, PI / 2)), (0, 0, 0), oak, smooth=0)
        f.add("post%d" % sx, S.move(_board(1.06 - 0.012 * (sx > 0), 0.065, 0.060, 0.2 * sx, cuts=1), (sx * (w / 2 + 0.030), l / 2 + 0.115, 0.53 - 0.006 * (sx > 0)), UP), (0, 0, 0), oak, smooth=0)
        f.add("leg%d" % sx, _leg((sx * (w / 2 + 0.005), -l / 2 + 0.01, 0), (sx * (w / 2 + 0.005), -l / 2 + 0.01, 0.20), 0.050, 0.066, 0.3 * sx), (0, 0, 0), oak, smooth=0)
    f.add("foot", S.move(_board(w + 0.10, 0.23, 0.036, 0.15), (0, -l / 2 - 0.040, 0.27), (PI / 2, 0, 0)), (0, 0, 0), oak, smooth=0)
    for i, (z, tilt) in enumerate(((0.56, 0.0), (0.745, 0.006), (0.925, -0.003))):        # three boards with gaps
        f.add("hb%d" % i, S.move(_board(w + 0.01, 0.155, 0.026, 0.27 * i), (0, l / 2 + 0.108, z), (PI / 2, tilt, 0)), (0, 0, 0), oak, smooth=0)
    f.add("cap", S.move(_board(w + 0.135, 0.085, 0.040, 0.7, 0.006, 0.014), (0, l / 2 + 0.114, 1.075)), (0, 0, 0), oak, smooth=0)
    o = f.add("mat", _pad(w - 0.02, l - 0.02, 0.24, crown=0.018, dent=0.022, at=(-0.35, 0.1), soft=0.045, bulge=0.01, seed=3), (0, 0, 0.365), linen, smooth=50)
    _darken(o, lambda a, b, c: 1 - 0.25 * max(0, (b - l * 0.38) / (l * 0.12)))
    top, rr = 0.500, random.Random(int(abs(x * 31 + y * 17) * 10))
    ph = [rr.uniform(0, 6.28) for _ in range(4)]
    half = w / 2 + 0.030

    def edge(s):
        """Where the quilt ends towards the head: pulled far back on the side one gets out (-X)."""
        return l * (0.16 if made else 0.06) + (0.02 if made else 0.26) * s / half - 0.05 * math.sin(s * 5 + ph[0]) * (0.3 if made else 1)

    def point(u, v):
        drop = 0.20 + 0.04 * math.sin(v * 9 + ph[1])
        s = (half + drop) * (2 * u - 1)
        y1 = edge(max(-half, min(half, s)))
        yy = y1 + (-l / 2 - 0.16 - y1) * v
        out = max(0.0, abs(s) - half)
        z = top + 0.032 - 0.018 * max(0, abs(s) - half + 0.10) / 0.10 * (out == 0)
        flat = (out == 0) * min(1.0, (half - abs(s)) / 0.18)
        bump = 0.030 * abs(math.sin(s * 3.1 + yy * 2.3 + ph[2])) ** 2 + 0.022 * abs(math.sin(yy * 4.7 - s * 2.0 + ph[3])) ** 3
        xx = math.copysign(min(abs(s), half + 0.010 + 0.014 * math.sin(yy * 8 + ph[1]) * min(1, out * 8)), s)
        over = max(0.0, (-l / 2 - 0.005) - yy)
        if over:
            yy = -l / 2 - 0.064 - 0.006 * math.sin(s * 7)
        return (xx, yy, z + bump * flat - out - over * 0.9)
    q = Quads()
    nu, nv = 14, 10
    g = [[point(i / nu, j / nv) for j in range(nv + 1)] for i in range(nu + 1)]
    for i in range(nu):
        for j in range(nv):
            c = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
            pts = [g[a][b] for a, b in c]
            mx = sum(p[0] for p in pts) / 4
            lowy = min(p[1] for p in pts) < -l / 2 - 0.03
            q.add(pts, [(a / nu * 2.0, 1 - b / nv * 1.35) for a, b in c], (mx * 0.6, -1.0 if lowy else 0.0, 1.0))
    f.add("quilt", q.done(), (0, 0, 0), cover, smooth=45)
    # the turned-back hem: a thick uneven roll along the edge
    q = Quads()
    st = []
    for i in range(9):
        s = -half + 2 * half * i / 8
        side = i in (0, 8)                            # the ends lie flat and hang over the edge of the mattress
        r = 0.022 if side else 0.052 + 0.020 * math.sin(i * 1.7 + ph[0])
        cy, cz = edge(s) - 0.03, top + (-0.015 if side else 0.030 + r * 0.42)
        st.append([(s, cy + 1.5 * r * math.cos(a), cz + 0.80 * r * math.sin(a)) for a in (PI * 2 * j / 6 for j in range(6))])
    for i in range(8):
        for j in range(6):
            k = (j + 1) % 6
            a = PI * 2 * (j + 0.5) / 6
            q.add([st[i][j], st[i + 1][j], st[i + 1][k], st[i][k]], [(i * 0.24, j / 9), (i * 0.24 + 0.24, j / 9), (i * 0.24 + 0.24, (j + 1) / 9), (i * 0.24, (j + 1) / 9)], (0, math.cos(a), math.sin(a)))
    for ring, sx in ((st[0], -1), (st[-1], 1)):
        q.add(ring, [(0.1 + 0.04 * j, 0.1 + 0.05 * (j % 3)) for j in range(6)], (sx, 0, 0))
    f.add("roll", q.done(), (0, 0, 0), cover, smooth=45)
    for i, (px, py, rz, rx, dent) in enumerate(((-w * 0.235, l / 2 - 0.27, -0.16, 0.14, 0.050), (w * 0.235, l / 2 - 0.235, 0.07, 0.30, 0.015))):
        f.add("pl%d" % i, _pad(min(0.66, w * 0.42), 0.42, 0.13, side=(0, 4, 128, 24), crown=0.045, dent=dent, at=(0.1, 0), soft=0.05, bulge=0.0, seed=7 + i),
              (px, py, top + 0.060 + 0.02 * i), linen, rot=(rx, 0, rz), smooth=50)
    f.hit("c", (w, l, 0.5), (0, 0, 0.25))


def nightstand(x, y, yaw=0.0, w=0.42, d=0.40, h=0.50, mat=None):
    """Two drawers, the upper one not pushed home."""
    f = F((x, y, 0), yaw, "night")
    oak, lg = sheet(mat) if mat else P.M("v2_oak"), 0.16
    f.add("top", S.move(_board(w, d, 0.028, 0.45, cham=0.010), (0, 0, h - 0.014)), (0, 0, 0), oak, smooth=0)
    for sx in (-1, 1):
        f.add("s%d" % sx, S.move(_board(h - 0.029 - lg, d - 0.03, 0.022, 0.2 * sx), (sx * (w / 2 - 0.022), 0.005, (h - 0.029 + lg) / 2), UP), (0, 0, 0), oak, smooth=0)
        for sy in (-1, 1):
            f.add("leg%d%d" % (sx, sy), _leg((sx * (w / 2 - 0.022), sy * (d / 2 - 0.030), 0), (sx * (w / 2 - 0.040), sy * (d / 2 - 0.045), lg + 0.004), 0.024, 0.038, 0.1 * sx), (0, 0, 0), P.M("v2_dark"), smooth=0)
    f.add("bot", S.move(_board(w - 0.06, d - 0.04, 0.020, 0.9), (0, 0.005, lg + 0.010)), (0, 0, 0), oak, smooth=0)
    q = Quads()
    for yy, s in ((d / 2 - 0.022, -1), (d / 2 - 0.010, 1)):
        q.rect([(-s * (w / 2 - 0.02), yy, lg), (s * (w / 2 - 0.02), yy, lg), (s * (w / 2 - 0.02), yy, h - 0.03), (-s * (w / 2 - 0.02), yy, h - 0.03)], (64, 80, 128, 128), (0, s, 0))
    f.add("back", q.done(), (0, 0, 0), tint("front", mat), smooth=0)
    dh = (h - 0.030 - lg - 0.022) / 2
    for i in range(2):
        z, pull = lg + 0.022 + dh * (i + 0.5), 0.022 * i
        f.add("d%d" % i, _front(w - 0.072, dh - 0.012, d - 0.06, DRAWER_ZONE), (0, 0.000 - pull + 0.001, z), tint("front", mat), rot=(0, 0, 0.012 * i), smooth=0)
        f.add("k%d" % i, S.lathe([(0.008, 0), (0.008, 0.012), (0.017, 0.018), (0.013, 0.028)], 6), (0.002 * i, -d / 2 + 0.032 - pull, z), P.M("v2_brass"), rot=(PI / 2, 0, 0), smooth=0)
    f.hit("c", (w, d, h), (0, 0, h / 2))


# ------------------------------------------------------------------ wall fittings
def door(x, y, yaw=0.0, w=0.9, h=2.1, mat=None, z=0.0, trim=None, ident=None, hinge=-1, angle=90.0, locked=False, to_scene="", prompt="[E] Mở cửa", glass=None):
    """Same frame, leaf size, hinge marker and settings as furniture.door(), so door.gd and wall() see no difference."""
    f = F((x, y, z), yaw, "door")
    tr, paint = sheet(trim) if trim else P.M("v2_trim"), P.M("v2_door")
    for sx in (-1, 1):
        f.add("j%d" % sx, S.move(_board(h + 0.08, 0.17, 0.08, 0.31 * sx), (sx * (w / 2 + 0.035), 0, (h + 0.08) / 2), UP), (0, 0, 0), tr, smooth=0)
        f.add("pl%d" % sx, S.move(_board(0.10, 0.19, 0.15 + 0.01 * sx, 0.1 * sx, face=LOW), (sx * (w / 2 + 0.035), 0, 0.075 + 0.005 * sx)), (0, 0, 0), tr, smooth=0)
    f.add("hd", S.move(_board(w + 0.20, 0.19, 0.09, 0.55, cham=0.020), (0, 0, h + 0.05)), (0, 0, 0), tr, smooth=0)
    ww, hh, t = w + 0.01, h + 0.015, 0.018
    if glass:
        return _glass_leaf(f, yaw, w, h, sheet(mat or "metal_dark"), glass, ident, hinge, angle, locked, to_scene, prompt)
    xs, zs = [(-0.5 + k) * ww for k in DOOR_X], [k * hh for k in DOOR_Z]
    q = Quads()

    def uv(a, c):
        return (min(0.996, max(0.004, -hinge * a / ww + 0.5)), min(0.996, max(0.004, c / hh)))
    for s in (-1, 1):
        for i in range(5):
            for j in range(5):
                c = [(xs[i], zs[j]), (xs[i + 1], zs[j]), (xs[i + 1], zs[j + 1]), (xs[i], zs[j + 1])]
                if i in (1, 3) and j in (1, 3):           # sunk panel: four slopes and a field, all sharing corners
                    b = 0.022
                    n = [(c[0][0] + b, c[0][1] + b), (c[1][0] - b, c[1][1] + b), (c[2][0] - b, c[2][1] - b), (c[3][0] + b, c[3][1] - b)]
                    for k in range(4):
                        m = (k + 1) % 4
                        q.add([(*c[k][:1], s * t, c[k][1]), (c[m][0], s * t, c[m][1]), (n[m][0], s * (t - 0.011), n[m][1]), (n[k][0], s * (t - 0.011), n[k][1])],
                              [uv(*c[k]), uv(*c[m]), uv(*n[m]), uv(*n[k])], (0, s, 0))
                    q.add([(a, s * (t - 0.011), b2) for a, b2 in n], [uv(*p) for p in n], (0, s, 0))
                else:
                    q.add([(a, s * t, b2) for a, b2 in c], [uv(*p) for p in c], (0, s, 0))
    for j in range(5):
        for xx, sx in ((xs[0], -1), (xs[-1], 1)):
            q.add([(xx, -t, zs[j]), (xx, t, zs[j]), (xx, t, zs[j + 1]), (xx, -t, zs[j + 1])], [uv(xx, zs[j]), uv(xx * 0.96, zs[j]), uv(xx * 0.96, zs[j + 1]), uv(xx, zs[j + 1])], (sx, 0, 0))
    for i in range(5):
        for zz, sz in ((zs[0], -1), (zs[-1], 1)):
            q.add([(xs[i], -t, zz), (xs[i + 1], -t, zz), (xs[i + 1], t, zz), (xs[i], t, zz)], [uv(xs[i], zz), uv(xs[i + 1], zz), uv(xs[i + 1], zz * 0.98 + 0.01), uv(xs[i], zz * 0.98 + 0.01)], (0, 0, sz))
    leaf = [f.add("slab", q.done(), (0, 0, 0), paint, smooth=0, collide=ident is None)]
    for sy in (-1, 1):
        knob = S.lathe([(0.034, 0), (0.030, 0.010), (0.012, 0.014), (0.012, 0.036), (0.030, 0.046), (0.029, 0.062), (0.014, 0.070)], 7)
        leaf.append(f.add("knob%d" % sy, knob, (-hinge * (w / 2 - 0.075), sy * t, 1.0), P.M("v2_brass"), rot=(-sy * PI / 2, 0, 0), smooth=30))
    _hang_leaf(f, leaf, yaw, w, h, ident, hinge, angle, locked, to_scene, prompt)


def _hang_leaf(f, leaf, yaw, w, h, ident, hinge, angle, locked, to_scene, prompt):
    if ident is not None:
        name = "door_" + ident
        OLD._hang(name, leaf, f.w((hinge * (w - 0.02) / 2, 0, 0)), math.radians(yaw))
        P.CFG["doors"][name] = {"locked": locked, "angle": angle, "to_scene": to_scene, "prompt": prompt,
                                "hinge": hinge, "width": round(w - 0.005, 3), "height": round(h + 0.015, 3)}


def _glass_leaf(f, yaw, w, h, steel, glass, ident, hinge, angle, locked, to_scene, prompt):
    """Slim steel frame around a pane, a bar handle on each side."""
    ww, hh, b, foot = w + 0.01, h + 0.015, 0.075, 0.16
    bars = [S.move(_board(hh, 0.044, b, 0.2 * sx), (sx * (ww - b) / 2, 0, hh / 2), UP) for sx in (-1, 1)]
    bars += [S.move(_board(ww - 2 * b, 0.044, foot, 0.4, face=LOW), (0, 0, foot / 2)), S.move(_board(ww - 2 * b, 0.044, b, 0.7), (0, 0, hh - b / 2))]
    leaf = [f.add("slab", S.join(*bars), (0, 0, 0), steel, smooth=0),
            f.add("pane", S.box((ww - 2 * b + 0.01, 0.012, hh - foot - b + 0.01)), (0, 0, (hh + foot - b) / 2), glass, smooth=0, ao=False)]
    x = -hinge * (w / 2 - 0.06)
    for sy in (-1, 1):
        leaf.append(f.add("knob%d" % sy, _tube([(x, sy * 0.02, 0.85), (x, sy * 0.065, 0.87), (x, sy * 0.065, 1.23), (x, sy * 0.02, 1.25)], 0.015, 4), (0, 0, 0), sheet("chrome"), smooth=0))
    if ident is None:
        f.hit("c", (ww, 0.05, hh), (0, 0, hh / 2))
    _hang_leaf(f, leaf, yaw, w, h, ident, hinge, angle, locked, to_scene, prompt)


def picture(x, y, z, yaw=0.0, w=0.6, h=0.8, mat="v2_lake", tilt=0.014):
    """Framed print hanging slightly off level. w and h are the outer size of the frame. (x, y) on the wall, front = -Y."""
    f = F((x, y, z), yaw, "poster")
    bar, fo, fi, ar = 0.045, -0.040, -0.026, -0.016         # frame slopes towards the picture, which lies deeper

    def ring(a, b, yy):
        return [(-a / 2, yy, -b / 2), (a / 2, yy, -b / 2), (a / 2, yy, b / 2), (-a / 2, yy, b / 2)]
    back, out, inn, art = ring(w, h, 0.006), ring(w, h, fo), ring(w - 2 * bar, h - 2 * bar, fi), ring(w - 2 * bar, h - 2 * bar, ar)
    q = Quads()
    for i, n in enumerate(((0, 0, -1), (1, 0, 0), (0, 0, 1), (-1, 0, 0))):
        k = (i + 1) % 4
        ln = (w, h)[i % 2] * N
        for a, b, r0, r1, o in ((back, out, 78, 70, n), (out, inn, 65, 79, (0, -1, 0)), (inn, art, 113, 126, tuple(-c for c in n))):
            q.add([a[i], a[k], b[k], b[i]], [_px(i * 23, r0), _px(i * 23 + ln, r0), _px(i * 23 + ln - 5, r1), _px(i * 23 + 5, r1)], o)
    f.add("frame", q.done(), (0, 0, 0), P.M("v2_dark"), rot=(0, tilt, 0), smooth=0, ao=False)
    q = Quads()
    q.rect(art, (0, 0, 128, 128), (0, -1, 0))
    f.add("art", q.done(), (0, 0, 0), P.M(mat), rot=(0, tilt, 0), smooth=0, ao=False)


# ------------------------------------------------------------------ the other groups, one file each
import v2_home  # noqa: E402
import v2_kitchen  # noqa: E402
import v2_office  # noqa: E402
import v2_outdoor  # noqa: E402
import v2_cars  # noqa: E402
import v2_small  # noqa: E402

# every object a location can place; loc(..., v2=True) in props.py puts these in the place of the old ones
EXPORTS = ["sofa", "table", "shelf", "media_unit", "floor_lamp", "plant", "bed", "nightstand", "door", "picture"]
for _m in (v2_home, v2_kitchen, v2_office, v2_outdoor, v2_cars, v2_small):
    for _name in _m.ITEMS:
        globals()[_name] = getattr(_m, _name)
    EXPORTS += _m.ITEMS
