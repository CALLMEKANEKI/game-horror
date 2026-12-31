"""
Pin board with newspaper clippings for Kaine's bedroom (L03).

Headlines: only the ones K approved (prompt 03). The only case named is the cruise ship attack (docs/story-bible.md);
the newspaper name is invented. Pictures carry no text. Textures are 128x128 like all others.
"""
import math
import os
import tempfile

import blf
import bmesh
import bpy
import imbuf
import numpy as np
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

import common as C
import props as P
import shapes as S

N = C.SIZE
INK, PAPER = 0.10, (0.84, 0.80, 0.69)
_font = []


# ------------------------------------------------------------------ drawing: arrays with row 0 at the top
def _raster(text, size=88):
    """Coverage (0..1) of one line of bold text, cut to its ink, plus the rows of the capital letters."""
    if not _font:
        _font.append(blf.load(os.path.join(bpy.utils.resource_path("LOCAL"), "datafiles", "fonts", "Inter.woff2")))
    blf.size(_font[0], size)
    w, h = int(blf.dimensions(_font[0], text)[0]) + 40, size * 2
    buf = imbuf.new((w, h))
    with blf.bind_imbuf(_font[0], buf):
        blf.color(_font[0], 1, 1, 1, 1)
        blf.position(_font[0], 20, size // 2, 0)
        blf.draw_buffer(_font[0], text)
    path = os.path.join(tempfile.gettempdir(), "clip_text_%d.png" % os.getpid())
    imbuf.write(buf, filepath=path)
    img = bpy.data.images.load(path)
    img.colorspace_settings.name = "Non-Color"
    a = np.array(img.pixels).reshape(h, w, 4)[::-1, :, 0]
    bpy.data.images.remove(img)
    os.remove(path)
    a = np.max([np.roll(a, k, 1) for k in range(-size // 22, size // 22 + 1)], 0)     # bold
    xs = np.flatnonzero(a.max(0) > 0.3)
    return a[:, xs[0]:xs[-1] + 1], h - size // 2, size * 0.727


def _resize(a, w, h):
    """Area average, so thin strokes survive."""
    for axis, n in ((0, h), (1, w)):
        c = np.concatenate([np.zeros_like(np.take(a, [0], axis)), np.cumsum(a, axis)], axis)
        at = np.linspace(0, a.shape[axis], n + 1)
        i = np.minimum(at.astype(int), a.shape[axis] - 1)
        f = (at - i).reshape([-1, 1] if axis == 0 else [1, -1])
        v = np.take(c, i, axis) * (1 - f) + np.take(c, i + 1, axis) * f
        a = np.diff(v, axis=axis) / (a.shape[axis] / n)
    return a


def _text(img, text, x0, x1, baseline, cap, ink=INK):
    """One line between x0 and x1, capitals `cap` pixels high above the baseline row."""
    a, base, cap0 = _raster(text)
    k = cap / cap0
    top, bot = int(base - (cap + 9) / k), int(base + 4 / k)
    a = np.pad(a, ((max(0, -top), 0), (0, 0)))[max(top, 0):bot + max(0, -top)]
    a = np.clip(_resize(a, x1 - x0, cap + 13) * 1.35, 0, 1)
    r0 = baseline - cap - 9
    cut = max(0, -r0)
    a = a[cut:][:N - r0 - cut]
    part = img[r0 + cut:r0 + cut + a.shape[0], x0:x1]
    part[:] = part * (1 - a[:, :, None]) + ink * a[:, :, None]


def _sheet(seed):
    r = np.random.default_rng(seed)
    img = C.col(PAPER)[None, None, :] * (1 + (C.smooth(r, 32) - 0.5) * 0.14 + r.normal(0, 0.012, (N, N)))[:, :, None]
    img[[0, -1]] *= 0.72
    img[:, [0, -1]] *= 0.72
    return img


def _columns(img, x0, y0, x1, y1, cols, seed):
    """Body copy: too small to read, drawn as broken grey lines."""
    r = np.random.default_rng(seed)
    cw = (x1 - x0 + 4) // cols
    for c in range(cols):
        for y in range(y0, y1 - 1, 4):
            x, end = x0 + c * cw, x0 + c * cw + cw - 4 - (int(r.integers(0, cw // 2)) if r.random() < 0.15 else 0)
            while x < end - 2:
                n = min(int(r.integers(3, 10)), end - x)
                img[y:y + 2, x:x + n] = img[y:y + 2, x:x + n] * 0.45
                x += n + 2


def _photo(kind, w, h, seed):
    """Grainy grey press photo, h x w x 3."""
    r = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:h, 0:w]
    u, v = xx / w, yy / h                     # v = 0 at the top
    g = 0.72 - 0.25 * v
    if kind == "ship":
        g = np.where(v > 0.66, 0.34 + 0.05 * np.sin(v * 70 + 5 * np.sin(u * 9)), 0.74 - 0.20 * v)
        hull = (v > 0.50) & (v < 0.70) & (u > 0.10 + (v - 0.50) * 0.55) & (u < 0.93 - (v - 0.50) * 0.45)
        g = np.where(hull, 0.16, g)
        for k, (a, b) in enumerate(((0.20, 0.84), (0.26, 0.78), (0.33, 0.70))):
            deck = (v > 0.44 - k * 0.075) & (v < 0.505 - k * 0.075) & (u > a) & (u < b)
            g = np.where(deck, np.where((xx % 4 < 2) & (np.abs(v - (0.475 - k * 0.075)) < 0.02), 0.20, 0.90), g)
        g = np.where((u > 0.55) & (u < 0.63) & (v > 0.19) & (v < 0.30), 0.25, g)
        plume = np.hypot((u - 0.72 - (0.25 - v) * 0.5) / 0.20, (v - 0.12) / 0.13) + (C.smooth(r, 8)[:h, :w] - 0.5) * 0.9
        g = np.where(plume < 1, 0.30, g)
    elif kind == "port":
        g = np.where(v > 0.78, 0.30, g)
        for cx, s in ((0.24, 1), (0.66, 0.8)):
            for off in (-0.07, 0.07):
                g = np.where((np.abs(u - cx - off) < 0.012) & (v > 0.78 - 0.55 * s) & (v < 0.80), 0.12, g)
            g = np.where((np.abs(v - (0.78 - 0.50 * s)) < 0.025) & (u > cx - 0.17) & (u < cx + 0.27), 0.12, g)
        box = (v > 0.62) & (v < 0.79) & (u > 0.38)
        g = np.where(box, 0.24 + 0.10 * ((xx // max(1, w // 9) + yy // max(1, h // 12)) % 3), g)
    elif kind == "suit":
        g = np.where(v > 0.86, 0.35, 0.46 - 0.10 * np.abs(u - 0.5))
        body = (np.abs(u - 0.5) < 0.14 + 0.16 * np.clip((v - 0.38) * 2.2, 0, 1)) & (v > 0.38)
        head = np.hypot((u - 0.5) / 0.15, (v - 0.27) / 0.15) < 1
        g = np.where(body | head, 0.86 - 0.25 * np.abs(u - 0.42) * 2, g)
        g = np.where((np.abs(u - 0.5) < 0.10) & (np.abs(v - 0.26) < 0.05), 0.12, g)
        g = np.where((np.hypot((u - 0.5) / 0.05, (v - 0.36) / 0.04) < 1), 0.22, g)
        g = np.where((np.abs(u - 0.5) < 0.008) & (v > 0.42), 0.45, g)
    elif kind == "man":
        g = 0.62 - 0.18 * v + 0.10 * (np.abs(u - 0.5) > 0.36)
        body = (np.abs(u - 0.48) < 0.11 + 0.20 * np.clip((v - 0.46) * 3, 0, 1)) & (v > 0.46)
        head = np.hypot((u - 0.48) / 0.12, (v - 0.32) / 0.16) < 1
        g = np.where(body | head, 0.11, g)
    g = g + (C.smooth(r, 8)[:h, :w] - 0.5) * 0.10 + r.normal(0, 0.035, (h, w))
    return np.clip(g, 0.05, 0.95)[:, :, None] * C.col((1.0, 0.97, 0.90))[None, None, :]


def _picture(kind, seed):
    img = np.ones((N, N, 3)) * C.col((0.88, 0.86, 0.80))[None, None, :]
    img[7:-7, 7:-7] = _photo(kind, N - 14, N - 14, seed)
    return img


def _main():
    img = _sheet(301)
    _text(img, "Nhật báo Hải Cảng", 22, 106, 13, 7)
    img[17:19, 5:123] = INK
    _text(img, "THẢM KỊCH", 6, 122, 40, 13)
    _text(img, "DU THUYỀN:", 6, 122, 63, 13)
    _text(img, "345 NGƯỜI CHẾT", 6, 122, 86, 13, (0.50, 0.06, 0.05))
    img[91:124, 6:76] = _photo("ship", 70, 33, 302)
    _columns(img, 80, 91, 122, 124, 2, 303)
    return img


def _two_lines(a, b, seed, spans):
    img = _sheet(seed)
    _text(img, a, spans[0][0], spans[0][1], 33, 18)
    _text(img, b, spans[1][0], spans[1][1], 65, 18)
    img[72:73, 6:122] = INK
    _columns(img, 6, 78, 122, 122, 3, seed + 1)
    return img


def _body(seed):
    img = _sheet(seed)
    _columns(img, 6, 8, 122, 120, 3, seed + 1)
    return img


def _cork():
    r = np.random.default_rng(320)
    return C.col((0.56, 0.40, 0.26))[None, None, :] * (1 + (C.smooth(r, 4) - 0.5) * 0.35 + (C.smooth(r, 32) - 0.5) * 0.2 + r.normal(0, 0.06, (N, N)))[:, :, None]


P.LIB.update({
    "cork": _cork,
    "clip_main": _main,
    "clip_attack": lambda: _two_lines("NGHI TẤN CÔNG", "SINH HỌC", 304, ((6, 122), (6, 122))),
    "clip_who": lambda: _two_lines("AI ĐỨNG", "SAU?", 306, ((6, 122), (26, 102))),
    "clip_body_a": lambda: _body(308),
    "clip_body_b": lambda: _body(310),
    "photo_ship": lambda: _picture("ship", 312),
    "photo_port": lambda: _picture("port", 313),
    "photo_suit": lambda: _picture("suit", 314),
    "photo_man": lambda: _picture("man", 315),
})

# material, centre x, centre z, width, height, tilt in degrees. They must not overlap.
CARDS = (
    ("clip_main", 0.0, 0.10, 0.60, 0.60, 1.5), ("clip_attack", -0.53, 0.25, 0.37, 0.37, -3.5), ("clip_who", 0.53, 0.26, 0.35, 0.35, 3.0),
    ("photo_man", -0.57, -0.10, 0.22, 0.26, 4.0), ("photo_ship", 0.54, -0.11, 0.32, 0.26, -3.0), ("photo_port", -0.13, -0.365, 0.32, 0.23, 2.5),
    ("photo_suit", 0.20, -0.36, 0.20, 0.25, -4.0), ("clip_body_a", -0.45, -0.38, 0.24, 0.20, -2.0), ("clip_body_b", 0.52, -0.385, 0.28, 0.19, 2.0))
# The big one hangs on four pins (0 = top left, 1 = top right, 2 = bottom left, 3 = bottom right), the others on one
# (3 + card number). The strings start at its corners and stay off the headlines.
STRINGS = ((0, 4), (1, 5), (2, 6), (2, 8), (3, 7), (3, 9))


def pinboard(x, y, z, yaw=0.0, w=1.60, h=1.10):
    """Framed cork board, (x, y, z) = centre on the wall face, front = local -Y. The clippings are cut into the cork and
    share its corner points, so no sheet lies on top of another face: vertex snapping cannot make them flicker."""
    f = P.F((x, y, z), yaw, "board")
    bar, face = 0.04, -0.022
    P.framed(f, "fr", w, h, bar, -0.036, face, -0.002, "wood_dark", None)
    iw, ih = w / 2 - bar, h / 2 - bar
    outer = [Vector((sx * iw, face, sz * ih)) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    holes = []
    for _m, cx, cz, cw, ch, deg in CARDS:
        c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        holes.append([Vector((cx + a * c - b * s, face, cz + a * s + b * c))
                      for a, b in ((-cw / 2, -ch / 2), (cw / 2, -ch / 2), (cw / 2, ch / 2), (-cw / 2, ch / 2))])

    def add(bm, verts):
        fc = bm.faces.new(verts)
        fc.normal_update()
        if fc.normal.y > 0:
            fc.normal_flip()
        return fc

    bm = bmesh.new()
    vs = [bm.verts.new(p) for loop in [outer] + holes for p in loop]
    for tri in tessellate_polygon([outer] + holes):
        add(bm, [vs[i] for i in tri])
    f.add("cork", bm, (0, 0, 0), "cork", tile=0.8, smooth=0, ao=False)
    for i, (card, corners) in enumerate(zip(CARDS, holes)):
        bm = bmesh.new()
        uv = bm.loops.layers.uv.new("UVMap")
        co = [bm.verts.new(p) for p in corners]
        at = dict(zip(co, ((0, 0), (1, 0), (1, 1), (0, 1))))
        for lp in add(bm, co).loops:
            lp[uv].uv = at[lp.vert]
        S._mark_uv(bm)
        f.add("c%d" % i, bm, (0, 0, 0), card[0], smooth=0, ao=False)

    pins = []
    centre = sum(holes[0], Vector()) / 4
    for k in (3, 2, 0, 1):
        pins.append(holes[0][k].lerp(centre, 0.05))
    for corners in holes[1:]:
        top, low = (corners[2] + corners[3]) / 2, (corners[0] + corners[1]) / 2
        pins.append(top.lerp(low, 0.02 / (top - low).length))
    for i, p in enumerate(pins):
        f.add("p%d" % i, S.lathe([(0.004, 0), (0.004, 0.012), (0.011, 0.016), (0.011, 0.026), (0.006, 0.030)], 6), p, "plastic_red" if i % 2 == 0 else "plastic_blue",
              rot=(math.pi / 2, 0, 0), ao=False)
    out = Vector((0, -0.020, 0))
    for i, (a, b) in enumerate(STRINGS):
        f.add("s%d" % i, S.tube([pins[a] + out, pins[b] + out], 0.0035, 4), (0, 0, 0), "plastic_red", ao=False)
