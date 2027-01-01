"""
Parts every head is made of: sheet regions, face grid, hair, fringe, ear and the painted head sheet.

A head is one file in heads/, named <character>_<number>.py. It holds everything from the neck up, so heads can be swapped:
    FACE_ROWS               one row per height, seven points from the middle of the face to behind the ear: (x, y, z)
    SIDES (optional)        scale across the face for those seven points
    NECK (optional)         rings from the bottom up: height, radius, centre y, shade. Short hair needs a third one behind the ears
    BASE, SKIN_TONE         colours of the face, and of neck and hands
    paint(img, X, Z, A, blob)           details of the face
    hair_color(yy, drift, light)        colour of the hair, root (yy = 0) to end
    build_hair(b)           long hair: hair(), fringe(), ear(). Short hair: crop(), fringe(), tuft(), ear_solid()

Numbers are for a body of 1.75 m (see characters.py). The sheet is 128x128.
"""
import importlib
import math

import numpy as np
from mathutils import Vector

import characters as K
import common as C

# ---- regions of the sheet in pixels: left, top, right, bottom
FACE, HAIR, SKIN = (0, 0, 88, 96), (88, 0, 128, 96), (0, 96, 128, 128)
FACE_Z = (1.505, 1.735)                         # z range the face covers on the sheet
# how far each face column lies from the middle: metres on the skin -> share of half the sheet region
FACE_X = (0.0, 0.0125, 0.030, 0.053, 0.073, 0.095, 0.115)
SIDES = (1.04, 1.04, 1.04, 1.03, 0.98, 0.93, 0.92)          # the sides keep clear of the hair
NECK = ((1.455, 0.056, 0.006, 0.55), (1.556, 0.044, 0.010, 0.55))
HAIR_MID, HAIR_R = Vector((0, 0.004, 1.655)), (0.091, 0.117, 0.095)


def load(name):
    return importlib.import_module("heads." + name)


def uv(region, a, b):
    """a, b: 0..1 across and down a region. Half a pixel stays free, so that the neighbour never shows."""
    x0, y0, x1, y1 = region
    return ((x0 + 0.6 + a * (x1 - x0 - 1.2)) / 128, 1 - (y0 + 0.6 + b * (y1 - y0 - 1.2)) / 128)


class Figure(K.Body):
    def quad(self, vs, uvs):
        keep = [i for i, v in enumerate(vs) if v not in vs[:i]]
        if len(keep) > 2:
            self.face([vs[i] for i in keep], [uvs[i] for i in keep])

    def sheet(self, rings, region, ts=None, start=0.0, lengthwise=False, closed=True, skip=()):
        """Joins rings; the region goes once round. ts: place of each ring, 0 = top (or left when lengthwise) of the region."""
        n = len(rings[0])
        if ts is None:
            d = [0.0]
            for a, b in zip(rings, rings[1:]):
                d.append(d[-1] + sum((p.co - q.co).length for p, q in zip(a, b)) / n)
            ts = [x / d[-1] for x in d]
        sides = n if closed else n - 1
        for j, (a, b) in enumerate(zip(rings, rings[1:])):
            for k in range(sides):
                if (j, k) in skip:
                    continue
                m = (k + 1) % n
                s = (k / sides + start) % 1.0
                e = s + 1 / sides
                corners = [(s, ts[j]), (e, ts[j]), (e, ts[j + 1]), (s, ts[j + 1])]
                if lengthwise:
                    corners = [(t, q) for q, t in corners]
                self.quad([a[k], a[m], b[m], b[k]], [uv(region, *c) for c in corners])

    def lid(self, ring, region, weights, lift=(0, 0, 0), shade=1.0, at=(0.5, 0.5), size=0.2):
        mid = sum((v.co for v in ring), Vector()) / len(ring) + Vector(lift)
        top = self.vert(mid, weights, shade)
        n = len(ring)
        for k in range(n):
            a, b = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
            self.quad([ring[k], ring[(k + 1) % n], top], [uv(region, at[0] + size * math.sin(a), at[1] + size * math.cos(a)),
                                                          uv(region, at[0] + size * math.sin(b), at[1] + size * math.cos(b)), uv(region, *at)])

# ------------------------------------------------------------------ mesh
def build_face(b, head, with_neck=True):
    sides = getattr(head, "SIDES", SIDES)
    rows = []
    for j, row in enumerate(head.FACE_ROWS):
        line = []
        for c in range(-6, 7):
            x, y, z = row[abs(c)]
            x *= sides[abs(c)]
            dark = 0.60 if j == 0 else (0.86 if j == 1 else 1.0)
            line.append(b.vert((math.copysign(x, c) if c else 0.0, y, z), {"head": 1.0} if j else {"head": 0.7, "neck": 0.3}, dark))
        rows.append(line)

    def place(j, c):
        side = math.copysign(FACE_X[abs(c)] / FACE_X[-1], c) if c else 0.0
        return uv(FACE, 0.5 + 0.5 * side, (FACE_Z[1] - head.FACE_ROWS[j][abs(c)][2]) / (FACE_Z[1] - FACE_Z[0]))
    for j in range(len(rows) - 1):
        for i in range(12):
            c = i - 6
            b.quad([rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]], [place(j, c), place(j, c + 1), place(j + 1, c + 1), place(j + 1, c)])
    if not with_neck:                           # the body brings its own
        return
    neck = [[b.vert(co, K.spine_weights(z), sh) for co in K.oval(0, y, z, r, r * 1.05, [45 * k for k in range(8)])] for z, r, y, sh in getattr(head, "NECK", NECK)]
    b.sheet(neck, (4, 100, 60, 124))


def shell(az, el, out=0.0):
    """A point on the scalp. az: 0 = front, 90 = her left, 180 = back. el: 90 = crown."""
    a, e = math.radians(az), math.radians(el)
    return HAIR_MID + Vector(((HAIR_R[0] + out) * math.cos(e) ** 0.8 * math.sin(a), -(HAIR_R[1] + out) * math.cos(e) ** 0.8 * math.cos(a), (HAIR_R[2] + out * 0.5) * math.sin(e)))


def hair(b, strands, parting, low, tip, front=0.9, lock=0.006, ragged=(0.018, -0.004, 0.008), front_drop=0.022, tip_head=0.70, tuck=None, edge="lifted", skip=()):
    """
    The hair without the fringe: five strands a side and one at the back, from the parting to the ends.
    strands: where each ends up round the head (0 = front, 180 = back), where on the parting it starts (height angle)
    parting: degrees off the middle, + = towards her left eye
    low: (z, width, depth) at the ear and the jaw; (width, depth) at the ends. tip: height of the ends
    front: how the front strand falls; below 1 it leaves the forehead sooner
    ragged: the ends, every second strand up, the others up, chance
    tuck: {"l" or "r": one line per strand from the front: degrees pushed back at temple, ear, jaw, ends}
    edge: "lifted" turns the thickness of the front edge up behind the hair, "flat" leaves it dark and showing
    skip: faces left out: (row, strip), strips counted from her left front; negative = from her right front
    """
    tuck = tuck or {}
    roots = [b.vert(shell(parting, e), {"head": 1.0}, 0.74) for _, e in strands]
    cols = [("l", i) for i in range(5)] + [("b", 4)] + [("r", i) for i in range(4, -1, -1)]
    rng = np.random.default_rng(11)
    grid = []
    for n, (s, i) in enumerate(cols):
        end, root = (180, 88) if s == "b" else strands[i]
        sign = -1 if s == "r" else 1
        out = lock if n % 2 else 0.0            # every second strand stands out: locks, not a helmet
        push = tuck[s][i] if s in tuck and i < len(tuck[s]) else None
        col = [roots[i]]
        for t in (0.30, 0.62, 1.0):
            a = sign * end if root > 75 else parting + (sign * end - parting) * t ** 0.75
            if push and t == 1.0:
                a += sign * push[0]
            col.append(b.vert(shell(a, root * (1 - t ** (front if i == 0 and s != "b" else 1.5)), out * t), {"head": 1.0}, 0.86 + 0.14 * (n % 2)))
        ends = tip + (ragged[0] if n % 2 else ragged[1]) + rng.uniform(-ragged[2], ragged[2]) - (front_drop if i == 0 else 0)
        for row, (z, wide, deep, share) in enumerate(((*low[0], 1.0), (*low[1], 1.0), (ends, *low[2], tip_head))):
            a = math.radians(sign * (end + (push[row + 1] if push else ({0: 1}.get(i, 0) * (1.655 - z) / 0.05 * 0.5 if not tuck else 0))))
            r = out * 1.3
            co = Vector(((HAIR_R[0] * wide + r) * math.sin(a), HAIR_MID.y - (HAIR_R[1] * deep + r) * math.cos(a), z))
            col.append(b.vert(co, {"head": share, "chest": 1 - share}, (0.80 if z < 1.5 else 0.92) + 0.08 * (n % 2)))
        co = col[-1].co
        col.append(b.vert((co.x * 0.80, co.y * 0.80, co.z + 0.012), {"head": 0.7, "chest": 0.3}, 0.5))          # the underside
        grid.append(col)
    lifted = edge == "lifted"
    for side in (grid[0], grid[-1]):                                                # thickness of the front edge
        inner = [] if lifted else [side[0]]
        for v in side[len(inner):]:
            d = v.co - HAIR_MID
            x, y = (0.90, d.y * 0.72) if d.y < 0 else (0.62, d.y + 0.016)           # a tucked strand folds back, away from the ear
            inner.append(b.vert((v.co.x * x, HAIR_MID.y + y, v.co.z + (0.014 if lifted and v.co.z > 1.66 else 0)),
                                {"head": 1.0} if v.co.z > 1.5 else {"head": 0.7, "chest": 0.3}, 1.0 if lifted else 0.55))
        grid.insert(0, inner) if side is grid[0] else grid.append(inner)
    strips = len(grid) - 1
    b.sheet(list(zip(*grid)), HAIR, ts=[0.0, 0.14, 0.30, 0.46, 0.62, 0.80, 0.97, 1.0], closed=False, skip={(j, k % strips) for j, k in skip})


def fringe(b, locks, span=(-54, 54), top=0.005, off=0.0):
    """
    One piece over the crown, then it breaks up into locks with skin between them.
    locks: how wide each still is at brow height, where its tip points (degrees), how low it hangs;
           optional: its share of the whole width, height angle at which it parts from the one before
    top: how far its upper edge stands off the hair. off: lifts the locks below it
    """
    n = len(locks)
    wide = span[1] - span[0]
    edge = [span[0] + wide * k / n for k in range(n + 1)]
    split = [25] * (n + 1)
    half = [wide / 2 / n * lock[0] for lock in locks]
    if len(locks[0]) > 3:
        part = [0.0] + list(np.cumsum([lock[3] for lock in locks]) / sum(lock[3] for lock in locks))
        edge = [span[0] + wide * float(p) for p in part]
        split = [lock[4] for lock in locks] + [25]
        half = [(edge[k + 1] - edge[k]) / 2 * locks[k][0] for k in range(n)]
    high = [b.vert(shell(a * 0.55, 56, top), {"head": 1.0}, 0.86) for a in edge]
    low = [b.vert(shell(a, split[k], off + 0.002 + 0.003 * (k % 2)), {"head": 1.0}, 0.94) for k, a in enumerate(edge)]
    for k, (to, z) in enumerate(lock[1:3] for lock in locks):
        u = [k / n, (k + 1) / n]
        b.quad([high[k], high[k + 1], low[k + 1], low[k]], [uv(HAIR, u[0], 0.06), uv(HAIR, u[1], 0.06), uv(HAIR, u[1], 0.34), uv(HAIR, u[0], 0.34)])
        mid = (edge[k] + edge[k + 1]) / 2 * 0.6 + to * 0.4
        out = off - 0.004 + 0.003 * (k % 2)
        pair = [b.vert(shell(mid + d, 7, out), {"head": 1.0}, 1.0) for d in (-half[k], half[k])]
        end = shell(to, 0, out - 0.002)
        end.z = z
        end = b.vert(end, {"head": 1.0}, 0.90)
        b.quad([low[k], low[k + 1], pair[1], pair[0]], [uv(HAIR, u[0], 0.34), uv(HAIR, u[1], 0.34), uv(HAIR, u[1], 0.52), uv(HAIR, u[0], 0.52)])
        b.quad([pair[0], pair[1], end], [uv(HAIR, u[0], 0.52), uv(HAIR, u[1], 0.52), uv(HAIR, sum(u) / 2, 0.78)])


def ear(b, outline, side="r", shade=0.58):
    """outline: seen from the side (y, z) and how far it stands off. Only needed where the hair is tucked back."""
    s = -1 if side == "r" else 1
    ring = [b.vert((s * (0.0665 + off), y, z), {"head": 1.0}, 0.95) for y, z, off in outline]
    b.lid(ring, SKIN, {"head": 1.0}, lift=(s * 0.006, -0.001, 0), shade=shade, at=(0.3, 0.5), size=0.06)


# ---- short hair
def scalp(az, el, out=0.0):
    """shell(), carried on below the widest line of the head: el = -60 is the nape, 14.5 cm further down."""
    if el >= 0:
        return shell(az, el, out)
    a, k = math.radians(az), 1 - 0.48 * (el / 60) ** 2
    return Vector(((HAIR_R[0] + out) * k * math.sin(a), HAIR_MID.y - (HAIR_R[1] + out) * k * math.cos(a), HAIR_MID.z + el / 60 * 0.145))


def crop(b, line, out=0.0, lock=0.004, whorl=(180, 84), hug=0.014, dark=0.80):
    """
    Short hair as one cap. line: where each column ends, all round the head: direction (-180..180), height angle as in scalp().
    out: volume. lock: every second column stands out that much. whorl: where the hair starts on the crown
    hug: how close the edge comes to the head at the temples, so that the ears show
    """
    top = b.vert(shell(*whorl), {"head": 1.0}, 0.80)
    cols = []
    for i, (az, el) in enumerate(line):
        col = [top]
        for t, sh in ((0.24, 0.92), (0.50, 1.0), (0.76, 0.96), (1.0, 0.82)):
            o = (out + (lock if i % 2 else 0.0)) * math.sin(math.pi * min(t, 0.62) / 1.24)
            late = max(0.0, t - 0.5) * 2
            o *= 1 - late * max(0.0, math.cos(math.radians(az))) ** 0.5                         # the front edge dives under the fringe
            o -= hug * late * abs(math.sin(math.radians(az)))
            col.append(b.vert(scalp(az, 90 + (el - 90) * t, o), {"head": 1.0}, sh * (1.0 if i % 2 else 0.84)))
        col.append(b.vert(scalp(az, el + 5, -0.020 - hug * abs(math.sin(math.radians(az)))), {"head": 1.0}, dark))                      # thickness of the edge
        cols.append(col)
    b.sheet(list(zip(*cols)), HAIR, ts=[0.02, 0.20, 0.42, 0.66, 0.92, 1.0])


def tuft(b, az, el, to, out=0.018, wide=9, high=12, shade=1.0):
    """A pointed lock that leaves the cap: root at (az, el), tip over `to` (direction, height angle), `out` away from the head."""
    turn = math.cos(math.radians(max(el, 0))) + 0.15
    root = [b.vert(scalp(az + d / turn, el + e, 0.001), {"head": 1.0}, 0.80 * shade) for d, e in ((-wide, 0), (0, high), (wide, 0))]
    tip = b.vert(scalp(*to, out), {"head": 1.0}, shade)
    u = (az / 360) % 0.8
    for i, j in ((0, 1), (1, 2), (2, 0)):
        b.quad([root[i], root[j], tip], [uv(HAIR, u + 0.06 * i, 0.20), uv(HAIR, u + 0.06 * j, 0.20), uv(HAIR, u + 0.06, 0.62)])


def ear_solid(b, side, at=(0.008, 1.613), size=1.0, stand=0.020, shade=0.62):
    """An ear that can be seen from behind too. at: its middle (y, z)."""
    s = -1 if side == "r" else 1
    outline = ((-0.013, 0.013, 0.35), (-0.003, 0.028, 0.75), (0.013, 0.023, 1.0), (0.012, -0.003, 0.85), (-0.002, -0.027, 0.45), (-0.012, -0.014, 0.25))
    root = [b.vert((s * 0.060, at[0] + y * size * 0.75, at[1] + z * size * 0.85), {"head": 1.0}, 0.70) for y, z, _ in outline]
    rim = [b.vert((s * (0.066 + stand * o), at[0] + y * size, at[1] + z * size), {"head": 1.0}, 1.0) for y, z, o in outline]
    b.sheet([root, rim], (6, 102, 30, 122))
    b.lid(rim, SKIN, {"head": 1.0}, lift=(-s * 0.005, 0.001, 0), shade=shade, at=(0.3, 0.5), size=0.06)


# ------------------------------------------------------------------ paint
def over(img, mask, rgb):
    """Lays a colour over an image where mask (0..1) says so."""
    m = np.clip(mask, 0, 1)[:, :, None]
    img[:] = img * (1 - m) + C.col(rgb)[None, None, :] * m


def soft(d, w):
    """1 inside (d < 0), 0 outside, over a border w wide."""
    return np.clip(0.5 - d / w, 0, 1)


def eye(img, X, Z, s, at=(0.0312, 1.6302), half=0.0160, up=0.0060, down=0.0040, tilt=0.0002, iris=0.0066, color=(0.30, 0.22, 0.16), gaze=(0.0, 0.0),
        white=(0.78, 0.75, 0.72), lash=(0.10, 0.07, 0.065), lid=0.0011, fold=0.0034):
    """One eye, s = 1: her or his left. up, down: how far it opens. tilt: the outer corner that much higher. gaze: both irises move that way."""
    x = (X * s - at[0]) / half
    top = at[1] + tilt * x + up * np.sqrt(np.clip(1 - np.abs(x + 0.02) ** 2.2, 0, 1))
    low = at[1] - 0.0006 + tilt * x - down * np.clip(1 - np.abs(x - 0.12) ** 2.2, 0, 1)
    inside = (np.abs(x) < 1.0) & (Z < top) & (Z > low)
    over(img, inside * 1.0, white)
    cx, cz = at[0] - 0.0004 + s * gaze[0], at[1] + 0.0006 + gaze[1]
    d = np.hypot(X * s - cx, Z - cz)
    over(img, inside * soft(d - iris, 0.0010), np.array(color) * 0.42)
    over(img, inside * soft(d - iris * 0.80, 0.0013), color)
    over(img, inside * soft(d - iris * 0.42, 0.0010), (0.04, 0.035, 0.04))
    over(img, inside * 0.58 * np.clip((Z - top + 0.0030) / 0.0030, 0, 1), (0.14, 0.10, 0.10))    # shadow of the lid
    over(img, soft(np.maximum(np.abs(X - s * cx + 0.0026), np.abs(Z - cz - 0.0024)) - 0.0010, 0.0006), (0.93, 0.92, 0.90))
    over(img, (np.abs(x) < 1.07) * soft(np.abs(Z - top - 0.0006) - lid, 0.0010), lash)
    over(img, 0.50 * (np.abs(x) < 0.98) * soft(np.abs(Z - low + 0.0005) - 0.0008, 0.0012), (0.36, 0.22, 0.20))
    over(img, 0.45 * (np.abs(x) < 1.0) * soft(np.abs(Z - top - fold) - 0.0006, 0.0011), (0.42, 0.28, 0.24))


def brow(img, X, Z, s, start=(0.0130, 1.6475), long=0.0370, rise=0.0040, fall=0.0050, thick=0.0034, color=(0.18, 0.13, 0.11), a=0.85):
    """One eyebrow, from its inner end outwards: climbs by `rise` up to two thirds of its length, then drops by `fall`."""
    t = (X * s - start[0]) / long
    c = np.clip(t, 0, 1)
    line = start[1] + rise * np.sin(np.clip(c / 0.66, 0, 1) * math.pi / 2) - fall * np.clip((c - 0.66) / 0.34, 0, 1) ** 1.5
    over(img, a * ((t > 0) & (t < 1)) * soft(np.abs(Z - line) - thick * (1 - 0.60 * c ** 1.6), 0.0016) * np.clip(t / 0.14 + 0.45, 0, 1), color)


def mouth(img, X, Z, half=0.0235, z=1.5668, up=0.0044, down=0.0066, curl=0.0, skew=0.0, upper=(0.62, 0.39, 0.345), lower=(0.73, 0.48, 0.425), a=0.75):
    """Closed mouth. curl: corners higher (+) or lower (-). skew: only the corner on his left higher."""
    m = X / half
    wide = np.abs(m) < 1
    seam = z + 0.0006 * np.cos(m * 4.0) + curl * np.abs(m) ** 2 + skew * np.clip(m, 0, 1) ** 2
    bow = up * np.clip(1 - np.abs(m) ** 1.7, 0, 1) - up * 0.24 * np.exp(-(X / 0.0030) ** 2)
    under = down * np.clip(1 - np.abs(m) ** 2.3, 0, 1)
    over(img, a * wide * soft(seam - Z, 0.0008) * soft(Z - seam - bow, 0.0014), upper)
    over(img, a * wide * soft(Z - seam, 0.0008) * soft(seam - under - Z, 0.0018), lower)
    over(img, 0.90 * (np.abs(m) < 1.05) * soft(np.abs(Z - seam) - 0.0009, 0.0008), (0.30, 0.150, 0.135))


def shrink(img, n=4):
    h, w, c = img.shape
    return img.reshape(h // n, n, w // n, n, c).mean((1, 3))

def paint_face(head):
    """The face in metres: X across the skin, Z the height. Painted four times larger and averaged down."""
    w, h = (FACE[2] - FACE[0]) * 4, (FACE[3] - FACE[1]) * 4
    X, Z = np.meshgrid((np.arange(w) + 0.5) / w * 2 - 1, FACE_Z[1] - (np.arange(h) + 0.5) / h * (FACE_Z[1] - FACE_Z[0]))
    X = X * FACE_X[-1]
    img = np.ones((h, w, 3)) * C.col(head.BASE)

    def blob(x, z, rx, rz):
        return np.exp(-(((X - x) / rx) ** 2 + ((Z - z) / rz) ** 2))
    head.paint(img, X, Z, np.abs(X), blob)
    return shrink(img)


def sheet_head(head, seed=21):
    r = np.random.default_rng(seed)
    out = np.zeros((128, 128, 3))
    x0, y0, x1, y1 = FACE
    out[y0:y1, x0:x1] = paint_face(head)
    out[y0:y1, x0:x1] *= (1 + (C.smooth(r, 8)[y0:y1, x0:x1] - 0.5) * 0.05 + r.normal(0, 0.010, (y1 - y0, x1 - x0)))[:, :, None]
    # hair: strands run from the parting (top) to the ends, with a dull band of light
    x0, y0, x1, y1 = HAIR
    w, h = x1 - x0, y1 - y0
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    tone = np.repeat(r.random(w // 2), 2)[None, :] * 0.6 + r.random(w)[None, :] * 0.4
    drift = np.take_along_axis(np.repeat(tone, h, 0), ((xx + 2.0 * np.sin(yy / 15.0)).astype(int) % w), 1)
    light = np.exp(-((yy - 26 - 5 * drift) / 11.0) ** 2) + 0.45 * np.exp(-((yy - 66) / 12.0) ** 2)
    out[y0:y1, x0:x1] = head.hair_color(yy, drift, light)
    # skin of neck, hands and thumbs
    x0, y0, x1, y1 = SKIN
    out[y0:y1, x0:x1] = C.col(head.SKIN_TONE) * (1 + (C.smooth(r, 8)[y0:y1, x0:x1] - 0.5) * 0.10 + r.normal(0, 0.012, (y1 - y0, x1 - x0)))[:, :, None]
    hand = out[97:127, 64:104]
    hand[15:19] *= 0.93                                                                         # knuckles
    for side in (10, 30):                                                                       # back of the hand and palm, in the middle of the two flat sides
        for gap in (-6, 0, 6):
            hand[18:, side + gap - 1:side + gap + 1] *= 0.66
    hand[26:] *= C.col((1.04, 0.90, 0.88))
    return out
