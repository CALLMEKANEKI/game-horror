"""
Night city seen from a flat high up in an apartment block. Loaded at the end of props.py: call P.backdrop_city(...).

What moves away gets simpler: the own block and the tower across the street are solid (recessed windows, balconies, air
conditioners), the middle layer is boxes with painted facades, the skyline is flat fronts. Fog by distance and by height
(CFG["fog"]) fades them. Windows are never laid on top of a wall face, so vertex snapping cannot make them flicker.
Nothing here collides.
"""
import math
import random

import bmesh
import numpy as np
from mathutils import Vector

import common as C
import props as P
import shapes as S

N = C.SIZE
WARM, COOL, TV = (1.0, 0.76, 0.42), (0.80, 0.90, 1.0), (0.34, 0.52, 1.0)
DARK = (0.10, 0.12, 0.17)


# ------------------------------------------------------------------ textures (row 0 = top)
def _pane(img, kind, hue, what):
    """One 32 x 32 px window. kind: window | door | slot. what: things seen inside."""
    yy, xx = np.mgrid[0:32, 0:32]
    lit = hue is not None
    if lit:
        glow = 0.98 - 0.35 * (yy / 31.0) - 0.20 * np.abs(xx - 15.5) / 16
        img[:] = np.array(hue)[None, None, :] * glow[:, :, None]
        img[23:] *= 0.72
    else:
        img[:] = np.array(DARK)[None, None, :] * (1.15 - 0.5 * yy / 31.0)[:, :, None]
        img[(xx + yy > 26) & (xx + yy < 32)] *= 1.6                    # faint reflection of the street
    shade = 0.16 if lit else 0.6

    def fill(mask, k=shade):
        img[mask] *= k

    if "curtain" in what:
        side = (xx < 8 + (yy // 11)) | (xx > 24 - (yy // 13))
        img[side] = img[side] * np.where(xx[side] % 3 == 0, 0.38, 0.62)[:, None]
    if "drawn" in what:
        img[:] = img * np.where(xx % 4 < 1, 0.42, 0.66)[:, :, None]
    if "blind" in what:
        fill((yy % 3 == 0) & (yy < 22), 0.45)
    if "person" in what:
        fill((np.hypot(xx - 20, yy - 13) < 3.2) | ((np.abs(xx - 20) < 4.5 + (yy > 22)) & (yy > 16)))
    if "sitting" in what:
        fill((np.hypot(xx - 11, yy - 20) < 3) | ((np.abs(xx - 11) < 5) & (yy > 23)))
    if "plant" in what:
        fill((np.hypot((xx - 7) / 4.0, (yy - 20) / 5.0) < 1) | ((np.abs(xx - 7) < 2.5) & (yy > 23)), 0.3)
    if "lamp" in what:
        fill((np.abs(xx - 23) < 1) & (yy > 14), 0.4)
        img[(np.abs(xx - 23) < 3 + (yy - 12) * 0.5) & (yy > 9) & (yy < 15)] = np.array(hue) * 1.0
    if "shelf" in what:
        fill((xx > 20) & (yy > 7) & ((yy % 6 == 0) | (xx % 3 == 0)), 0.5)
    frame = np.array((0.30, 0.29, 0.30)) * (1.0 if lit else 0.75)
    edge = (xx < 2) | (xx > 29) | (yy < 2) | (yy > 29) | (np.abs(xx - 15.5) < 1)
    if kind == "window":
        edge |= (yy > 8) & (yy < 11)
    if kind == "slot":
        edge = (xx < 3) | (xx > 28) | (yy < 3) | (yy > 28)
    img[edge] = frame


CELLS = {"warm_curtain": ("window", WARM, "curtain lamp"), "warm_person": ("window", WARM, "curtain person"), "warm_plant": ("window", WARM, "plant shelf"),
         "warm_blind": ("window", (1.0, 0.66, 0.34), "blind"), "cool_shelf": ("window", COOL, "shelf plant"), "cool_person": ("window", COOL, "person blind"),
         "cool_curtain": ("window", COOL, "drawn"), "tv": ("window", TV, "sitting curtain"), "tv_plain": ("window", TV, "curtain plant"),
         "dark_a": ("window", None, "curtain"), "dark_b": ("window", None, "blind"), "door_warm": ("door", WARM, "curtain sitting"),
         "door_cool": ("door", COOL, "shelf person"), "door_dark": ("door", None, "curtain"), "stair": ("slot", (0.30, 0.36, 0.30), ""),
         "shop": ("door", (1.0, 0.86, 0.62), "shelf")}


def _atlas():
    img = np.zeros((N, N, 3))
    for i, (kind, hue, what) in enumerate(CELLS.values()):
        r, c = divmod(i, 4)
        _pane(img[r * 32:r * 32 + 32, c * 32:c * 32 + 32], kind, hue, what.split())
    return img + np.random.default_rng(400).normal(0, 0.012, (N, N, 1))


def _uv(cell):
    r, c = divmod(list(CELLS).index(cell), 4)
    e = 0.4 / N
    return c / 4 + e, 1 - (r + 1) / 4 + e, (c + 1) / 4 - e, 1 - r / 4 - e


def _panels(base, seed):
    """Concrete slabs of one storey: joints, a darker foot and thin rain marks (outside walls only)."""
    r = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:N, 0:N]
    k = 1 + (C.smooth(r, 32) - 0.5) * 0.30 + (C.smooth(r, 8) - 0.5) * 0.14 + r.normal(0, 0.02, (N, N))
    streak = np.repeat(r.normal(0, 0.05, (1, N)), N, 0) * np.clip(1.2 - yy / 70.0, 0, 1)
    k = k + streak - 0.16 * (yy > 118)
    k[(yy < 3) | (np.abs(xx - 64) < 1)] *= 0.62
    k[(yy >= 3) & (yy < 5)] *= 1.18
    return C.col(base)[None, None, :] * k[:, :, None]


def _facade(seed, hour, base, px=8, dim=1.0):
    """Painted front for the far layers: flats of 2-3 windows share one light, some columns are dark stairwells."""
    r = random.Random(seed)
    img = _panels(base, seed)
    n = N // px
    for f in range(n):
        img[f * px] *= 0.6
    c = 0
    while c < n:
        if r.random() < 0.16:                                    # stairs: a dark column with a dim slot now and then
            img[:, c * px:c * px + px] *= 0.6
            for f in range(n):
                if r.random() < 0.3:
                    img[f * px + 3:f * px + 5, c * px + 3:c * px + 5] = np.array((0.30, 0.34, 0.28)) * dim
            c += 1
            continue
        w = min(r.choice((2, 2, 3)), n - c)
        for f in range(n):
            on = r.random() < _busy(hour, f / n)
            hue = np.array(r.choice((WARM, WARM, WARM, (1.0, 0.66, 0.34), COOL, COOL, TV)))
            for k in range(w):
                here = on and r.random() < 0.82
                y, x = f * px, (c + k) * px
                img[y + 2:y + px - 2, x + 2:x + px - 1] = hue * r.uniform(0.65, 1.0) * dim if here else np.array(DARK) * 0.9
        c += w
    return img


def _busy(hour, up=0.5):
    """Share of the flats with a light on: most in the evening, few deep in the night."""
    table = ((18, 0.55), (20, 0.68), (22, 0.52), (24, 0.30), (26, 0.14), (29, 0.10), (31, 0.35))
    h = hour + 24 if hour < 12 else hour
    for (a, p), (b, q) in zip(table, table[1:]):
        if a <= h <= b:
            return (p + (q - p) * (h - a) / (b - a)) * (0.85 + 0.3 * up)
    return 0.3


def _road(cars, seed):
    """24 m of a 12 m wide street from above (u along, v across): lamp pools, dashes, blurred lights of traffic."""
    r = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:N, 0:N]
    u, v = xx / N, yy / N
    img = C.col((0.17, 0.17, 0.20))[None, None, :] * (1 + (C.smooth(r, 16) - 0.5) * 0.4 + r.normal(0, 0.03, (N, N)))[:, :, None]
    img[(yy < 9) | (yy > 118)] *= 1.5
    img[(np.abs(yy - 63.5) < 1.2) & (xx % 32 < 16)] = (0.50, 0.50, 0.46)
    for cu, cv in ((0.75, 0.0), (0.25, 1.0)):
        d = np.hypot((u - cu) * 2.0, (v - cv) * 1.15)
        img += np.exp(-(d / 0.33) ** 2)[:, :, None] * C.col((0.85, 0.58, 0.28))[None, None, :]
    if cars:
        for lane, hue, a, b in ((0.30, (1.0, 0.16, 0.10), 0.12, 0.80), (0.36, (1.0, 0.16, 0.10), 0.20, 0.86),
                                (0.68, (1.0, 0.95, 0.80), 0.18, 0.92), (0.74, (1.0, 0.95, 0.80), 0.10, 0.84)):
            along = np.clip((u - a) / 0.25, 0, 1) * np.clip((b - u) / 0.25, 0, 1)
            img += (np.exp(-((v - lane) / 0.014) ** 2) * along + 0.25 * np.exp(-((v - lane) / 0.05) ** 2) * along)[:, :, None] * C.col(hue)[None, None, :]
    return img


def _blocks():
    """Courtyards and roofs between the streets, 40 m a side: dark, with paths, trees and a few small lights."""
    r = np.random.default_rng(420)
    img = C.col((0.11, 0.12, 0.15))[None, None, :] * (1 + (C.smooth(r, 32) - 0.5) * 0.9 + (C.smooth(r, 8) - 0.5) * 0.5)[:, :, None]
    yy, xx = np.mgrid[0:N, 0:N]
    img[(np.abs(yy - 40) < 2) | (np.abs(xx - 90) < 2)] = (0.22, 0.21, 0.22)
    for _ in range(26):
        d = np.hypot(xx - r.integers(0, N), yy - r.integers(0, N))
        img[d < r.uniform(3, 6)] *= np.array((0.55, 0.75, 0.55))
    for _ in range(9):
        d = np.hypot(xx - r.integers(8, N - 8), yy - r.integers(8, N - 8))
        img += np.exp(-(d / 5.0) ** 2)[:, :, None] * C.col((0.75, 0.50, 0.24))[None, None, :]
    return img


def _rail_front():
    """Balcony front of the neighbours: painted bars over a dark gap."""
    r = np.random.default_rng(421)
    yy, xx = np.mgrid[0:N, 0:N]
    k = np.where(xx % 8 < 3, 0.42, 0.13)
    k = np.where((yy < 10) | (yy > 116), 0.46, k) + (C.smooth(r, 16) - 0.5) * 0.08
    return C.col((0.80, 0.84, 0.92))[None, None, :] * k[:, :, None]


def _aircon():
    r = np.random.default_rng(422)
    yy, xx = np.mgrid[0:N, 0:N]
    d = np.hypot(xx - 50, yy - 64)
    k = np.where(d < 46, np.where((d.astype(int) % 7 < 2) | (d < 9), 0.55, 0.16), 0.72)
    k = np.where((xx > 100) & (yy % 9 < 3), 0.30, k) + (C.smooth(r, 16) - 0.5) * 0.10
    return C.col((0.92, 0.92, 0.88))[None, None, :] * k[:, :, None]


# ------------------------------------------------------------------ faces collected per object and material
class _Shell:
    def __init__(self):
        self.faces = {}

    def quad(self, part, mat, pts, normal, uv=None):
        self.faces.setdefault((part, mat), []).append(([Vector(p) for p in pts], Vector(normal), uv))

    def box(self, part, mat, lo, hi, sides="xXyYzZ", uv=None):
        """Only the listed sides: x = the face looking to -X, X = to +X ... uv: draw 0..1 over each side."""
        for s in sides:
            k = "xyz".index(s.lower())
            a, b = [i for i in range(3) if i != k]
            pts = []
            for i, j in ((0, 0), (1, 0), (1, 1), (0, 1)):
                p = [0.0, 0.0, 0.0]
                p[k] = hi[k] if s.isupper() else lo[k]
                p[a], p[b] = (lo[a], hi[a])[i], (lo[b], hi[b])[j]
                pts.append(p)
            n = [0, 0, 0]
            n[k] = 1 if s.isupper() else -1
            self.quad(part, mat, pts, n, uv)

    def build(self, tiles):
        for (part, mat), faces in self.faces.items():
            bm = bmesh.new()
            layer = bm.loops.layers.uv.new("UVMap")
            keep = bm.faces.layers.int.new("keep_uv")
            at = {}
            for pts, normal, uv in faces:
                vs = []
                for p in pts:
                    key = tuple(round(c, 3) for c in p)
                    if key not in at:
                        at[key] = bm.verts.new(p)
                    vs.append(at[key])
                if len(set(vs)) < 4 or bm.faces.get(vs):
                    continue
                fc = bm.faces.new(vs)
                fc.normal_update()
                if uv:
                    fc[keep] = 1
                    co = uv if len(uv) == 4 and not isinstance(uv[0], (int, float)) else ((uv[0], uv[1]), (uv[2], uv[1]), (uv[2], uv[3]), (uv[0], uv[3]))
                    spot = dict(zip(vs, co))
                    for lp in fc.loops:
                        lp[layer].uv = spot[lp.vert]
                if fc.normal.dot(normal) < 0:
                    fc.normal_flip()
            obj = C.add_bmesh(P.uid("Backdrop") + "_%s_%s" % (part, mat), bm, (0, 0, 0), P.M(mat), tile=tiles.get(mat, 2.0), smooth=0)
            C.shade(obj, 0.0, False)
            obj["keep"] = True


def _front(sh, part, wall, origin, u, out, columns, z0, storey, floors, pick, depth=0.22):
    """A wall with recessed windows. columns: [(from, to, (win_from, win_to, z_from, z_to) or None), ...] along u.
    pick(floor, column) -> cell name, None = blank wall, "" = leave the whole field open. Wall, reveals and panes share points."""
    o, u, out = Vector(origin), Vector(u), Vector(out)
    heights = sorted({0.0, storey} | {z for c in columns if c[2] for z in c[2][2:]})

    def pt(a, z, d=0.0):
        return o + u * a + Vector((0, 0, z)) - out * d

    for f in range(floors):
        zb = z0 + f * storey
        for c, (a0, a1, win) in enumerate(columns):
            cell = pick(f, c)
            if cell == "":
                continue
            name = part if isinstance(part, str) else part[c]
            cuts = [a0, a1] if not win else [a0, win[0], win[1], a1]
            for i in range(len(cuts) - 1):
                for j in range(len(heights) - 1):
                    p, q, lo, hi = cuts[i], cuts[i + 1], heights[j], heights[j + 1]
                    if cell and win and i == 1 and win[2] - 1e-6 <= lo and hi <= win[3] + 1e-6:
                        continue
                    uv = (p / storey, lo / storey, q / storey, hi / storey)
                    sh.quad(name, wall, (pt(p, zb + lo), pt(q, zb + lo), pt(q, zb + hi), pt(p, zb + hi)), out, uv)
            if not (cell and win):
                continue
            p, q, lo, hi = win
            ring = [(p, lo), (q, lo), (q, hi), (p, hi)]
            sh.quad(name, "night_windows", [pt(a, zb + z, depth) for a, z in ring], out, _uv(cell))
            mid = pt((p + q) / 2, zb + (lo + hi) / 2)
            zs = [z for z in heights if lo - 1e-6 <= z <= hi + 1e-6]
            for x in (p, q):
                for l, h in zip(zs, zs[1:]):
                    a = pt(x, zb + l)
                    sh.quad(name, wall, (a, pt(x, zb + h), pt(x, zb + h, depth), pt(x, zb + l, depth)), (mid - a).project(u))
            for z in (lo, hi):
                sh.quad(name, wall, (pt(p, zb + z), pt(q, zb + z), pt(q, zb + z, depth), pt(p, zb + z, depth)), (0, 0, 1 if z == lo else -1))


def _flats(rnd, hour, floors, homes, doors, stairs, shops=False):
    """Light plan: homes = [(columns), ...]. All lit windows of one home on one floor share the hue."""
    plan = {}
    for f in range(floors):
        for home in homes:
            on = rnd.random() < _busy(hour, f / max(1, floors))
            hue = rnd.choice(("warm", "warm", "warm", "cool", "cool", "tv"))
            for c in home:
                here = on and rnd.random() < 0.80
                if c in doors:
                    plan[f, c] = {"warm": "door_warm", "cool": "door_cool"}.get(hue, "door_dark") if here else "door_dark"
                elif here:
                    plan[f, c] = rnd.choice({"warm": ("warm_curtain", "warm_person", "warm_plant", "warm_blind"), "cool": ("cool_shelf", "cool_person", "cool_curtain"),
                                             "tv": ("tv", "tv_plain")}[hue])
                else:
                    plan[f, c] = rnd.choice(("dark_a", "dark_b"))
                if shops and f == 0:
                    plan[f, c] = "shop"
        for c in stairs:
            plan[f, c] = "stair" if rnd.random() < 0.75 else None
    return plan


def _balcony(sh, part, x0, x1, y, z, depth, rail=True):
    """Balcony of somebody else, hanging on a wall that faces -Y."""
    sh.box(part, "tower_wall", (x0, y - depth, z - 0.16), (x1, y, z), "xXyzZ")
    if rail:
        lo, hi = (x0 + 0.03, y - depth + 0.03, z), (x1 - 0.03, y, z + 1.0)
        w, d = (x1 - x0) / 2.6, depth / 2.6
        sh.box(part, "night_rail", lo, hi, "y", (0, 0, w, 1))
        sh.box(part, "night_rail", lo, hi, "xX", (0, 0, d, 1))
        t = 0.05                                                 # inner side and top, so it has a thickness
        sh.quad(part, "night_rail", ((lo[0], lo[1] + t, z), (hi[0], lo[1] + t, z), (hi[0], lo[1] + t, hi[2]), (lo[0], lo[1] + t, hi[2])), (0, 1, 0), (0, 0, w, 1))
        sh.quad(part, "metal_dark", ((lo[0], lo[1], hi[2]), (hi[0], lo[1], hi[2]), (hi[0], lo[1] + t, hi[2]), (lo[0], lo[1] + t, hi[2])), (0, 0, 1))


def _aircon_box(sh, part, x, y, z, side="y"):
    """Outdoor unit on a wall facing -Y (side y) or -X (side x); (x, y) lies on the wall, z is its underside."""
    if side == "y":
        lo, hi = (x - 0.42, y - 0.34, z), (x + 0.42, y - 0.04, z + 0.58)
        sh.box(part, "night_aircon", lo, hi, "y", (0, 0, 1, 1))
        sh.box(part, "metal", lo, hi, "xXzZ")
    else:
        lo, hi = (x - 0.34, y - 0.42, z), (x - 0.04, y + 0.42, z + 0.58)
        sh.box(part, "night_aircon", lo, hi, "x", (0, 0, 1, 1))
        sh.box(part, "metal", lo, hi, "yYzZ")


def _window(a, b, w, lo=0.95, hi=2.45):
    m = (a + b) / 2
    return (a, b, (m - w / 2, m + w / 2, lo, hi))


def _own_block(sh, rnd, hour, floor, storey, flat, bal):
    """The block the flat belongs to: the wall left and right of it, above and below, with the neighbours' balconies."""
    (x0, x1), (bx0, bx1, by) = flat, bal
    below, above = floor - 1, 5
    y, s = -0.06, 1.2                       # the face hides inside the thickness of the flat's own wall
    e = x1 + s                              # here the next stairwell sticks out by 3.4 m
    cols = [_window(-14.0, -10.8, 1.6), _window(-10.8, -7.4, 1.6), (-7.4, -2.6, (-6.3, -3.7, 0.0, 2.45)), (-2.6, x0 + 0.06, None),
            _window(x0 + 0.06, bx0, 1.8, 0.95, 2.45), (bx0, x1 + 0.06, (7.2, 9.8, 0.0, 2.45)), (x1 + 0.06, e, None)]
    parts = ["ownW", "ownW", "ownW", "ownW", "ownM", "ownM", "ownE"]
    plan = _flats(rnd, hour, below + above + 1, [(0, 1, 2), (4, 5)], (2, 5), ())
    home = below
    plan[home, 2], plan[home, 1] = "door_warm", "warm_plant"
    _front(sh, parts, "tower_wall", (0, y, 0), (1, 0, 0), (0, -1, 0), cols, -below * storey, storey, below + above + 1,
           lambda f, c: "" if f == home and c in (4, 5) else plan.get((f, c)))
    sh.box("ownM", "tower_wall", (x0 + 0.06, y, 3.44), (x1 + 0.06, y + 0.01, storey), "y")
    for f in range(-below, above + 1):
        z = f * storey
        if f:
            _balcony(sh, "ownM", bx0, bx1, y, z, -by + y, True)
        if f:
            _balcony(sh, "ownW", -7.0, -2.8, y, z, 1.7)
        if rnd.random() < 0.7 or f == 0:
            _aircon_box(sh, "ownW", -1.5, y, z + 0.75)
        if rnd.random() < 0.6:
            _aircon_box(sh, "ownW", -9.1, y, z + 0.2)
    # the stairwell of the next flats: a side wall you can almost touch
    side = [(0.06, 1.25, None), (1.25, 3.4, (1.75, 2.75, 1.05, 2.15))]
    lit = _flats(rnd, hour, below + above + 1, [(1,)], (), ())
    lit[home, 1] = "cool_curtain"
    _front(sh, "ownE", "tower_wall", (e, 0, 0), (0, -1, 0), (-1, 0, 0), side, -below * storey, storey, below + above + 1, lambda f, c: lit.get((f, c)))
    for f in range(-below, above + 1):
        if rnd.random() < 0.6 or f == 0:
            _aircon_box(sh, "ownE", e, -2.25, f * storey + 0.28, "x")
    zs = [-below * storey + i * storey for i in range(below + above + 2)]
    f0 = P.F((0, 0, 0), 0, "Backdrop")
    for i, (py, r) in enumerate(((-0.42, 0.055), (-0.66, 0.035), (-3.05, 0.055))):
        f0.add("pipe%d" % i, S.tube([(e - 0.09, py, z) for z in zs], r, 6), (0, 0, 0), "metal_rust" if i == 1 else "metal", ao=False)["keep"] = True
    for i, (a, b, sag) in enumerate((((-7.2, -1.95, 3.30), (e, -2.2, 3.05), 0.45), ((e - 0.03, -0.9, 6.0), (e - 0.03, -2.9, 2.6), 0.5))):
        f0.add("cable%d" % i, S.tube(S.arc(a, b, (0, 0, -sag), 9), 0.012, 4), (0, 0, 0), "black", ao=False)["keep"] = True


def _neighbour(sh):
    """The balcony next door, on the same floor: lamp, washing on a line, a plant."""
    sh.box("ownW", "tower_wall", (-7.0, -1.76, -0.16), (-2.8, -0.06, 0.0), "xXyzZ")
    P.bar_rail(((-6.95, -0.10), (-6.95, -1.70), (-2.85, -1.70), (-2.85, -0.10)), collide=False, gap=0.20)
    f = P.F((-3.20, -0.06, 2.05), 0, "Backdrop")
    f.add("lamp", S.box((0.16, 0.12, 0.22), 0.02), (0, -0.07, 0), "lamp_glow", ao=False)
    P.light((-3.4, -0.9, 1.95), (1.0, 0.78, 0.48), 1.8, 3.4)
    f.add("line", S.tube(S.arc((-3.97, -1.25, -0.10), (0.13, -1.25, -0.10), (0, 0, -0.06), 5), 0.008, 4), (0, 0, 0), "white", ao=False)
    for i, (x, w, h, mat) in enumerate(((-3.3, 0.55, 0.72, "cloth_white"), (-2.55, 0.42, 0.85, "cloth_blue"), (-1.85, 0.62, 0.60, "cloth_red"), (-1.1, 0.40, 0.70, "cloth_white"))):
        def fn(u, v, x=x, w=w, h=h, i=i):
            return (x + (u - 0.5) * w * (1 - 0.10 * v), -1.25 + 0.035 * math.sin(u * 7 + i) * v, -0.14 - h * v)
        f.add("wash%d" % i, S.sheet(fn, 4, 2, 0.018), (0, 0, 0), mat, ao=False)
    P.plant(-6.5, -1.25, 0.9, "wood_red", spread=0.34)


def _tower(sh, rnd, hour, x0, x1, y, ground, storey, floors):
    """The block across the street: front to +Y and the side to +X."""
    bays = "WDWSWDDW"
    bw = (x1 - x0) / len(bays)
    cols = []
    for i, b in enumerate(bays):                 # u runs to -X, so that the front reads left to right from the flat
        a = i * bw
        cols.append((a, a + bw, (a + 0.35, a + bw - 0.35, 0.0, 2.35)) if b == "D" else _window(a, a + bw, 0.8 if b == "S" else 1.7, 0.95, 2.35))
    plan = _flats(rnd, hour, floors, [(0, 1, 2), (4, 5), (6, 7)], (1, 5, 6), (3,), shops=True)
    _front(sh, "tower", "tower_wall", (x1, y, 0), (-1, 0, 0), (0, 1, 0), cols, ground, storey, floors, lambda f, c: plan.get((f, c)))
    for f in range(1, floors):
        z = ground + f * storey
        for c in (1, 5, 6):
            a, b = x1 - (c + 1) * bw + 0.12, x1 - c * bw - 0.12
            d = 1.25
            sh.box("tower", "tower_wall", (a, y, z - 0.15), (b, y + d, z), "xXYzZ")
            sh.box("tower", "night_rail", (a + 0.03, y, z), (b - 0.03, y + d - 0.03, z + 1.0), "Y", (0, 0, 0.9, 1))
            sh.box("tower", "night_rail", (a + 0.03, y, z), (b - 0.03, y + d - 0.03, z + 1.0), "xX", (0, 0, 0.45, 1))
            sh.box("tower", "metal_dark", (a + 0.03, y + d - 0.12, z + 0.99), (b - 0.03, y + d - 0.03, z + 1.0), "yZ")
            if rnd.random() < 0.35:                              # washing or a cupboard above the rail
                k = rnd.uniform(a + 0.3, b - 1.1)
                sh.box("tower", rnd.choice(("cloth_white", "cloth_blue", "cloth_red", "wood_light")), (k, y + d - 0.45, z + 0.7), (k + rnd.uniform(0.4, 0.8), y + d - 0.25, z + rnd.uniform(1.4, 1.8)), "xXyYZ")
        for c in (0, 2, 4, 7):
            if rnd.random() < 0.55:
                x = x1 - (c + 0.5) * bw + rnd.choice((-0.5, 0.5))
                lo, hi = (x - 0.42, y + 0.04, z + 0.18), (x + 0.42, y + 0.36, z + 0.76)
                sh.box("tower", "night_aircon", lo, hi, "Y", (0, 0, 1, 1))
                sh.box("tower", "metal", lo, hi, "xXzZ")
    side = [(0.0, 3.2, None), _window(3.2, 6.0, 0.8), _window(6.0, 9.2, 1.6), (9.2, 12.0, None)]
    lit = _flats(rnd, hour, floors, [(2,)], (), (1,))
    _front(sh, "towerE", "tower_wall", (x1, y, 0), (0, -1, 0), (1, 0, 0), side, ground, storey, floors, lambda f, c: lit.get((f, c)))
    top = ground + floors * storey
    sh.box("tower", "tower_wall", (x0 + 5, y - 8, top), (x0 + 11, y - 3, top + 3), "XY")
    sh.box("tower", "metal_dark", (x0 + 8, y - 5, top + 3), (x0 + 8.15, y - 4.85, top + 8), "xXY")
    sh.box("tower", "blink_red", (x0 + 7.9, y - 5.1, top + 8), (x0 + 8.25, y - 4.75, top + 8.35))


def _streets(sh, ground, reach):
    """Ground cut on one grid: the street below (y -19..-7), a street running away (x 14..26), dark blocks between."""
    def cuts(lo, hi, marks, step):
        out = sorted({lo, hi, *marks})
        return sorted({round(a + (b - a) * i / n, 3) for a, b in zip(out, out[1:]) for n in [max(1, math.ceil((b - a) / step - 1e-6))] for i in range(n + 1)})
    ends = 24 * math.ceil(reach / 24)
    xs, ys = cuts(-ends, ends, (14.0, 26.0, *range(-ends, ends, 24)), 24), cuts(-ends - 19, -0.06, (-19.0, -7.0), 24)
    for xa, xb in zip(xs, xs[1:]):
        for ya, yb in zip(ys, ys[1:]):
            mx, my = (xa + xb) / 2, (ya + yb) / 2
            pts = ((xa, ya, ground), (xb, ya, ground), (xb, yb, ground), (xa, yb, ground))
            if -19 < my < -7:
                mat, uv = ("road_trail" if (int(xa // 24) % 3 != 1) else "road_night"), [((p[0]) / 24, (p[1] + 19) / 12) for p in pts]
            elif 14 < mx < 26 and my < -19:
                mat, uv = ("road_trail" if (int(ya // 24) % 2) else "road_night"), [((p[1] + 19) / 24, (p[0] - 14) / 12) for p in pts]
            else:
                mat, uv = "night_blocks", [(p[0] / 40, p[1] / 40) for p in pts]
            sh.quad("ground", mat, pts, (0, 0, 1), uv)
    for k in range(-3, 4):                       # lamps stand over the painted pools
        for x, y, d in ((24 * k + 18, -19.4, 1), (24 * k + 6, -6.6, -1)):
            if 13 < x < 27 and y < -19:
                continue
            sh.box("ground", "metal_dark", (x - 0.08, y - 0.08, ground), (x + 0.08, y + 0.08, ground + 7), "xXyY")
            a, b = sorted((y, y + d * 1.8))
            sh.box("ground", "metal_dark", (x - 0.06, a, ground + 6.95), (x + 0.06, b, ground + 7.1))
            sh.box("ground", "lamp_glow", (x - 0.28, y + d * 1.8 - 0.3, ground + 6.75), (x + 0.28, y + d * 1.8 + 0.3, ground + 6.94))
    for i, x in enumerate((-31.0, -9.5, 1.5, 11.0, 33.0)):       # parked along the near kerb
        z, mat = ground + 0.35, ("car_red", "car_white", "car_blue", "car_white", "car_red")[i]
        sh.box("ground", mat, (x - 2.1, -9.0, z), (x + 2.1, -7.4, z + 0.5), "xXyYZ")
        sh.box("ground", "glass_dark", (x - 1.1, -8.85, z + 0.5), (x + 1.0, -7.55, z + 1.0), "xXyY")
        sh.box("ground", mat, (x - 1.1, -8.85, z + 0.5), (x + 1.0, -7.55, z + 1.0), "Z")


def _polar(centre, deg, r):
    a = math.radians(deg)
    return centre[0] + r * math.sin(a), centre[1] - r * math.cos(a)


def _middle(sh, rnd, centre, ground, density):
    """60 to 120 m away, lower than the tower across the street."""
    count = int(round(20 * density))
    for i in range(count):
        deg = -82 + 164 * (i + rnd.uniform(0.2, 0.8)) / count
        x, y = _polar(centre, deg, (66, 92, 112)[i % 3] + rnd.uniform(-6, 7))
        w, d, h = rnd.uniform(15, 25), rnd.uniform(11, 16), rnd.uniform(14, 27) + (7 if i % 5 == 0 else 0)
        y = min(y, -26 - d / 2)
        if x - w / 2 < 27 and x + w / 2 > 13:                    # keep the street that runs away open
            x = 27.5 + w / 2 if x > 20 else 12.5 - w / 2
        mat = "night_front_%s" % "abc"[i % 3]
        lo, hi = (x - w / 2, y - d / 2, ground), (x + w / 2, y + d / 2, ground + h)
        u0, v0 = rnd.randrange(16) / 16, rnd.randrange(16) / 16
        cell = 2.9 * 16                                          # metres per texture: 16 windows, 16 floors
        sh.box("mid", mat, lo, hi, "Y", (u0, v0, u0 + round(w / 2.9) / 16, v0 + round(h / 2.9) / 16))
        near = "x" if x > centre[0] else "X"
        sh.box("mid", mat, lo, hi, near, (u0 + 0.5, v0, u0 + 0.5 + round(d / cell * 16) / 16, v0 + round(h / 2.9) / 16))
        sh.box("mid", "tower_wall", lo, hi, "Z")
        a = x + rnd.uniform(-w / 4, w / 4)
        sh.box("mid", "tower_wall", (a - 2, y - 2, hi[2]), (a + 2, y + 2, hi[2] + rnd.uniform(1.6, 3.2)), "xXY")
        if i % 6 == 2:
            sh.box("mid", "blink_slow", (a - 0.35, y - 0.35, hi[2] + 5), (a + 0.35, y + 0.35, hi[2] + 5.7))
            sh.box("mid", "metal_dark", (a - 0.1, y - 0.1, hi[2]), (a + 0.1, y + 0.1, hi[2] + 5), "xXY")


def _skyline(sh, rnd, centre, ground, density):
    """Two rows of flat fronts at 165 and 215 m, a few towers with a red light."""
    for row, (r, low, high) in enumerate(((165, 26, 44), (215, 38, 66))):
        count = int(round(26 * density))
        for i in range(count):
            deg = -89 + 178 * (i + rnd.uniform(0.25, 0.75)) / count
            x, y = _polar(centre, deg, r + rnd.uniform(-8, 8))
            w, h = rnd.uniform(16, 32), rnd.uniform(low, high)
            tall = row == 1 and i % 5 == 2
            if tall:
                w, h = w * 0.7, h * 1.5
            a = math.radians(deg)
            along, out = Vector((math.cos(a), math.sin(a), 0)) * (w / 2), Vector((-math.sin(a), math.cos(a), 0))
            c, up = Vector((x, y, ground)), Vector((0, 0, h))
            u0, v0 = rnd.randrange(32) / 32, rnd.randrange(32) / 32
            sh.quad("far", "night_skyline", (c - along, c + along, c + along + up, c - along + up), out, (u0, v0, u0 + round(w / 2.6) / 32, v0 + round(h / 3.0) / 32))
            if tall:
                p = c + up + Vector((0, 0, 3.0))
                sh.box("far", "blink_red" if i % 2 else "blink_slow", p - Vector((0.8, 0.8, 0.8)), p + Vector((0.8, 0.8, 0.8)))


def backdrop_city(floor=9, distance=21.0, density=1.0, hour=22.0, flat=(0.0, 12.0), balcony=(5.0, 12.0, -1.8), storey=3.7, seed=9):
    """City at night around a flat whose floor is z = 0 and whose balcony looks to -Y.

    floor: storey of the flat (1 = street level), the street lies (floor - 1) * storey below it.
    distance: from the balcony rail to the block across the street. density: amount of buildings in the far layers.
    hour: 0-24, decides how many windows are lit. flat: x range of the flat. balcony: x from, x to, outer y.
    storey: floor to floor in this block, ceiling height plus slab."""
    rnd = random.Random(seed)
    ground = -(floor - 1) * storey
    P.LIB.update({"night_windows": _atlas, "tower_wall": lambda: _panels((0.50, 0.49, 0.50), 401), "road_night": lambda: _road(False, 402), "road_trail": lambda: _road(True, 403),
                  "night_blocks": _blocks, "night_rail": _rail_front, "night_aircon": _aircon,
                  "night_front_a": lambda: _facade(411, hour, (0.24, 0.24, 0.30)), "night_front_b": lambda: _facade(412, hour, (0.28, 0.25, 0.26)),
                  "night_front_c": lambda: _facade(413, hour, (0.20, 0.23, 0.30)), "night_skyline": lambda: _facade(414, hour, (0.20, 0.21, 0.28), 4, 1.0),
                  "blink_red": lambda: C.tex_flat((1.0, 0.03, 0.02), 415, 0.01), "blink_slow": lambda: C.tex_flat((1.0, 0.04, 0.02), 416, 0.01)})
    for name in ("night_windows", "road_night", "road_trail", "night_blocks", "night_front_a", "night_front_b", "night_front_c", "night_skyline", "blink_red", "blink_slow"):
        P.EMIT[name] = 1.0
    sh = _Shell()
    _own_block(sh, rnd, hour, floor, storey, flat, balcony)
    _neighbour(sh)
    y = balcony[2] - distance
    _tower(sh, rnd, hour, -14.0, 8.0, y, ground, 3.2, max(8, int(round((18 - ground) / 3.2))))
    centre = ((balcony[0] + balcony[1]) / 2, balcony[2])
    _streets(sh, ground, 240)
    _middle(sh, rnd, centre, ground, density)
    _skyline(sh, rnd, centre, ground, density)
    sh.build({"metal": 1.0, "metal_dark": 1.0})
    # night haze: starts outside the flat, thickens with the distance and towards the street
    haze = [0.215, 0.185, 0.215]
    P.CFG["fog"] = {"color": haze, "density": 1.0, "begin": 15.0, "end": 330.0, "curve": 0.80, "height": -7.0, "height_density": round(1.05 / -(ground + 7.0), 4) if ground < -8 else 0.0}
    P.CFG["sky"] = {"top": [0.030, 0.036, 0.070], "horizon": [0.330, 0.235, 0.215], "curve": 0.13, "ground": haze}
