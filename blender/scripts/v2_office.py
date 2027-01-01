"""Group 3 of the new props: office, diner and other public places. Loaded by props_v2.py."""
import math

import numpy as np
from mathutils import Matrix, Vector

import common as C
import furniture as OLD
import props as P
import shapes as S
from props import F, light
from props_v2 import (DRAWER_ZONE, EDGE, FACE, LOW, N, PI, TINT, UP, Quads, _bend, _block, _board, _body, _darken, _frame, _front, _leg, _mix, _mul, _noise, _pad,
                      _picture_uv, _plain, _planar, _px, _top, _tube, _wrap, _write, sheet, tint)
from v2_kitchen import _steel_bar

ITEMS = ("office_chair", "desk", "monitor", "keyboard", "cubicle", "copier", "vending", "register", "ceil_light", "diner_stool", "jukebox", "tv", "office_bench", "menu_board", "wall_clock", "neon_sign", "neon_strip", "iv_stand", "patient_monitor", "tray")


# ------------------------------------------------------------------ drawings
def _t_screen():
    """Desktop with an open table, a mail window and a task bar."""
    r = np.random.default_rng(1201)
    xx, yy = C.grid()
    img = np.ones((N, N, 3)) * C.col((0.10, 0.24, 0.32)) * (1.1 - 0.35 * yy / N)[:, :, None]
    img[10:92, 8:86] = (0.72, 0.76, 0.76)
    img[10:18, 8:86] = (0.16, 0.30, 0.50)
    img[24:92:9, 8:86] = (0.46, 0.52, 0.54)
    img[18:92, 26:86:15] = (0.46, 0.52, 0.54)
    for a in range(8):
        for b in range(4):
            if r.random() < 0.8:
                x, y = 30 + b * 15, 27 + a * 9
                img[y:y + 3, x:x + int(r.integers(4, 10))] = (0.20, 0.24, 0.28)
    img[46:110, 70:120] = (0.84, 0.84, 0.78)
    img[46:54, 70:120] = (0.50, 0.20, 0.16)
    for k in range(6):
        img[60 + k * 7:63 + k * 7, 75:75 + int(r.integers(18, 40))] = (0.30, 0.30, 0.32)
    img[119:] = (0.14, 0.16, 0.19)
    for k in range(4):
        img[121:126, 4 + k * 10:11 + k * 10] = ((0.50, 0.55, 0.20), (0.20, 0.45, 0.55), (0.60, 0.35, 0.15), (0.5, 0.5, 0.5))[k]
    return _mul(img, np.where(yy % 3 == 0, 0.90, 1.0))


def _t_news():
    """Night news: a reader at a desk, a photo of a house behind police tape, two lines of text below."""
    xx, yy = C.grid()
    img = np.ones((N, N, 3)) * C.col((0.12, 0.17, 0.31)) * (0.85 + 0.4 * np.exp(-((xx - 40) / 40) ** 2))[:, :, None]
    img[14:66, 74:120] = (0.07, 0.08, 0.13)
    img[(yy > 34) & (yy < 60) & (xx > 84) & (xx < 110)] = (0.28, 0.24, 0.22)
    img[(yy > 34 - (13 - np.abs(xx - 97)) * 0.8) & (yy < 36) & (np.abs(xx - 97) < 15)] = (0.20, 0.13, 0.12)
    img[42:50, 88:94] = (0.85, 0.66, 0.30)
    img[48:60, 99:105] = (0.10, 0.08, 0.08)
    tape = (np.abs(yy - 55 + (xx - 97) * 0.18) < 2.2) & (xx > 74) & (xx < 120)
    img[tape] = np.where(((xx // 5) % 2 == 0)[:, :, None], (0.80, 0.68, 0.15), (0.10, 0.10, 0.10))[tape]
    img[(np.hypot((xx - 38) / 12.5, (yy - 42) / 16.5) < 1)] = (0.72, 0.52, 0.42)
    img[(np.hypot((xx - 38) / 14.5, (yy - 32) / 12.5) < 1) & ((yy < 33) | (np.abs(xx - 38) > 11))] = (0.14, 0.09, 0.07)
    for ex in (33, 43):
        img[40:43, ex - 2:ex + 2] = (0.13, 0.10, 0.10)
    img[50:52, 34:43] = (0.45, 0.20, 0.18)
    body = (yy > 60) & (np.abs(xx - 38) < 11 + (yy - 60) * 1.1)
    img[body] = (0.16, 0.17, 0.22)
    img[(yy > 58) & (yy < 82) & (np.abs(xx - 38) < (82 - yy) * 0.36)] = (0.78, 0.78, 0.76)
    img[(yy > 64) & (yy < 86) & (np.abs(xx - 38) < 2.4)] = (0.48, 0.10, 0.10)
    img[88:98] = (0.34, 0.24, 0.18)
    img[98:114] = (0.55, 0.08, 0.08)
    _write(img, "NEWS 23:47", 5, 101, 2, (0.92, 0.90, 0.84))
    img[114:] = (0.84, 0.82, 0.74)
    for a, b in ((4, 30), (34, 46), (50, 82), (86, 96), (100, 124)):
        img[119:123, a:b] = (0.18, 0.18, 0.20)
    return _mul(img, np.where(yy % 3 == 0, 0.88, 1.0))


def _t_standby():
    """Screen without a signal: plain blue and two lines of text."""
    xx, yy = C.grid()
    img = np.ones((N, N, 3)) * C.col((0.16, 0.34, 0.50)) * (1.08 - 0.22 * np.hypot(xx - 64, yy - 64) / 64)[:, :, None]
    _write(img, "NO SIGNAL", 20, 54, 2, (0.74, 0.82, 0.86))
    _write(img, "HDMI 1", 20, 70, 2, (0.50, 0.62, 0.70))
    return _mul(img, np.where(yy % 32 < 2, 0.94, 1.0))


def _t_screen_off():
    """Switched off: the window of the room mirrored in the glass, dust along the lower edge."""
    r = np.random.default_rng(1203)
    xx, yy = C.grid()
    img = _plain((0.045, 0.055, 0.065), 1203, 0.10)
    u = xx - yy * 0.18
    for a, b in ((74, 88), (91, 105)):
        img[(u > a) & (u < b) & (yy > 18) & (yy < 62) & (np.abs(yy - 40) > 1.5)] += (0.07, 0.08, 0.09)
    return _mix(img, (0.30, 0.28, 0.25), np.clip((yy - 112) / 16 + 0.4 * _noise(r, 16, 4), 0, 1) * 0.35 * (yy > 100))


def _t_keys():
    """Rows 0-63 keyboard, 64-127 keypad of a till: 5 columns, greasy around the numbers."""
    r = np.random.default_rng(1204)
    xx, yy = C.grid()
    img = np.ones((N, N, 3)) * C.col((0.085, 0.085, 0.09))
    kb = yy < 64
    key = kb & (yy > 5) & (yy < 58) & (xx > 4) & (xx < 124) & ((yy - 6) % 13 > 2) & ((xx + 3 * ((yy - 6) // 13)) % 8 > 1.5)
    img[key] = (0.24, 0.24, 0.25)
    img[(yy > 45) & (yy < 58) & (xx > 36) & (xx < 86) & ((yy - 6) % 13 > 2)] = (0.24, 0.24, 0.25)
    img = _mix(img, (0.42, 0.41, 0.39), np.where(key, 0.5 * np.exp(-(((xx - 50) / 30) ** 2 + ((yy - 30) / 14) ** 2)), 0))
    till = (yy > 68) & (yy < 125) & ((yy - 68) % 19 > 4) & (xx % 25.6 > 5) & (xx > 3)
    img[till] = np.where((xx > 102)[:, :, None], (0.58, 0.13, 0.10), (0.66, 0.64, 0.58))[till]
    till_dirt = np.exp(-(((xx - 50) / 34) ** 2 + ((yy - 98) / 20) ** 2)) * (yy > 64)
    return _mix(img, (0.28, 0.22, 0.15), 0.45 * till_dirt * np.clip(0.6 + _noise(r, 8, 4), 0, 1))


SODA = [(0.66, 0.12, 0.10), (0.18, 0.40, 0.22), (0.72, 0.55, 0.16), (0.16, 0.38, 0.44), (0.52, 0.24, 0.12), (0.66, 0.64, 0.60)]


def _t_vend():
    """Lit window of the drinks machine: four shelves of cans, two slots sold out, one can lying on its side."""
    xx, yy = C.grid()
    img = np.ones((N, N, 3)) * C.col((0.40, 0.46, 0.48)) * (1.15 - 0.75 * np.abs(yy / N - 0.35))[:, :, None]
    for row in range(4):
        y1 = 29 + row * 32
        for col in range(6):
            if (row, col) in ((1, 4), (2, 1)):
                continue
            c = np.array(SODA[(row * 2 + col // 2) % 6])
            x0 = 4 + col * 21
            if (row, col) == (3, 3):
                img[y1 - 11:y1, x0:x0 + 19] = c * 0.8
                continue
            img[y1 - 23:y1, x0:x0 + 15] = c * 0.72          # wide flat bands: the window is 40 px across from 5 m
            img[y1 - 23:y1, x0 + 4:x0 + 11] = c
            img[y1 - 16:y1 - 8, x0:x0 + 15] = c * 0.6 + 0.22
        img[y1:y1 + 3] = (0.10, 0.10, 0.11)
        for col in range(6):
            img[y1:y1 + 3, 7 + col * 21:13 + col * 21] = (0.42, 0.39, 0.27)
    return _mul(img, 1 + 0.16 * np.exp(-((xx - 92 - yy * 0.2) / 7.0) ** 2))


def _t_vendface():
    """Columns 0-63: control strip (display, keypad, coin slot, sticker). Columns 64-127: take-out flap, polished by hands."""
    r = np.random.default_rng(1206)
    xx, yy = C.grid()
    img = _plain((0.15, 0.15, 0.16), 1206, 0.08)
    img[8:24, 10:54] = (0.05, 0.10, 0.06)
    _write(img, "1:50", 13, 12, 2, (0.35, 0.92, 0.45))
    for a in range(4):
        for b in range(3):
            img[34 + a * 11:42 + a * 11, 12 + b * 15:23 + b * 15] = (0.58, 0.57, 0.53) if (a, b) != (1, 1) else (0.36, 0.33, 0.28)
    img[86:92, 18:46] = (0.52, 0.52, 0.52)
    img[88:90, 24:40] = (0.03, 0.03, 0.03)
    img[102:120, 14:50] = (0.66, 0.58, 0.24)
    img[106:108, 18:46] = img[112:114, 18:40] = (0.20, 0.18, 0.12)
    flap = xx >= 64
    img[flap] = _plain((0.20, 0.20, 0.21), 1207, 0.10)[flap]
    img = _mix(img, (0.42, 0.41, 0.40), np.where(flap, np.exp(-(((xx - 96) / 18) ** 2 + ((yy - 84) / 22) ** 2)) * np.clip(0.5 + _noise(r, 8, 4), 0, 1), 0))
    img[flap & ((yy < 5) | (xx < 67) | (xx > 124))] *= 0.5
    return img


def _t_copier():
    """Front of the copier. Rows 0-26 paper slot, rows 27-127 three drawers with grips and a paper size sign."""
    r = np.random.default_rng(1208)
    xx, yy = C.grid()
    img = _plain((0.63, 0.62, 0.58), 1208, 0.05)
    img[6:23, 12:116] = (0.045, 0.045, 0.05)
    img[17:22, 24:100] = (0.70, 0.69, 0.64)
    for k in range(3):
        y = 28 + k * 33
        img[y:y + 2] = (0.14, 0.14, 0.14)
        img[y + 8:y + 15, 44:84] = (0.16, 0.16, 0.17)
        img[y + 8:y + 10, 44:84] = (0.06, 0.06, 0.06)
        img[y + 20:y + 28, 102:116] = (0.24, 0.36, 0.50)
        img = _mix(img, (0.33, 0.29, 0.23), 0.35 * np.exp(-(((xx - 64) / 24) ** 2 + ((yy - y - 15) / 6) ** 2)) * np.clip(0.7 + _noise(r, 8, 4), 0, 1))
    return _mix(img, (0.22, 0.20, 0.17), np.clip((yy - 112) / 16 + 0.3 * _noise(r, 16, 4), 0, 1) * 0.6 * (yy > 104))


def _t_lid():
    """Top of the copier. Left: the grey lid with a rubbed edge. Columns 88-127: touch panel, start key."""
    img = _plain((0.20, 0.205, 0.22), 1209, 0.08)
    xx, yy = C.grid()
    img[:, 88:] = _plain((0.34, 0.34, 0.34), 1210, 0.05)[:, 88:]
    img[16:66, 92:124] = (0.40, 0.62, 0.66)
    img[22:30, 95:121] = (0.16, 0.26, 0.32)
    for k in range(4):
        img[36 + (k // 2) * 14:46 + (k // 2) * 14, 95 + (k % 2) * 14:107 + (k % 2) * 14] = (0.74, 0.78, 0.74)
    img[np.hypot(xx - 108, yy - 94) < 10] = (0.16, 0.50, 0.24)
    edge = np.minimum(np.minimum(xx, 87 - xx), np.minimum(yy, 127 - yy))
    return _mix(img, (0.40, 0.40, 0.40), np.where(xx < 88, np.clip(1 - edge / 3, 0, 1) * 0.6, 0))


def _t_fluor():
    """Two tubes behind a ribbed cover: the ends of one have gone brown, dead flies lie along the edge."""
    r = np.random.default_rng(1211)
    xx, yy = C.grid()
    k = 0.80 + 0.30 * np.exp(-((yy - 38) / 11.0) ** 2) + 0.30 * np.exp(-((yy - 90) / 11.0) ** 2)
    img = np.ones((N, N, 3)) * C.col((0.93, 0.97, 1.0)) * np.clip(k, 0, 1.0)[:, :, None]
    img = _mul(img, np.where(xx % 8 == 0, 0.95, 1.0))
    img = _mix(img, (0.44, 0.32, 0.20), 0.8 * np.exp(-((yy - 90) / 12.0) ** 2) * (np.exp(-(xx / 9.0) ** 2) + np.exp(-((127 - xx) / 13.0) ** 2)))
    for _ in range(9):
        x, y = int(r.integers(8, 118)), int(r.choice((r.integers(6, 20), r.integers(108, 122))))
        img[y:y + 2, x:x + 3] = (0.20, 0.17, 0.14)
    img[(yy < 4) | (yy > 123)] = (0.42, 0.43, 0.42)
    return img


def _t_juke():
    """Front of the jukebox. Top half round: record and arm behind glass; cards with song names; grille below."""
    r = np.random.default_rng(1212)
    xx, yy = C.grid()
    img = _plain((0.26, 0.12, 0.08), 1212, 0.14)
    d = np.hypot(xx - 64, (yy - 34) * 1.35)
    glass = (d < 50) & (yy < 56)
    img[glass] = (0.12, 0.08, 0.07)
    img[glass] += (np.exp(-((yy - 52) / 18.0) ** 2)[:, :, None] * np.array((0.38, 0.22, 0.10)))[glass]
    disc = np.hypot(xx - 60, (yy - 36) * 1.35)
    img[(disc < 23)] = np.array((0.05, 0.05, 0.055))
    img[(disc < 22) & (disc.astype(int) % 5 == 0)] = (0.13, 0.13, 0.14)
    img[disc < 8] = (0.60, 0.12, 0.10)
    img[disc < 1.8] = (0.7, 0.7, 0.6)
    img[(np.abs((xx - 86) + (yy - 24) * 0.9) < 1.8) & (yy > 14) & (yy < 40)] = (0.66, 0.64, 0.58)
    img[59:84, 14:114] = (0.72, 0.66, 0.48)
    for a in range(4):
        for b in range(3):
            img[62 + a * 6:65 + a * 6, 18 + b * 33:18 + b * 33 + int(r.integers(12, 27))] = (0.46, 0.12, 0.10) if a % 2 == 0 else (0.20, 0.18, 0.18)
    img[59:84, 46:48] = img[59:84, 79:81] = (0.20, 0.10, 0.07)
    grille = (yy > 90) & (yy < 122) & (xx > 16) & (xx < 112)
    img[grille] = np.where(((xx + yy) % 16 < 6)[:, :, None], (0.58, 0.55, 0.48), (0.10, 0.07, 0.06))[grille]
    return img


TINT["cub"] = lambda base, wood=False: _cub(base)


def _cub(base):
    """Cloth partition: steel edge, pinned notes, a calendar; greasy where the chair hits it."""
    from props_v2 import _cloth
    img = _cloth(base, 1213, 0.08)
    xx, yy = C.grid()
    d = np.minimum(np.minimum(xx, 127 - xx), yy)
    img[d < 3] = (0.36, 0.37, 0.38)
    for x, y, w, h, c in ((18, 14, 22, 26, (0.72, 0.70, 0.62)), (46, 18, 13, 13, (0.72, 0.64, 0.24)), (64, 12, 13, 13, (0.66, 0.42, 0.40)), (88, 16, 26, 22, (0.66, 0.68, 0.66))):
        img[y:y + h, x:x + w] = c
        for k in range(3):
            img[y + 5 + k * 6:y + 7 + k * 6, x + 3:x + w - 3 - 2 * k] = np.array(c) * 0.55
        img[y:y + 2, x + w // 2 - 1:x + w // 2 + 2] = (0.55, 0.10, 0.10)
    return _mix(img, base * 0.4, np.clip((yy - 100) / 28, 0, 1) * 0.6)


P.LIB.update({"v2_screen": _t_screen, "v2_news": _t_news, "v2_screen_off": _t_screen_off, "v2_keys": _t_keys, "v2_vend": _t_vend, "v2_vendface": _t_vendface,
              "v2_copier": _t_copier, "v2_lid": _t_lid, "v2_fluor": _t_fluor, "v2_juke": _t_juke})
P.LIB["v2_standby"] = _t_standby
P.EMIT.update({"v2_screen": 1.3, "v2_standby": 1.3, "v2_news": 1.3, "v2_vend": 1.2, "v2_fluor": 2.0, "v2_juke": 0.9})


# ------------------------------------------------------------------ work places
def office_chair(x, y, yaw=0.0, mat="fabric_grey"):
    """Star base on castors. The back is tipped to one side, one arm pad sits lower."""
    f = F((x, y, 0), yaw, "ochair")
    steel, black, cloth = P.M("v2_metal"), sheet("black"), tint("seat", mat)
    for i in range(5):
        a = i * 2 * PI / 5 + PI / 2 + 0.05
        c, s = math.cos(a), math.sin(a)
        f.add("sp%d" % i, _tube([(c * 0.02, s * 0.02, 0.125), (c * 0.29, s * 0.29, 0.074)], 0.032, 4, 0.019, EDGE), (0, 0, 0), steel, smooth=0)
        f.add("cw%d" % i, _planar(S.box((0.046, 0.030, 0.056)), LOW), (c * 0.29, s * 0.29, 0.029), black, rot=(0, 0, a + 0.5 * i), smooth=0)
    f.add("post", _wrap(S.lathe([(0.044, 0.09), (0.042, 0.25), (0.024, 0.26), (0.030, 0.43)], 6), (0, 0, 128, 90)), (0, 0, 0), steel, smooth=0)
    f.add("plate", _block(0.28, 0.26, 0.025), (0, 0, 0.425), steel, smooth=0)
    o = f.add("seat", _pad(0.505, 0.495, 0.085, crown=0.020, dent=0.034, at=(0.05, 0.1), soft=0.028, bulge=0.006, slump=0.004, seed=8), (0, -0.01, 0.490), cloth, rot=(0.012, 0.010, 0), smooth=50)
    _darken(o, lambda a, b, c: 1 - 0.25 * max(0, (b - 0.12) / 0.13))
    back = _bend(_pad(0.475, 0.56, 0.060, crown=0.030, dent=0.045, at=(0.0, -0.45), soft=0.035, bulge=0.004, seed=9),
                 lambda a, b, c: (-a * 0.24 * max(0, b / 0.28) ** 2, -0.045 * (abs(a) / 0.237) ** 2 * (b > 0.2), 0.0))      # round shoulders
    f.add("back", back, (0, 0.262, 0.885), cloth, rot=(PI / 2 - 0.14, 0.022, 0), smooth=50)
    f.add("arm", _tube([(0, 0.10, 0.440), (0, 0.325, 0.46), (0, 0.335, 0.62), (0, 0.315, 0.84)], 0.028, 4, rows=EDGE), (0, 0, 0), steel, smooth=0)
    for sx in (-1, 1):
        low = 0.014 if sx > 0 else 0.0
        f.add("as%d" % sx, _tube([(sx * 0.14, 0.02, 0.440), (sx * 0.285, 0.02, 0.455), (sx * 0.292, 0.02, 0.655 - low)], 0.020, 4, rows=EDGE), (0, 0, 0), steel, smooth=0)
        f.add("ap%d" % sx, S.move(_board(0.25, 0.062, 0.030, 0.2, 0, 0.010), (sx * 0.290, -0.01, 0.667 - low), (0, 0, PI / 2)), (0, 0, 0), black, smooth=0)
    f.hit("c", (0.46, 0.46, 0.5), (0, 0, 0.25))


def monitor(f, x, y, z, w=0.55, h=0.33, on=True, tag="mon", face=1):
    """Flat screen on a foot, turned and tipped by hand. face = 1 looks toward local -Y, -1 toward +Y."""
    s, zc = face, z + 0.15 + h / 2
    black = sheet("black")
    roll = 0.010 if int(abs(x * 10 + y * 7)) % 2 else -0.006
    _frame(f, tag, w, h, 0.016, -0.032, -0.028, -0.023, 0.014, black, P.M("v2_screen" if on else "v2_screen_off"), (x, y, zc), (0, roll, 0 if s > 0 else PI), cover=True)
    f.add(tag + "n", _tube([(x, y + s * 0.040, z + 0.006), (x, y + s * 0.004, z + 0.158)], 0.020, 4, rows=EDGE), (0, 0, 0), black, smooth=0)
    f.add(tag + "f", _planar(S.prism([(-0.085, 0), (0.085, 0), (0.060, 0.014), (-0.060, 0.014)], 0.25), FACE), (x, y + s * 0.03, z), black, smooth=0)


def keyboard(f, x, y, z, tag="kb", face=1):
    art, black = P.M("v2_keys"), sheet("black")
    q = Quads()
    a, b = 0.21, 0.0725
    lo, hi = 0.020 + 0.006, 0.020
    top = [(-a, -b, hi), (a, -b, hi), (a, b, lo), (-a, b, lo)]
    q.rect(top, (0, 0, 128, 64), (0, 0, 1))
    for i, out in enumerate(((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0))):
        k = (i + 1) % 4
        q.rect([(*top[i][:2], 0.001), (*top[k][:2], 0.001), top[k], top[i]], (0, 1, 60, 4), out)
    f.add(tag, q.done(), (x, y, z), art, rot=(0, 0, (0 if face > 0 else PI) + 0.03), smooth=0, ao=False)
    f.add(tag + "m", _planar(S.prism([(-0.049, 0), (0.049, 0), (0.035, 0.026), (-0.010, 0.034), (-0.045, 0.022)], 0.058), FACE), (x + 0.29 * face, y, z), black, rot=(0, 0, -0.15), smooth=0, ao=False)


def desk(x, y, yaw=0.0, w=1.4, d=0.7, mat="wood_light", pc=True, screen_on=True):
    """Desk with a drawer unit; the middle drawer is left open a little."""
    f = F((x, y, 0), yaw, "desk")
    dark, px = sheet("wood_dark"), w / 2 - 0.24
    _top(f, w, d, 0.760, tint("tabletop", mat), 0.038)
    f.add("ped", _body(0.40, d - 0.12, 0.05, 0.716, 0.12), (px, 0.01, 0), dark, smooth=0)
    for i, (z0, dh) in enumerate(((0.07, 0.29), (0.37, 0.16), (0.54, 0.16))):
        pull = 0.030 if i == 1 else 0.0
        t = 0.022 + pull
        f.add("dr%d" % i, _front(0.372, dh - 0.012, t, DRAWER_ZONE), (px, -d / 2 + 0.071 - t / 2, z0 + dh / 2), tint("front", "wood_dark"), smooth=0)
        _steel_bar(f, "dh%d" % i, (px, -d / 2 + 0.073 - t, z0 + dh / 2), 0.13, out=0.032)
    for sy in (-1, 1):
        f.add("lg%d" % sy, _leg((-w / 2 + 0.055, sy * (d / 2 - 0.055), 0), (-w / 2 + 0.08, sy * (d / 2 - 0.08), 0.722), 0.036, 0.056, 0.2 * sy), (0, 0, 0), dark, smooth=0)
    f.add("mod", S.move(_board(w - 0.52, 0.30, 0.018, 0.4), (-0.20, d / 2 - 0.09, 0.565), (PI / 2, 0, 0)), (0, 0, 0), dark, smooth=0)
    if pc:
        monitor(f, 0, 0.17, 0.757, 0.54, 0.32, screen_on)
        keyboard(f, 0, -0.13, 0.757)
    f.hit("c", (w, d, 0.76), (0, 0, 0.38))


def office_bench(x, y, yaw=0.0):
    """Benching desk for four, 3.2 x 1.5 m: two white tops with a cable slot between them, splayed steel legs, a cable tray
    and a glass screen on clamps."""
    f = F((x, y, 0), yaw, "bench")
    steel = sheet("metal_dark")
    for sy in (-1, 1):
        f.add("top%d" % sy, S.move(_board(3.2, 0.738, 0.030, 0.4 * sy, 0, 0.010), (0, -sy * 0.381, 0.745), (0, 0, 0 if sy > 0 else PI)), (0, 0, 0), sheet("plastic_white"), smooth=0)
    f.add("beam", S.move(_block(2.94, 0.16, 0.05, 0.2), (0, 0, 0.675)), (0, 0, 0), steel, smooth=0)
    for sx in (-1, 1):
        f.add("leg%d" % sx, _tube([(sx * 1.5, -0.62, 0), (sx * 1.5, -0.52, 0.702), (sx * 1.5, 0.52, 0.702), (sx * 1.5, 0.62, 0)], 0.034, 4), (0, 0, 0), steel, smooth=0)
        f.add("cl%d" % sx, S.move(S.box((0.06, 0.05, 0.05)), (sx * 1.1, 0, 0.782)), (0, 0, 0), steel, smooth=0, ao=False)
    f.add("div", S.move(S.box((3.1, 0.02, 0.35)), (0, 0, 0.94)), (0, 0, 0), P.M("glass_light"), smooth=0, ao=False)
    f.hit("c", (3.2, 1.4, 0.76), (0, 0, 0.38))


def cubicle(x, y, yaw=0.0, w=1.7, d=1.6, panel="fabric_grey", screen_on=True, chair_=True):
    f = F((x, y, 0), yaw, "cube")
    skin, h = tint("cub", panel), 1.35
    for n, ln, loc, rot in (("pb", w + 0.06, (0, d / 2, 0), 0.0), ("pl", d - 0.03, (-w / 2, -0.015, 0), PI / 2), ("pr", d - 0.03, (w / 2, -0.015, 0), -PI / 2)):
        q = Quads()
        a, t = ln / 2, 0.03
        for s in (-1, 1):                # notes only on the side of the desk, which is -Y of every panel
            q.rect([(s * a, s * t, 0), (-s * a, s * t, 0), (-s * a, s * t, h), (s * a, s * t, h)], (0, 0 if s < 0 else 46, 128, 128), (0, s, 0))
            q.rect([(s * a, -s * t, 0), (s * a, s * t, 0), (s * a, s * t, h), (s * a, -s * t, h)], (0, 4, 2, 126), (s, 0, 0))
        q.rect([(-a, -t, h), (a, -t, h), (a, t, h), (-a, t, h)], (2, 0, 126, 2), (0, 0, 1))
        f.add(n, q.done(), loc, skin, rot=(0, 0, rot), smooth=0, collide=True)
    dp = f.w((0, d / 2 - 0.45, 0))
    desk(dp[0], dp[1], yaw, w=w - 0.2, d=0.7, screen_on=screen_on)
    if chair_:
        cp = f.w((0, -0.1, 0))
        office_chair(cp[0], cp[1], yaw + 190)


# ------------------------------------------------------------------ machines
def copier(x, y, yaw=0.0):
    """Copier: drawers and slot drawn on the front, lid not quite shut on the last original."""
    f = F((x, y, 0), yaw, "copier")
    white, grey = sheet("plastic_white"), sheet("metal_dark")
    bm = _body(0.66, 0.62, 0.055, 0.925, 0.14)
    front, rest = S.split_faces(bm, lambda q: q.normal.y > -0.9)
    f.add("fr", _picture_uv(front), (0, 0, 0), P.M("v2_copier"), smooth=0)
    f.add("b", rest, (0, 0, 0), white, smooth=0)
    f.add("ft", _block(0.58, 0.54, 0.056), (0, 0, 0), P.M("black"), smooth=0)
    lid = S.prism([(-0.30, 0.0), (0.30, 0.0), (0.30, 0.085), (0.14, 0.105), (-0.30, 0.065)], 0.68)
    up, side = S.split_faces(lid, lambda q: q.normal.z < 0.5)
    f.add("lid", _picture_uv(up, (0, 0, 88, 128), (0, 1)), (0, 0.02, 0.928), P.M("v2_lid"), rot=(-0.012, 0, 0), smooth=0)
    f.add("lids", _planar(side, EDGE), (0, 0.02, 0.928), grey, rot=(-0.012, 0, 0), smooth=0)
    f.add("pp", S.move(_board(0.30, 0.21, 0.014, 0.3), (-0.10, -0.245, 0.930), (0, 0, 0.12)), (0, 0, 0), sheet("paper"), smooth=0)
    pn = S.prism([(-0.40, 0.88), (-0.29, 0.90), (-0.29, 0.975), (-0.40, 0.935)], 0.30)
    up, side = S.split_faces(pn, lambda q: q.normal.z < 0.5)
    f.add("pn", _picture_uv(up, (88, 0, 128, 128), (0, 1)), (0.16, 0, 0), P.M("v2_lid"), smooth=0)
    f.add("pns", _planar(side, EDGE), (0.16, 0, 0), grey, smooth=0)
    f.add("tr", _board(0.26, 0.36, 0.014, 0.1), (0.46, 0, 0.62), white, rot=(0, -0.22, 0), smooth=0)
    f.hit("c", (0.7, 0.66, 1.05), (0, 0, 0.525))


def vending(x, y, yaw=0.0, mat="plastic_blue"):
    """Lit drinks machine. Window, control strip and flap are cut into the front."""
    f = F((x, y, 0), yaw, "vend")
    b, gl, pn, fl = OLD._inset(S.box((0.90, 0.78, 1.80)), (-0.40, 0.16, -0.27, 0.81, 0.07), (0.20, 0.41, 0.02, 0.69, 0.010), (-0.40, 0.16, -0.66, -0.40, 0.05))
    b = S.join(b)
    f.add("b", _planar(b, FACE, 1.0), (0, 0.01, 0.93), sheet(mat), smooth=0)
    f.add("gl", _picture_uv(gl), (0, 0.01, 0.93), P.M("v2_vend"), smooth=0, ao=False)
    f.add("pn", _picture_uv(pn, (0, 0, 64, 128)), (0, 0.01, 0.93), P.M("v2_vendface"), smooth=0, ao=False)
    f.add("fl", _picture_uv(fl, (64, 0, 128, 128)), (0, 0.01, 0.93), P.M("v2_vendface"), rot=(0, 0, 0), smooth=0, ao=False)
    f.add("ft", _block(0.80, 0.68, 0.035), (0, 0.02, 0), P.M("black"), smooth=0)
    f.add("cap", S.move(_board(0.91, 0.06, 0.05, 0.2), (0, -0.375, 1.800)), (0, 0, 0), sheet("metal_dark"), smooth=0, ao=False)
    f.hit("c", (0.9, 0.8, 1.85), (0, 0, 0.925))


def register(x, y, z, yaw=0.0):
    f = F((x, y, z), yaw, "reg")
    f.add("dr", _front(0.38, 0.10, 0.38, DRAWER_ZONE), (0, 0, 0.05), tint("front", "metal_dark"), smooth=0, ao=False)
    bm = S.prism([(-0.17, 0.10), (0.17, 0.10), (0.17, 0.25), (0.06, 0.26), (-0.17, 0.145)], 0.35)
    keys, rest = S.split_faces(bm, lambda q: not (q.normal.y < -0.2 and q.normal.z > 0.5))
    f.add("k", _picture_uv(keys, (0, 64, 128, 128), (0, 1)), (0, 0, 0), P.M("v2_keys"), smooth=0, ao=False)
    f.add("b", _planar(rest, FACE), (0, 0, 0), sheet("black"), smooth=0, ao=False)
    _frame(f, "sc", 0.22, 0.10, 0.014, -0.020, -0.016, -0.012, 0.020, sheet("black"), P.M("neon_green"), (0, 0.09, 0.315), (-0.15, 0, 0.05), cover=True)
    f.add("nk", _block(0.05, 0.03, 0.03), (0, 0.09, 0.245), sheet("black"), smooth=0, ao=False)


def ceil_light(x, y, z, w=1.2, d=0.3, mat="fluor", lit=True, color=(1.0, 0.95, 0.85), energy=0.9, rng=7.0):
    """Ceiling lamp, same outer box as before: steel tray with a drawn cover. mat "lamp_glow": warm shade. energy 0: glows, no light."""
    f = F((x, y, z), 0, "Lamp")
    q, a, b = Quads(), w / 2, d / 2
    lo = [(-a + 0.012, -b + 0.012, -0.060), (a - 0.012, -b + 0.012, -0.060), (a - 0.012, b - 0.012, -0.060), (-a + 0.012, b - 0.012, -0.060)]
    up = [(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0)]
    cover = Quads()
    zone = (0, 0, 128, 128)
    cover.add(lo, [_px(0.5, 127.5), _px(127.5, 127.5), _px(127.5, 0.5), _px(0.5, 0.5)] if w >= d else [_px(0.5, 0.5), _px(0.5, 127.5), _px(127.5, 127.5), _px(127.5, 0.5)], (0, 0, -1))
    for i, out in enumerate(((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0))):
        k = (i + 1) % 4
        (cover if i % 2 == (w < d) else q).rect([lo[i], lo[k], up[k], up[i]], (20, 32, 108, 44) if i % 2 == (w < d) else (0, 65, 120, 79), out)     # the cover wraps round the long sides
    name = {"fluor": "v2_fluor", "lamp_glow": "v2_shade"}.get(mat, mat)
    f.add("c", cover.done(), (0, 0, 0), P.M(name if lit else "glass_light"), smooth=0, ao=False)
    f.add("t", q.done(), (0, 0, 0), sheet("plastic_white"), smooth=0, ao=False)
    if lit and energy:
        light((x, y, z - 0.3), color, energy, rng)


def tv(x, y, z, yaw=0.0, w=1.2, h=0.7, on=True, show="v2_news", stand=0.0):
    """Wall-mounted flat TV; (x, y, z) is the centre of the panel. show: the late news, or "v2_standby" for an office.
    stand: distance from the panel down to the furniture it stands on (0 = hangs on the wall)."""
    f = F((x, y, z), yaw, "tv")
    _frame(f, "s", w, h, 0.040, -0.070, -0.062, -0.055, 0.010, sheet("black"), P.M(show if on else "v2_screen_off"), cover=True)
    if stand:
        f.add("n", _body(0.09, 0.05, -h / 2 - stand, -h / 2 + 0.10, 0.3), (0, 0.016, 0), sheet("black"), smooth=0, ao=False)
        f.add("f", _block(0.46, 0.24, 0.022, 0.3, 0.01), (0, 0, -h / 2 - stand), sheet("black"), smooth=0, ao=False)


# ------------------------------------------------------------------ diner
def diner_stool(x, y):
    f = F((x, y, 0), 0, "dstool")
    chrome = sheet("chrome")
    f.add("foot", _wrap(S.lathe([(0.21, 0), (0.21, 0.014), (0.055, 0.058), (0.036, 0.11), (0.036, 0.62), (0.10, 0.655)], 9), (0, 2, 128, 62)), (0, 0, 0), chrome, smooth=35)
    f.add("band", _wrap(S.lathe([(0.205, 0.652), (0.208, 0.708)], 11), (0, 64, 128, 80)), (0, 0, 0), chrome, smooth=0)
    seat = S.lathe([(0.205, 0.706), (0.214, 0.732), (0.196, 0.768), (0.090, 0.782)], 11)
    f.add("seat", _picture_uv(seat, (0, 0, 128, 96), (0, 1)), (0, 0, 0), tint("seat", "vinyl_red"), rot=(0.008, 0.010, 0), smooth=40)
    pts = [(math.cos(a) * 0.155, math.sin(a) * 0.155, 0.27) for a in (2 * PI * i / 8 for i in range(9))]
    f.add("ring", _tube(pts, 0.013, 4, rows=EDGE), (0, 0, 0), chrome, smooth=0)
    f.add("sp", _tube([(-0.155, 0, 0.27), (0.155, 0, 0.27)], 0.011, 4, rows=EDGE), (0, 0, 0), chrome, smooth=0)
    f.hit("c", (0.36, 0.36, 0.76), (0, 0, 0.38))


def jukebox(x, y, yaw):
    """Arched cabinet, two neon tubes around a lit front."""
    f = F((x, y, 0), yaw, "juke")

    def arch(hw, z0, yy, n=8):
        return [(-hw, yy, z0)] + [(-hw * math.cos(PI * i / n), yy, 1.06 + hw * math.sin(PI * i / n)) for i in range(n + 1)] + [(hw, yy, z0)]

    bm = S.loft([arch(0.45, 0.05, 0.27), arch(0.45, 0.05, -0.215), arch(0.425, 0.06, -0.26)])
    front, rest = S.split_faces(bm, lambda q: q.normal.y > -0.95)
    f.add("fr", _picture_uv(front), (0, 0, 0), P.M("v2_juke"), smooth=0, ao=False)
    f.add("body", _planar(rest, FACE), (0, 0, 0), sheet("wood_red"), smooth=35)
    f.add("kick", _block(0.80, 0.46, 0.055), (0, 0.01, 0), P.M("black"), smooth=0)
    for i, (r, m) in enumerate(((0.395, "neon_pink"), (0.335, "neon_blue"))):
        path = [(-r, -0.272, 0.40)] + [(-r * math.cos(PI * k / 7), -0.272, 1.06 + r * math.sin(PI * k / 7)) for k in range(8)] + [(r, -0.272, 0.40)]
        f.add("nt%d" % i, S.tube(path, 0.026, 4), (0, 0, 0), P.M(m), smooth=0, ao=False)
    pan = S.prism([(-0.26, 0.60), (-0.37, 0.62), (-0.36, 0.655), (-0.26, 0.72)], 0.58)
    keys, side = S.split_faces(pan, lambda q: q.normal.z < 0.5)
    f.add("kb", _picture_uv(keys, (0, 84, 128, 104), (0, 1)), (0, 0, 0), P.M("v2_keys"), smooth=0, ao=False)
    f.add("pan", _planar(side, EDGE), (0, 0, 0), sheet("chrome"), smooth=0)
    for sx in (-1, 1):
        f.add("tr%d" % sx, S.move(_board(0.34, 0.05, 0.035, 0.2), (sx * 0.395, -0.262, 0.235), UP), (0, 0, 0), sheet("chrome"), smooth=0)
    f.hit("c", (0.9, 0.56, 1.5), (0, 0, 0.75))
    light(f.w((0, -0.8, 1.0)), (0.5, 0.6, 1.0), 0.8, 4.5)


# ------------------------------------------------------------------ signs and clocks
def _t_menu():
    """Black board, white plastic letters, two prices missing. Rows 0-31 are used (4 m x 0.8 m: 3 cm per pixel)."""
    img = _plain((0.05, 0.05, 0.055), 1220, 0.10)
    pale, warm = (0.80, 0.77, 0.68), (0.80, 0.52, 0.18)
    _write(img, "MENU", 52, 2, 1, warm)
    for i, (a, b) in enumerate((("BURGER 7", "COFFEE 2"), ("FRIES 3", "SHAKE"), ("HOT DOG", "PIE 4"))):
        _write(img, a, 8, 9 + i * 7, 1, pale)
        _write(img, b, 74, 9 + i * 7, 1, pale)
    return img


def _t_clock():
    """Clock face, ten to two; yellowed, a stain at the lower edge."""
    r = np.random.default_rng(1221)
    xx, yy = C.grid()
    img = _plain((0.70, 0.67, 0.57), 1221, 0.06)
    u, v = xx - 63.5, yy - 63.5
    d, a = np.hypot(u, v), np.arctan2(u, -v)
    img[(d > 44) & (d < 55) & (np.abs((a + PI / 12) % (PI / 6) - PI / 12) * d < 3)] = (0.10, 0.09, 0.09)
    for ang, ln, wd in ((-PI / 3, 42, 2.4), (PI / 3 * 0.98, 28, 3.4)):
        along, side = u * math.sin(ang) - v * math.cos(ang), u * math.cos(ang) + v * math.sin(ang)
        img[(along > -7) & (along < ln) & (np.abs(side) < wd)] = (0.07, 0.065, 0.065)
    img = _mix(img, (0.40, 0.30, 0.18), np.clip((yy - 96) / 30 + 0.4 * _noise(r, 16, 8), 0, 1) * 0.5 * (yy > 84))
    img[d > 61] = (0.30, 0.05, 0.06)
    return img


def _t_ecg():
    """Bedside monitor: a flat green pulse line with two beats, numbers at the right."""
    xx, yy = C.grid()
    img = np.ones((N, N, 3)) * C.col((0.02, 0.05, 0.05))
    img[(xx < 84) & ((yy % 24 < 1) | (xx % 21 < 1))] = (0.04, 0.10, 0.09)
    for y0, amp, c in ((34, 22, (0.30, 0.90, 0.45)), (80, 9, (0.85, 0.75, 0.25)), (106, 6, (0.35, 0.70, 0.90))):
        t = (xx[0] % 42) / 42
        line = y0 - amp * (np.exp(-((t - 0.45) / 0.035) ** 2) - 0.35 * np.exp(-((t - 0.54) / 0.03) ** 2) + 0.18 * np.exp(-((t - 0.78) / 0.07) ** 2))
        for x in range(84):
            a, b = sorted((line[x], line[min(x + 1, 127)]))
            img[int(a) - 1:int(b) + 2, x] = c
    _write(img, "58", 92, 20, 3, (0.30, 0.90, 0.45))
    _write(img, "91", 92, 68, 3, (0.35, 0.70, 0.90))
    img[100:104, 92:118] = img[110:114, 92:108] = (0.45, 0.45, 0.40)
    return img


P.LIB.update({"v2_menu": _t_menu, "v2_clock": _t_clock, "v2_ecg": _t_ecg})
P.EMIT["v2_ecg"] = 1.3


def menu_board(x, y, z, yaw=0.0, w=4.0, h=0.8):
    """Letter board above the pass of a diner. (x, y) on the wall."""
    _frame(F((x, y, z), yaw, "Menu"), "m", w, h, 0.05, -0.055, -0.045, -0.038, 0.0, sheet("chrome"), P.M("v2_menu"), zone=(0, 0, 128, 32))


def wall_clock(x, y, z, yaw=0.0, r=0.28):
    f = F((x, y, z), yaw, "clock")
    bm = S.lathe([(r, 0), (r, 0.040), (r - 0.018, 0.052)], 12)
    bm.transform(Matrix.Rotation(PI / 2, 4, "X"))
    bm.normal_update()
    face, rest = S.split_faces(bm, lambda q: q.normal.y > -0.95)
    f.add("f", _picture_uv(face), (0, 0, 0), P.M("v2_clock"), smooth=0, ao=False)
    f.add("r", _planar(rest, EDGE), (0, 0, 0), sheet("vinyl_red"), smooth=0, ao=False)


STROKES = {"O": [[(0, 0), (0, 1), (1, 1), (1, 0), (0, 0)]], "P": [[(0, 0), (0, 1), (1, 1), (1, 0.45), (0, 0.45)]],
           "E": [[(1, 0), (0, 0), (0, 1), (1, 1)], [(0, 0.5), (0.8, 0.5)]], "N": [[(0, 0), (0, 1), (1, 0), (1, 1)]]}


def neon_sign(x, y, z, yaw=0.0, text="OPEN", w=0.9, h=0.28, mat="neon_red"):
    """Bent glass tubes on a black rail. Letters of STROKES only. (x, y, z) is the middle."""
    f = F((x, y, z), yaw, "Neon")
    cell = w / len(text)
    for i, ch in enumerate(text):
        for j, s in enumerate(STROKES[ch]):
            f.add("l%d%d" % (i, j), S.tube([(-w / 2 + cell * (i + 0.15 + 0.70 * a), -0.025, -h / 2 + 0.02 + (h - 0.04) * b) for a, b in s], 0.014, 4), (0, 0, 0), P.M(mat), smooth=0, ao=False)
    for k, zz in enumerate((-h / 2 - 0.012, h / 2 + 0.012)):
        f.add("r%d" % k, S.box((w, 0.022, 0.018)), (0, 0, zz), sheet("black"), smooth=0, ao=False)
    for k, sx in enumerate((-1, 1)):
        f.add("s%d" % k, S.box((0.018, 0.018, h + 0.03)), (sx * (w / 2 - 0.009), 0, 0), sheet("black"), smooth=0, ao=False)


def neon_strip(x, y, z, yaw=0.0, w=4.0, mat="neon_blue"):
    """Long straight tube on brackets. (x, y) on the wall, front = -Y."""
    f = F((x, y, z), yaw, "Neon")
    f.add("t", S.tube([(-w / 2 + 0.05, -0.045, 0), (w / 2 - 0.05, -0.045, 0)], 0.020, 6), (0, 0, 0), P.M(mat), smooth=0, ao=False)
    n = max(2, int(w / 2.2))
    for i in range(n + 1):
        f.add("b%d" % i, S.box((0.06, 0.070, 0.050)), (-w / 2 + 0.03 + (w - 0.06) * i / n, -0.034, 0), sheet("black"), smooth=0, ao=False)


# ------------------------------------------------------------------ hospital
def iv_stand(x, y, yaw=0.0):
    """Drip stand on five castors, bag nearly empty, hose down to the bed."""
    f = F((x, y, 0), yaw, "iv")
    steel = sheet("metal")
    for i in range(5):
        a = 2 * PI * i / 5
        c, s = math.cos(a), math.sin(a)
        f.add("f%d" % i, _tube([(0, 0, 0.085), (c * 0.24, s * 0.24, 0.055)], 0.014, 4, 0.010), (0, 0, 0), steel, smooth=0)
        f.add("w%d" % i, S.box((0.028, 0.028, 0.046)), (c * 0.235, s * 0.235, 0.024), P.M("black"), smooth=0)
    f.add("p", _tube([(0, 0, 0.06), (0, 0, 1.90)], 0.013, 5), (0, 0, 0), steel, smooth=0)
    f.add("h", _tube([(-0.11, 0, 1.915), (-0.09, 0, 1.885), (0.09, 0, 1.885), (0.11, 0, 1.915)], 0.007, 4), (0, 0, 0), steel, smooth=0)
    f.add("b", _planar(S.loft([S.ring(0, 0, zz, a, b, 8, 3.0) for zz, a, b in ((1.62, 0.018, 0.012), (1.66, 0.052, 0.024), (1.83, 0.055, 0.020), (1.87, 0.020, 0.006))]), FACE), (-0.09, 0, 0), sheet("plastic_white"), smooth=40, ao=False)
    f.add("t", _tube([(-0.09, 0, 1.62), (-0.10, -0.02, 1.30), (-0.03, -0.06, 0.95), (0.16, -0.08, 0.80)], 0.006, 3), (0, 0, 0), sheet("plastic_white"), smooth=0, ao=False)


def patient_monitor(x, y, yaw=0.0):
    """Heart monitor on a trolley stand, screen on, front = -Y."""
    f = F((x, y, 0), yaw, "mon")
    steel = sheet("metal")
    for i in range(4):
        a = PI / 4 + i * PI / 2
        c, s = math.cos(a), math.sin(a)
        f.add("f%d" % i, _tube([(0, 0, 0.09), (c * 0.24, s * 0.24, 0.055)], 0.016, 4, 0.011), (0, 0, 0), steel, smooth=0)
        f.add("w%d" % i, S.box((0.03, 0.03, 0.046)), (c * 0.235, s * 0.235, 0.024), P.M("black"), smooth=0)
    f.add("p", _tube([(0, 0, 0.06), (0, 0, 1.13)], 0.020, 5), (0, 0, 0), steel, smooth=0)
    f.add("b", _planar(S.box((0.44, 0.13, 0.30), 0.0, (0.94, 0.94)), FACE), (0, 0.035, 1.30), sheet("plastic_white"), smooth=0, ao=False)
    _frame(f, "s", 0.48, 0.35, 0.028, -0.052, -0.044, -0.038, -0.028, sheet("plastic_white"), P.M("v2_ecg"), (0, 0, 1.30), cover=True)
    f.add("c", _tube([(0.16, 0.09, 1.20), (0.20, 0.10, 0.90), (0.10, 0.06, 0.60), (0.03, 0.03, 0.45)], 0.008, 4), (0, 0, 0), sheet("black"), smooth=0, ao=False)


def tray(x, y, z, yaw=0.0, w=0.35, d=0.25):
    """Steel instrument tray with a raised rim, empty."""
    f = F((x, y, z), yaw, "Tray")
    rings = [S.ring(0, 0, zz, a, b, 12, 5.0) for zz, a, b in ((0, w / 2 - 0.02, d / 2 - 0.02), (0.030, w / 2, d / 2), (0.030, w / 2 - 0.010, d / 2 - 0.010), (0.006, w / 2 - 0.028, d / 2 - 0.028))]
    f.add("t", _planar(S.loft(rings), FACE), (0, 0, 0), sheet("chrome"), smooth=0, ao=False)
