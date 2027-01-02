"""
Prop + level helpers on top of common.py. Every location script is a short composition of these.

A location builder does:
    P.reset(); P.env(...); P.room(...) / P.ground(...); P.table(...); P.interact(...); P.spawn(...)
and the runner (build_location.py) calls P.finish(name, title) which exports the GLB, a JSON config
(data/locations/<name>.json: prompts, lights, spawn yaw, environment) and a scene file.

Coordinates: Blender, metres, Z up. Wall sides: n = +Y, s = -Y, e = +X, w = -X.
Godot yaw (used for spawn): 0 looks toward +Y in Blender; positive turns left (toward -X).
"""
import contextlib
import json
import math
import os
import random

import bmesh
import numpy as np
import common as C
import shapes as S
from mathutils import Euler, Quaternion, Vector

CFG = {}
_n = [0]


def reset():
    CFG.clear()
    CFG.update({"title": "", "mode": "walk", "prompts": {}, "doors": {}, "lights": {}, "spawn_yaw": 0.0,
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


def _glazing(base, seed):
    """2 x 2 m of frosted office glazing: a steel frame on the edge, faint slanted reflections, a pale band at eye level.
    Painted, because thin bars in front of a pane flicker under vertex snapping."""
    r = np.random.default_rng(seed)
    xx, yy = C.grid()
    k = 1 + (C.smooth(r, 32) - 0.5) * 0.14 + r.normal(0, 0.008, (C.SIZE, C.SIZE))
    s = (xx + yy * 0.6) % 128
    k = k + 0.09 * ((s > 30) & (s < 52)) + 0.05 * ((s > 58) & (s < 64))
    img = C.col(base)[None, None, :] * k[:, :, None]
    band = (yy > 26) & (yy < 48)                   # z 1.25 - 1.6 m
    img[band] = img[band] * 0.7 + np.array((0.86, 0.90, 0.92)) * 0.3
    img[(xx < 3) | (xx > 124) | (yy < 2) | (yy > 125)] = (0.23, 0.24, 0.27)
    img[(xx == 3) | (yy == 2)] = (0.36, 0.38, 0.41)
    return img


def _ribs(base, seed):
    r = np.random.default_rng(seed)
    xx, yy = C.grid()
    k = np.where(yy % 8 < 3, 0.62, 1.0) + (C.smooth(r, 16) - 0.5) * 0.35 + r.normal(0, 0.06, (C.SIZE, C.SIZE))
    return C.col(base)[None, None, :] * k[:, :, None]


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
    "paper_wet": lambda: C.tex_paint((0.50, 0.48, 0.42), 163, 0.14),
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

    base = 0.0          # height of the storey that is being furnished, see upstairs()

    def __init__(self, loc=(0, 0, 0), yaw=0.0, tag="p"):
        self.o = Vector(loc) + Vector((0, 0, F.base))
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
        ao = kw.pop("ao", size[2] >= 0.03)   # rugs and paper lie flat, no contact shade
        obj = C.add_box("%s_%s" % (self.tag, n), size, self.w(p), M(mat), rot=self.r(rot), **kw)
        return C.shade(obj, self.o.z, ao)

    def add(self, n, bm, p, mat, rot=(0, 0, 0), collide=False, tile=1.0, smooth=42.0, ao=True):
        """Place a bmesh from shapes.py. smooth: edges flatter than this angle are shaded round."""
        obj = C.add_bmesh("%s_%s" % (self.tag, n), bm, self.w(p), M(mat), tile=tile, rot=self.r(rot), collide=collide, smooth=smooth)
        return C.shade(obj, self.o.z, ao)

    def hit(self, n, size, p):
        """Invisible box collider (Godot reads the -colonly suffix)."""
        return C.add_collider("%s_%s" % (self.tag, n), size, self.w(p), self.r((0, 0, 0)))

    def cyl(self, n, r1, r2, d, p, mat, seg=8, rot=(0, 0, 0), collide=False):
        return C.add_cyl("%s_%s" % (self.tag, n), r1, r2, d, self.w(p), M(mat), seg=seg, rot=self.r(rot), collide=collide)

    def ell(self, n, radii, p, mat, segs=8, rings=6, rot=(0, 0, 0)):
        return C.add_ellipsoid("%s_%s" % (self.tag, n), radii, self.w(p), M(mat), segs=segs, rings=rings, rot=self.r(rot))


@contextlib.contextmanager
def upstairs(z):
    """Inside this block every prop lands z higher. Not for wall(), lights, markers, and not for wall_shelf() (it nests two frames)."""
    F.base = z
    try:
        yield
    finally:
        F.base = 0.0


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


def light(pos, color=(1.0, 0.9, 0.75), energy=1.0, rng=6.0, side_room=False, name=None):
    """side_room: a small room with a low ceiling next to the main one. The lamp leaves meshes called Ceiling* alone, because lamps
    shine through walls here; name the ceiling of the small room differently. name: for a scene script that switches it off."""
    name = "light_" + name if name else uid("light_")
    C.add_marker(name, pos)
    CFG["lights"][name] = {"color": list(color), "energy": energy, "range": rng}
    if side_room:
        CFG["lights"][name]["side_room"] = True


def interact(ident, pos, prompt):
    name = "interact_" + ident
    C.add_marker(name, pos)
    CFG["prompts"][name] = prompt


def spawn(x, y, look=None, yaw=0.0, name="player", z=0.0):
    """Where the player starts. A location may have more of them by other names: see spawn_id in location_scene.gd."""
    C.add_marker("spawn_" + name, (x, y, z))
    if look is not None:
        yaw = math.degrees(math.atan2(-(look[0] - x), look[1] - y))
    if name == "player":
        CFG["spawn_yaw"] = yaw
    else:
        CFG.setdefault("spawns", {})[name] = yaw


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

def wall_grid(a, b, h, ops, heights=()):
    """Cut lines of a wall with openings: (xs, zs, solid) where solid(i, j) tells if the cell between xs[i], xs[i+1] and
    zs[j], zs[j+1] is wall. The hole for a door is a little bigger than the door, so that the frame overlaps the wall
    edge by 2.5 cm (door() puts the inner face of the frame 5 mm inside the opening)."""
    holes = []
    for c, wd, bot, top, kind in (op[:5] for op in ops):
        side, up = (0.02, 0.03) if kind == "door" else (0.0, 0.0)
        holes.append((max(a, c - wd / 2 - side), min(b, c + wd / 2 + side), max(0.0, bot), min(h, top + up)))

    def cuts(lo, hi, values):
        out = [lo]
        for v in sorted(values):
            if v - out[-1] > 0.01 and hi - v > 0.01:
                out.append(v)
        return out + [hi]

    xs = cuts(a, b, [v for o in holes for v in o[:2]])
    zs = cuts(0.0, h, [v for o in holes for v in o[2:]] + list(heights))

    def solid(i, j):
        if not (0 <= i < len(xs) - 1 and 0 <= j < len(zs) - 1):
            return False
        x, z = (xs[i] + xs[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2
        return not any(l < x < r and lo < z < hi for l, r, lo, hi in holes)
    return xs, zs, solid


def wall(axis, fixed, a, b, h, mat, ops=(), t=0.12, z0=0.0, glow="sky_glow", heights=()):
    """Straight wall along `axis` ('x' or 'y') at coordinate `fixed`, from a to b. ops: openings
    (center, width, bottom, top, kind) with kind 'door' | 'window' | 'gap'. A door takes a sixth item, a dict of
    door() options such as {"ident": "bedroom"}, to make it open in the game.
    The wall is one closed mesh with holes. All its faces share their corner points, so vertex snapping cannot open a
    crack between them. heights: extra cut heights, for a wall that meets another one flush at a corner: give it the
    heights of the openings in that wall (top + 0.03 for a door) and the corner closes too."""
    xs, zs, solid = wall_grid(a, b, h, ops, heights)
    bm = bmesh.new()
    pts = {}

    def face(*corners):
        vs = []
        for i, j, side in corners:
            if (i, j, side) not in pts:
                d = fixed + side * t / 2
                pts[i, j, side] = bm.verts.new((xs[i], d, z0 + zs[j]) if axis == "x" else (d, xs[i], z0 + zs[j]))
            vs.append(pts[i, j, side])
        bm.faces.new(vs)

    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            if not solid(i, j):
                continue
            for side in (-1, 1):
                face((i, j, side), (i + 1, j, side), (i + 1, j + 1, side), (i, j + 1, side))
            for ni, nj, p, q in ((i - 1, j, (i, j), (i, j + 1)), (i + 1, j, (i + 1, j), (i + 1, j + 1)),
                                 (i, j - 1, (i, j), (i + 1, j)), (i, j + 1, (i, j + 1), (i + 1, j + 1))):
                if not solid(ni, nj):
                    face((*p, -1), (*q, -1), (*q, 1), (*p, 1))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    C.add_bmesh(uid("Wall"), bm, (0, 0, 0), M(mat), tile=2.0, collide=True, smooth=0)

    for op in sorted(ops, key=lambda o: o[0]):
        c, wd, bot, top, kind = op[:5]
        pos = (c, fixed) if axis == "x" else (fixed, c)
        yaw = 0 if axis == "x" else 90
        if kind == "door":
            door(pos[0], pos[1], yaw, wd, top, z=z0, **(op[5] if len(op) > 5 else {}))
        elif kind == "window":
            window(pos[0], pos[1], z0 + bot, yaw, wd, top - bot, glow=op[5] if len(op) > 5 else glow)


def floor_patches(rects, z=0.0, cell=1.0, collide=True):
    """One flat floor made of different materials: rects = [(x0, y0, x1, y1, mat, tile), ...], a later rect replaces the
    earlier ones where they overlap. All patches are cut on the same grid and share their corner points, so vertex
    snapping cannot push one through another, and small cells wobble less than one 25 m triangle."""
    def cuts(lo, hi):
        edges = sorted({round(r[k], 4) for r in rects for k in (lo, hi)})
        out = [edges[0]]
        for a, b in zip(edges, edges[1:]):
            n = max(1, int(math.ceil((b - a) / cell - 1e-6)))
            out += [a + (b - a) * i / n for i in range(1, n + 1)]
        return out

    xs, ys = cuts(0, 2), cuts(1, 3)
    bms = [bmesh.new() for _ in rects]
    pts = [{} for _ in rects]
    for i, (xa, xb) in enumerate(zip(xs, xs[1:])):
        for j, (ya, yb) in enumerate(zip(ys, ys[1:])):
            mx, my = (xa + xb) / 2, (ya + yb) / 2
            k = max((n for n, r in enumerate(rects) if r[0] < mx < r[2] and r[1] < my < r[3]), default=None)
            if k is None:
                continue
            vs = []
            for key, co in (((i, j), (xa, ya)), ((i + 1, j), (xb, ya)), ((i + 1, j + 1), (xb, yb)), ((i, j + 1), (xa, yb))):
                if key not in pts[k]:
                    pts[k][key] = bms[k].verts.new((co[0], co[1], z))
                vs.append(pts[k][key])
            bms[k].faces.new(vs)
    for bm, (x0, y0, x1, y1, mat, tile) in zip(bms, rects):
        name = "%s_%s" % (uid("Floor"), mat)
        C.add_bmesh(name, bm, (0, 0, 0), M(mat), tile=tile, smooth=0)["keep"] = True
        if collide:
            C.add_collider(name, (x1 - x0, y1 - y0, 0.1), ((x0 + x1) / 2, (y0 + y1) / 2, z - 0.05))


def room(x0, y0, x1, y1, h=3.0, wallm="wall_cream", floor="floor_wood", ceil="ceiling_white",
         ops=None, t=0.12, ceiling=True, floor_tile=2.0, glow="sky_glow", z0=0.0, inlays=None):
    """inlays: rugs and other floors lying flush in this one, as floor_patches() rects. None = one plain slab."""
    ops = ops or {}
    if inlays is None:
        C.add_box(uid("Floor"), (x1 - x0 + 2 * t, y1 - y0 + 2 * t, 0.1), ((x0 + x1) / 2, (y0 + y1) / 2, z0 - 0.05),
                  M(floor), tile=floor_tile, collide=True)
    else:
        floor_patches([(x0 - t, y0 - t, x1 + t, y1 + t, floor, floor_tile)] + list(inlays), z0)
    if ceiling:
        C.add_box(uid("Ceiling"), (x1 - x0 + 2 * t, y1 - y0 + 2 * t, 0.1), ((x0 + x1) / 2, (y0 + y1) / 2, z0 + h + 0.05),
                  M(ceil), tile=floor_tile, collide=True)
    cuts = [v for side in "nsew" for v in wall_grid(-1e3, 1e3, h, ops.get(side, ()))[1]]     # the corners share their points
    wall("x", y1 + t / 2, x0 - t, x1 + t, h, wallm, ops.get("n", ()), t, z0, glow, cuts)
    wall("x", y0 - t / 2, x0 - t, x1 + t, h, wallm, ops.get("s", ()), t, z0, glow, cuts)
    wall("y", x1 + t / 2, y0, y1, h, wallm, ops.get("e", ()), t, z0, glow, cuts)
    wall("y", x0 - t / 2, y0, y1, h, wallm, ops.get("w", ()), t, z0, glow, cuts)


# ------------------------------------------------------------------ wall fittings
def framed(f, n, w, h, bar, front, inner, back, frame_mat, mat, p=(0, 0, 0), rot=(0, 0, 0)):
    """Four mitred bars (outer size w x h, front = -Y) around a recessed picture, screen or mirror.
    front, inner, back: local y of the bar face, the picture and the wall side. The picture is one quad whose corners
    are the inner corners of the bars, so vertex snapping moves both together, and nothing sits right behind it.
    mat None: bars only, the caller fills the opening."""
    def rect(ww, hh, y):
        return [Vector((sx * ww / 2, y, sz * hh / 2)) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]

    def mesh(quads):
        bm = bmesh.new()
        for pts, normal in quads:
            fc = bm.faces.new([bm.verts.new(q) for q in pts])
            fc.normal_update()
            if fc.normal.dot(Vector(normal)) < 0:
                fc.normal_flip()
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        return bm

    iw, ih = w - 2 * bar, h - 2 * bar
    of, inf, inn, ob = rect(w, h, front), rect(iw, ih, front), rect(iw, ih, inner), rect(w, h, back)
    quads = [(ob, (0, 1, 0))]           # back cover: faces away, never drawn from the front
    for i, out in enumerate(((0, 0, -1), (1, 0, 0), (0, 0, 1), (-1, 0, 0))):
        k = (i + 1) % 4
        quads += [((of[i], of[k], inf[k], inf[i]), (0, -1, 0)), ((of[i], of[k], ob[k], ob[i]), out),
                  ((inf[i], inf[k], inn[k], inn[i]), [-c for c in out])]
    f.add(n, mesh(quads), p, frame_mat, rot=rot, smooth=0, ao=False)
    if mat is not None:
        f.add(n + "in", mesh([(inn, (0, -1, 0))]), p, mat, rot=rot, smooth=0, ao=False)


def poster(x, y, z, yaw=0.0, w=0.6, h=0.8, mat="poster_a"):
    f = F((x, y, z), yaw, "poster")
    framed(f, "art", w + 0.06, h + 0.06, 0.035, -0.030, -0.014, 0.020, "wood_dark", mat)


def mirror(x, y, z, yaw=0.0, w=0.6, h=0.8, frame="metal_dark"):
    f = F((x, y, z), yaw, "mirror")
    framed(f, "glass", w, h, 0.03, -0.034, -0.020, 0.020, frame, "mirror")


def ceil_light(x, y, z, w=1.2, d=0.3, mat="fluor", lit=True, color=(1.0, 0.95, 0.85), energy=0.9, rng=7.0):
    C.add_box(uid("Lamp"), (w, d, 0.06), (x, y, z - 0.03), M(mat))
    if lit:
        light((x, y, z - 0.3), color, energy, rng)


# ------------------------------------------------------------------ furniture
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


def rug(x, y, w, d, mat="fabric_red", yaw=0.0):
    f = F((x, y, 0), yaw, "rug")
    f.box("r", (w, d, 0.015), (0, 0, 0.008), mat, bevel=0.004, bsegs=1)


# ------------------------------------------------------------------ outdoor
def fence_bars(x0, y0, x1, y1, h=2.4, mat="metal_dark", gap=0.14, z=0.0):
    length = math.hypot(x1 - x0, y1 - y0)
    yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
    f = F((x0, y0, z), yaw, "fence")
    n = max(2, int(length / gap))
    for i in range(n + 1):
        f.box("v%d" % i, (0.03, 0.03, h), (i * length / n, 0, h / 2), mat)
    for z in (0.3, h - 0.1):
        f.box("h%d" % int(z * 10), (length, 0.04, 0.05), (length / 2, 0, z), mat, collide=True)


def road(x0, y0, x1, y1, width=7.0, sidewalk=3.0, dashed=True, lamp_every=0.0, curb=0.15, inlays=()):
    """Straight road along X or Y with sidewalks both sides. The lane dashes and inlays (drain(), manhole(), puddle_shape(),
    sheet()) lie flush in the asphalt."""
    along_y = abs(y1 - y0) >= abs(x1 - x0)
    c = (x0 + x1) / 2 if along_y else (y0 + y1) / 2
    lo, hi = (y0, y1) if along_y else (x0, x1)
    turn = (lambda u, v: (u, v)) if along_y else (lambda u, v: (v, u))
    shapes = []
    if dashed:
        v = lo + 1
        while v < hi - 2:
            shapes.append((S.rect(*turn(c - 0.075, v), *turn(c + 0.075, v + 2.0)), "plastic_white"))
            v += 5.0
    shapes += [s for part in inlays for s in part]
    n = int(math.ceil((hi - lo) / 3.0))
    # extra points against wobbling long triangles, none on the two ends (street_extend() meets the road there)
    pts = [turn(c + width / 2 * k, lo + (hi - lo) * i / n) for i in range(1, n) for k in (-1, -0.5, 0.5, 1)]
    parts = S.inlay(S.rect(*turn(c - width / 2, lo), *turn(c + width / 2, hi)), "asphalt", shapes,
                    lambda u, v: (u, v, 0.0), (0, 0, 1), pts)
    axis = 1 if along_y else 0
    for mat, bm in parts.items():
        for va, vb in _splits(lo, hi):          # <=12 m chunks, see ground()
            bm, piece = S.split_faces(bm, lambda f: f.calc_center_median()[axis] < vb)
            if piece.faces:
                C.add_bmesh("%s_%s" % (uid("Floor"), mat), piece, (0, 0, 0), M(mat), tile=4.0 if mat == "asphalt" else 1.0, smooth=0)["keep"] = True
            else:
                piece.free()
        bm.free()
    for va, vb in _splits(lo, hi):
        size, mid = turn(width, vb - va), turn(c, (va + vb) / 2)
        C.add_collider(uid("Road"), (size[0], size[1], 0.2), (mid[0], mid[1], -0.1))
    for s in (-1, 1):
        a, b = sorted((c + s * width / 2, c + s * (width / 2 + sidewalk)))
        slab(*turn(a, lo), *turn(b, hi), -0.2, curb, "sidewalk", tile=3.0, name="Walk")


def _turned(x, y, yaw, pts):
    a = math.radians(yaw)
    return [(x + px * math.cos(a) - py * math.sin(a), y + px * math.sin(a) + py * math.cos(a)) for px, py in pts]


def _oval(x, y, rx, ry, seg=12):
    return [(x + rx * math.cos(2 * math.pi * (i + 0.5) / seg), y + ry * math.sin(2 * math.pi * (i + 0.5) / seg)) for i in range(seg)]


def puddle_shape(x, y, rx, ry, seed=1):
    """road(inlays=...): water with an uneven edge."""
    rr = _rnd.Random(seed)
    return [([(x + (px - x) * k, y + (py - y) * k) for (px, py), k in ((p, rr.uniform(0.80, 1.08)) for p in _oval(x, y, rx, ry))], "glass_dark")]


def manhole_shape(x, y, r=0.45):
    return [(_oval(x, y, r, r), "wall_concrete"), (_oval(x, y, r - 0.08, r - 0.08), "metal_dark")]


def drain_shape(x, y):
    return [(S.rect(x - 0.15, y - 0.30, x + 0.15, y + 0.30), "metal_dark")] + \
           [(S.rect(x - 0.10, y + k - 0.03, x + 0.10, y + k + 0.03), "black") for k in (-0.19, -0.065, 0.06, 0.185)]


def sheets(x0, y0, x1, y1, n=6, seed=1):
    """road(inlays=...): flat pages of newspaper on the ground, one list per page."""
    rr = _rnd.Random(seed)
    page = ((-0.12, -0.17), (0.02, -0.15), (0.12, -0.17), (0.12, 0.09), (0.05, 0.17), (-0.12, 0.17))      # one corner torn off
    out = []
    for _ in range(n):
        pts = [(px + rr.uniform(-0.02, 0.02), py + rr.uniform(-0.02, 0.02)) for px, py in page]
        out.append([(_turned(rr.uniform(x0, x1), rr.uniform(y0, y1), rr.uniform(0, 360), pts), "paper_wet")])
    return out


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


def boundary(points, h=4.0, z=0.0, t=0.5):
    """Invisible walls along a closed outline [(x, y), ...], so the player cannot leave the map. The inner face lies on
    the outline when the points run counter-clockwise."""
    for (ax, ay), (bx, by) in zip(points, points[1:] + points[:1]):
        ln = math.hypot(bx - ax, by - ay)
        ang = math.atan2(by - ay, bx - ax)
        out = (math.sin(ang) * t / 2, -math.cos(ang) * t / 2)
        C.add_collider(uid("Boundary"), (ln + 2 * t, t, h + 0.5), ((ax + bx) / 2 + out[0], (ay + by) / 2 + out[1], z + h / 2 - 0.25),
                       (0, 0, ang))


def street_extend(y0, y1, length=80.0, width=7.0, sidewalk=3.0, curb=0.15, front=7.3, step=9.0, depth=5.0,
                  mats=("wall_brick", "wall_dirty"), lit=0.35, lamp_gap=14.0, lamp_x=4.0, seed=0):
    """Scenery only: carries a road along Y (centre x = 0) on past both ends. The two houses and the lamp next to the
    boundary are the normal ones, further away the houses are plain and the lamps cast no light. Use it with fog and with boundary() at or before y0 and y1. length must be at least 60 m."""
    w, side = width / 2, width / 2 + sidewalk
    for s, end in ((-1, y0), (1, y1)):
        a, b = (end, end + length) if s > 0 else (end - length, end)
        dashes = []
        d = 0.0 if s > 0 else 4.0
        while d + 2.0 < length:
            q = end + s * d
            dashes.append((-0.075, q, 0.075, q + 2.0, "plastic_white", 1.0))
            d += 5.0
        floor_patches([(-w, a, w, b, "asphalt", 4.0)] + dashes, cell=12.0, collide=False)
        for sx in (-1, 1):
            x0, x1 = sorted((sx * w, sx * side))
            slab(x0, a, x1, b, -0.2, curb, "sidewalk", collide=False, name="Walk")
            x0, x1 = sorted((sx * side, sx * (front + 1.0)))
            ground(x0, a, x1, b, "dirt", collide=False)
            n = int(math.ceil(length / step))
            for i in range(n):
                k = i + (n if sx > 0 else 0)
                house = building if i < 2 else building_far
                house(sx * (front + depth / 2), end + s * (0.3 + (i + 0.5) * step), step - (0.5 if i < 2 else 0), depth, 6 + (k * 2 % 3) * 3,
                      -90 * sx, mats[k % 2], lit, seed + 200 + k + (50 if s > 0 else 0))
            y = lamp_gap / 2 if sx > 0 else lamp_gap
            while y < length:
                streetlamp(sx * lamp_x, end + s * y, 180 if sx > 0 else 0, cast=y <= lamp_gap)
                y += lamp_gap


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
    bpy.context.view_layer.update()
    C.merge_static()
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


def _with_v2(fn):
    def run():
        import props_v2 as V        # not at the top: props_v2 imports this module
        g = globals()
        old = {n: g[n] for n in V.EXPORTS if n in g}
        g.update({n: getattr(V, n) for n in V.EXPORTS})
        try:
            fn()
        finally:
            for n in V.EXPORTS:
                del g[n]
            g.update(old)
    return run


def loc(name, title, v2=False):
    """v2: while this location is built, P.sofa() and the others, and the doors and windows of wall(), come from props_v2."""
    def deco(fn):
        REG[name] = (_with_v2(fn) if v2 else fn, title)
        return fn
    return deco



# ------------------------------------------------------------------ extra materials (modern / diner)
LIB["wall_white"] = lambda: C.tex_paint((0.92, 0.92, 0.90), 210, 0.015)
LIB["glass_wall"] = lambda: _glazing((0.55, 0.68, 0.74), 222)
LIB["door_mat"] = lambda: _ribs((0.20, 0.19, 0.19), 223)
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


def paper(x, y, z, yaw=0.0, n=3, seed=1):
    """Untidy stack of A4 sheets, one closed shape. Single sheets a few mm above a table flicker under vertex snapping,
    so a stack is never thinner than 24 mm."""
    rr = _rnd.Random(seed)
    layers = max(3, n)
    t = 0.008 * layers
    rings = []
    for i in range(layers + 1):
        a = math.radians(rr.uniform(-9, 9))
        dx, dy = rr.uniform(-0.008, 0.008), rr.uniform(-0.008, 0.008)
        rings.append([(dx + sx * 0.105 * math.cos(a) - sy * 0.148 * math.sin(a), dy + sx * 0.105 * math.sin(a) + sy * 0.148 * math.cos(a), t * i / layers)
                      for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    F((x, y, z), yaw + rr.uniform(-12, 12), "paper").add("p", S.loft(rings), (0, 0, 0), "paper", smooth=0, ao=False)


def crumpled(x, y, z=0.0, seed=1):
    """Ball of waste paper."""
    r = 0.035 + 0.004 * (seed % 5)
    F((x, y, z), seed * 47 % 360, "waste").add("p", S.blob((r, r * 0.9, r * 0.8), seed, 0.35, 1), (0, 0, r * 0.7), "paper", smooth=0, ao=False)


def run_box(points, w, z0, z1, mat, name="Rail", collide=False):
    """Bar or panel of constant width along a polyline of (x, y) points, mitred at the corners: one closed piece per
    segment, and neighbours share their corner points."""
    pts = [Vector(p) for p in points]
    dirs = [(b - a).normalized() for a, b in zip(pts, pts[1:])]
    rings = []
    for i, p in enumerate(pts):
        d0, d1 = dirs[max(i - 1, 0)], dirs[min(i, len(dirs) - 1)]
        n0, n1 = Vector((-d0.y, d0.x)), Vector((-d1.y, d1.x))
        m = (n0 + n1) / (1 + n0.dot(n1)) * (w / 2)
        rings.append([(p.x + s * m.x, p.y + s * m.y, z) for s, z in ((-1, z0), (1, z0), (1, z1), (-1, z1))])
    for pair in zip(rings, rings[1:]):
        C.add_bmesh(uid(name), S.loft(pair), (0, 0, 0), M(mat), smooth=0, collide=collide)


def cable(x0, y0, x1, y1, z=0.0, mat="black", w=0.02):
    ln = math.hypot(x1 - x0, y1 - y0)
    ang = math.atan2(y1 - y0, x1 - x0)
    C.add_box(uid("Cable"), (ln, w, 0.012), ((x0 + x1) / 2, (y0 + y1) / 2, z + 0.008), M(mat), rot=(0, 0, ang))


def bar_rail(points, h=1.06, gap=0.13, mat="metal_dark", collide=True):
    """Balcony rail along (x, y) points: slim handrail (45 x 40 mm, top at h), foot rail, posts and upright bars."""
    run_box(points, 0.045, h - 0.04, h, mat, "HandRail")
    run_box(points, 0.030, 0.07, 0.10, mat, "Rail")
    for a, b in zip(points, points[1:]):
        a, b = Vector(a), Vector(b)
        ln, d = (b - a).length, (b - a).normalized()
        bays = max(1, round(ln / 1.2))
        n = bays * max(1, round(ln / bays / gap))
        bm = bmesh.new()
        for i in range(n + 1):
            post = i % (n // bays) == 0
            if i == n and b != Vector(points[-1]):
                continue                                         # the next side starts with this post
            r, p = 0.020 if post else 0.009, a + d * (ln * i / n)
            z0 = 0.0 if post else 0.09
            ring = [[bm.verts.new((p.x + sx * r, p.y + sy * r, z)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z in (z0, h - 0.02)]
            for k in range(4):
                bm.faces.new((ring[0][k], ring[0][(k + 1) % 4], ring[1][(k + 1) % 4], ring[1][k]))
        C.add_bmesh(uid("Rail"), bm, (0, 0, 0), M(mat), smooth=0)
        if collide:
            m = (a + b) / 2
            C.add_collider(uid("Rail"), (abs(b.x - a.x) + 0.06, abs(b.y - a.y) + 0.06, h), (m.x, m.y, h / 2))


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
        crumpled(rr.uniform(x0, x1), rr.uniform(y0, y1), z, seed * 50 + i)


def wall_stain(x, y, z, yaw=0.0, w=0.8, h=1.2, mat="wall_dirty"):
    f = F((x, y, z), yaw, "wstain")
    f.box("s", (w, 0.01, h), (0, 0, 0), mat)


def puddle(x, y, rx, ry, z=0.0):
    C.add_ellipsoid(uid("Puddle"), (rx, ry, 0.004), (x, y, z + 0.004), M("glass_dark"), segs=10, rings=3)


def manhole(x, y, r=0.45, z=0.0):
    C.add_cyl(uid("Manhole"), r, r, 0.02, (x, y, z + 0.012), M("metal_dark"), seg=10)


def sign_post(x, y, yaw=0.0, z=0.0, mat="plastic_blue"):
    f = F((x, y, z), yaw, "sign")
    f.cyl("pole", 0.03, 0.03, 1.97, (0, 0, 0.985), "metal_dark", seg=5)       # ends inside the plate, never behind its face
    f.box("plate", (0.5, 0.07, 0.5), (0, 0, 2.2), mat)


# Furniture, people, vehicles, trees and buildings live in furniture.py; importing it adds them to this module.
import furniture  # noqa: E402,F401
from backdrop import backdrop_city  # noqa: E402,F401
