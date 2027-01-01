"""
Parts every head is made of: sheet regions, face grid, hair, fringe, ear and the painted head sheet.

A head is one file in heads/, named <character>_<number>.py. It holds everything from the neck up, so heads can be swapped:
    FACE_ROWS               one row per height, seven points from the middle of the face to behind the ear: (x, y, z)
    SIDES (optional)        scale across the face for those seven points
    BASE, SKIN_TONE         colours of the face, and of neck and hands
    paint(img, X, Z, A, blob)           details of the face
    hair_color(yy, drift, light)        colour of the hair, root (yy = 0) to end
    build_hair(b)           calls hair(), fringe(), ear()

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
def build_face(b, head):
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
    neck = [[b.vert(co, K.spine_weights(z), 0.55) for co in K.oval(0, y, z, r, r * 1.05, [45 * k for k in range(8)])] for z, r, y in ((1.455, 0.056, 0.006), (1.556, 0.044, 0.010))]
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
    locks: how wide each still is at brow height, where its tip points (degrees), how low it hangs
    top: how far its upper edge stands off the hair. off: lifts the locks below it
    """
    n = len(locks)
    wide = span[1] - span[0]
    edge = [span[0] + wide * k / n for k in range(n + 1)]
    high = [b.vert(shell(a * 0.55, 56, top), {"head": 1.0}, 0.86) for a in edge]
    low = [b.vert(shell(a, 25, off + 0.002 + 0.003 * (k % 2)), {"head": 1.0}, 0.94) for k, a in enumerate(edge)]
    for k, (share, to, z) in enumerate(locks):
        u = [k / n, (k + 1) / n]
        b.quad([high[k], high[k + 1], low[k + 1], low[k]], [uv(HAIR, u[0], 0.06), uv(HAIR, u[1], 0.06), uv(HAIR, u[1], 0.34), uv(HAIR, u[0], 0.34)])
        mid = (edge[k] + edge[k + 1]) / 2 * 0.6 + to * 0.4
        half = wide / 2 / n * share
        out = off - 0.004 + 0.003 * (k % 2)
        pair = [b.vert(shell(mid + d, 7, out), {"head": 1.0}, 1.0) for d in (-half, half)]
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


# ------------------------------------------------------------------ paint
def over(img, mask, rgb):
    """Lays a colour over an image where mask (0..1) says so."""
    m = np.clip(mask, 0, 1)[:, :, None]
    img[:] = img * (1 - m) + C.col(rgb)[None, None, :] * m


def soft(d, w):
    """1 inside (d < 0), 0 outside, over a border w wide."""
    return np.clip(0.5 - d / w, 0, 1)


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
