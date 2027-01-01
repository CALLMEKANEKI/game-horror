"""Group 4 of the new props: buildings, trees and street furniture. Loaded by props_v2.py."""
import math
import random

import bmesh
import numpy as np
from mathutils import Vector

import common as C
import props as P
import shapes as S
from props import F, light
from props_v2 import (EDGE, FACE, LOW, N, PI, TINT, UP, Quads, _base, _bend, _block, _board, _body, _cut_sheet, _mix, _mul, _noise, _picture_uv, _plain,
                      _planar, _px, _tube, _uvl, _wrap, _write, sheet, tint)

ITEMS = ("building", "building_far", "streetlamp", "tree_pine", "tree_round", "tree_dead", "dumpster", "crate", "barrel", "pillar", "pipe", "shopfront",
         "sign_post", "fence_bars", "bar_rail", "awning", "wall_lamp", "gate_beam", "hand_rail", "escalator", "flower", "flesh")


# ------------------------------------------------------------------ drawings: walls (3 m = 128 px, z = 0 on the last row)
def _t_facade(base, wood=False, brick=False, foot=False):
    """Bricks with a few replaced ones, or render with hair cracks and a repaired patch. foot: splash dirt up to 60 cm."""
    r = np.random.default_rng(1301 + int(base.sum() * 100))
    xx, yy = np.meshgrid(np.arange(N), np.arange(N))
    if brick:
        row = yy // 8
        col = ((xx + 8 * (row % 2)) % N) // 16
        tone = 1 + r.normal(0, 0.11, (16, 8))[row, col]
        img = _mul(np.ones((N, N, 3)) * base, tone + r.normal(0, 0.03, (N, N)))
        img = np.where((r.random((16, 8)) < 0.06)[row, col][:, :, None], img * 0.62, img)
        joint = (yy % 8 == 7) | ((xx + 8 * (row % 2)) % 16 == 15)
        img[joint] = base * 0.45 + 0.13
    else:
        img = _plain(base, 1302, 0.07)
        patch = (xx > 70) & (xx < 106) & (yy > 24 + 2 * np.sin(xx / 3)) & (yy < 50 + 2 * np.sin(xx / 4))
        img[patch] *= 1.10
        for x0, y0, n, lean in ((20, 0, 70, 0.35), (92, 60, 50, -0.3)):
            x = float(x0)
            for y in range(y0, y0 + n):
                x += lean + r.normal(0, 0.7)
                img[y % N, int(x) % N] *= 0.66
    img = _mul(img, 1 - 0.13 * np.clip(_noise(r, 32, 16) + 0.05, 0, 1))
    if foot:
        k = np.clip((yy - 103) / 25 + 0.45 * _noise(r, 16, 8), 0, 1) * (yy > 101)
        img = _mix(img, (0.15, 0.135, 0.11), k * 0.75)
        img = _mix(img, (0.20, 0.24, 0.13), k * np.clip(_noise(r, 32, 8), 0, 1) * 0.6)
    return img


def _wall(mat, foot=False):
    brick = mat == "wall_brick"
    name = "v2_wall_%s%s" % (mat, "_foot" if foot else "")
    if name not in P.LIB:
        P.LIB[name] = lambda: _t_facade(_base(mat) * (0.92 if brick else 1.0), brick=brick, foot=foot)
    return P.M(name)


def _cell(k):
    return ((k % 2) * 64, (k // 2) * 64, (k % 2) * 64 + 64, (k // 2) * 64 + 64)


def _sash(img, x0, y0, c):
    """Wooden window frame, cross bar and centre bar inside one 64 x 64 cell."""
    yy, xx = np.mgrid[0:64, 0:64]
    d = np.minimum(np.minimum(xx, 63 - xx), np.minimum(yy, 63 - yy))
    bar = (d < 5) | (np.abs(xx - 31.5) < 2) | (np.abs(yy - 22) < 2)
    part = img[y0:y0 + 64, x0:x0 + 64]
    part[bar] = c
    part[(d == 5) | (d == 0)] = np.array(c) * 0.5


def _t_win_lit():
    """Four lit rooms: curtains half drawn, a lamp by the wall, a blind half down, a figure behind net curtains."""
    xx, yy = np.mgrid[0:64, 0:64][::-1]
    img = np.zeros((N, N, 3))
    for k in range(4):
        x0, y0, _, _ = _cell(k)
        room = np.ones((64, 64, 3)) * np.array(((0.66, 0.47, 0.24), (0.60, 0.44, 0.25), (0.68, 0.50, 0.28), (0.58, 0.46, 0.28))[k]) * (1.15 - 0.5 * yy / 64)[:, :, None]
        if k == 0:
            cur = np.abs(xx - 32) > 13 + yy * 0.10
            room[cur] = np.array((0.42, 0.16, 0.12)) * (0.8 + 0.3 * np.sin(xx * 1.1))[cur][:, None]
        elif k == 1:
            room[(yy > 40) & (xx > 8) & (xx < 40)] = (0.24, 0.16, 0.11)
            room[(np.abs(xx - 22) < 5 + (yy - 24) * 0.5) & (yy > 24) & (yy < 36)] = (0.98, 0.84, 0.54)
            room[(np.abs(xx - 22) < 1.5) & (yy >= 36) & (yy < 41)] = (0.20, 0.14, 0.10)
            room[(yy > 14) & (yy < 30) & (xx > 42) & (xx < 55)] = (0.26, 0.20, 0.16)
        elif k == 2:
            blind = yy < 36 + xx * 0.05
            room[blind] = np.where((yy % 5 < 1)[:, :, None], (0.34, 0.25, 0.14), (0.74, 0.60, 0.38))[blind]
            room[(yy > 48) & (np.abs(xx - 44) < 5)] = (0.28, 0.14, 0.10)
            room[(np.hypot(xx - 44, (yy - 44) * 1.1) < 8) & (yy > 36)] = (0.14, 0.20, 0.10)
        else:
            net = 0.86 + 0.14 * np.sin(xx * 1.3)
            man = (np.hypot(xx - 40, (yy - 28) * 0.85) < 6) | ((np.abs(xx - 40) < np.clip((yy - 33) * 1.6, 0, 12)) & (yy > 33))
            room[man] *= 0.34
            room = room * net[:, :, None]
        img[y0:y0 + 64, x0:x0 + 64] = room
        _sash(img, x0, y0, (0.17, 0.13, 0.10))
    return img


def _t_win_dark():
    """Four dark ones: sky mirrored in the glass, curtains closed, a blind hanging by one cord, a pane mended with board."""
    xx, yy = np.mgrid[0:64, 0:64][::-1]
    img = np.zeros((N, N, 3))
    for k in range(4):
        x0, y0, _, _ = _cell(k)
        room = np.ones((64, 64, 3)) * np.array((0.055, 0.068, 0.085))
        u = xx + yy * 0.5
        room[(u > 30) & (u < 42) | (u > 46) & (u < 50)] = (0.12, 0.145, 0.17)
        if k == 1:
            cur = np.abs(xx - 30) > 3 + yy * 0.08
            room[cur] = np.array((0.16, 0.15, 0.14)) * (0.8 + 0.3 * np.sin(xx * 1.1))[cur][:, None]
        elif k == 2:
            blind = yy < 20 + xx * 0.36
            room[blind] = np.where((((yy - xx * 0.36) % 5) < 1)[:, :, None], (0.07, 0.07, 0.07), (0.19, 0.185, 0.17))[blind]
        elif k == 3:
            room[(yy > 24) & (xx < 31)] = (0.27, 0.20, 0.13)
            room[(yy > 24) & (xx < 31) & (yy % 13 == 0)] = (0.12, 0.09, 0.06)
        img[y0:y0 + 64, x0:x0 + 64] = room
        _sash(img, x0, y0, (0.25, 0.235, 0.205))
    return img


def _t_win_shop():
    """Four panes of a lit room: counter with stools, table with hanging lamp, shelf of bottles, plant and a card OPEN."""
    xx, yy = np.mgrid[0:64, 0:64][::-1]
    img = np.zeros((N, N, 3))
    for k in range(4):
        x0, y0, _, _ = _cell(k)
        room = np.ones((64, 64, 3)) * np.array((0.64, 0.46, 0.25)) * (1.2 - 0.6 * yy / 64)[:, :, None]
        room[yy > 50] = (0.24, 0.17, 0.12)
        if k == 0:
            room[(yy > 34) & (yy < 50)] = (0.38, 0.14, 0.10)
            room[(yy > 32) & (yy < 35)] = (0.80, 0.70, 0.54)
            for c in (12, 32, 52):
                room[(np.abs(xx - c) < 5) & (yy > 40) & (yy < 44)] = (0.15, 0.06, 0.05)
                room[(np.abs(xx - c) < 1) & (yy >= 44) & (yy < 56)] = (0.15, 0.12, 0.10)
        elif k == 1:
            room[(np.abs(xx - 32) < 1) & (yy < 14)] = (0.14, 0.10, 0.08)
            room[(np.abs(xx - 32) < 3 + (yy - 13) * 0.9) & (yy > 13) & (yy < 22)] = (1.0, 0.88, 0.60)
            room[(np.abs(xx - 32) < 19) & (yy > 41) & (yy < 45)] = (0.16, 0.10, 0.07)
            room[(np.abs(xx - 32) < 2) & (yy >= 45) & (yy < 60)] = (0.16, 0.10, 0.07)
            room[(np.abs(xx - 24) < 2) & (yy > 35) & (yy < 42)] = (0.48, 0.10, 0.08)
        elif k == 2:
            for s in (16, 29, 42):
                room[(yy > s) & (yy < s + 2)] = (0.20, 0.13, 0.09)
                for i in range(9):
                    c = ((0.16, 0.26, 0.14), (0.38, 0.17, 0.08), (0.50, 0.38, 0.14))[(i * 5 + s) % 3]
                    if (i * 7 + s) % 5:
                        room[(np.abs(xx - 6 - i * 6.4) < 1.8) & (yy > s - 9) & (yy <= s)] = c
        else:
            _write(room, "OPEN", 12, 14, 2, (0.95, 0.90, 0.78))
            room[(np.abs(xx - 46) < 6) & (yy > 48) & (yy < 60)] = (0.34, 0.15, 0.10)
            for a in range(7):
                c, s = math.cos(a * 0.45 + 0.2), math.sin(a * 0.45 + 0.2)
                for t in range(20):
                    room[int(48 - s * t * 0.95), int(np.clip(46 + c * t * 0.8, 1, 61)) - 1:int(np.clip(46 + c * t * 0.8, 1, 61)) + 2] = (0.13, 0.19, 0.09)
        d = np.minimum(np.minimum(xx, 63 - xx), np.minimum(yy, 63 - yy))
        room[d < 2] = (0.16, 0.11, 0.08)
        img[y0:y0 + 64, x0:x0 + 64] = room
    return img


def _t_entry():
    """House door, 1.04 x 2.40 m: three rows of panels, small panes on top, letter slot, paint rubbed off below."""
    r = np.random.default_rng(1306)
    xx, yy = C.grid()
    img = _plain((0.19, 0.13, 0.10), 1306, 0.16)
    for x0 in (14, 68):
        for y0, y1, glass in ((12, 34, True), (44, 76, False), (86, 116, False)):
            box = (xx >= x0) & (xx < x0 + 46) & (yy >= y0) & (yy < y1)
            d = np.minimum(np.minimum(xx - x0, x0 + 45 - xx) * 0.5, np.minimum(yy - y0, y1 - 1 - yy))
            img[box & (d < 2)] *= 0.50
            if glass:
                img[box & (d >= 2)] = (0.075, 0.09, 0.105)
                img[box & (d >= 2) & (np.abs(xx - yy - x0 + 4) < 4)] = (0.15, 0.17, 0.19)
            else:
                img[box & (d >= 2) & (d < 3.5)] *= 1.30
    img[78:83, 46:82] = (0.42, 0.34, 0.20)
    img[80:81, 50:78] = (0.08, 0.06, 0.04)
    edge = np.minimum(np.minimum(xx, 127 - xx) * 0.5, yy)
    img[edge < 1.5] *= 0.4
    return _mix(img, (0.33, 0.28, 0.22), np.clip((yy - 108) / 20 + 0.5 * _noise(r, 16, 4), 0, 1) * 0.55 * (yy > 98))


def _t_awning(base, wood=False):
    """Striped cloth: bleached on top, water marks along the lower hem."""
    r = np.random.default_rng(1307)
    xx, yy = C.grid()
    img = np.where(((xx // 16) % 2 == 0)[:, :, None], base, np.array((0.60, 0.56, 0.47))) * (1.16 - 0.34 * yy / N)[:, :, None]
    img = _mix(img, (0.22, 0.19, 0.15), np.clip((yy - 84) / 40 + 0.5 * _noise(r, 32, 8), 0, 1) * 0.45)
    return _mul(img, 1 + r.normal(0, 0.025, (N, N)))


def _sign(glow, word):
    """Lit letters of 4 x 4 blocks on black board. One letter is failing."""
    name = "v2_sign_%s_%s" % (glow, word.lower())
    if name not in P.LIB:
        def make():
            c = np.clip(P.LIB[glow](), 0, 1).reshape(-1, 3).mean(0)
            img = np.ones((N, N, 3)) * C.col((0.030, 0.030, 0.034))
            kx = 124 // (len(word) * 5 - 1)
            x = (N - kx * (len(word) * 5 - 1)) // 2
            big = np.zeros((32, N, 3))
            _write(big, word, 0, 0, 1, (1, 1, 1))
            for i in range(len(word) * 5 - 1):
                for j in range(4):
                    if big[j, i, 0] > 0:
                        dim = 0.45 if i // 5 == len(word) - 2 else 1.0
                        img[22 + j * 21:22 + j * 21 + 21, x + i * kx:x + i * kx + kx] = c * dim
            return img
        P.LIB[name], P.EMIT[name] = make, 1.8
    return P.M(name)


def _t_paint(base, wood=False):
    """Painted steel for thin bars, safe under any UV: chips down to rust spread over the whole sheet."""
    r = np.random.default_rng(1308)
    img = _plain(base, 1308, 0.08)
    return _mix(img, (0.33, 0.19, 0.11), np.clip(_noise(r, 16, 8, 4) - 0.35, 0, 1) * 1.6)


def _t_barrel(base, wood=False):
    """Wrapped once around. Rust runs down from the rings, remains of a label, soot at the rim."""
    r = np.random.default_rng(1309)
    xx, yy = C.grid()
    img = _plain(base, 1309, 0.12)
    tag = (xx > 40) & (xx < 74) & (yy > 50) & (yy < 76) & (_noise(r, 16, 8) > -0.35)
    img[tag] = np.array((0.52, 0.46, 0.33)) * 0.9
    img[tag & (np.abs(yy - 58) < 2)] = (0.20, 0.17, 0.14)
    img[tag & (np.abs(yy - 66) < 2) & (xx < 66)] = (0.20, 0.17, 0.14)
    run = np.repeat(np.clip(r.normal(0, 0.8, N // 2), 0, 1), 2)[None, :]
    for y in (4, 42, 84):
        img = _mix(img, (0.28, 0.14, 0.07), run * np.clip(1 - (yy - y) / 30, 0, 1) * (yy >= y) * 0.8)
        img[np.abs(yy - y) < 1.5] *= 1.25
    return _mix(img, (0.08, 0.07, 0.06), np.maximum(np.clip(1 - yy / 14, 0, 1), np.clip((yy - 112) / 16, 0, 1)) * 0.65)


def _t_dump(base, wood=False):
    """Long side of the skip: pressed ribs, white stencil bar, slime below the lid, rust along the foot."""
    r = np.random.default_rng(1310)
    xx, yy = C.grid()
    img = _plain(base, 1310, 0.10)
    k = xx % 32
    img[k < 2] *= 0.62
    img[(k >= 2) & (k < 4)] *= 1.25
    img[(xx > 40) & (xx < 88) & (yy > 30) & (yy < 36) & (_noise(r, 8, 4) > -0.5)] = (0.62, 0.60, 0.52)
    img[(xx > 40) & (xx < 74) & (yy > 41) & (yy < 45) & (_noise(r, 8, 4) > -0.5)] = (0.62, 0.60, 0.52)
    run = np.repeat(np.clip(r.normal(-0.1, 0.8, N // 2), 0, 1), 2)[None, :]
    img = _mix(img, (0.13, 0.11, 0.07), run * np.clip(1 - yy / 54, 0, 1) * 0.8)
    return _mix(img, (0.31, 0.17, 0.09), np.clip((yy - 98) / 30 + 0.5 * _noise(r, 16, 8), 0, 1) * 0.8 * (yy > 86))


def _t_crate(base, wood=True):
    """One side of a wooden box: four boards, nails, a stencilled arrow pair, one cracked board."""
    r = np.random.default_rng(1311)
    xx, yy = C.grid()
    img = np.zeros((N, N, 3))
    for i in range(4):
        grain = np.repeat(r.normal(0, 1, (N, 8)), 16, 1)
        img[i * 32:i * 32 + 32] = (base * (0.90 + 0.10 * ((i * 3) % 4) / 1.5) * (1 + 0.07 * (grain + _noise(r, 16, 4)))[:, :, None])[i * 32:i * 32 + 32]
    img[yy % 32 < 2] = base * 0.22
    img[yy % 32 == 2] *= 1.25
    for cx in (52, 76):
        img[(np.abs(xx - cx) < np.clip((yy - 40) * 0.9, 0, 9)) & (yy > 40) & (yy < 52)] = base * 0.30
        img[(np.abs(xx - cx) < 3) & (yy >= 52) & (yy < 62)] = base * 0.30
    img[92:95, 42:86] = base * 0.30
    for x in range(70, 128):
        img[int(76 + 3 * math.sin(x / 7)), x] = base * 0.20
    return _mix(img, (0.13, 0.10, 0.08), np.clip((yy - 104) / 24 + 0.3 * _noise(r, 16, 8), 0, 1) * 0.55 * (yy > 96))


def _t_bcrate(base, wood=False):
    """Plastic bottle crate: row of slots below the grip, scratched rim."""
    r = np.random.default_rng(1312)
    xx, yy = C.grid()
    img = _plain(base, 1312, 0.06)
    slot = (yy > 48) & (yy < 86) & (xx % 32 > 5) & (xx % 32 < 27)
    img[slot] = base * 0.16
    img[(yy >= 86) & (yy < 89) & (xx % 32 > 5) & (xx % 32 < 27)] = np.clip(base * 1.35, 0, 1)
    img[(np.abs(xx - 64) < 20) & (yy > 14) & (yy < 30)] = base * 0.16
    return _mix(img, base * 0.6 + 0.20, np.clip(1 - yy / 6, 0, 1) * np.clip(_noise(r, 8, 4) + 0.5, 0, 1) * 0.7)


def _t_fire():
    """Rows from the tip (dark red) to the foot (near white), licking edges."""
    xx, yy = C.grid()
    k = np.clip(yy / N + 0.10 * np.sin(xx / 6.0 + yy / 9.0), 0, 1)[:, :, None]
    return np.where(k < 0.5, np.array((0.62, 0.14, 0.03)) * (1 - k * 2) + np.array((0.98, 0.45, 0.08)) * k * 2,
                    np.array((0.98, 0.45, 0.08)) * (2 - k * 2) + np.array((1.0, 0.86, 0.48)) * (k * 2 - 1))


def _t_bark():
    r = np.random.default_rng(1313)
    xx, yy = C.grid()
    ridge = np.sin((xx + 4 * np.sin(yy / 11.0)) * 2 * PI * 9 / N) + 0.6 * np.sin(xx * 2 * PI * 4 / N + yy / 23.0)
    return _mul(np.ones((N, N, 3)) * C.col((0.235, 0.190, 0.150)), 1 + 0.20 * ridge + 0.14 * _noise(r, 16, 4) + r.normal(0, 0.04, (N, N)))


def _t_signplate(base, wood=False):
    """Road sign: white rim, white arrow to the left, scratches, one bullet-sized dent with rust."""
    r = np.random.default_rng(1314)
    xx, yy = C.grid()
    img = _plain(base, 1314, 0.06)
    d = np.minimum(np.minimum(xx, 127 - xx), np.minimum(yy, 127 - yy))
    white = (0.74, 0.73, 0.69)
    img[(d > 5) & (d < 13)] = white
    img[(np.abs(yy - 64) < 9) & (xx > 52) & (xx < 102)] = white
    img[(np.abs(yy - 64) < (xx - 24) * 0.95) & (xx > 24) & (xx < 56)] = white
    spot = np.hypot(xx - 92, yy - 34)
    img = _mix(img, (0.34, 0.18, 0.10), np.clip(1.6 - spot / 5, 0, 1) + 0.5 * np.exp(-((xx - 92) / 3.0) ** 2) * (yy > 34) * np.clip(1 - (yy - 34) / 50, 0, 1))
    return _mix(img, (0.30, 0.26, 0.20), np.clip(1 - d / 5, 0, 1) * np.clip(_noise(r, 16, 4) + 0.3, 0, 1) * 0.7)


TINT.update({"awning": _t_awning, "paint": _t_paint, "barrel": _t_barrel, "dump": _t_dump, "crate": _t_crate, "bcrate": _t_bcrate, "signplate": _t_signplate})
P.LIB.update({"v2_win_lit": _t_win_lit, "v2_win_dark": _t_win_dark, "v2_win_shop": _t_win_shop, "v2_entry": _t_entry, "v2_fire": _t_fire, "v2_bark": _t_bark})
P.EMIT.update({"v2_win_lit": 1.5, "v2_win_shop": 1.5, "v2_fire": 2.0})


# ------------------------------------------------------------------ drawings: leaves with holes
def _leafy(name, base, paint):
    """Material <name>_cut made once; paint(rgba, r, base) fills the sheet."""
    name += "_cut"
    if name not in C.ctx.materials:
        rgba = np.zeros((N, N, 4))
        paint(rgba, np.random.default_rng(1320), np.array(base))
        _cut_sheet(name, rgba, tuple(np.array(base) * 0.7))
    return name


def _stroke(rgba, x0, y0, x1, y1, w, c):
    n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    for t in range(n + 1):
        k = t / n
        x, y, h = x0 + (x1 - x0) * k, y0 + (y1 - y0) * k, w * (1 - 0.7 * k)
        a, b, e, g = int(x - h), int(x + h + 1), int(y - h * 0.6), int(y + h * 0.6 + 1)
        for yy in range(max(0, e), min(N, g)):
            for xx in range(a, b):
                rgba[yy, xx % N] = (*c, 1)


def _paint_pine(snow):
    def paint(rgba, r, base):
        """Hanging fir twigs: closed at the top, fringed at the foot."""
        for y in range(0, 64):
            rgba[y, :, :3] = base * (0.50 + 0.25 * r.random((N, 1)))
            rgba[y, :, 3] = 1
        for _ in range(150):
            x, y = r.uniform(0, N), r.uniform(0, 84)
            c = np.clip(base * r.uniform(0.7, 1.35), 0, 1)
            if snow and r.random() < 0.34:
                c = np.array((0.66, 0.69, 0.72)) * r.uniform(0.8, 1.05)
            ln = r.uniform(16, 40)
            dx = r.uniform(-9, 9)
            _stroke(rgba, x, y, x + dx, min(126, y + ln), 3.0, c)
    return paint


def _paint_spray(rgba, r, base):
    """A tuft of leaves seen from the front, loose at the rim."""
    for k in range(230):
        a, d = r.uniform(0, 2 * PI), 58 * math.sqrt(r.random())
        x, y = 64 + math.cos(a) * d * 0.94, 64 + math.sin(a) * d * 0.94
        light_ = 0.62 + 0.55 * (1 - y / N) + r.uniform(-0.14, 0.14)
        c = np.clip(base * light_ * (1.0 if k % 9 else 1.35), 0, 1)
        b = r.uniform(0, PI)
        x1, y1 = x + 9 * math.cos(b), y + 7 * math.sin(b)
        if 2 < min(x, x1) and max(x, x1) < 125 and 2 < min(y, y1) and max(y, y1) < 125:
            _stroke(rgba, x, y, x1, y1, 3.6, c)


def _t_leaves(base, wood=False):
    """Closed foliage for the heart of a crown."""
    rgba = np.zeros((N, N, 4))
    rgba[:, :, :3] = base * 0.42
    r = np.random.default_rng(1321)
    for _ in range(330):
        x, y = r.uniform(0, N), r.uniform(4, N - 8)
        _stroke(rgba, x, y, x + r.uniform(-8, 8), y + r.uniform(3, 8), 3.4, np.clip(base * r.uniform(0.55, 1.15), 0, 1))
    return rgba[:, :, :3]


TINT["leaves"] = _t_leaves


# ------------------------------------------------------------------ buildings
def _banded(w, d, h, z, skip_front=True):
    """Walls in two bands (foot up to z, rest) plus the roof, sharing their corner points. Returns (upper, foot)."""
    out = []
    c = ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))
    for z0, z1, roof in ((z, h, True), (0.0, z, False)):
        bm = bmesh.new()
        _uvl(bm)
        lo, hi = [bm.verts.new((*p, z0)) for p in c], [bm.verts.new((*p, z1)) for p in c]
        for i in range(1 if skip_front else 0, 4):
            k = (i + 1) % 4
            bm.faces.new((lo[i], lo[k], hi[k], hi[i]))
        if roof:
            bm.faces.new(hi)
        bm.normal_update()
        out.append(bm)
    return out


def _front_wall(f, w, h, fy, mat, holes, foot=0.6):
    """Front face with the given rectangles cut out."""
    shapes = ([(S.rect(-w / 2, 0.0, w / 2, foot), "foot")] if foot else []) + [(S.rect(*q), "hole") for q in holes]
    for m, bm in S.inlay(S.rect(-w / 2, 0.0, w / 2, h), "wall", shapes, lambda u, v: (u, fy, v), (0, -1, 0)).items():
        if m == "hole":
            bm.free()
            continue
        _uvl(bm)
        f.add("fr_" + m, bm, (0, 0, 0), _wall(mat, m == "foot"), tile=3.0, smooth=0, ao=False)


def _pane(panes, reveal, q, zone, fy, deep):
    """Picture set back into the wall by `deep`, with the four sides of the opening."""
    x0, z0, x1, z1 = q
    a = [(x0, fy, z0), (x1, fy, z0), (x1, fy, z1), (x0, fy, z1)]
    b = [(p[0], fy + deep, p[2]) for p in a]
    panes.rect(b, zone, (0, -1, 0))
    if deep:
        for i, out in enumerate(((0, 0, 1), (-1, 0, 0), (0, 0, -1), (1, 0, 0))):
            k = (i + 1) % 4
            reveal.rect([a[i], a[k], b[k], b[i]], (0, 65, 100, 79) if i != 2 else (0, 113, 100, 127), out)


def building(x, y, w, d, h, yaw=0.0, mat="wall_brick", lit=0.4, seed=1, shop=False, sign=None):
    """Front faces local -Y. Same window grid, doors and shop front as before. Windows sit in real openings, 10 cm deep."""
    f = F((x, y, 0), yaw, "bld")
    fy, far = -d / 2, h > 25
    trim = sheet("wall_concrete")
    upper, foot = _banded(w, d, h, 0.6)
    f.add("body", upper, (0, 0, 0), _wall(mat), tile=3.0, smooth=0, ao=False)
    f.add("foot", foot, (0, 0, 0), _wall(mat, True), tile=3.0, smooth=0, ao=False)
    f.hit("body", (w, d, h), (0, 0, h / 2))
    if not far:
        f.add("cor", _planar(S.prism([(fy - 0.26, h - 0.02), (fy + 0.06, h - 0.02), (fy + 0.06, h - 0.55), (fy - 0.06, h - 0.55), (fy - 0.24, h - 0.20)], w + 0.30), FACE), (0, 0, 0), trim, smooth=0, ao=False)
        f.add("para", S.box((w + 0.1, 0.22, 0.45)), (0, fy + 0.08, h + 0.20), _wall(mat), tile=3.0, smooth=0, ao=False)
        f.add("belt", _planar(S.prism([(fy - 0.10, 3.40), (fy + 0.04, 3.38), (fy + 0.04, 3.54), (fy - 0.06, 3.50)], w + 0.10), FACE), (0, 0, 0), trim, smooth=0, ao=False)
        px = w / 2 - 0.16
        f.add("drain", _tube([(px, fy - 0.07, 0.25), (px, fy - 0.07, 3.0), (px + 0.03, fy - 0.07, h - 0.5)], 0.055, 5, rows=(66, 110)), (0, 0, 0), tint("paint", "metal_dark"), smooth=0, ao=False)
    rnd = random.Random(seed)
    cols, rows = max(1, int(w // 2.4)), max(1, int((h - 1.0) // 3.0))
    dx = rnd.uniform(-w / 4, w / 4)
    holes, art, reveal = [], {"v2_win_lit": Quads(), "v2_win_dark": Quads(), "v2_win_shop": Quads(), "v2_entry": Quads()}, Quads()
    deep = 0.0 if far else 0.10
    sills = []
    for r in range(rows):
        for c in range(cols):
            wx = -w / 2 + (c + 0.5) * w / cols
            wz = 4.75 + (r - 1) * 3.0 if r else 1.95
            on = rnd.random() < lit
            if wz + 0.85 > h or (r == 0 and (shop or abs(wx - dx) < 1.1)):
                continue
            q = (wx - 0.5, wz - 0.7, wx + 0.5, wz + 0.7)
            holes.append(q)
            _pane(art["v2_win_lit" if on else "v2_win_dark"], reveal, q, _cell((r * 3 + c * 5 + seed) % 4), fy, deep)
            if not far:
                sills.append((wx, wz))
    for i, (wx, wz) in enumerate(sills):
        f.add("si%d" % i, _planar(S.prism([(fy - 0.16, wz - 0.80), (fy + 0.02, wz - 0.80), (fy + 0.02, wz - 0.70), (fy - 0.16, wz - 0.73)], 1.24), LOW), (wx, 0, 0), trim, smooth=0, ao=False)
        f.add("he%d" % i, _planar(S.prism([(fy - 0.06, wz + 0.70), (fy + 0.02, wz + 0.70), (fy + 0.02, wz + 0.86), (fy - 0.06, wz + 0.86)], 1.24), FACE), (wx, 0, 0), trim, smooth=0, ao=False)
    if shop:
        open_ = random.Random(seed * 31 + 7).random() < 0.8 or sign
        sw = w - 0.9
        n = max(3, int(sw / 1.4))
        bay = sw / n
        wood = sheet("wood_dark")
        for i in range(n):
            x0 = -sw / 2 + bay * i
            if i == n - 1:
                q = (x0, 0.0, x0 + bay, 2.60)
                _pane(art["v2_entry"], reveal, q, (0, 0, 128, 128), fy, 0.10)
            else:
                q = (x0, 0.45, x0 + bay, 2.60)
                _pane(art["v2_win_shop" if open_ else "v2_win_dark"], reveal, q, _cell((i + seed) % 4), fy, 0.10)
            holes.append(q)
        f.add("st", S.move(_board(sw - bay + 0.1, 0.16, 0.50, 0.1, 0, 0.03), (-bay / 2, fy - 0.07, 0.25)), (0, 0, 0), wood, smooth=0)
        for i in range(n + 1):
            f.add("mu%d" % i, S.move(_board(2.35, 0.13, 0.09, 0.3 * i), (-sw / 2 + bay * i, fy - 0.03, 1.42), UP), (0, 0, 0), wood, smooth=0)
        f.add("sh", S.move(_board(sw + 0.3, 0.20, 0.28, 0, 0, 0.03), (0, fy - 0.08, 2.68)), (0, 0, 0), wood, smooth=0)
        f.add("kn", _tube([(sw / 2 - bay + 0.18, fy + 0.06, 0.95), (sw / 2 - bay + 0.18, fy + 0.06, 1.35)], 0.022, 4), (0, 0, 0), sheet("metal"), smooth=0)
        _awning(f, w - 0.5, fy, rnd.choice(("fabric_red", "fabric_green", "fabric_blue")))
    else:
        q = (dx - 0.52, 0.18, dx + 0.52, 2.44)
        holes.append(q)
        _pane(art["v2_entry"], reveal, q, (0, 0, 128, 128), fy, 0.10)
        for sx in (-1, 1):
            f.add("dj%d" % sx, S.move(_board(2.3, 0.16, 0.12, 0.3 * sx), (dx + sx * 0.58, fy - 0.05, 1.25), UP), (0, 0, 0), trim, smooth=0)
        f.add("dc", _planar(S.prism([(fy - 0.62, 2.50), (fy + 0.02, 2.62), (fy + 0.02, 2.44), (fy - 0.62, 2.42)], 1.6), FACE), (dx, 0, 0), trim, smooth=0, ao=False)
        f.add("sp", _planar(S.prism([(fy - 0.50, 0), (fy + 0.02, 0), (fy + 0.02, 0.18), (fy - 0.25, 0.18), (fy - 0.25, 0.09), (fy - 0.50, 0.09)], 1.3), LOW), (dx, 0, 0), trim, smooth=0)
        f.add("kn", _block(0.045, 0.06, 0.09), (dx + 0.40, fy + 0.07, 1.10), sheet("metal"), smooth=0)
    if sign:
        sw, sz = min(w - 0.5, 4.0), 3.85
        f.add("sgb", _planar(S.box((sw + 0.24, 0.16, 0.80)), FACE), (0, fy - 0.10, sz), sheet("black"), smooth=0, ao=False)
        q = Quads()
        q.rect([(-sw / 2, fy - 0.215, sz - 0.34), (sw / 2, fy - 0.215, sz - 0.34), (sw / 2, fy - 0.215, sz + 0.34), (-sw / 2, fy - 0.215, sz + 0.34)], (0, 0, 128, 128), (0, -1, 0))
        f.add("sg", q.done(), (0, 0, 0), _sign(sign, "OPEN"), smooth=0, ao=False)
    _front_wall(f, w, h, fy, mat, holes)
    for m, q in art.items():
        if len(q.bm.faces):
            f.add(m, q.done(), (0, 0, 0), P.M(m), smooth=0, ao=False)
        else:
            q.bm.free()
    if len(reveal.bm.faces):
        f.add("rev", reveal.done(), (0, 0, 0), trim, smooth=0, ao=False)


def _awning(f, aw, fy, mat):
    """Cloth on a frame, sagging between its ribs; zig-zag hem. Both sides drawn."""
    q, n = Quads(), 10
    rows = ((0.0, 0.0, 0.0), (0.5, 0.15, 0.45), (1.0, 0.42, 0.80))
    for side in (1, -1):
        for i in range(n):
            pts = []
            for j in (i, i + 1):
                u = (j / n - 0.5) * aw
                sag = 0.025 if j % 2 else 0.0
                col = [(u, fy - 0.08 - a, 2.80 - b - (sag if 0 < k < 2 else 0), v) for k, (a, b, v) in enumerate(rows)]
                col.append((u, fy - 1.085, 2.38 - (0.13 if j % 2 else 0.20), 1.0))
                pts.append(col)
            for k in range(3):
                a, b = pts
                quad = [a[k + 1], b[k + 1], b[k], a[k]]
                out = Vector((0, -0.4, 1)) if k < 2 else Vector((0, -1, 0))
                q.add([p[:3] for p in quad], [_px(((p[0] / aw + 0.5) * n * 8), 1 + p[3] * 125) for p in quad], out * side)
    bm = q.bm                                       # the two sides stay separate
    bm.normal_update()
    f.add("awn", bm, (0, 0, 0), tint("awning", mat), smooth=0, ao=False)


def building_far(x, y, w, d, h, yaw=0.0, mat="wall_brick", lit=0.35, seed=1):
    """House for the part of a street nobody can reach: drawn windows cut flush into the wall, a roof edge, no collision."""
    f = F((x, y, 0), yaw, "far")
    fy = -d / 2
    upper, foot = _banded(w, d, h, 0.6)
    f.add("body", upper, (0, 0, 0), _wall(mat), tile=3.0, smooth=0, ao=False)
    f.add("foot", foot, (0, 0, 0), _wall(mat, True), tile=3.0, smooth=0, ao=False)
    f.add("edge", _planar(S.prism([(fy - 0.08, h - 0.02), (fy + 0.02, h - 0.02), (fy + 0.02, h - 0.30), (fy - 0.08, h - 0.22)], w), FACE), (0, 0, 0), sheet("wall_concrete"), smooth=0, ao=False)
    rnd = random.Random(seed)
    cols = max(1, int(w // 2.4))
    holes, art = [], {"v2_win_lit": Quads(), "v2_win_dark": Quads()}
    for r in range(max(1, int((h - 1.0) // 3.0))):
        for c in range(cols):
            cx, cz = -w / 2 + (c + 0.5) * w / cols, 1.95 + r * 3.0
            q = (cx - 0.5, cz - 0.7, cx + 0.5, cz + 0.7)
            holes.append(q)
            _pane(art["v2_win_lit" if rnd.random() < lit else "v2_win_dark"], None, q, _cell((r * 3 + c * 5 + seed) % 4), fy, 0.0)
    _front_wall(f, w, h, fy, mat, holes)
    for m, q in art.items():
        if len(q.bm.faces):
            f.add(m, q.done(), (0, 0, 0), P.M(m), smooth=0, ao=False)
        else:
            q.bm.free()


def shopfront(x, y, z, yaw=0.0, w=3.6, h=2.6, glow="window_warm", seed=1):
    """Mall unit: the lit shop is one drawing behind a frame; door side and goods follow the seed as before."""
    f = F((x, y, z), yaw, "shop")
    rnd = random.Random(seed)
    n = rnd.randint(4, 6)
    side = rnd.choice((-1, 1))
    kind = rnd.choice(("clothes", "shelves"))
    door_x = side * w * 0.33
    steel, wood = sheet("metal_dark"), sheet("wood_dark")
    q = Quads()
    zone = (0, 0, 128, 128) if side > 0 else (128, 0, 0, 128)
    q.rect([(-w / 2, 0.08, 0), (w / 2, 0.08, 0), (w / 2, 0.08, h), (-w / 2, 0.08, h)], zone, (0, -1, 0))
    f.add("bk", q.done(), (0, 0, 0), _mall(glow, kind), smooth=0, ao=False)
    f.add("bb", _planar(S.box((w, 0.03, h)), FACE), (0, 0.105, h / 2), steel, smooth=0, ao=False)
    for sx in (-1, 1):
        f.add("sd%d" % sx, S.move(_board(h + 0.1, 0.26, 0.16, 0.3 * sx), (sx * (w / 2 + 0.02), 0, h / 2), UP), (0, 0, 0), steel, smooth=0, ao=False)
    a, b = (-w / 2 + 0.06, door_x - 0.48) if side > 0 else (door_x + 0.48, w / 2 - 0.06)
    f.add("st", S.move(_board(b - a, 0.24, 0.34, 0.1, 0, 0.025), ((a + b) / 2, 0, 0.17)), (0, 0, 0), wood, smooth=0, ao=False)
    f.add("fa", S.move(_board(w + 0.24, 0.30, 0.52, 0, 0, 0.03), (0, 0, h + 0.24)), (0, 0, 0), sheet("black"), smooth=0, ao=False)
    sw = n * 0.36
    q = Quads()
    q.rect([(-sw / 2, -0.175, h + 0.06), (sw / 2, -0.175, h + 0.06), (sw / 2, -0.175, h + 0.42), (-sw / 2, -0.175, h + 0.42)], (0, 0, 128, 128), (0, -1, 0))
    f.add("sg", q.done(), (0, 0, 0), _sign(glow, ("SHOP", "SALE", "OPEN")[seed % 3]), smooth=0, ao=False)
    for i, px in enumerate((door_x - 0.48, door_x + 0.48)):
        f.add("dm%d" % i, S.move(_board(h - 0.1, 0.12, 0.06, 0.4 * i), (px, -0.05, h / 2), UP), (0, 0, 0), steel, smooth=0, ao=False)
    f.add("dt", S.move(_board(0.96, 0.10, 0.07), (door_x, -0.05, 2.08)), (0, 0, 0), steel, smooth=0, ao=False)
    f.add("dh", _tube([(door_x + 0.36, -0.10, 0.85), (door_x + 0.36, -0.10, 1.25)], 0.020, 4), (0, 0, 0), sheet("metal"), smooth=0, ao=False)
    f.add("tr", S.move(_board(w, 0.08, 0.05, 0.2), (0, -0.05, h - 0.42)), (0, 0, 0), steel, smooth=0, ao=False)


def _mall(glow, kind):
    """Inside of the shop, door on the right: dressed dummies or shelves with boxes, ceiling lamps, floor in perspective."""
    name = "v2_mall_%s_%s" % (glow, kind)
    if name not in P.LIB:
        def make():
            c = np.clip(P.LIB[glow](), 0, 1).reshape(-1, 3).mean(0)
            c = c / c.max() * 0.55 + np.array((0.30, 0.27, 0.22)) * 0.45
            xx, yy = C.grid()
            img = np.ones((N, N, 3)) * c * (1.12 - 0.35 * np.abs(yy - 40) / 64)[:, :, None]
            floor = yy > 104 - 0.0 * xx
            img[floor] = c * 0.42
            img[yy < 20] = c * 0.55
            for x0 in (14, 52, 96):
                img[(yy > 11) & (yy < 15) & (xx > x0) & (xx < x0 + 18)] = (1.0, 0.95, 0.82)
            dark = c * 0.22
            if kind == "clothes":
                for px, cl in ((18, (0.36, 0.12, 0.11)), (40, (0.14, 0.18, 0.28)), (62, (0.52, 0.47, 0.40))):
                    img[np.hypot((xx - px) * 1.0, (yy - 41) * 0.85) < 4] = (0.62, 0.54, 0.46)
                    body = (yy > 46) & (yy < 88) & (np.abs(xx - px) < 5 + 4 * np.abs(yy - 64) / 24)
                    img[body] = np.array(cl) * (1.1 - 0.02 * np.abs(xx - px) ** 1.5)[body][:, None]
                    img[(np.abs(xx - px) < 1) & (yy >= 88) & (yy < 106)] = dark
                    img[(np.abs(xx - px) < 6) & (np.abs(yy - 106) < 2)] = dark
                img[(yy > 30) & (yy < 32) & (xx < 72)] = dark
            else:
                r = np.random.default_rng(1330)
                for s in (48, 68, 88):
                    img[(yy >= s) & (yy < s + 3) & (xx > 4) & (xx < 74)] = dark
                    x = 7
                    while x < 68:
                        bw, bh = int(r.integers(5, 12)), int(r.integers(6, 15))
                        if r.random() < 0.82:
                            img[s - bh:s, x:x + bw] = np.array(((0.42, 0.15, 0.12), (0.16, 0.24, 0.32), (0.58, 0.50, 0.34), (0.20, 0.28, 0.17), (0.62, 0.58, 0.52))[int(r.integers(5))])
                            img[s - bh:s, x + bw - 1] *= 0.5
                        x += bw + 1
            img[(xx > 90) & (xx < 121) & (yy > 62) & (yy < 82)] = np.array((0.20, 0.13, 0.10))      # till at the back
            img[(xx > 98) & (xx < 106) & (yy > 55) & (yy < 62)] = np.array((0.08, 0.08, 0.09))
            img[_diag(xx, yy)] *= 1.14
            return img
        P.LIB[name], P.EMIT[name] = make, min(1.5, P.EMIT.get(glow, 1.5))
    return P.M(name)


def _diag(xx, yy):
    u = xx - yy * 0.3
    return ((u > 30) & (u < 42)) | ((u > 46) & (u < 49))


# ------------------------------------------------------------------ street
def streetlamp(x, y, yaw=0.0, h=5.0, color=(1.0, 0.85, 0.55), energy=1.5, rng=9.0, lit=True, cast=True):
    """cast=False: the lens glows but no light is created (lamps outside the walkable area)."""
    f = F((x, y, 0), yaw, "slamp")
    paint = sheet("metal_dark")
    f.add("foot", _wrap(S.lathe([(0.15, 0), (0.15, 0.10), (0.105, 0.17), (0.095, 0.55), (0.066, 0.64)], 7), (0, 80, 128, 112)), (0, 0, 0), paint, smooth=0, ao=False)
    f.add("pole", _wrap(S.lathe([(0.066, 0.63), (0.046, h - 0.55)], 6), (0, 4, 128, 60)), (0, 0, 0), paint, smooth=0, ao=False)
    f.add("hatch", _block(0.02, 0.075, 0.24), (-0.098, 0, 0.24), sheet("metal"), smooth=0, ao=False)
    f.add("arm", _tube([(0, 0, h - 0.58), (0.03, 0, h - 0.22), (0.24, 0, h + 0.02), (0.82, 0, h + 0.03)], 0.045, 5, 0.030), (0, 0, 0), paint, smooth=0, ao=False)
    head = [S.ring(0, 0, -0.055, 0.25, 0.115, 8, 2.6), S.ring(0, 0, 0.000, 0.27, 0.130, 8, 2.6), S.ring(-0.02, 0, 0.060, 0.17, 0.075, 8, 2.4)]
    f.add("head", _wrap(S.loft(head), (0, 4, 128, 60)), (1.0, 0, h - 0.005), paint, rot=(0.03, 0, 0), smooth=0, ao=False)
    lens = S.loft([S.ring(0, 0, -0.095, 0.13, 0.055, 8), S.ring(0, 0, -0.050, 0.20, 0.090, 8)])
    f.add("lens", lens, (1.0, 0, h - 0.005), P.M("v2_shade" if lit else "glass_dark"), rot=(0.03, 0, 0), smooth=0, ao=False)
    f.hit("c", (0.24, 0.24, 2.5), (0, 0, 1.25))
    if lit and cast:
        light(f.w((1.0, 0, h - 0.4)), color, energy, rng)


def sign_post(x, y, yaw=0.0, z=0.0, mat="plastic_blue"):
    """Road sign, knocked a little out of plumb."""
    f = F((x, y, z), yaw, "sign")
    f.add("pole", _tube([(0, 0, 0), (0.004, 0, 1.0), (0.010, 0, 1.97)], 0.032, 5, rows=(66, 110)), (0, 0, 0), sheet("metal"), smooth=0)
    bm = S.box((0.5, 0.07, 0.5))
    bm.normal_update()
    bm, front = S.split_faces(bm, lambda q: q.normal.y < -0.9)
    f.add("plate", _planar(bm, EDGE), (0.010, 0, 2.2), sheet("metal"), rot=(0, 0.035, 0), smooth=0)
    f.add("face", _picture_uv(front), (0.010, 0, 2.2), tint("signplate", mat), rot=(0, 0.035, 0), smooth=0)


def dumpster(x, y, yaw=0.0):
    """Skip with two lids, one not quite shut over a full load."""
    f = F((x, y, 0), yaw, "dump")
    art, black, dark = tint("dump", "plastic_green"), sheet("black"), sheet("metal_dark")
    side = [(-0.36, 0.20), (0.40, 0.20), (0.45, 1.22), (-0.50, 1.06), (-0.50, 0.92)]
    f.add("b", _sides_uv(S.prism(side, 1.75)), (0, 0, 0), art, smooth=0)
    for sx in (-0.6, -0.2, 0.2, 0.6):
        f.add("rb%d" % int(sx * 10), _tube([(sx, -0.375, 0.24), (sx, -0.505, 0.90)], 0.034, 4, rows=(36, 42)), (0, 0, 0), art, smooth=0)
    f.add("rim", S.move(_board(1.84, 0.07, 0.06), (0, -0.50, 1.05)), (0, 0, 0), dark, smooth=0)
    for sx in (-1, 1):
        lift = 0.030 if sx > 0 else 0.0
        f.add("lid%d" % sx, _board(0.90, 1.00, 0.05, 0.2 * sx, 0, 0.018), (sx * 0.455, -0.02, 1.200 + lift * 0.5), black, rot=(0.17 - lift, 0, 0), smooth=0)
        f.add("pk%d" % sx, _block(0.07, 0.34, 0.16), (sx * 0.915, 0, 0.64), dark, smooth=0)
        for yy in (-0.26, 0.30):
            k = (sx, int(yy * 10))
            f.add("w%d%d" % k, _planar(S.lathe([(0.055, -0.03), (0.085, -0.022), (0.085, 0.022), (0.055, 0.03)], 7), LOW), (sx * 0.72, yy, 0.085), black, rot=(0, PI / 2, 0.3 * sx), smooth=0)
            f.add("wb%d%d" % k, _block(0.09, 0.09, 0.10), (sx * 0.72, yy, 0.115), dark, smooth=0)
    f.hit("c", (1.8, 0.95, 1.2), (0, 0, 0.6))


def _sides_uv(bm):
    """One drawing per side, 1.75 m across and 1.05 m high (foot at z = 0.2)."""
    uv, keep = _uvl(bm), bm.faces.layers.int.get("keep_uv") or bm.faces.layers.int.new("keep_uv")
    bm.normal_update()
    for fc in bm.faces:
        fc[keep] = 1
        flat = abs(fc.normal.z) > 0.9
        for lp in fc.loops:
            c = lp.vert.co
            a = c.y + 0.5 if abs(fc.normal.x) > 0.7 else c.x + 0.875
            lp[uv].uv = _px(a / 1.75 * 127, 126 - (c.z - 0.2) / 1.05 * 125 if not flat else 127)
    return bm


def crate(x, y, yaw=0.0, s=0.7, mat="wood_light", z=0.0):
    f = F((x, y, z), yaw, "crate")
    if mat.startswith("plastic"):          # open bottle crate
        t, h = 0.022, s * 0.72
        a = s / 2
        q = Quads()
        rings = [[(sx * r, sy * r, zz) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for r, zz in ((a * 0.97, 0), (a, h), (a - t, h), (a - t, 0.03))]
        for i, out in enumerate(((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0))):
            k = (i + 1) % 4
            inn = tuple(-c for c in out)
            q.rect([rings[0][i], rings[0][k], rings[1][k], rings[1][i]], (0, 0, 128, 128), out)
            q.rect([rings[1][i], rings[1][k], rings[2][k], rings[2][i]], (0, 2, 128, 8), (0, 0, 1))
            q.rect([rings[3][k], rings[3][i], rings[2][i], rings[2][k]], (0, 0, 128, 128), inn)
        q.rect(rings[3], (4, 32, 124, 46), (0, 0, 1))
        f.add("b", q.done(), (0, 0, 0), tint("bcrate", mat), smooth=0)
        m = 4 if s > 0.35 else 3
        for i in range(m * m):
            if (i * 7 + int(abs(x * 10))) % 9 == 0:
                continue
            bx, by = (-0.5 + (i % m + 0.5) / m) * (s - 0.07), (-0.5 + (i // m + 0.5) / m) * (s - 0.07)
            bm = S.loft([S.ring(0, 0, zz, r, r, 4) for zz, r in ((0.10, 0.036), (0.18, 0.036), (0.235, 0.015), (0.300, 0.018))])
            f.add("bt%d" % i, _wrap(bm, (0, 2, 128, 60)), (bx, by, 0), sheet("leaf_dark" if i % 3 else "leather_brown"), rot=(0, 0, i), smooth=0, ao=False)
    else:
        art, batten = tint("crate", mat), sheet("wood_dark")
        b = s * 0.985 / 2
        bm = S.move(S.box((b * 2, b * 2, s)), (0, 0, s / 2))
        f.add("c", _faces_uv(bm), (0, 0, 0), art, smooth=0)
        for sy in (-1, 1):
            for sx in (-1, 1):
                f.add("ct%d%d" % (sy, sx), S.move(_board(s, 0.022, 0.075, 0.3 * sx), (sx * (s / 2 - 0.045), sy * (s / 2 + 0.002), s / 2), UP), (0, 0, 0), batten, smooth=0)
    f.hit("c", (s, s, s), (0, 0, s / 2))


def _faces_uv(bm):
    """The whole drawing on every face of a box."""
    uv, keep = _uvl(bm), bm.faces.layers.int.get("keep_uv") or bm.faces.layers.int.new("keep_uv")
    bm.normal_update()
    for fc in bm.faces:
        fc[keep] = 1
        ax = max(range(3), key=lambda i: abs(fc.normal[i]))
        a, b = ((1, 2), (0, 2), (0, 1))[ax]
        lo = [min(v.co[i] for v in fc.verts) for i in range(3)]
        hi = [max(v.co[i] for v in fc.verts) for i in range(3)]
        for lp in fc.loops:
            c = lp.vert.co
            lp[uv].uv = _px(0.5 + 127 * (c[a] - lo[a]) / max(hi[a] - lo[a], 1e-4), 127.5 - 127 * (c[b] - lo[b]) / max(hi[b] - lo[b], 1e-4))
    return bm


def barrel(x, y, h=0.9, r=0.3, mat="metal_rust", fire=False):
    """Oil drum with two rolling rings and a kicked-in side. fire: glowing embers and four flames."""
    f = F((x, y, 0), 0, "barrel")
    a = r * 0.955
    prof = [(r, 0), (r, 0.035), (a, 0.055)]
    for k in (0.34, 0.66):
        prof += [(a, h * k - 0.035), (r, h * k), (a, h * k + 0.035)]
    prof += [(a, h - 0.055), (r, h - 0.03), (r, h), (r * 0.92, h), (r * 0.91, h - 0.05)]
    bm = S.lathe(prof, 11)
    _bend(bm, lambda u, v, w: tuple(-c * 0.055 * max(0, 1 - math.hypot(v + r, (w - h * 0.52) * 1.2) / (r * 0.95)) for c in (u * 0.3, v, 0)))
    bm.normal_update()
    bm, caps = S.split_faces(bm, lambda q: len(q.verts) > 4)
    f.add("b", _wrap(bm, (0, 0, 128, 128)), (0, 0, 0), tint("barrel", mat), smooth=0)
    f.add("lid", _picture_uv(caps, (4, 4, 60, 60), (0, 1)), (0, 0, 0), sheet(mat), smooth=0)
    f.hit("c", (r * 1.75, r * 1.75, h), (0, 0, h / 2))
    if fire:
        glow = P.M("v2_fire")
        f.add("coal", _picture_uv(S.loft([S.ring(0, 0, h - 0.045, r * 0.88, r * 0.88, 7), S.ring(0.02, 0, h - 0.01, r * 0.45, r * 0.45, 7)]), (0, 30, 128, 90), (0, 1)), (0, 0, 0), glow, smooth=0, ao=False)
        for i, (ang, t, w) in enumerate(((0.3, 0.52, 0.13), (2.3, 0.40, 0.11), (4.3, 0.46, 0.12), (5.6, 0.30, 0.09))):
            c, s = math.cos(ang) * r * 0.42, math.sin(ang) * r * 0.42
            rings = [S.ring(c * u, s * v, h + t * k - 0.04 * (k == 0), w * g, w * g * 0.8, 5) for u, v, k, g in ((1, 1, 0, 0.8), (1.3, 1.2, 0.30, 1.0), (0.7, 0.9, 0.68, 0.5), (0.95, 0.5, 1.0, 0.04))]
            f.add("fl%d" % i, _wrap(S.loft(rings), (0, 0, 128, 128)), (0, 0, 0), glow, smooth=0, ao=False)
        light((x, y, h + 0.6), (1.0, 0.55, 0.2), 1.3, 6.0)


def pillar(x, y, h=3.0, s=0.5, mat="wall_concrete", z=0.0):
    """Square column, corners chipped off, splash dirt at the foot."""
    f = F((x, y, z), 0, "pillar")
    a, c = s * 0.545, 0.045
    corner = [(-a, -a + c), (-a + c, -a), (a - c, -a), (a, -a + c), (a, a - c), (a - c, a), (-a + c, a), (-a, a - c)]
    for n, z0, z1, foot in (("lo", 0.0, 0.6, True), ("p", 0.6, h, False)):
        bm = S.loft([[(u, v, zz) for u, v in corner] for zz in (z0, z1)], cap=False)
        keep = bm.faces.layers.int.get("keep_uv")
        for fc in bm.faces:
            if keep:
                fc[keep] = 0
        f.add(n, bm, (0, 0, 0), _wall(mat, foot), tile=3.0, smooth=0, collide=True)
    trim = sheet("wall_concrete") if mat != "wall_concrete" else sheet(mat)
    f.add("b", _block(s * 1.18, s * 1.18, 0.12, 0, 0.02), (0, 0, 0), trim, smooth=0)
    f.add("t", S.move(_board(s * 1.18, s * 1.18, 0.10), (0, 0, h - 0.05)), (0, 0, 0), trim, smooth=0)


def pipe(p0, p1, r=0.06, mat="metal_rust", every=3.0):
    f = F(p0, 0, "pipe")
    d = [b - a for a, b in zip(p0, p1)]
    ln = math.sqrt(sum(c * c for c in d))
    skin = tint("barrel", mat)
    bm = S.tube([(0, 0, 0), d], r, 6)
    uv = _uvl(bm)
    for fc in bm.faces:
        for lp in fc.loops:
            u, v = lp[uv].uv
            lp[uv].uv = _px(v * 0.6 * 48, 8 + u * 100)
    f.add("p", bm, (0, 0, 0), skin, smooth=0, ao=False)
    for i in range(int(ln / every) + 1):
        a, b = (i * every - 0.05) / ln, (i * every + 0.05) / ln
        f.add("f%d" % i, _tube([[c * a for c in d], [c * b for c in d]], r * 1.35, 6, rows=LOW), (0, 0, 0), sheet("metal"), smooth=0, ao=False)


def _bars(q, p, d, r, z0, z1, tip=0.0, lean=(0.0, 0.0)):
    """Upright square bar without hidden ends. tip: height of the point on top."""
    nrm = Vector((-d.y, d.x))
    lo = [(p.x + d.x * a * r + nrm.x * b * r, p.y + d.y * a * r + nrm.y * b * r, z0) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    hi = [(c[0] + lean[0], c[1] + lean[1], z1) for c in lo]
    top = (p.x + lean[0], p.y + lean[1], z1 + tip)
    x = (p.x * 71 + p.y * 37) % 1 * N
    for i in range(4):
        k = (i + 1) % 4
        out = Vector(((lo[i][0] + lo[k][0]) / 2 - p.x, (lo[i][1] + lo[k][1]) / 2 - p.y, 0))
        q.add([lo[i], lo[k], hi[k], hi[i]], [_px(x, 127), _px(x + 6, 127), _px(x + 6, 127 - (z1 - z0) * 40), _px(x, 127 - (z1 - z0) * 40)], out)
        if tip:
            q.add([hi[i], hi[k], top], [_px(x, 20), _px(x + 6, 20), _px(x + 3, 12)], out + Vector((0, 0, 0.01)))


def fence_bars(x0, y0, x1, y1, h=2.4, mat="metal_dark", gap=0.14, z=0.0):
    """Railings with pointed bars. One bar in about twenty is bent."""
    length = math.hypot(x1 - x0, y1 - y0)
    f = F((x0, y0, z), math.degrees(math.atan2(y1 - y0, x1 - x0)), "fence")
    n = max(2, int(length / gap))
    q, r = Quads(), random.Random(int(abs(x0 * 7 + y0 * 13 + length * 5)))
    for i in range(n + 1):
        bent = 0 < i < n and r.random() < 0.06
        _bars(q, Vector((i * length / n, 0)), Vector((1, 0)), 0.015, 0.0, h - 0.06, 0.06, (0.05 * r.choice((-1, 1)), -0.01) if bent else (0, 0))
    f.add("v", q.done(), (0, 0, 0), tint("paint", mat), smooth=0)
    for zz in (0.3, h - 0.1):
        f.add("h%d" % int(zz * 10), S.box((length, 0.04, 0.05)), (length / 2, 0, zz), tint("paint", mat), smooth=0, collide=True)


def bar_rail(points, h=1.06, gap=0.13, mat="metal_dark", collide=True):
    """Balcony rail along (x, y) points: handrail (45 x 40 mm, top at h), foot rail, posts and upright bars."""
    skin = tint("paint", mat)
    P.run_box(points, 0.045, h - 0.04, h, skin, "HandRail")
    P.run_box(points, 0.030, 0.07, 0.10, skin, "Rail")
    for a, b in zip(points, points[1:]):
        a, b = Vector(a), Vector(b)
        ln, d = (b - a).length, (b - a).normalized()
        bays = max(1, round(ln / 1.2))
        n = bays * max(1, round(ln / bays / gap))
        q = Quads()
        for i in range(n + 1):
            post = i % (n // bays) == 0
            if i == n and b != Vector(points[-1]):
                continue                                         # the next side starts with this post
            _bars(q, a + d * (ln * i / n), d, 0.020 if post else 0.009, 0.0 if post else 0.09, h - 0.02)
        C.add_bmesh(P.uid("Rail"), q.done(), (0, 0, 0), skin, smooth=0)
        if collide:
            m = (a + b) / 2
            C.add_collider(P.uid("Rail"), (abs(b.x - a.x) + 0.06, abs(b.y - a.y) + 0.06, h), (m.x, m.y, h / 2))


# ------------------------------------------------------------------ trees (same seeds, trunks and sizes)
def _bark_uv(bm, turns=1.0):
    uv = _uvl(bm)
    for fc in bm.faces:
        for lp in fc.loops:
            u, v = lp[uv].uv
            lp[uv].uv = (u * turns, v * 0.6)
    return bm


def _trunk(f, h, r, top, seed):
    rr = random.Random(seed)
    pts = [(0, 0, -0.05)]
    for i in range(1, 5):
        pts.append((rr.uniform(-1, 1) * 0.035 * h / 4 * i, rr.uniform(-1, 1) * 0.035 * h / 4 * i, h * i / 4))
    bark = P.M("v2_bark")
    f.add("trunk", _bark_uv(S.tube(pts, r, 6, top)), (0, 0, 0), bark, smooth=0, ao=False)
    roots = [[(math.cos(a) * r * k, math.sin(a) * r * k, zz) for a, k in ((2 * PI * i / 10, (big if i % 2 else small)) for i in range(10))]
             for zz, big, small in ((-0.02, 2.5, 1.25), (0.14, 1.35, 1.10), (0.36, 0.98, 0.98))]
    f.add("flare", _bark_uv(S.loft(roots, uv_len=0.6)), (0, 0, 0), bark, smooth=0, ao=False)
    f.hit("c", (r * 2, r * 2, 2.2), (0, 0, 1.1))
    return pts


def tree_pine(x, y, h=6.0, snow=False):
    """Skirts of hanging twigs, painted with gaps along the rim, seen from both sides."""
    seed = int(abs(x * 37 + y * 91)) + 1
    rr = random.Random(seed)
    f = F((x, y, 0), rr.uniform(0, 360), "pine")
    _trunk(f, h * 0.90, 0.028 * h + 0.02, 0.02, seed)
    leaf = _leafy("v2_pine_snow" if snow else "v2_pine", (0.135, 0.195, 0.130), _paint_pine(snow))
    q, n, tiers = Quads(), 7, 6
    for i in range(tiers):
        k = i / (tiers - 1)
        big = h * (0.260 - 0.185 * k) * rr.uniform(0.94, 1.06)
        z1 = h * (0.34 + 0.66 * k) if i < tiers - 1 else h * 1.005
        z0 = h * (0.155 + 0.64 * k)
        off = rr.uniform(0, 1)
        rim = []
        for j in range(n):
            a, m = 2 * PI * (j + off) / n, rr.uniform(0.86, 1.10)
            rim.append((math.cos(a) * big * m, math.sin(a) * big * m, z0 + rr.uniform(-0.05, 0.05) * h * 0.4))
        tip = (0, 0, z1)
        for j in range(n):
            a, b = rim[j], rim[(j + 1) % n]
            out = Vector((a[0] + b[0], a[1] + b[1], big))
            u = j * 37 % N
            uvs = [_px(u, 127), _px(u + 50, 127), _px(u + 25, 1)]
            q.add([a, b, tip], uvs, out)
            q.add([a, b, tip], uvs, -out)
    bm = q.bm
    bm.normal_update()
    o = f.add("c", bm, (0, 0, 0), leaf, smooth=0, ao=False)
    _shade(o, lambda a, b, c: 0.55 + 0.45 * min(1, math.hypot(a, b) / (h * 0.16) + max(0, c / h - 0.75)))


def _shade(obj, fn):
    from props_v2 import _darken
    _darken(obj, fn)


def tree_round(x, y, h=4.5, mat="leaf_green"):
    """Five clumps: a dark closed heart inside loose sprays of leaves."""
    seed = int(abs(x * 37 + y * 91)) + 1
    rr = random.Random(seed)
    f = F((x, y, 0), rr.uniform(0, 360), "tree")
    pts = _trunk(f, h * 0.58, 0.030 * h + 0.02, 0.055, seed)
    top, base = pts[-1], _base(mat) * np.array((0.95, 0.85, 0.80))
    core, loose = tint("leaves", mat), _leafy("v2_spray_" + mat, base, _paint_spray)
    clumps = []
    for i in range(4):
        a = i * PI / 2 + rr.uniform(-0.4, 0.4)
        b = (math.cos(a) * h * 0.20, math.sin(a) * h * 0.20, h * rr.uniform(0.66, 0.76))
        f.add("br%d" % i, _bark_uv(S.tube([(top[0], top[1], h * 0.45), (b[0] * 0.6, b[1] * 0.6, h * 0.54), b], 0.050, 4, 0.018)), (0, 0, 0), P.M("v2_bark"), smooth=0, ao=False)
        clumps.append((b, h * rr.uniform(0.175, 0.215)))
    clumps.append(((top[0], top[1], h * 0.84), h * 0.23))
    q = Quads()
    for i, (c, s) in enumerate(clumps):
        f.add("cl%d" % i, _leaf_ball(S.blob((s * 0.82, s * 0.82, s * 0.66), seed + i, 0.24, 1)), c, core, smooth=0, ao=False)
        for j in range(5):
            a = j * 2 * PI / 5 + rr.uniform(-0.3, 0.3)
            lift = rr.uniform(-0.25, 0.55)
            n = Vector((math.cos(a), math.sin(a), lift)).normalized()
            side = Vector((-math.sin(a), math.cos(a), 0))
            up = n.cross(side)
            if up.z < 0:
                up = -up
            m = Vector(c) + Vector((n.x, n.y, n.z * 0.8)) * s * 0.58
            g = s * rr.uniform(0.66, 0.80)
            quad = [m - side * g - up * g, m + side * g - up * g, m + side * g + up * g, m - side * g + up * g]
            for o in (n, -n):
                q.rect([tuple(p) for p in quad], (0, 0, 128, 128), o)
    bm = q.bm
    bm.normal_update()
    o = f.add("lf", bm, (0, 0, 0), loose, smooth=0, ao=False)
    _shade(o, lambda a, b, c: 0.62 + 0.38 * max(0, min(1, (c - h * 0.5) / (h * 0.4))))


def _leaf_ball(bm):
    """Box-projected leaves, 1.1 m per sheet."""
    uv, keep = _uvl(bm), bm.faces.layers.int.get("keep_uv") or bm.faces.layers.int.new("keep_uv")
    bm.normal_update()
    for fc in bm.faces:
        fc[keep] = 1
        ax = max(range(3), key=lambda i: abs(fc.normal[i]))
        a, b = ((1, 2), (0, 2), (0, 1))[ax]
        for lp in fc.loops:
            lp[uv].uv = (lp.vert.co[a] / 1.1 + 0.3, lp.vert.co[b] / 1.1 + 0.3)
    return bm


def tree_dead(x, y, h=4.0):
    seed = int(abs(x * 37 + y * 91)) + 1
    rr = random.Random(seed)
    f = F((x, y, 0), rr.uniform(0, 360), "dead")
    bark = P.M("v2_bark")
    pts = _trunk(f, h, 0.030 * h + 0.03, 0.018, seed)
    for i in range(7):
        k = 0.34 + 0.09 * i
        a = i * 2.4 + rr.uniform(-0.3, 0.3)
        ln = h * (0.36 - 0.035 * i) * rr.uniform(0.85, 1.15)
        idx = min(3, int(k * 4))
        t = k * 4 - idx
        p0 = [pts[idx][c] * (1 - t) + pts[idx + 1][c] * t for c in range(3)]
        c, s = math.cos(a), math.sin(a)
        p1 = (p0[0] + c * ln * 0.45, p0[1] + s * ln * 0.45, p0[2] + ln * 0.30)
        p2 = (p1[0] + c * ln * 0.30 - s * ln * 0.15, p1[1] + s * ln * 0.30 + c * ln * 0.15, p1[2] + ln * 0.40)
        snapped = i == 2                     # broken off, the stub ends blunt
        f.add("br%d" % i, _bark_uv(S.tube([p0, p1] if snapped else [p0, p1, p2], 0.052 - 0.004 * i, 4, 0.032 if snapped else 0.010)), (0, 0, 0), bark, smooth=0, ao=False)
        if not snapped:
            p3 = (p1[0] - s * ln * 0.30, p1[1] + c * ln * 0.30, p1[2] + ln * 0.22)
            f.add("tw%d" % i, _bark_uv(S.tube([p1, p3], 0.022, 3, 0.008)), (0, 0, 0), bark, smooth=0, ao=False)


# ------------------------------------------------------------------ shop front, alley, mall, field
def awning(x, y, z, yaw=0.0, w=4.0, d=1.8, drop=0.18, mat="fabric_red"):
    """Cloth roof over a pavement. (x, y, z): middle of the upper edge on the wall, front = -Y. Same slope as the old board."""
    f = F((x, y, z), yaw, "Awning")
    n, q = max(6, int(w / 0.8)), Quads()
    for side in (1, -1):
        for i in range(n):
            cols = []
            for j in (i, i + 1):
                u = (j / n - 0.5) * w
                cols.append([(u, 0.0, 0.0, 0.0), (u, -d * 0.5, -drop * 0.5 - (0.030 if j % 2 else 0.0), 0.42), (u, -d, -drop, 0.80), (u, -d - 0.01, -drop - (0.14 if j % 2 else 0.21), 1.0)])
            for k in range(3):
                a, b = cols
                quad = [a[k + 1], b[k + 1], b[k], a[k]]
                q.add([p[:3] for p in quad], [_px((p[0] / w + 0.5) * n * 16, 1 + p[3] * 125) for p in quad], Vector((0, -0.2, 1) if k < 2 else (0, -1, 0)) * side)
    bm = q.bm                                       # the two sides stay separate
    bm.normal_update()
    f.add("awn", bm, (0, 0, 0), tint("awning", mat), smooth=0, ao=False)
    for i in range(max(2, int(w / 2.4)) + 1):
        u = (i / max(2, int(w / 2.4)) - 0.5) * (w - 0.1)
        f.add("r%d" % i, _tube([(u, -0.01, -0.42), (u, -d + 0.03, -drop - 0.035)], 0.018, 4), (0, 0, 0), sheet("metal_dark"), smooth=0, ao=False)


def wall_lamp(x, y, z, yaw=0.0):
    """Alley lamp: plate, bent arm, enamel shade, bare bulb. (x, y) on the wall, front = -Y. No light of its own."""
    f = F((x, y, z), yaw, "AlleyLamp")
    f.add("p", S.box((0.12, 0.025, 0.18)), (0, -0.0125, 0), sheet("metal_dark"), smooth=0, ao=False)
    f.add("a", _tube([(0, -0.02, 0.03), (0, -0.13, 0.13), (0, -0.25, 0.10)], 0.014, 5), (0, 0, 0), sheet("metal_dark"), smooth=0, ao=False)
    f.add("s", _wrap(S.lathe([(0.150, -0.020), (0.160, -0.014), (0.070, 0.070), (0.030, 0.110)], 9), (0, 16, 128, 110)), (0, -0.25, 0), P.M("v2_metal"), smooth=35, ao=False)
    f.add("b", S.lathe([(0.018, -0.105), (0.046, -0.075), (0.040, -0.030), (0.020, 0.0)], 7), (0, -0.25, 0), P.M("lamp_glow"), ao=False)


def gate_beam(x, y, z, yaw=0.0, span=4.9, w=3.2, h=0.6, mat="wood_dark"):
    """Two steel tubes between the gate posts carry a weathered board without a name. z = middle of the board."""
    f = F((x, y, z), yaw, "Sign")
    for i, zz in enumerate((-h * 0.28, h * 0.28)):
        f.add("t%d" % i, _tube([(-span / 2, 0.055, zz), (span / 2, 0.055, zz)], 0.032, 5), (0, 0, 0), sheet("metal_dark"), smooth=0, ao=False)
    for i in range(3):
        f.add("b%d" % i, _board(w - 0.02 * (i == 1), h / 3 - 0.012, 0.040, 0.31 * i), (0.01 * (i - 1), 0, (1 - i) * h / 3), sheet(mat), rot=(PI / 2, 0.004 * (i == 2), 0), smooth=0, ao=False)


def hand_rail(p0, p1, r=0.038, mat="metal"):
    """Plain tube on top of a railing, from p0 to p1."""
    C.add_bmesh(P.uid("Rail"), _tube([p0, p1], r, 6), (0, 0, 0), sheet(mat), smooth=0)


def _t_steps():
    """Escalator treads side by side: ribbed steel, a yellow edge on each step (32 rows per step)."""
    xx, yy = C.grid()
    img = _plain((0.34, 0.34, 0.35), 1420, 0.08)
    img = _mul(img, np.where(xx % 16 < 7, 0.72, 1.0))
    img[yy % 32 < 4] = (0.62, 0.50, 0.16)
    img[yy % 32 > 28] *= 0.5
    return img


P.LIB["v2_steps"] = _t_steps


def escalator(x0, x1, y, z0, z1, w=1.8, steps=20):
    """Moving stair along X from (x0, z0) up to (x1, z1): real treads between two solid sides, rubber rails on top."""
    f = F((0, y, 0), 0, "escalator")
    dx, dz, q = (x1 - x0) / steps, (z1 - z0) / steps, Quads()
    a = w / 2 - 0.12
    for i in range(steps):
        xa, za = x0 + i * dx, z0 + i * dz
        v = (i % 4) * 32
        q.add([(xa, -a, za), (xa, a, za), (xa, a, za + dz), (xa, -a, za + dz)], [_px(2, v + 31), _px(126, v + 31), _px(126, v + 24), _px(2, v + 24)], (-1, 0, 0))
        q.add([(xa, -a, za + dz), (xa, a, za + dz), (xa + dx, a, za + dz), (xa + dx, -a, za + dz)], [_px(2, v + 1), _px(126, v + 1), _px(126, v + 23), _px(2, v + 23)], (0, 0, 1))
    f.add("st", q.done(), (0, 0, 0), P.M("v2_steps"), smooth=0, ao=False)
    ang = math.atan2(z1 - z0, x1 - x0)
    ln, mid = math.hypot(x1 - x0, z1 - z0) + 0.5, ((x0 + x1) / 2, (z0 + z1) / 2)
    for sy in (-1, 1):
        yy = sy * (w / 2 - 0.06)
        f.add("s%d" % sy, _planar(S.box((ln, 0.12, 0.62)), FACE), (mid[0], yy, mid[1] + 0.06), sheet("metal"), rot=(0, -ang, 0), smooth=0, ao=False)
        f.add("p%d" % sy, S.box((ln - 0.3, 0.030, 0.56)), (mid[0] - 0.60 * math.sin(ang), yy, mid[1] + 0.06 + 0.60 * math.cos(ang)), P.M("glass_light"), rot=(0, -ang, 0), smooth=0, ao=False)
        f.add("h%d" % sy, S.box((ln, 0.085, 0.060)), (mid[0] - 0.90 * math.sin(ang), yy, mid[1] + 0.06 + 0.90 * math.cos(ang)), sheet("rubber"), rot=(0, -ang, 0), smooth=0, ao=False)


def _flower_material():
    """Three flowers on a transparent sheet, 42 columns each: yellow, pink, white."""
    name = "v2_flower_cut"
    if name in C.ctx.materials:
        return name
    rgba = np.zeros((N, N, 4))
    for k, petal in enumerate(((0.86, 0.72, 0.22), (0.80, 0.42, 0.56), (0.86, 0.85, 0.78))):
        cx, cy = 21 + k * 42, 26
        for y in range(N):
            for x in range(k * 42, k * 42 + 42):
                u, v = x - cx, y - cy
                d, a = math.hypot(u, v), math.atan2(v, u)
                if d < 6:
                    c = (0.42, 0.28, 0.10)
                elif d < 15.5 + 4.5 * math.cos(5 * a + k):
                    c = tuple(p * (0.80 + 0.02 * d / 2) for p in petal)
                elif abs(u - 2.5 * math.sin(y / 22)) < 2.0 and y > cy:
                    c = (0.24, 0.38, 0.16)
                elif y > 70 and abs(abs(u) - (y - 70) * 0.05 - (126 - y) * 0.24) < 3.2:
                    c = (0.30, 0.45, 0.19)
                else:
                    continue
                rgba[y, x] = (*c, 1)
    return _cut_sheet(name, rgba, (0.40, 0.45, 0.25))


def flower(x, y, kind=0, h=0.26, z=0.0):
    """One field flower on two crossed cards, both sides drawn. kind: 0 yellow, 1 pink, 2 white."""
    f = F((x, y, z), (x * 97 + y * 53) % 180, "Flower")
    q, w = Quads(), h * 0.34
    for c, s in ((1, 0), (0, 1)):
        for side in (1, -1):
            q.rect([(-w * c, -w * s, 0), (w * c, w * s, 0), (w * c, w * s, h), (-w * c, -w * s, h)], (kind * 42, 0, kind * 42 + 42, 128), (s * side, -c * side, 0))
    bm = q.bm
    bm.normal_update()
    f.add("f", bm, (0, 0, 0), _flower_material(), smooth=0, ao=False)


def _t_flesh(base, wood=False):
    """Skin over muscle: broad folds, a few dark veins that fork, wet highlights."""
    r = np.random.default_rng(1421)
    xx, yy = C.grid()
    w = xx * 0.35 + yy + 16 * np.sin(2 * PI * xx / N) + 9 * np.sin(4 * PI * yy / N)
    img = _mul(np.ones((N, N, 3)) * base, 0.90 + 0.20 * np.sin(2 * PI * w / 42.0) + 0.14 * _noise(r, 32, 16))
    for k in range(5):
        x, y, a = r.uniform(0, N), 0.0, r.uniform(-0.3, 0.3)
        for t in range(N):
            x, y, a = x + math.sin(a) * 1.0, y + 1.0, np.clip(a + r.normal(0, 0.12), -0.9, 0.9)
            for d in range(-1, 2):
                img[int(y) % N, int(x + d) % N] = base * (np.array((0.62, 0.45, 0.66)) if d == 0 else np.array((0.80, 0.70, 0.82)))
    return _mix(img, (0.86, 0.58, 0.55), np.clip(_noise(r, 16, 8) - 0.35, 0, 1) * 0.7)


TINT["flesh"] = _t_flesh


def flesh(x, y, rx, ry, rz, z=0.0, seed=1, mat="flesh", collide=False, tag="Mass"):
    """Lump of flesh growing out of the floor, same outer size as the ellipsoid it replaces, never round."""
    bm = S.blob((rx, ry, rz), seed, 0.10, 2 if rz > 0.5 else 1)
    for axis, r in enumerate((rx * 0.97, ry * 0.97, rz)):        # the noise must not make it wider than asked
        lo, hi = min(v.co[axis] for v in bm.verts), max(v.co[axis] for v in bm.verts)
        for v in bm.verts:
            v.co[axis] = (v.co[axis] - (lo + hi) / 2) * 2 * r / (hi - lo)
    f = F((x, y, z), 0, tag)
    f.add("m", _wrap(bm, (0, 0, 256 if rz > 0.5 else 64, 128)), (0, 0, 0), tint("flesh", mat), smooth=70, collide=collide, ao=False)
