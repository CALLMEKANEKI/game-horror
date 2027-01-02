"""
Layout checker for the data-driven locations. Read only: runs the builder functions in memory, never exports.
Not covered: L02 (build_beatrice_room.py) and L04 (build_car_interior.py), they have their own scripts.

    blender -b --python-exit-code 1 -P tools\\check_overlap.py -- --selftest
    blender -b --python-exit-code 1 -P tools\\check_overlap.py -- --out blender\\previews\\overlap.txt [id ...]

Reports, in Blender metres:
  VAT-VAT      two props whose surfaces really cross, deeper than 2.5 cm
  XUYEN-TUONG  a prop goes more than 2.5 cm into a wall ("LO RA" = it comes out on the other side)
  LOI-DI       a passage narrower than 1.0 m between two open areas that the player can walk between
  O-CUA        less than 0.9 m free in a doorway or within 0.6 m in front of it
  KHONG-TOI    an interact marker the player cannot get close to, or a blocked spawn
  CO-CHU-Y     contact that is part of the design (see ON_PURPOSE); listed, not counted as an error

Passages and reach use the VISIBLE shapes plus colliders, on the ground floor only. A narrow gap that has a wider way
around it is not reported.
"""
import math
import os
import re
import sys
import tempfile
import time

sys.dont_write_bytecode = True
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(ROOT, "blender", "scripts"))

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import common as C
import props as P
import locs_ch1, locs_ch2, locs_ch3, locs_ch4  # noqa: E401,F401  (register builders)

DEPTH = 0.025         # ignore contacts shallower than this
AISLE = 1.0           # docs/ART-BIBLE.md
DOORWAY = 0.9
TOL = 0.02            # a door frame eats 1 cm of the nominal width
APPROACH = 0.6        # free depth wanted in front of a doorway
BAND = (0.25, 1.7)    # heights that stop a walking player (lower: steps, shoes, paper)
BODY = 0.6            # player capsule diameter (player.gd)
REACH = 1.3           # player.gd interact_distance, measured from the eyes to the E box
EYE, EBOX = 1.6, (0.3, 0.5)   # eye height; half width and half height of the box in location_scene.gd
OPEN_AREA = 0.25      # m2 of standing room that makes a spot an "open area"
KINDS = ("VAT-VAT", "XUYEN-TUONG", "LOI-DI", "O-CUA", "KHONG-TOI")
NOTE = "CO-CHU-Y"
STAIRS = "Stair|StairPanel|StairSlope|StairHead|Landing|Baluster|Newel|Rail"
RAILS, TREES, FLESH = "GlassRail|HandRail|Handrail|ChromeRail|Rail|fence", "pine|tree|Flower", "Mass|Blob"
ON_PURPOSE = [(re.compile("^(%s)$" % a), re.compile("^(%s)$" % b)) for a, b in (
    (RAILS, RAILS), (STAIRS, STAIRS), (RAILS, "Wall|pillar"), ("pillar", "Wall"), (TREES, TREES), (FLESH, FLESH),
    ("GirlHead", "person"), ("basin", "counter"), ("Backdrop", "Wall"))]
LEAF = re.compile(r"^door\d+_(slab|p-?\d|knob)")

walls, openings, floors = {}, [], set()


def on_purpose(a, b):
    """Parts that are meant to touch, or something standing inside a glass case."""
    ka, kb = a.tag.rstrip("0123456789"), b.tag.rstrip("0123456789")
    if any((x.match(ka) and y.match(kb)) or (x.match(kb) and y.match(ka)) for x, y in ON_PURPOSE):
        return True
    return any(g.glass and (o.lo >= g.lo).all() and (o.hi <= g.hi).all() for g, o in ((a, b), (b, a)))


# ---------------------------------------------------------------- run a builder without touching the project
def _plain_materials(textures, emissive=None):
    for name in textures:
        C.ctx.materials[name] = bpy.data.materials.new(name)


def _names():
    return {o.name for o in bpy.data.objects}


_wall, _slab, _ground = P.wall, P.slab, P.ground


def _rec_wall(axis, fixed, a, b, h, mat, ops=(), t=0.12, z0=0.0, glow="sky_glow", heights=()):
    before = _names()
    _wall(axis, fixed, a, b, h, mat, ops, t, z0, glow)
    # The wall is one mesh with holes. The checks below want convex pieces, so test it as one box per run of solid cells.
    for n in _names() - before:
        if n.startswith("Wall"):
            bpy.data.objects.remove(bpy.data.objects[n])
    xs, zs, solid = P.wall_grid(a, b, h, ops)
    for i in range(len(xs) - 1):
        j = 0
        while j < len(zs) - 1:
            k = j
            while solid(i, k):
                k += 1
            if k > j:
                mid, size = [(xs[i] + xs[i + 1]) / 2, fixed], [xs[i + 1] - xs[i], t]
                if axis == "y":
                    mid.reverse()
                    size.reverse()
                o = C.add_box(P.uid("Wall"), (*size, zs[k] - zs[j]), (*mid, z0 + (zs[j] + zs[k]) / 2), P.M(mat), collide=True)
                walls[o.name] = (axis, fixed, t)
            j = max(k, j + 1)
    for op in ops:
        if op[4] in ("door", "gap") and op[2] <= 0.3 and op[3] >= 1.8:
            openings.append((axis, fixed, t, z0, op[0], op[1], op[4]))


def _rec_floor(fn):
    def run(*args, **kw):
        before = _names()
        fn(*args, **kw)
        floors.update(_names() - before)
    return run


C.make_textures = _plain_materials
C.shade = lambda obj, *a, **k: obj          # vertex colours do not matter here
P.wall, P.slab, P.ground = _rec_wall, _rec_floor(_slab), _rec_floor(_ground)


class Part:
    def __init__(self, o):
        self.name = o.name.split("-col")[0]
        self.tag = self.name.split("_")[0].split(".")[0]
        self.hidden = "-colonly" in o.name
        m = o.matrix_world
        self.v = np.array([m @ v.co for v in o.data.vertices])
        self.polys = [tuple(p.vertices) for p in o.data.polygons]
        self.lo, self.hi = self.v.min(0), self.v.max(0)
        r = np.array(m.to_3x3().normalized())
        n = np.array([r @ np.array(p.normal) for p in o.data.polygons])
        n = n[np.abs(n).sum(1) > 0.5]
        n[(n * (1, 1.01, 1.02)).sum(1) < 0] *= -1
        n = np.unique(np.round(n, 2), axis=0)
        self.frame = r.T
        self.axes = np.vstack([self.frame, n[:: max(1, len(n) // 48)]])
        self.wall = walls.get(o.name)
        self.floor = o.name in floors or bool(re.match(r"^(Floor|Ceiling|KitFloor)\d", self.name))
        self.glass = bool(o.data.materials) and o.data.materials[0].name.startswith("glass")
        self.thin = float(np.ptp(self.v @ self.frame.T, axis=0).min())
        self._bvh = self._convex = None

    def sheets(self, parts):
        """backdrop.py joins hundreds of open pieces in one mesh. It is scenery, so its pieces may touch each other; test
        every face near the rest of the scene on its own, all under one tag."""
        rest = [p for p in parts if not p.tag.startswith("Backdrop")]
        lo, hi = np.min([p.lo for p in rest], 0) - 0.1, np.max([p.hi for p in rest], 0) + 0.1
        out = []
        for poly in self.polys:
            v = self.v[list(poly)]
            if (v.max(0) < lo).any() or (v.min(0) > hi).any():
                continue
            q = Part.__new__(Part)
            q.__dict__.update(self.__dict__, tag="Backdrop", v=v, polys=[tuple(range(len(v)))], lo=v.min(0), hi=v.max(0), _bvh=None, _convex=True)
            e = (v[1] - v[0]) / np.linalg.norm(v[1] - v[0])
            n = np.cross(e, v[2] - v[1])
            n = n / np.linalg.norm(n)
            q.frame = q.axes = np.array([e, np.cross(n, e), n])
            q.thin = 0.05
            out.append(q)
        return out

    def convex(self):
        if self._convex is None:
            fn = np.array([np.cross(self.v[p[1]] - self.v[p[0]], self.v[p[2]] - self.v[p[1]]) for p in self.polys])
            ln = np.linalg.norm(fn, axis=1)
            at = np.array([self.v[p[0]] for p in self.polys])[ln > 1e-9]
            fn = fn[ln > 1e-9] / ln[ln > 1e-9][:, None]
            self._convex = bool(((fn @ self.v.T) - (fn * at).sum(1)[:, None]).max() < 0.002)
        return self._convex

    def bvh(self):
        if self._bvh is None:
            self._bvh = BVHTree.FromPolygons([Vector(p) for p in self.v], self.polys)
        return self._bvh


def depth(a, b):
    """Separating axes on the real vertices: how far a must move to stop touching b (0 = apart)."""
    cross = np.array([np.cross(x, y) for x in a.frame for y in b.frame])
    ax = np.vstack([a.axes, b.axes, cross])
    ln = np.linalg.norm(ax, axis=1)
    ax = ax[ln > 1e-3] / ln[ln > 1e-3][:, None]
    pa, pb = a.v @ ax.T, b.v @ ax.T
    return max(0.0, float(np.minimum(pa.max(0) - pb.min(0), pb.max(0) - pa.min(0)).min()))


def _inside(a, b):
    """First vertex of a is inside the closed mesh b."""
    p, d, hits = Vector(a.v[0]), Vector((0.137, 0.241, 0.961)).normalized(), 0
    for _ in range(32):
        loc, _n, _i, _d = b.bvh().ray_cast(p, d)
        if loc is None:
            break
        hits += 1
        p = loc + d * 1e-4
    return hits % 2 == 1


def limit(a, b):
    """Two thin parts can cross without ever being DEPTH deep, so the limit shrinks with them."""
    return min(DEPTH, max(0.01, 0.6 * min(a.thin, b.thin)))


def crosses(a, b):
    """Call after depth() > 0. Convex shapes need nothing more; BVH overlap misses faces that coincide."""
    if a.convex() and b.convex():
        return True
    if a.bvh().overlap(b.bvh()):
        return True
    if (a.lo >= b.lo).all() and (a.hi <= b.hi).all():
        return _inside(a, b)
    if (b.lo >= a.lo).all() and (b.hi <= a.hi).all():
        return _inside(b, a)
    return False


# ---------------------------------------------------------------- props against props and walls
def check_solids(parts):
    wall_parts = [p for p in parts if p.wall]

    def cladding(p):   # accent panel or wainscot glued to a wall, standing on the floor
        s = p.hi - p.lo
        k = 0 if s[0] < s[1] else 1
        return ("_" not in p.name and s[k] <= 0.08 and s[1 - k] >= 1.5 and p.lo[2] < 0.1 and
                any("xy".index(w.wall[0]) != k and abs((p.lo[k] + p.hi[k]) / 2 - w.wall[1]) < w.wall[2] / 2 + 0.1 for w in wall_parts))

    solid = [p for p in parts if not (p.wall or p.floor or p.hidden) and p.hi[2] - p.lo[2] > 0.03
             and not re.match(r"^(door|win)\d", p.tag) and not cladding(p)]
    frames = [p for p in parts if re.match(r"^(door|win)\d", p.tag)]
    found = []

    everything = solid + frames
    lo, hi = np.array([p.lo for p in everything]), np.array([p.hi for p in everything])
    best = {}
    for i, a in enumerate(solid):
        near = np.nonzero((np.minimum(hi, a.hi) - np.maximum(lo, a.lo) > 0.01).all(1))[0]
        for j in near:
            b = everything[j]
            if j <= i or a.tag == b.tag:
                continue
            d = depth(a, b)
            if d > limit(a, b) and crosses(a, b):
                key = tuple(sorted((a.tag, b.tag)))
                if d > best.get(key, (0,))[0]:
                    mid = (np.maximum(a.lo, b.lo) + np.minimum(a.hi, b.hi)) / 2
                    best[key] = (d, mid, a, b)
    for d, mid, a, b in best.values():
        found.append((NOTE if on_purpose(a, b) else "VAT-VAT", d, mid, "%s va %s, sau %.0f cm (%s / %s)" % (a.tag, b.tag, d * 100, a.name, b.name)))

    worst = {}
    for p in solid:
        for w in wall_parts if p.tag != "Backdrop" else ():       # the facade hides inside the flat's own walls
            if (np.minimum(p.hi, w.hi) - np.maximum(p.lo, w.lo)).min() <= DEPTH or depth(p, w) <= DEPTH or not crosses(p, w):
                continue
            axis, fixed, t = w.wall
            k, l = (1, 0) if axis == "x" else (0, 1)
            own = next(q for q in tag_box if q[0] == p.tag)
            side = 1 if own[1][k] >= fixed else -1
            sel = p.v[(p.v[:, l] > w.lo[l]) & (p.v[:, l] < w.hi[l]) & (p.v[:, 2] > w.lo[2]) & (p.v[:, 2] < w.hi[2])]
            sel = sel if len(sel) else p.v
            d = float((t / 2 - side * (sel[:, k] - fixed)).max())
            if d <= DEPTH:
                continue
            mid = (np.maximum(p.lo, w.lo) + np.minimum(p.hi, w.hi)) / 2
            key = (p.tag, axis, round(fixed, 3))
            if d > worst.get(key, (0,))[0]:
                worst[key] = (d, mid, p, w, d > t + 0.005)
    for d, mid, p, w, out in worst.values():
        found.append((NOTE if on_purpose(p, w) else "XUYEN-TUONG", d, mid, "%s an vao %s %.0f cm%s (%s)" % (p.tag, w.tag, d * 100, ", LO RA phia ben kia" if out else "", p.name)))
    return found


# ---------------------------------------------------------------- footprints on the floor plan
def hull(pts):
    pts = sorted(set(map(tuple, np.round(pts, 4))))
    if len(pts) < 3:
        return None

    def half(seq):
        out = []
        for p in seq:
            while len(out) > 1 and (out[-1][0] - out[-2][0]) * (p[1] - out[-2][1]) - (out[-1][1] - out[-2][1]) * (p[0] - out[-2][0]) <= 0:
                out.pop()
            out.append(p)
        return out[:-1]
    h = np.array(half(pts) + half(pts[::-1]))
    return h if len(h) >= 3 else None


def footprint(p):
    """Convex outline of the part of the mesh that is inside the walking height band."""
    if p.hi[2] <= BAND[0] or p.lo[2] >= BAND[1] or p.tag.startswith("Stair"):        # stairs are walked on: tools/test_stairs.gd
        return None
    pts = [q[:2] for q in p.v if BAND[0] <= q[2] <= BAND[1]]
    for poly in p.polys:
        for i in range(len(poly)):
            a, b = p.v[poly[i - 1]], p.v[poly[i]]
            for z in BAND:
                if (a[2] - z) * (b[2] - z) < 0:
                    pts.append((a + (b - a) * (z - a[2]) / (b[2] - a[2]))[:2])
    return hull(pts) if len(pts) >= 3 else None


def clip(poly, k, value, keep_above):
    out = []
    for i in range(len(poly)):
        a, b = poly[i - 1], poly[i]
        ia, ib = ((a[k] >= value) == keep_above), ((b[k] >= value) == keep_above)
        if ia != ib:
            out.append(a + (b - a) * (value - a[k]) / (b[k] - a[k]))
        if ib:
            out.append(b)
    return np.array(out)


def on_floor(parts, x, y):
    return any(p.floor and p.lo[0] <= x <= p.hi[0] and p.lo[1] <= y <= p.hi[1] and p.hi[2] < 0.3 for p in parts)


def check_doorways(parts, prints):
    found = []
    for axis, fixed, t, z0, c, width, kind in openings:
        if z0 > 0.5:
            continue
        k, l = (1, 0) if axis == "x" else (0, 1)
        clear = width - 0.01 if kind == "door" else width
        worst = None
        for side in (-1, 1):
            probe = [0, 0]
            probe[k], probe[l] = fixed + side * (t / 2 + 0.4), c
            if not on_floor(parts, *probe):
                continue
            edge = sorted((fixed, fixed + side * (t / 2 + APPROACH)))
            cuts = []
            for p, poly in prints:
                if p.wall and p.wall[0] == axis and abs(p.wall[1] - fixed) < 0.01:
                    continue
                if re.match(r"^door\d", p.tag) and abs(p.lo[k] + p.hi[k] - 2 * fixed) < 0.3 and abs((p.lo[l] + p.hi[l]) / 2 - c) < width:
                    continue
                q = clip(poly, k, edge[0], True)
                q = clip(q, k, edge[1], False) if len(q) else q
                if len(q) and q[:, l].max() > c - clear / 2 and q[:, l].min() < c + clear / 2 and np.ptp(q[:, k]) > 0.01:
                    cuts.append((q[:, l].min(), q[:, l].max(), p.tag))
            pos, free, names = c - clear / 2, 0.0, []
            for a, b, tag in sorted(cuts):
                free = max(free, a - pos)
                pos = max(pos, b)
                names.append(tag)
            free = max(free, c + clear / 2 - pos)
            if free < DOORWAY - TOL and (worst is None or free < worst[0]):
                worst = (free, probe, names)
        if worst:
            what = "bi chan boi " + ", ".join(dict.fromkeys(worst[2])) if worst[2] else "o cua qua hep"
            found.append(("O-CUA", DOORWAY - worst[0], np.array([worst[1][0], worst[1][1], 1.0]),
                          "o cua rong %.2f m chi con trong %.2f m, %s" % (width, max(worst[0], 0), what)))
    return found


# ---------------------------------------------------------------- walkable plan
class Union:
    def __init__(self):
        self.p, self.area = [], []

    def new(self, area=0.0):
        self.p.append(len(self.p))
        self.area.append(area)
        return len(self.p) - 1

    def find(self, i):
        while self.p[i] != i:
            self.p[i] = self.p[self.p[i]]
            i = self.p[i]
        return i

    def join(self, a, b):
        a, b = self.find(a), self.find(b)
        if a != b:
            self.p[b] = a
            self.area[a] += self.area[b]
        return a


def label(mask, uf, cell):
    """Connected areas of a boolean grid, from runs of cells per row."""
    lab = np.full(mask.shape, -1, int)
    prev = []
    for r in range(mask.shape[0]):
        edge = np.flatnonzero(np.diff(np.concatenate(([0], mask[r].astype(np.int8), [0]))))
        cur = []
        for a, b in zip(edge[::2], edge[1::2]):
            i = uf.new((b - a) * cell)
            lab[r, a:b] = i
            cur.append((a, b, i))
        k = 0
        for a, b, i in cur:
            while k < len(prev) and prev[k][1] <= a:
                k += 1
            m = k
            while m < len(prev) and prev[m][0] < b:
                uf.join(prev[m][2], i)
                m += 1
        prev = cur
    return lab


def check_walk(parts, prints):
    fl = [p for p in parts if p.floor and p.hi[2] < 0.3]
    spawn = bpy.data.objects.get("spawn_player")
    if not fl or spawn is None:
        return [("KHONG-TOI", 1.0, np.zeros(3), "canh khong co san hoac spawn_player")]
    lo = np.min([p.lo[:2] for p in fl], 0) - 0.2
    hi = np.max([p.hi[:2] for p in fl], 0) + 0.2
    area = float(np.prod(hi - lo))
    h = 0.025 if area < 700 else 0.05 if area < 4000 else 0.1
    nx, ny = np.ceil((hi - lo) / h).astype(int)
    xs, ys = lo[0] + (np.arange(nx) + 0.5) * h, lo[1] + (np.arange(ny) + 0.5) * h
    block = np.ones((ny, nx), bool)

    def span(a, b, c):
        return slice(max(0, np.searchsorted(c, a)), np.searchsorted(c, b, "right"))
    for p in fl:
        block[span(p.lo[1], p.hi[1], ys), span(p.lo[0], p.hi[0], xs)] = False
    walk = [(p, poly) for p, poly in prints if not LEAF.match(p.name)]
    for p, poly in walk:
        sy, sx = span(poly[:, 1].min() - h, poly[:, 1].max() + h, ys), span(poly[:, 0].min() - h, poly[:, 0].max() + h, xs)
        gx, gy = np.meshgrid(xs[sx], ys[sy])
        inside = np.ones(gx.shape, bool)
        for i in range(len(poly)):
            a, b = poly[i - 1], poly[i]
            inside &= (b[0] - a[0]) * (gy - a[1]) - (b[1] - a[1]) * (gx - a[0]) >= -0.5 * h * math.hypot(*(b - a))
        block[sy, sx] |= inside

    # distance to the nearest blocked cell, up to a bit more than half an aisle
    n = int(math.ceil((AISLE / 2 + 2 * h) / h))
    far = (n + 1) * h
    d = np.full(block.shape, far, np.float32)
    pad = np.pad(block, n, constant_values=True)
    for dy in range(-n, n + 1):
        for dx in range(-n, n + 1):
            r = math.hypot(dx, dy) * h
            if r < far:
                hit = pad[n + dy:n + dy + ny, n + dx:n + dx + nx]
                np.minimum(d, np.where(hit, np.float32(r), np.float32(far)), out=d)

    uf = Union()
    lab = label(d >= AISLE / 2 + h / 2, uf, h * h)
    rest = np.argwhere((lab < 0) & (d >= 0.15))
    order = np.argsort(-d[rest[:, 0], rest[:, 1]], kind="stable")
    merges, body_lab = [], None

    def snapshot():
        out = lab.copy()
        idx = np.nonzero(out >= 0)
        roots = np.array([uf.find(i) for i in range(len(uf.p))] or [0])
        out[idx] = roots[out[idx]]
        return out
    for r, c in rest[order]:
        if body_lab is None and d[r, c] < BODY / 2:
            body_lab = snapshot()
        me = uf.new()
        lab[r, c] = me
        for rr, cc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
            if 0 <= rr < ny and 0 <= cc < nx and lab[rr, cc] >= 0:
                a, b = uf.find(me), uf.find(lab[rr, cc])
                if a != b:
                    if uf.area[a] >= OPEN_AREA and uf.area[b] >= OPEN_AREA:
                        merges.append((r, c, me))
                    uf.join(a, b)
    if body_lab is None:
        body_lab = snapshot()

    found = []
    sx, sy = spawn.location.x, spawn.location.y
    r, c = int((sy - lo[1]) / h), int((sx - lo[0]) / h)
    if not (0 <= r < ny and 0 <= c < nx) or body_lab[r, c] < 0:
        return [("KHONG-TOI", 1.0, np.array([sx, sy, 0]), "spawn_player bi ket (cach vat gan nhat duoi %.1f m)" % (BODY / 2))]
    home = uf.find(lab[r, c])

    seg_a = np.vstack([np.roll(poly, 1, 0) for _, poly in walk])
    seg_b = np.vstack([poly for _, poly in walk])
    owner = np.concatenate([[i] * len(poly) for i, (_, poly) in enumerate(walk)])

    def narrowest(pt):
        """Exact width through a point: shortest line between the obstacles on both sides."""
        best = (9.0, None, None)
        e, ap = seg_b - seg_a, seg_a - pt
        for k in range(90):
            u = np.array((math.cos(math.pi * k / 90), math.sin(math.pi * k / 90)))
            den = u[0] * e[:, 1] - u[1] * e[:, 0]
            den = np.where(np.abs(den) < 1e-9, 1e-9, den)
            s = (ap[:, 0] * e[:, 1] - ap[:, 1] * e[:, 0]) / den
            q = (ap[:, 0] * u[1] - ap[:, 1] * u[0]) / den
            ok = (q >= 0) & (q <= 1)
            pos, neg = np.where(ok & (s >= 0), s, 9.0), np.where(ok & (s < 0), -s, 9.0)
            i, j = pos.argmin(), neg.argmin()
            if pos[i] + neg[j] < best[0]:
                best = (pos[i] + neg[j], walk[owner[i]][0].tag, walk[owner[j]][0].tag)
        return best

    for r, c, me in merges:
        if uf.find(me) != home:
            continue
        pt = np.array((xs[c], ys[r]))
        width, a, b = narrowest(pt)
        if width >= AISLE - TOL:
            continue
        in_door = False
        for axis, fixed, t, _z, cen, wd, _k in openings:
            k, l = (1, 0) if axis == "x" else (0, 1)
            in_door |= abs(pt[k] - fixed) < t / 2 + 0.15 and abs(pt[l] - cen) < wd / 2
        if in_door:
            continue       # doorways have their own 0.9 m rule
        note = ", nguoi choi khong lot (can %.1f m)" % BODY if width < BODY else ""
        found.append(("LOI-DI", AISLE - width, np.array([pt[0], pt[1], 0.0]), "rong %.2f m giua %s va %s%s" % (width, a, b, note)))

    home_body = body_lab[int((sy - lo[1]) / h), int((sx - lo[0]) / h)]
    rr, cc = np.nonzero(body_lab == home_body)
    for o in bpy.data.objects:
        if o.name.startswith("interact_"):
            near = float(np.hypot(xs[cc] - o.location.x, ys[rr] - o.location.y).min())
            gap = math.hypot(max(0.0, near - EBOX[0]), max(0.0, abs(EYE - o.location.z) - EBOX[1]))
            if gap > REACH:
                found.append(("KHONG-TOI", gap, np.array(o.location), "%s: mat nguoi choi cach vung bam E it nhat %.2f m (tam voi %.1f m)" % (o.name, gap, REACH)))
    return found


tag_box = []


def scan(fn):
    walls.clear()
    openings.clear()
    floors.clear()
    C.init(tempfile.gettempdir() + os.sep + "check_overlap", "scan")
    P.reset()
    fn()
    bpy.context.view_layer.update()
    parts = [Part(o) for o in bpy.data.objects if o.type == "MESH" and o.data.polygons]
    parts = [q for p in parts for q in (p.sheets(parts) if p.tag.startswith("Backdrop") else [p])]
    tag_box.clear()
    for tag in {p.tag for p in parts}:
        mine = [p for p in parts if p.tag == tag]
        tag_box.append((tag, (np.min([p.lo for p in mine], 0) + np.max([p.hi for p in mine], 0)) / 2))
    prints = [(p, f) for p in parts if not p.floor for f in [footprint(p)] if f is not None]
    found = check_solids(parts) + check_doorways(parts, prints) + check_walk(parts, prints)
    found.sort(key=lambda e: ((KINDS + (NOTE,)).index(e[0]), -e[1], tuple(np.round(e[2], 3))))
    return found


def lines(found):
    return ["  %-12s (%7.2f, %7.2f, %5.2f)  %s" % (k, *pos, text) for k, _d, pos, text in found]


# ---------------------------------------------------------------- self-test
def _room(ops=None):
    P.room(0, 0, 8, 5, 3.0, ops=ops)
    P.spawn(1.0, 2.5, look=(7, 2.5))


def _case_overlap():
    _room()
    P.crate(4.0, 4.5, 0, 0.7)
    P.crate(4.5, 4.5, 0, 0.7)


def _case_wall():
    _room()
    P.table(4.0, 4.8, 0, 1.2, 0.7)


def _case_aisle():
    _room()
    C.add_box("Left1", (1.0, 2.1, 1.0), (4.0, 1.05, 0.5), P.M("white"), collide=True)
    C.add_box("Right1", (1.0, 2.2, 1.0), (4.0, 3.9, 0.5), P.M("white"), collide=True)    # 2.1 .. 2.8 = 0.7 m


def _case_door():
    _room({"n": [(4.0, 0.9, 0, 2.1, "door")]})
    P.crate(4.3, 4.6, 0, 0.7)


def _case_clean():
    """Things that touch or nearly touch on purpose, and an aisle of exactly 1.0 m."""
    _room({"n": [(6.5, 0.9, 0, 2.1, "door")], "s": [(1.5, 1.2, 0.9, 2.1, "window")]})
    C.add_box("Left1", (0.6, 2.0, 1.0), (4.0, 1.0, 0.5), P.M("white"), collide=True)
    C.add_box("Right1", (0.6, 2.0, 1.0), (4.0, 4.0, 0.5), P.M("white"), collide=True)
    P.rug(2.0, 2.5, 2.0, 1.4)
    P.table(6.5, 1.6, 0, 1.2, 0.7)
    P.chair(6.5, 0.85, 180)
    P.cup(6.4, 1.6, 0.755)
    P.crate(1.0, 4.6, 0, 0.7)
    P.crate(1.71, 4.6, 0, 0.7)
    C.add_box("BoxA1", (0.5, 0.5, 0.5), (2.6, 4.6, 0.25), P.M("white"))
    C.add_box("BoxB1", (0.5, 0.5, 0.5), (3.1, 4.6, 0.25), P.M("white"))    # share one whole face
    P.poster(7.97, 2.5, 1.6, -90)
    P.interact("cup", (6.4, 1.6, 0.9), "")


def selftest():
    cases = (("hai vat chong nhau", _case_overlap, ["VAT-VAT"]), ("vat xuyen tuong", _case_wall, ["XUYEN-TUONG"]),
             ("loi di 0,7 m", _case_aisle, ["LOI-DI"]), ("cua bi chan", _case_door, ["O-CUA"]), ("ca sach", _case_clean, []))
    bad = 0
    for title, fn, want in cases:
        found = scan(fn)
        ok = [f[0] for f in found] == want
        bad += not ok
        print("SELFTEST %s %s: mong doi %s" % ("DUNG" if ok else "SAI ", title, want or "khong loi"))
        print("\n".join(lines(found)))
    if bad:
        raise SystemExit("selftest: %d ca sai" % bad)


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--selftest" in args:
        return selftest()
    out = None
    if "--out" in args:
        i = args.index("--out")
        out = args[i + 1]
        del args[i:i + 2]
    text, total = [], {k: 0 for k in KINDS}
    for loc_id in args or sorted(P.REG):
        t0 = time.time()
        found = scan(P.REG[loc_id][0])
        n = {k: sum(f[0] == k for f in found) for k in KINDS}
        for k in KINDS:
            total[k] += n[k]
        text.append("%s: %d loi | %s | co chu y: %d" % (loc_id, sum(n.values()), " ".join("%s=%d" % i for i in n.items()), len(found) - sum(n.values())))
        text += lines(found)
        print("SCAN %s (%.1f s)" % (text[-1 - len(found)], time.time() - t0), flush=True)
    text.append("TONG %d canh: %d loi | %s" % (len(args or P.REG), sum(total.values()), " ".join("%s=%d" % i for i in total.items())))
    text.append("Khong quet: L02, L04 (script dung rieng).")
    print("SCAN " + text[-2])
    if out:
        with open(out, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("\n".join(text) + "\n")


main()
