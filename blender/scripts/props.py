"""
Prop + level helpers on top of common.py. Every location script is a short composition of these.

A location builder does:
    P.reset(); P.env(...); P.room(...) / P.ground(...); P.table(...); P.interact(...); P.spawn(...)
and the runner (build_location.py) calls P.finish(name, title) which exports the GLB, a JSON config
(data/locations/<name>.json: prompts, lights, spawn yaw, environment) and a scene file.

Coordinates: Blender, metres, Z up. Wall sides: n = +Y, s = -Y, e = +X, w = -X.
Godot yaw (used for spawn): 0 looks toward +Y in Blender; positive turns left (toward -X).
"""
import json
import math
import os
import random

import numpy as np
import common as C
from mathutils import Euler, Quaternion, Vector

CFG = {}
_n = [0]


def reset():
    CFG.clear()
    CFG.update({"title": "", "mode": "walk", "prompts": {}, "lights": {}, "spawn_yaw": 0.0,
                "bg": [0.03, 0.03, 0.05], "ambient": [0.30, 0.30, 0.36], "fog": None, "rain": False})
    _n[0] = 0


def uid(kind):
    _n[0] += 1
    return "%s%d" % (kind, _n[0])


# ------------------------------------------------------------------ texture library
def _brick(base, seed):
    r = np.random.default_rng(seed)
    xx, yy = C.grid()
    row = (yy // 16).astype(int)
    off = (row % 2) * 16
    bx = ((xx + off) // 32).astype(int)
    tone = 1 + (r.random((9, 9)) - 0.5) * 0.25
    img = C.col(base)[None, None, :] * tone[row % 8, bx % 8][:, :, None]
    mortar = ((yy % 16) < 2) | (((xx + off) % 32) < 2)
    img = np.where(mortar[:, :, None], C.col((0.55, 0.52, 0.48))[None, None, :], img)
    return img + r.normal(0, 0.01, (C.SIZE, C.SIZE, 1))


def _tiles(c1, c2, seed, cell=32):
    r = np.random.default_rng(seed)
    xx, yy = C.grid()
    tx, ty = (xx // cell).astype(int), (yy // cell).astype(int)
    tone = 1 + (r.random((C.SIZE // cell + 1, C.SIZE // cell + 1)) - 0.5) * 0.06
    img = np.where(((tx + ty) % 2 == 0)[:, :, None], C.col(c1), C.col(c2)) * tone[ty, tx][:, :, None]
    grout = ((xx % cell) == 0) | ((yy % cell) == 0)
    return np.where(grout[:, :, None], img * 0.7, img)


def _stripes(c1, c2):
    xx, _ = C.grid()
    return np.where(((xx // 8) % 2 == 0)[:, :, None], C.col(c1), C.col(c2)) + np.zeros((C.SIZE, C.SIZE, 3))


def _planks(base, seed, ph=16):
    r = np.random.default_rng(seed)
    img = np.zeros((C.SIZE, C.SIZE, 3))
    for i in range(C.SIZE // ph):
        sl = slice(i * ph, (i + 1) * ph)
        img[sl] = C.col(base) * (1.0 + r.normal(0, 0.06))
        img[i * ph:i * ph + 1] *= 0.55
        x = int(r.integers(10, C.SIZE - 10))
        img[sl, x:x + 1] *= 0.6
    return img + r.normal(0, 0.008, (C.SIZE, C.SIZE, 1))


def _grass(base, seed):
    r = np.random.default_rng(seed)
    img = C.tex_flat(base, seed, 0.03)
    dark = (r.random((C.SIZE, C.SIZE)) > 0.88)[:, :, None]
    return np.where(dark, img * 0.75, img)


def _paving(base, seed):
    img = C.tex_flat(base, seed, 0.02)
    xx, yy = C.grid()
    line = ((xx % 64) < 2) | ((yy % 64) < 2)
    return np.where(line[:, :, None], img * 0.7, img)


LIB = {
    # walls
    "wall_cream": lambda: C.tex_paint((0.86, 0.78, 0.66), 101),
    "wall_pink": lambda: C.tex_paint((0.88, 0.74, 0.70), 102),
    "wall_green": lambda: C.tex_paint((0.52, 0.64, 0.56), 103),
    "wall_grey": lambda: C.tex_paint((0.56, 0.57, 0.60), 104),
    "wall_dirty": lambda: C.tex_paint((0.44, 0.41, 0.37), 105, 0.10),
    "wall_dark": lambda: C.tex_paint((0.17, 0.16, 0.19), 106, 0.03),
    "wall_hospital": lambda: C.tex_paint((0.78, 0.86, 0.82), 107, 0.03),
    "wall_brick": lambda: _brick((0.55, 0.30, 0.24), 108),
    "wall_brick_dark": lambda: _brick((0.30, 0.20, 0.19), 109),
    "wall_concrete": lambda: C.tex_flat((0.48, 0.48, 0.50), 110, 0.05),
    "wall_stripes": lambda: _stripes((0.84, 0.72, 0.60), (0.78, 0.64, 0.52)),
    "wall_tile": lambda: _tiles((0.88, 0.88, 0.86), (0.82, 0.85, 0.86), 111),
    "wall_flesh": lambda: C.tex_paint((0.62, 0.22, 0.26), 112, 0.14),
    "wall_yellow": lambda: C.tex_paint((0.88, 0.78, 0.45), 113),
    # floors / ground
    "floor_wood": lambda: _planks((0.55, 0.38, 0.25), 120),
    "floor_wood_dark": lambda: _planks((0.32, 0.21, 0.15), 121),
    "floor_checker": lambda: _tiles((0.86, 0.86, 0.82), (0.15, 0.15, 0.17), 122),
    "floor_tile": lambda: _tiles((0.70, 0.72, 0.70), (0.64, 0.66, 0.66), 123),
    "floor_concrete": lambda: C.tex_flat((0.42, 0.42, 0.43), 124, 0.05),
    "floor_carpet_grey": lambda: C.tex_fabric((0.34, 0.35, 0.38), 125, 0.04),
    "floor_carpet_red": lambda: C.tex_fabric((0.45, 0.14, 0.16), 126, 0.04),
    "floor_lino": lambda: _tiles((0.72, 0.74, 0.68), (0.68, 0.70, 0.64), 127),
    "asphalt": lambda: C.tex_flat((0.13, 0.13, 0.15), 128, 0.03),
    "sidewalk": lambda: _paving((0.52, 0.51, 0.48), 129),
    "grass": lambda: _grass((0.30, 0.52, 0.24), 130),
    "snow": lambda: C.tex_flat((0.86, 0.90, 0.96), 131, 0.02),
    "dirt": lambda: C.tex_flat((0.27, 0.20, 0.14), 132, 0.04),
    "gravel": lambda: C.tex_flat((0.38, 0.37, 0.35), 133, 0.07),
    "ceiling_white": lambda: C.tex_paint((0.88, 0.88, 0.84), 134, 0.03),
    "ceiling_dark": lambda: C.tex_paint((0.16, 0.16, 0.18), 135, 0.02),
    # materials
    "wood_dark": lambda: _planks((0.34, 0.22, 0.15), 140, 32),
    "wood_light": lambda: _planks((0.74, 0.58, 0.40), 141, 32),
    "wood_red": lambda: _planks((0.50, 0.24, 0.18), 142, 32),
    "metal": lambda: C.tex_flat((0.68, 0.70, 0.73), 143, 0.03),
    "metal_dark": lambda: C.tex_flat((0.22, 0.23, 0.26), 144, 0.03),
    "metal_rust": lambda: C.tex_flat((0.45, 0.28, 0.20), 145, 0.06),
    "fabric_blue": lambda: C.tex_fabric((0.28, 0.38, 0.55), 146, 0.03),
    "fabric_red": lambda: C.tex_fabric((0.58, 0.22, 0.26), 147, 0.03),
    "fabric_green": lambda: C.tex_fabric((0.28, 0.50, 0.40), 148, 0.03),
    "fabric_grey": lambda: C.tex_fabric((0.46, 0.47, 0.50), 149, 0.03),
    "fabric_beige": lambda: C.tex_fabric((0.78, 0.70, 0.56), 150, 0.03),
    "fabric_purple": lambda: C.tex_fabric((0.50, 0.32, 0.58), 151, 0.03),
    "leather_black": lambda: C.tex_flat((0.09, 0.09, 0.10), 152, 0.01),
    "leather_brown": lambda: C.tex_flat((0.34, 0.20, 0.12), 153, 0.02),
    "plastic_white": lambda: C.tex_flat((0.88, 0.88, 0.86), 154, 0.01),
    "plastic_red": lambda: C.tex_flat((0.75, 0.15, 0.14), 155, 0.02),
    "plastic_blue": lambda: C.tex_flat((0.18, 0.35, 0.72), 156, 0.02),
    "plastic_green": lambda: C.tex_flat((0.20, 0.55, 0.30), 157, 0.02),
    "black": lambda: C.tex_flat((0.06, 0.06, 0.07), 158, 0.008),
    "white": lambda: C.tex_flat((0.92, 0.92, 0.90), 159, 0.01),
    "glass_dark": lambda: C.tex_flat((0.10, 0.14, 0.20), 160, 0.01),
    "glass_light": lambda: C.tex_flat((0.55, 0.68, 0.74), 161, 0.02),
    "paper": lambda: C.tex_flat((0.90, 0.88, 0.80), 162, 0.02),
    "mirror": lambda: C.tex_mirror(),
    "blood": lambda: C.tex_flat((0.33, 0.03, 0.05), 163, 0.03),
    "flesh": lambda: C.tex_paint((0.78, 0.42, 0.44), 164, 0.12),
    "skin": lambda: C.tex_flat((0.88, 0.70, 0.58), 165, 0.02),
    "hair": lambda: C.tex_flat((0.10, 0.08, 0.07), 166, 0.01),
    "cloth_white": lambda: C.tex_fabric((0.85, 0.85, 0.85), 167, 0.02),
    "cloth_dark": lambda: C.tex_fabric((0.14, 0.14, 0.18), 168, 0.02),
    "cloth_red": lambda: C.tex_fabric((0.65, 0.15, 0.18), 169, 0.02),
    "cloth_blue": lambda: C.tex_fabric((0.22, 0.32, 0.55), 170, 0.02),
    "cloth_orange": lambda: C.tex_fabric((0.85, 0.45, 0.10), 171, 0.02),
    "bark": lambda: C.tex_flat((0.25, 0.17, 0.12), 172, 0.04),
    "leaf_pine": lambda: C.tex_flat((0.10, 0.28, 0.20), 173, 0.04),
    "leaf_snow": lambda: C.tex_flat((0.62, 0.72, 0.74), 174, 0.05),
    "leaf_green": lambda: C.tex_flat((0.26, 0.52, 0.24), 175, 0.04),
    "flower_a": lambda: C.tex_flat((0.95, 0.85, 0.30), 176, 0.02),
    "flower_b": lambda: C.tex_flat((0.90, 0.40, 0.55), 177, 0.02),
    "car_red": lambda: C.tex_flat((0.55, 0.10, 0.12), 178, 0.02),
    "car_blue": lambda: C.tex_flat((0.14, 0.22, 0.42), 179, 0.02),
    "car_white": lambda: C.tex_flat((0.78, 0.78, 0.80), 180, 0.02),
    "rubber": lambda: C.tex_flat((0.05, 0.05, 0.06), 181, 0.01),
    "poster_a": lambda: C.tex_flat((0.80, 0.62, 0.30), 182, 0.12),
    "poster_b": lambda: C.tex_flat((0.30, 0.42, 0.55), 183, 0.12),
    "poster_c": lambda: C.tex_flat((0.62, 0.30, 0.35), 184, 0.12),
    "food": lambda: C.tex_flat((0.70, 0.22, 0.10), 185, 0.06),
    # emissive
    "lamp_glow": lambda: C.tex_flat((1.0, 0.86, 0.58), 190, 0.01),
    "window_warm": lambda: C.tex_flat((1.0, 0.78, 0.42), 191, 0.03),
    "sky_glow": lambda: C.tex_flat((0.75, 0.88, 1.0), 192, 0.02),
    "screen_glow": lambda: C.tex_flat((0.55, 0.82, 1.0), 193, 0.03),
    "fire_glow": lambda: C.tex_flat((1.0, 0.50, 0.15), 194, 0.04),
    "neon_red": lambda: C.tex_flat((1.0, 0.20, 0.25), 195, 0.01),
    "neon_blue": lambda: C.tex_flat((0.30, 0.50, 1.0), 196, 0.01),
    "neon_green": lambda: C.tex_flat((0.30, 1.0, 0.50), 197, 0.01),
    "fluor": lambda: C.tex_flat((0.95, 0.98, 1.0), 198, 0.01),
}
EMIT = {"lamp_glow": 2.0, "window_warm": 1.8, "sky_glow": 1.6, "screen_glow": 1.6, "fire_glow": 2.0,
        "neon_red": 2.0, "neon_blue": 2.0, "neon_green": 2.0, "fluor": 2.0}


def M(name):
    if name not in C.ctx.materials:
        C.make_textures({name: LIB[name]()}, emissive={name: EMIT[name]} if name in EMIT else None)
    return name


class F:
    """A local frame: build a prop in local coordinates, it lands rotated/moved in the world."""

    def __init__(self, loc=(0, 0, 0), yaw=0.0, tag="p"):
        self.o = Vector(loc)
        self.q = Quaternion((0, 0, 1), math.radians(yaw))
        self.tag = uid(tag)

    def w(self, p):
        return tuple(self.o + self.q @ Vector(p))

    def r(self, rot):
        return (self.q @ Euler(rot).to_quaternion()).to_euler()

    def box(self, n, size, p, mat, rot=(0, 0, 0), **kw):
        if "bevel" not in kw and min(size) >= 0.05:
            kw["bevel"] = min(0.045, 0.28 * min(size))
            kw["bsegs"] = 2 if min(size) >= 0.15 else 1
        return C.add_box("%s_%s" % (self.tag, n), size, self.w(p), M(mat), rot=self.r(rot), **kw)

    def cyl(self, n, r1, r2, d, p, mat, seg=8, rot=(0, 0, 0), collide=False):
        return C.add_cyl("%s_%s" % (self.tag, n), r1, r2, d, self.w(p), M(mat), seg=seg, rot=self.r(rot), collide=collide)

    def ell(self, n, radii, p, mat, segs=8, rings=6, rot=(0, 0, 0)):
        return C.add_ellipsoid("%s_%s" % (self.tag, n), radii, self.w(p), M(mat), segs=segs, rings=rings, rot=self.r(rot))


# ------------------------------------------------------------------ markers / config
def env(bg=None, ambient=None, fog=None, rain=None, title=None):
    if bg is not None:
        CFG["bg"] = list(bg)
    if ambient is not None:
        CFG["ambient"] = list(ambient)
    if fog is not None:
        CFG["fog"] = {"color": list(fog[0]), "density": fog[1]}
    if rain is not None:
        CFG["rain"] = rain
    if title is not None:
        CFG["title"] = title


def light(pos, color=(1.0, 0.9, 0.75), energy=1.0, rng=6.0):
    name = uid("light_")
    C.add_marker(name, pos)
    CFG["lights"][name] = {"color": list(color), "energy": energy, "range": rng}


def interact(ident, pos, prompt):
    name = "interact_" + ident
    C.add_marker(name, pos)
    CFG["prompts"][name] = prompt


def spawn(x, y, look=None, yaw=0.0):
    C.add_marker("spawn_player", (x, y, 0.0))
    if look is not None:
        CFG["spawn_yaw"] = math.degrees(math.atan2(-(look[0] - x), look[1] - y))
    else:
        CFG["spawn_yaw"] = yaw


# ------------------------------------------------------------------ level building
def _splits(a, b, step=12.0):
    n = max(1, int(math.ceil((b - a) / step)))
    return [(a + (b - a) * i / n, a + (b - a) * (i + 1) / n) for i in range(n)]


def ground(x0, y0, x1, y1, mat, z=0.0, tile=3.0, collide=True, thick=0.2):
    """Big flat area, cut into <=12 m chunks so per-object light limits do not bite."""
    for xa, xb in _splits(x0, x1):
        for ya, yb in _splits(y0, y1):
            C.add_box(uid("Ground"), (xb - xa, yb - ya, thick), ((xa + xb) / 2, (ya + yb) / 2, z - thick / 2),
                      M(mat), tile=tile, collide=collide)


def slab(x0, y0, x1, y1, z0, z1, mat, tile=3.0, collide=True, name="Slab"):
    for xa, xb in _splits(x0, x1):
        for ya, yb in _splits(y0, y1):
            C.add_box(uid(name), (xb - xa, yb - ya, z1 - z0), ((xa + xb) / 2, (ya + yb) / 2, (z0 + z1) / 2),
                      M(mat), tile=tile, collide=collide)

def wall(axis, fixed, a, b, h, mat, ops=(), t=0.12, z0=0.0, glow="sky_glow"):
    """Straight wall along `axis` ('x' or 'y') at coordinate `fixed`, from a to b. ops: openings
    (center, width, bottom, top, kind) with kind 'door' | 'window' | 'gap'."""
    cursor = a

    def seg(s0, s1, za, zb):
        if s1 - s0 < 0.01 or zb - za < 0.01:
            return
        mid = (s0 + s1) / 2
        if axis == "x":
            C.add_box(uid("Wall"), (s1 - s0, t, zb - za), (mid, fixed, z0 + (za + zb) / 2), M(mat), tile=2.0, collide=True)
        else:
            C.add_box(uid("Wall"), (t, s1 - s0, zb - za), (fixed, mid, z0 + (za + zb) / 2), M(mat), tile=2.0, collide=True)

    for op in sorted(ops, key=lambda o: o[0]):
        c, wd, bot, top, kind = op[:5]
        l, r = c - wd / 2, c + wd / 2
        seg(cursor, l, 0, h)
        seg(l, r, 0, bot)
        seg(l, r, top, h)
        cursor = r
        pos = (c, fixed) if axis == "x" else (fixed, c)
        yaw = 0 if axis == "x" else 90
        if kind == "door":
            door(pos[0], pos[1], yaw, wd, top, z=z0)
        elif kind == "window":
            window(pos[0], pos[1], z0 + bot, yaw, wd, top - bot, glow=op[5] if len(op) > 5 else glow)
    seg(cursor, b, 0, h)


def room(x0, y0, x1, y1, h=3.0, wallm="wall_cream", floor="floor_wood", ceil="ceiling_white",
         ops=None, t=0.12, ceiling=True, floor_tile=2.0, glow="sky_glow", z0=0.0):
    ops = ops or {}
    C.add_box(uid("Floor"), (x1 - x0 + 2 * t, y1 - y0 + 2 * t, 0.1), ((x0 + x1) / 2, (y0 + y1) / 2, z0 - 0.05),
              M(floor), tile=floor_tile, collide=True)
    if ceiling:
        C.add_box(uid("Ceiling"), (x1 - x0 + 2 * t, y1 - y0 + 2 * t, 0.1), ((x0 + x1) / 2, (y0 + y1) / 2, z0 + h + 0.05),
                  M(ceil), tile=floor_tile, collide=True)
    wall("x", y1 + t / 2, x0 - t, x1 + t, h, wallm, ops.get("n", ()), t, z0, glow)
    wall("x", y0 - t / 2, x0 - t, x1 + t, h, wallm, ops.get("s", ()), t, z0, glow)
    wall("y", x1 + t / 2, y0, y1, h, wallm, ops.get("e", ()), t, z0, glow)
    wall("y", x0 - t / 2, y0, y1, h, wallm, ops.get("w", ()), t, z0, glow)


# ------------------------------------------------------------------ wall fittings
def door(x, y, yaw=0.0, w=0.9, h=2.1, mat="wood_dark", z=0.0):
    f = F((x, y, z), yaw, "door")
    f.box("jl", (0.06, 0.16, h), (-w / 2 - 0.03, 0, h / 2), "wood_light")
    f.box("jr", (0.06, 0.16, h), (w / 2 + 0.03, 0, h / 2), "wood_light")
    f.box("hd", (w + 0.12, 0.16, 0.07), (0, 0, h + 0.035), "wood_light")
    f.box("slab", (w - 0.02, 0.05, h - 0.03), (0, 0, (h - 0.03) / 2), mat)
    f.ell("knob", (0.04, 0.04, 0.04), (w / 2 - 0.1, -0.05, 1.0), "metal", segs=6, rings=4)


def window(x, y, z, yaw=0.0, w=1.6, h=1.2, glow="sky_glow"):
    f = F((x, y, z), yaw, "win")
    f.box("glass", (w, 0.03, h), (0, 0, h / 2), glow)
    for n, size, p in (("t", (w + 0.12, 0.12, 0.06), (0, 0, h)), ("b", (w + 0.18, 0.2, 0.05), (0, 0, 0)),
                       ("l", (0.06, 0.12, h), (-w / 2, 0, h / 2)), ("r", (0.06, 0.12, h), (w / 2, 0, h / 2)),
                       ("mv", (0.04, 0.1, h), (0, 0, h / 2)), ("mh", (w, 0.1, 0.04), (0, 0, h / 2))):
        f.box(n, size, p, "wood_light")


def poster(x, y, z, yaw=0.0, w=0.6, h=0.8, mat="poster_a"):
    f = F((x, y, z), yaw, "poster")
    f.box("frame", (w + 0.06, 0.03, h + 0.06), (0, 0, 0), "wood_dark")
    f.box("art", (w, 0.02, h), (0, -0.01, 0), mat)


def ceil_light(x, y, z, w=1.2, d=0.3, mat="fluor", lit=True, color=(1.0, 0.95, 0.85), energy=0.9, rng=7.0):
    C.add_box(uid("Lamp"), (w, d, 0.06), (x, y, z - 0.03), M(mat))
    if lit:
        light((x, y, z - 0.3), color, energy, rng)


def hang_lamp(x, y, z_top, drop=1.0, color=(1.0, 0.8, 0.5), energy=1.2, rng=6.0):
    f = F((x, y, 0), 0, "hang")
    f.cyl("cord", 0.01, 0.01, drop, (0, 0, z_top - drop / 2), "black", seg=4)
    f.cyl("shade", 0.25, 0.08, 0.2, (0, 0, z_top - drop - 0.05), "metal_dark", seg=8)
    f.cyl("bulb", 0.07, 0.07, 0.08, (0, 0, z_top - drop - 0.12), "lamp_glow", seg=6)
    light((x, y, z_top - drop - 0.3), color, energy, rng)


# ------------------------------------------------------------------ furniture
def table(x, y, yaw=0.0, w=1.2, d=0.7, h=0.75, mat="wood_light", leg="wood_dark", rnd=False):
    f = F((x, y, 0), yaw, "table")
    if rnd:
        f.cyl("top", w / 2, w / 2, 0.05, (0, 0, h - 0.025), mat, seg=12, collide=True)
        f.cyl("stem", 0.06, 0.08, h - 0.05, (0, 0, (h - 0.05) / 2), leg, seg=6)
        f.cyl("base", w * 0.3, w * 0.3, 0.04, (0, 0, 0.02), leg, seg=10)
    else:
        f.box("top", (w, d, 0.05), (0, 0, h - 0.025), mat, bevel=0.01, bsegs=1, collide=True)
        for sx in (-1, 1):
            for sy in (-1, 1):
                f.box("leg%d%d" % (sx, sy), (0.06, 0.06, h - 0.05), (sx * (w / 2 - 0.06), sy * (d / 2 - 0.06), (h - 0.05) / 2), leg)


def chair(x, y, yaw=0.0, mat="wood_dark", seat="fabric_red", back_h=0.5):
    f = F((x, y, 0), yaw, "chair")
    f.box("seat", (0.42, 0.42, 0.06), (0, 0, 0.45), seat, bevel=0.02, bsegs=1, collide=True)
    f.box("back", (0.42, 0.05, back_h), (0, 0.19, 0.45 + back_h / 2 + 0.02), mat, bevel=0.015, bsegs=1)
    for sx in (-1, 1):
        for sy in (-1, 1):
            f.box("leg%d%d" % (sx, sy), (0.04, 0.04, 0.43), (sx * 0.18, sy * 0.18, 0.215), mat)


def office_chair(x, y, yaw=0.0, mat="fabric_grey"):
    f = F((x, y, 0), yaw, "ochair")
    f.cyl("post", 0.03, 0.03, 0.4, (0, 0, 0.25), "metal_dark", seg=5)
    f.cyl("foot", 0.28, 0.28, 0.04, (0, 0, 0.04), "metal_dark", seg=5)
    f.box("seat", (0.48, 0.48, 0.08), (0, 0, 0.5), mat, bevel=0.03, bsegs=2, collide=True)
    f.box("back", (0.46, 0.08, 0.55), (0, 0.24, 0.82), mat, bevel=0.03, bsegs=2, rot=(0.12, 0, 0))


def stool(x, y, mat="plastic_blue", h=0.42, r=0.17):
    f = F((x, y, 0), 0, "stool")
    f.cyl("seat", r, r, 0.04, (0, 0, h), mat, seg=8, collide=True)
    for i in range(3):
        a = i * 2 * math.pi / 3
        f.box("leg%d" % i, (0.035, 0.035, h), (math.cos(a) * r * 0.7, math.sin(a) * r * 0.7, h / 2), mat)


def bed(x, y, yaw=0.0, w=1.6, l=2.0, sheet="fabric_purple", quilt="fabric_red", frame="wood_dark", made=True):
    f = F((x, y, 0), yaw, "bed")
    f.box("frame", (w + 0.1, l + 0.1, 0.3), (0, 0, 0.15), frame, bevel=0.03, collide=True)
    f.box("head", (w + 0.12, 0.08, 0.9), (0, l / 2 + 0.05, 0.55), frame, bevel=0.04, bsegs=2)
    f.box("mat", (w, l, 0.2), (0, 0, 0.4), sheet, bevel=0.05, bsegs=3)
    if made:
        f.box("quilt", (w + 0.04, l * 0.6, 0.08), (0, -l * 0.18, 0.52), quilt, bevel=0.04, bsegs=3)
    else:
        f.box("quilt", (w * 0.8, l * 0.4, 0.14), (w * 0.1, -l * 0.1, 0.55), quilt, bevel=0.06, bsegs=3, rot=(0, 0.1, 0.2))
    f.ell("pl", (0.28, 0.18, 0.09), (-w * 0.22, l / 2 - 0.3, 0.55), "cloth_white", segs=8, rings=5)
    f.ell("pr", (0.28, 0.18, 0.09), (w * 0.22, l / 2 - 0.3, 0.55), "cloth_white", segs=8, rings=5)


def sofa(x, y, yaw=0.0, w=1.9, mat="fabric_blue"):
    f = F((x, y, 0), yaw, "sofa")
    f.box("base", (w, 0.85, 0.4), (0, 0, 0.2), mat, bevel=0.05, bsegs=3, collide=True)
    f.box("back", (w, 0.2, 0.55), (0, 0.33, 0.65), mat, bevel=0.07, bsegs=3)
    for sx in (-1, 1):
        f.box("arm%d" % sx, (0.2, 0.85, 0.32), (sx * (w / 2 - 0.1), 0, 0.55), mat, bevel=0.07, bsegs=3)
    f.box("cushion", (w - 0.5, 0.6, 0.14), (0, -0.05, 0.47), mat, bevel=0.05, bsegs=3)


def shelf(x, y, yaw=0.0, w=1.0, h=1.9, d=0.32, mat="wood_dark", books=True, seed=1):
    f = F((x, y, 0), yaw, "shelf")
    f.box("l", (0.03, d, h), (-w / 2, 0, h / 2), mat, collide=True)
    f.box("r", (0.03, d, h), (w / 2, 0, h / 2), mat, collide=True)
    f.box("back", (w, 0.02, h), (0, d / 2 - 0.01, h / 2), mat)
    rnd = random.Random(seed)
    levels = [0.05 + i * (h - 0.1) / 4 for i in range(5)]
    for i, z in enumerate(levels):
        f.box("b%d" % i, (w, d, 0.03), (0, 0, z), mat, collide=True)
        if books and i < 4:
            bx = -w / 2 + 0.06
            while bx < w / 2 - 0.1:
                bw = rnd.uniform(0.03, 0.06)
                bh = rnd.uniform(0.2, 0.32)
                if rnd.random() < 0.12:
                    bx += 0.12
                    continue
                f.box("k%d_%d" % (i, int(bx * 100)), (bw, d * 0.7, bh), (bx + bw / 2, 0, z + 0.015 + bh / 2),
                      rnd.choice(("fabric_red", "fabric_blue", "fabric_beige", "fabric_green", "leather_brown")))
                bx += bw + 0.004


def wardrobe(x, y, yaw=0.0, w=1.6, h=2.2, mat="wood_dark"):
    f = F((x, y, 0), yaw, "ward")
    f.box("body", (w, 0.6, h), (0, 0, h / 2), mat, bevel=0.03, collide=True)
    f.box("dl", (w / 2 - 0.04, 0.03, h - 0.15), (-w / 4, -0.31, h / 2), "wood_light", bevel=0.015)
    f.box("dr", (w / 2 - 0.04, 0.03, h - 0.15), (w / 4, -0.31, h / 2), "wood_light", bevel=0.015)
    f.cyl("hl", 0.015, 0.015, 0.2, (-0.07, -0.34, h / 2), "metal", seg=5)
    f.cyl("hr", 0.015, 0.015, 0.2, (0.07, -0.34, h / 2), "metal", seg=5)


def counter(x, y, yaw=0.0, length=2.4, d=0.62, h=0.9, mat="wood_light", top="metal"):
    f = F((x, y, 0), yaw, "counter")
    f.box("base", (length, d, h - 0.04), (0, 0, (h - 0.04) / 2), mat, bevel=0.012, bsegs=1, collide=True)
    f.box("top", (length + 0.04, d + 0.04, 0.04), (0, 0, h - 0.02), top, bevel=0.01, bsegs=1)


def fridge(x, y, yaw=0.0, mat="plastic_white", h=1.8):
    f = F((x, y, 0), yaw, "fridge")
    f.box("body", (0.62, 0.65, h), (0, 0, h / 2), mat, bevel=0.04, collide=True)
    f.box("seam", (0.5, 0.02, 0.02), (0, -0.33, h * 0.68), "black")
    f.cyl("h1", 0.012, 0.012, 0.4, (0.22, -0.34, h * 0.82), "metal", seg=5)
    f.cyl("h2", 0.012, 0.012, 0.25, (0.22, -0.34, h * 0.45), "metal", seg=5)


def stove(x, y, yaw=0.0):
    f = F((x, y, 0), yaw, "stove")
    f.box("body", (0.8, 0.62, 0.88), (0, 0, 0.44), "metal", bevel=0.02, collide=True)
    for i, (dx, dy) in enumerate(((-0.2, -0.12), (0.2, -0.12), (-0.2, 0.14), (0.2, 0.14))):
        f.cyl("b%d" % i, 0.09, 0.09, 0.02, (dx, dy, 0.89), "black", seg=8)
    f.box("door", (0.6, 0.02, 0.4), (0, -0.32, 0.4), "black")


def desk(x, y, yaw=0.0, w=1.4, d=0.7, mat="wood_light", pc=True, screen_on=True):
    f = F((x, y, 0), yaw, "desk")
    f.box("top", (w, d, 0.04), (0, 0, 0.74), mat, bevel=0.01, bsegs=1, collide=True)
    f.box("drawers", (0.4, d - 0.1, 0.7), (w / 2 - 0.25, 0, 0.35), "wood_dark", collide=True)
    f.box("legs", (0.05, d - 0.1, 0.72), (-w / 2 + 0.05, 0, 0.36), "wood_dark")
    if pc:
        f.box("mon", (0.5, 0.05, 0.32), (0, 0.15, 1.05), "black", bevel=0.01, bsegs=1)
        f.box("scr", (0.45, 0.01, 0.27), (0, 0.12, 1.05), "screen_glow" if screen_on else "glass_dark")
        f.box("stand", (0.08, 0.08, 0.14), (0, 0.17, 0.83), "black")
        f.box("kb", (0.4, 0.14, 0.02), (0, -0.12, 0.77), "metal_dark")


def cubicle(x, y, yaw=0.0, w=1.7, d=1.6, panel="fabric_grey", screen_on=True, chair_=True):
    f = F((x, y, 0), yaw, "cube")
    f.box("pb", (w, 0.06, 1.35), (0, d / 2, 0.675), panel, bevel=0.01, bsegs=1, collide=True)
    f.box("pl", (0.06, d, 1.35), (-w / 2, 0, 0.675), panel, bevel=0.01, bsegs=1, collide=True)
    f.box("pr", (0.06, d, 1.35), (w / 2, 0, 0.675), panel, bevel=0.01, bsegs=1, collide=True)
    dp = f.w((0, d / 2 - 0.45, 0))
    desk(dp[0], dp[1], yaw, w=w - 0.2, d=0.7, screen_on=screen_on)
    if chair_:
        cp = f.w((0, -0.1, 0))
        office_chair(cp[0], cp[1], yaw + 180)


def pillar(x, y, h=3.0, s=0.5, mat="wall_concrete", z=0.0):
    C.add_box(uid("Pillar"), (s, s, h), (x, y, z + h / 2), M(mat), tile=1.5, collide=True)


def crate(x, y, yaw=0.0, s=0.7, mat="wood_light", z=0.0):
    f = F((x, y, z), yaw, "crate")
    f.box("c", (s, s, s), (0, 0, s / 2), mat, bevel=0.02, bsegs=1, collide=True)
    f.box("s1", (s + 0.02, 0.06, 0.06), (0, 0, s * 0.8), "wood_dark")
    f.box("s2", (s + 0.02, 0.06, 0.06), (0, 0, s * 0.2), "wood_dark")


def barrel(x, y, h=0.9, r=0.3, mat="metal_rust", fire=False):
    f = F((x, y, 0), 0, "barrel")
    f.cyl("b", r, r, h, (0, 0, h / 2), mat, seg=9, collide=True)
    f.box("ring", (r * 2.1, r * 2.1, 0.04), (0, 0, h * 0.5), "metal_dark") if False else None
    if fire:
        f.cyl("fire", r * 0.8, r * 0.3, 0.3, (0, 0, h + 0.1), "fire_glow", seg=7)
        light((x, y, h + 0.6), (1.0, 0.55, 0.2), 1.3, 6.0)


def dumpster(x, y, yaw=0.0):
    f = F((x, y, 0), yaw, "dump")
    f.box("b", (1.8, 0.9, 1.1), (0, 0, 0.7), "plastic_green", bevel=0.03, collide=True)
    f.box("lid", (1.85, 0.95, 0.06), (0, 0, 1.28), "metal_dark", rot=(0.05, 0, 0))
    for sx in (-1, 1):
        f.cyl("w%d" % sx, 0.1, 0.1, 0.06, (sx * 0.7, -0.5, 0.12), "rubber", seg=6, rot=(0, math.pi / 2, 0))


def plant(x, y, h=0.9, pot="wood_red"):
    f = F((x, y, 0), 0, "plant")
    f.cyl("pot", 0.2, 0.14, 0.3, (0, 0, 0.15), pot, seg=8)
    for i in range(6):
        a = i * math.pi / 3
        f.cyl("l%d" % i, 0.08, 0.0, h, (math.cos(a) * 0.1, math.sin(a) * 0.1, 0.3 + h / 2), "leaf_green", seg=5,
              rot=(math.sin(a) * 0.35, -math.cos(a) * 0.35, 0))


def rug(x, y, w, d, mat="fabric_red", yaw=0.0):
    f = F((x, y, 0), yaw, "rug")
    f.box("r", (w, d, 0.015), (0, 0, 0.008), mat, bevel=0.004, bsegs=1)


def toilet(x, y, yaw=0.0):
    f = F((x, y, 0), yaw, "toilet")
    f.box("tank", (0.4, 0.18, 0.4), (0, 0.25, 0.55), "plastic_white", bevel=0.03)
    f.cyl("bowl", 0.2, 0.17, 0.35, (0, 0, 0.2), "plastic_white", seg=8, collide=True)


def sink(x, y, yaw=0.0, mirror=True):
    f = F((x, y, 0), yaw, "sink")
    f.box("cab", (0.6, 0.45, 0.8), (0, 0, 0.4), "plastic_white", bevel=0.02, collide=True)
    f.cyl("tap", 0.015, 0.015, 0.2, (0, 0.15, 0.9), "metal", seg=5)
    if mirror:
        f.box("mir", (0.55, 0.02, 0.7), (0, 0.22, 1.5), "mirror")


def person(x, y, yaw=0.0, shirt="cloth_blue", pants="cloth_dark", lying=False, blood=False, scale=1.0, z=0.0):
    f = F((x, y, z), yaw, "person")

    def part(n, size, p, mat, shape="box"):
        if lying:
            size = (size[0], size[2], size[1])
            p = (p[0], p[2], p[1] + 0.12)
        s = scale
        size = tuple(v * s for v in size)
        p = tuple(v * s for v in p)
        if shape == "box":
            f.box(n, size, p, mat, bevel=0.02, bsegs=1)
        else:
            f.ell(n, tuple(v / 2 for v in size), p, mat, segs=7, rings=5)

    for sx in (-1, 1):
        part("leg%d" % sx, (0.15, 0.17, 0.82), (sx * 0.1, 0, 0.41), pants)
        part("arm%d" % sx, (0.1, 0.12, 0.62), (sx * 0.28, 0, 1.1), shirt)
    part("torso", (0.42, 0.24, 0.62), (0, 0, 1.12), shirt)
    part("head", (0.24, 0.26, 0.28), (0, 0, 1.58), "skin", shape="ell")
    part("hair", (0.26, 0.28, 0.2), (0, 0.02, 1.66), "hair", shape="ell")
    if blood:
        f.box("pool", (1.1, 0.9, 0.012), (0, 0.3, 0.006), "blood")


# ------------------------------------------------------------------ outdoor
def building(x, y, w, d, h, yaw=0.0, mat="wall_brick", lit=0.4, seed=1, shop=False, sign=None):
    """Front faces local -Y."""
    f = F((x, y, 0), yaw, "bld")
    f.box("body", (w, d, h), (0, 0, h / 2), mat, tile=3.0, collide=True)
    rnd = random.Random(seed)
    cols = max(1, int(w // 2.4))
    rows = max(1, int((h - 1.0) // 3.0))
    for r in range(rows):
        for c in range(cols):
            wx = -w / 2 + (c + 0.5) * w / cols
            wz = 2.6 + r * 3.0 if not shop or r > 0 else 2.6
            if wz + 0.7 > h:
                continue
            f.box("w%d_%d" % (r, c), (1.0, 0.06, 1.3), (wx, -d / 2 - 0.03, wz), "window_warm" if rnd.random() < lit else "glass_dark")
    if shop:
        f.box("shopfront", (w - 0.6, 0.08, 2.3), (0, -d / 2 - 0.04, 1.3), "window_warm" if rnd.random() < 0.8 else "glass_dark")
        f.box("awn", (w - 0.2, 0.6, 0.08), (0, -d / 2 - 0.3, 2.6), rnd.choice(("fabric_red", "fabric_green", "fabric_blue")), rot=(0.25, 0, 0))
    else:
        f.box("door", (1.0, 0.1, 2.1), (rnd.uniform(-w / 4, w / 4), -d / 2 - 0.05, 1.05), "wood_dark")
    if sign:
        f.box("sign", (min(w - 0.5, 4.0), 0.1, 0.7), (0, -d / 2 - 0.1, 3.3 if shop else 2.5), sign)


def car_ext(x, y, yaw=0.0, body="car_red", lights=True):
    f = F((x, y, 0), yaw, "car")
    f.box("body", (1.8, 4.2, 0.6), (0, 0, 0.6), body, bevel=0.12, bsegs=2, collide=True)
    f.box("cab", (1.6, 2.1, 0.5), (0, -0.15, 1.12), "glass_dark", bevel=0.08, bsegs=2)
    f.box("roof", (1.62, 2.0, 0.06), (0, -0.15, 1.4), body, bevel=0.02, bsegs=1)
    for sx in (-1, 1):
        for sy in (-1, 1):
            f.cyl("wh%d%d" % (sx, sy), 0.33, 0.33, 0.24, (sx * 0.9, sy * 1.3, 0.33), "rubber", seg=8, rot=(0, math.pi / 2, 0))
    if lights:
        for sx in (-1, 1):
            f.box("hl%d" % sx, (0.34, 0.05, 0.14), (sx * 0.62, 2.11, 0.7), "lamp_glow")
            f.box("tl%d" % sx, (0.34, 0.05, 0.14), (sx * 0.62, -2.11, 0.7), "neon_red")


def streetlamp(x, y, yaw=0.0, h=5.0, color=(1.0, 0.85, 0.55), energy=1.5, rng=9.0, lit=True):
    f = F((x, y, 0), yaw, "slamp")
    f.cyl("pole", 0.07, 0.09, h, (0, 0, h / 2), "metal_dark", seg=6, collide=True)
    f.box("arm", (1.0, 0.08, 0.08), (0.5, 0, h), "metal_dark")
    f.box("head", (0.5, 0.25, 0.12), (1.0, 0, h - 0.04), "lamp_glow" if lit else "metal_dark")
    if lit:
        light(tuple(Vector((x, y, h - 0.4)) + Quaternion((0, 0, 1), math.radians(yaw)) @ Vector((1.0, 0, 0))), color, energy, rng)


def tree_pine(x, y, h=6.0, snow=False):
    f = F((x, y, 0), 0, "pine")
    f.cyl("trunk", 0.16, 0.2, h * 0.3, (0, 0, h * 0.15), "bark", seg=5, collide=True)
    leaf = "leaf_snow" if snow else "leaf_pine"
    for i in range(4):
        r = (1.5 - i * 0.28) * h / 6
        z = h * 0.25 + i * h * 0.18
        f.cyl("c%d" % i, r, 0.0, h * 0.32, (0, 0, z + h * 0.16), leaf, seg=7)


def tree_round(x, y, h=4.5, mat="leaf_green"):
    f = F((x, y, 0), 0, "tree")
    f.cyl("trunk", 0.15, 0.22, h * 0.5, (0, 0, h * 0.25), "bark", seg=6, collide=True)
    f.ell("crown", (h * 0.38, h * 0.38, h * 0.3), (0, 0, h * 0.7), mat, segs=7, rings=5)


def tree_dead(x, y, h=4.0):
    f = F((x, y, 0), 0, "dead")
    f.cyl("trunk", 0.1, 0.2, h, (0, 0, h / 2), "bark", seg=5, collide=True)
    for i, (a, z) in enumerate(((0.6, 0.55), (-0.7, 0.7), (0.3, 0.85))):
        f.cyl("br%d" % i, 0.03, 0.07, 1.4, (math.sin(a) * 0.5, 0, h * z), "bark", seg=4, rot=(0, a, 0))


def fence_bars(x0, y0, x1, y1, h=2.4, mat="metal_dark", gap=0.14, z=0.0):
    length = math.hypot(x1 - x0, y1 - y0)
    yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
    f = F((x0, y0, z), yaw, "fence")
    n = max(2, int(length / gap))
    for i in range(n + 1):
        f.box("v%d" % i, (0.03, 0.03, h), (i * length / n, 0, h / 2), mat)
    for z in (0.3, h - 0.1):
        f.box("h%d" % int(z * 10), (length, 0.04, 0.05), (length / 2, 0, z), mat, collide=True)


def bench(x, y, yaw=0.0):
    f = F((x, y, 0), yaw, "bench")
    f.box("seat", (1.5, 0.45, 0.06), (0, 0, 0.45), "wood_light", collide=True)
    f.box("back", (1.5, 0.05, 0.4), (0, 0.22, 0.75), "wood_light")
    for sx in (-1, 1):
        f.box("leg%d" % sx, (0.06, 0.4, 0.45), (sx * 0.65, 0, 0.225), "metal_dark")


def road(x0, y0, x1, y1, width=7.0, sidewalk=3.0, dashed=True, lamp_every=0.0, curb=0.15):
    """Straight road along X or Y with sidewalks both sides."""
    along_y = abs(y1 - y0) >= abs(x1 - x0)
    if along_y:
        cx = (x0 + x1) / 2
        ground(cx - width / 2, y0, cx + width / 2, y1, "asphalt", tile=4.0)
        for s in (-1, 1):
            a, b = (cx + width / 2, cx + width / 2 + sidewalk) if s > 0 else (cx - width / 2 - sidewalk, cx - width / 2)
            slab(a, y0, b, y1, -0.2, curb, "sidewalk", tile=3.0, name="Walk")
        if dashed:
            yy = y0 + 1
            while yy < y1 - 2:
                C.add_box(uid("Dash"), (0.15, 2.0, 0.02), (cx, yy + 1.0, 0.01), M("plastic_white"))
                yy += 5.0
    else:
        cy = (y0 + y1) / 2
        ground(x0, cy - width / 2, x1, cy + width / 2, "asphalt", tile=4.0)
        for s in (-1, 1):
            a, b = (cy + width / 2, cy + width / 2 + sidewalk) if s > 0 else (cy - width / 2 - sidewalk, cy - width / 2)
            slab(x0, a, x1, b, -0.2, curb, "sidewalk", tile=3.0, name="Walk")
        if dashed:
            xx = x0 + 1
            while xx < x1 - 2:
                C.add_box(uid("Dash"), (2.0, 0.15, 0.02), (xx + 1.0, cy, 0.01), M("plastic_white"))
                xx += 5.0


def street_sides(y0, y1, step=9.0, half=6.5, mats=("wall_brick", "wall_dirty"), lit=0.35, shop_mod=3,
                 lamp_gap=14.0, seed=0, lamp_lit=True, sign=None):
    """Buildings and street lamps along both sides of a road running along Y (centre x = 0)."""
    n = 0
    yy = y0 + step / 2
    off = half + 0.6 + 3.5
    while yy < y1:
        P_h = 6 + (n % 3) * 3
        building(-off, yy, 8.0, 7.0, P_h, 90, mats[n % 2], lit, seed + n, shop=(n % shop_mod == 0),
                 sign=sign if (sign and n % shop_mod == 0) else None)
        building(off, yy + 3, 8.0, 7.0, 6 + ((n + 1) % 3) * 3, -90, mats[(n + 1) % 2], lit, seed + 50 + n,
                 shop=(n % shop_mod == 1))
        n += 1
        yy += step
    y = y0 + lamp_gap / 2
    k = 0
    while y < y1:
        streetlamp(-4.0, y, 0, lit=lamp_lit)
        streetlamp(4.0, y + lamp_gap / 2, 180, lit=lamp_lit and (k % 5 != 3))
        y += lamp_gap
        k += 1

# ------------------------------------------------------------------ finishing
def _bounds():
    lo = Vector((1e9, 1e9, 1e9))
    hi = Vector((-1e9, -1e9, -1e9))
    import bpy
    for o in bpy.data.objects:
        if o.type != "MESH":
            continue
        for c in o.bound_box:
            v = o.matrix_world @ Vector(c)
            lo = Vector((min(lo.x, v.x), min(lo.y, v.y), min(lo.z, v.z)))
            hi = Vector((max(hi.x, v.x), max(hi.y, v.y), max(hi.z, v.z)))
    return lo, hi


def finish(name, title):
    import bpy
    CFG["title"] = title
    CFG["glb"] = "res://assets/models/%s.glb" % name
    C.stats()
    C.export_glb()
    C.save_blend()
    root = C.ctx.root
    os.makedirs(os.path.join(root, "data", "locations"), exist_ok=True)
    os.makedirs(os.path.join(root, "scenes", "locations"), exist_ok=True)
    with open(os.path.join(root, "data", "locations", name + ".json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(CFG, fh, ensure_ascii=False, indent=1)
    with open(os.path.join(root, "scenes", "locations", name + ".tscn"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write('[gd_scene load_steps=2 format=3]\n\n'
                 '[ext_resource type="Script" path="res://scripts/core/location_scene.gd" id="1"]\n\n'
                 '[node name="Location" type="Node3D"]\nscript = ExtResource("1")\n'
                 'config_path = "res://data/locations/%s.json"\n' % name)
    # previews
    lo, hi = _bounds()
    ctr = (lo + hi) / 2
    span = max(hi.x - lo.x, hi.y - lo.y)
    C.setup_preview()
    C.render_view("top", (ctr.x, ctr.y, max(hi.z, 4.0) + span * 1.2), (ctr.x, ctr.y, 0), lens=30.0,
                  hide_prefix=("Ceiling",), ortho=span * 1.05)
    sp = bpy.data.objects.get("spawn_player")
    if sp is not None:
        yaw = math.radians(CFG["spawn_yaw"])
        fwd = Vector((-math.sin(yaw), math.cos(yaw), 0))
        eye = sp.location + Vector((0, 0, 1.6))
        C.render_view("eye", tuple(eye), tuple(eye + fwd * 3 - Vector((0, 0, 0.3))), lens=16.0)


# ------------------------------------------------------------------ registry
REG = {}


def loc(name, title):
    def deco(fn):
        REG[name] = (fn, title)
        return fn
    return deco



# ------------------------------------------------------------------ extra materials (modern / diner)
LIB["wall_white"] = lambda: C.tex_paint((0.92, 0.92, 0.90), 210, 0.015)
LIB["wall_teal"] = lambda: C.tex_paint((0.28, 0.60, 0.58), 211, 0.03)
LIB["wall_accent_blue"] = lambda: C.tex_paint((0.20, 0.33, 0.52), 212, 0.02)
LIB["wall_charcoal"] = lambda: C.tex_paint((0.22, 0.23, 0.26), 213, 0.02)
LIB["wood_oak"] = lambda: _planks((0.70, 0.55, 0.38), 214, 32)
LIB["floor_oak"] = lambda: _planks((0.66, 0.50, 0.34), 215, 16)
LIB["floor_polished"] = lambda: C.tex_flat((0.60, 0.60, 0.62), 216, 0.03)
LIB["fabric_charcoal"] = lambda: C.tex_fabric((0.22, 0.23, 0.26), 217, 0.03)
LIB["vinyl_red"] = lambda: C.tex_flat((0.68, 0.08, 0.12), 218, 0.02)
LIB["chrome"] = lambda: C.tex_flat((0.84, 0.86, 0.90), 219, 0.03)
LIB["plastic_teal"] = lambda: C.tex_flat((0.20, 0.55, 0.55), 220, 0.02)
LIB["neon_pink"] = lambda: C.tex_flat((1.0, 0.35, 0.75), 221, 0.01)
EMIT["neon_pink"] = 2.0


# ------------------------------------------------------------------ lived-in clutter / grime
import random as _rnd


def cup(x, y, z, mat="plastic_white"):
    f = F((x, y, z), 0, "cup")
    f.cyl("c", 0.04, 0.032, 0.09, (0, 0, 0.045), mat, seg=8)


def paper(x, y, z, yaw=0.0, n=3, seed=1):
    rr = _rnd.Random(seed)
    for i in range(n):
        f = F((x + rr.uniform(-0.12, 0.12), y + rr.uniform(-0.1, 0.1), z + 0.004 * i), yaw + rr.uniform(-30, 30), "paper")
        f.box("p", (0.21, 0.297, 0.003), (0, 0, 0.0015), "paper")


def trash_bin(x, y, h=0.5, r=0.17, mat="metal_dark", z=0.0):
    f = F((x, y, z), 0, "bin")
    f.cyl("b", r, r * 0.85, h, (0, 0, h / 2), mat, seg=8, collide=True)
    f.cyl("rim", r * 1.04, r * 1.04, 0.02, (0, 0, h), "black", seg=8)
    f.box("junk", (0.16, 0.12, 0.05), (0, 0, h + 0.01), "paper")


def cable(x0, y0, x1, y1, z=0.0, mat="black", w=0.02):
    ln = math.hypot(x1 - x0, y1 - y0)
    ang = math.atan2(y1 - y0, x1 - x0)
    C.add_box(uid("Cable"), (ln, w, 0.012), ((x0 + x1) / 2, (y0 + y1) / 2, z + 0.008), M(mat), rot=(0, 0, ang))


def stain(x, y, r=0.6, z=0.0, mat="wall_dirty", seed=1, ry=None):
    rr = _rnd.Random(seed)
    C.add_ellipsoid(uid("Stain"), (r, ry if ry else r * rr.uniform(0.6, 1.0), 0.004), (x, y, z + 0.003), M(mat),
                    segs=8, rings=3, rot=(0, 0, rr.uniform(0, 3.14)))


def grime(x0, y0, x1, y1, n=10, seed=1, mat="wall_dirty", rmin=0.25, rmax=0.8, z=0.0):
    rr = _rnd.Random(seed)
    for i in range(n):
        stain(rr.uniform(x0, x1), rr.uniform(y0, y1), rr.uniform(rmin, rmax), z, mat, seed * 100 + i)


def litter(x0, y0, x1, y1, n=6, seed=1, z=0.0):
    rr = _rnd.Random(seed)
    for i in range(n):
        paper(rr.uniform(x0, x1), rr.uniform(y0, y1), z, rr.uniform(0, 360), 1, seed * 50 + i)


def wall_stain(x, y, z, yaw=0.0, w=0.8, h=1.2, mat="wall_dirty"):
    f = F((x, y, z), yaw, "wstain")
    f.box("s", (w, 0.01, h), (0, 0, 0), mat)


def trash_bag(x, y, s=0.32, z=0.0):
    C.add_ellipsoid(uid("Bag"), (s, s * 0.9, s * 0.75), (x, y, z + s * 0.65), M("black"), segs=7, rings=5)


def puddle(x, y, rx, ry, z=0.0):
    C.add_ellipsoid(uid("Puddle"), (rx, ry, 0.004), (x, y, z + 0.004), M("glass_dark"), segs=10, rings=3)


def manhole(x, y, r=0.45, z=0.0):
    C.add_cyl(uid("Manhole"), r, r, 0.02, (x, y, z + 0.012), M("metal_dark"), seg=10)


def sign_post(x, y, yaw=0.0, z=0.0, mat="plastic_blue"):
    f = F((x, y, z), yaw, "sign")
    f.cyl("pole", 0.03, 0.03, 2.4, (0, 0, 1.2), "metal_dark", seg=5)
    f.box("plate", (0.5, 0.04, 0.5), (0, 0, 2.2), mat)
