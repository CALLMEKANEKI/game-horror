"""
Beatrice, outfit beatrice_modest (docs/NHAN-VAT.md). Reference for clothes and build: docs/ref/nhan-vat/beatrice_2_kin-dao.png.
That picture ends above the feet: the loafers are our own choice. The necklace belongs to later chapters and is not built here.
Her heads (face, hair, hair colour) are numbered: heads/beatrice_1.py and so on.

Run (from the project root). First the shape, nothing is exported:
    "C:\\Program Files\\Blender Foundation\\Blender 5.1\\blender.exe" -b --python-exit-code 1 -P blender\\scripts\\char_beatrice.py -- check 2
Then export, one or more heads:
    "C:\\Program Files\\Blender Foundation\\Blender 5.1\\blender.exe" -b --python-exit-code 1 -P blender\\scripts\\char_beatrice.py -- 1 2 modest

Outputs per head: assets/models/beatrice_<n>.glb, assets/textures/beatrice_<n>/{beatrice_face,beatrice_modest}.png, blender/src/beatrice_<n>.blend.
"modest" builds assets/models/beatrice_modest.glb, the one for the game, with the head CHOSEN.

Skeleton, idle and walk come from characters.py. Like there, all numbers are for a body of 1.75 m.
Two sheets of 128x128: beatrice_face (face, hair, skin: from the head) and beatrice_modest (clothes).
"""
import math
import os
import sys
import tempfile

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import body_kit as B  # noqa: E402
import characters as K  # noqa: E402
import common as C  # noqa: E402
import head_kit as H  # noqa: E402
from head_kit import over  # noqa: E402

CHOSEN = 2                                      # the head beatrice_modest.glb wears
MAX_TRIS = 2000
# slender, long legs, narrow shoulders. Only neck, wrists and hands show; the clothes carry the rest
BODY = dict(height=1.67, head=1.0, shoulder=(0.150, 0.003, 1.392), arm_long=0.97, arms_out=12.0, hand=0.86, foot=0.90,
            neck=((1.440, 0.074, 0.064, 0.008, 0.74), (1.482, 0.046, 0.049, 0.010, 0.78), (1.560, 0.0385, 0.045, 0.014, 0.70), (1.645, 0.044, 0.045, 0.022, 0.60)),
            arm=((0.470, 0.027, 0.030, 0.0, 0.0, "forearm", "hand", 0.04, 0.60), (0.535, 0.0200, 0.0245, 0.0, 0.0, "forearm", "hand", 0.50, 0.90)))

# ---- regions of the clothes sheet in pixels: left, top, right, bottom
COAT, SLEEVE, LAPEL, TOP = (0, 0, 128, 52), (0, 52, 64, 76), (64, 52, 98, 76), (98, 52, 128, 76)
JEANS, BAG, SHOE = (0, 76, 92, 128), (92, 76, 128, 104), (92, 104, 128, 128)
FACE_SKIN, CLOTH = 0, 1                         # material slots
CHEST_SKIN = (4, 100, 60, 124)                  # on the sheet of the head

# z, half width, half depth, centre y, squareness, how far round the front edge lies (degrees), shade
BLAZER = ((0.735, 0.190, 0.146, 0.010, 2.4, 27, 0.78), (0.870, 0.187, 0.143, 0.010, 2.4, 22, 0.96), (0.990, 0.173, 0.132, 0.008, 2.3, 19, 1.0), (1.095, 0.162, 0.124, 0.004, 2.3, 17, 0.94),
          (1.190, 0.165, 0.126, 0.002, 2.3, 21, 1.0), (1.285, 0.173, 0.131, -0.002, 2.4, 27, 0.80), (1.355, 0.174, 0.120, 0.002, 2.4, 33, 0.96), (1.425, 0.152, 0.096, 0.007, 2.2, 42, 1.0),
          (1.468, 0.078, 0.074, 0.012, 2.0, 62, 0.80))
HOLE = 5                                        # the arm hole spans the rows 5, 6, 7
TURN = (None, 38, 62, 90, 120, 150, 180)        # columns of one half: front edge, then degrees
# distance below the shoulder, half thickness, half depth, bone, next bone, share of the next bone, shade
SLEEVES = ((0.145, 0.056, 0.064, "upper_arm", "forearm", 0.0, 0.94), (0.235, 0.050, 0.056, "upper_arm", "forearm", 0.08, 0.84), (0.285, 0.055, 0.061, "upper_arm", "forearm", 0.50, 1.0),
           (0.335, 0.046, 0.051, "upper_arm", "forearm", 0.90, 0.84), (0.535, 0.040, 0.047, "forearm", "hand", 0.30, 0.96))
# the black top and the skin above it: z, half width, half depth, centre y, how far the bust stands out, shade
FRONT = ((1.025, 0.112, 0.084, 0.006, 0.0, 0.66), (1.205, 0.130, 0.093, 0.001, 0.002, 0.84), (1.278, 0.142, 0.099, 0.000, 0.016, 1.0), (1.345, 0.136, 0.094, 0.002, 0.008, 0.92),
         (1.405, 0.118, 0.080, 0.006, 0.0, 0.90), (1.455, 0.064, 0.058, 0.009, 0.0, 0.72))
NECKLINE = 3                                    # row of FRONT where the cloth ends
WAIST = ((1.046, 0.124, 0.096, 0.006, 2.2, 0.82), (1.022, 0.128, 0.099, 0.006, 2.2, 1.0), (0.885, 0.160, 0.116, 0.014, 2.4, 0.74))
# z, centre x, centre y, half width, half depth, share of the shin (above 1: of the foot), shade
WIDE_LEG = ((0.780, 0.088, 0.010, 0.085, 0.106, 0.0, 0.84), (0.490, 0.092, 0.001, 0.082, 0.094, 0.45, 0.94), (0.420, 0.092, 0.006, 0.084, 0.097, 0.92, 1.0),
            (0.130, 0.095, 0.013, 0.091, 0.110, 1.0, 0.94), (0.031, 0.095, 0.010, 0.091, 0.114, 1.22, 0.78))
JEANS_Z = (1.046, 0.031)
# y, half width, height, share of the toe bone
LOAFER = ((0.072, 0.031, 0.070, 0.0), (-0.050, 0.039, 0.070, 0.0), (-0.104, 0.043, 0.056, 0.5), (-0.160, 0.040, 0.046, 1.0), (-0.190, 0.024, 0.036, 1.0))


def coat_point(row, a):
    z, rx, ry, cy, p = row[:5]
    return K.oval(0, cy, z, rx, ry, [a], p)[0]


def coat_weights(co):
    """The long hem gives way to the legs."""
    w = K.spine_weights(co.z)
    leg = 0.86 * K.smoothstep((0.960 - co.z) / 0.22)
    left = K.smoothstep(0.5 + co.x / 0.14)
    w = {k: v * (1 - leg) for k, v in w.items()}
    w["thigh_l"], w["thigh_r"] = leg * left, leg * (1 - left)
    return w


def build_front(b):
    """Top and skin between the open edges of the blazer. The sides and the back are never seen and are left out."""
    rows = []
    for z, rx, ry, cy, bust, sh in FRONT:
        ring = K.oval(0, cy, z, rx, ry, [30 * k for k in range(-3, 4)], 2.2)
        for k, push in ((1, 0.35), (2, 1.0), (3, 0.45), (4, 1.0), (5, 0.35)):
            ring[k].y -= bust * push
        rows.append((ring, K.spine_weights(z), sh))

    def verts(part, more=1.0):
        return [[b.vert(co, w, sh * more) for co in ring] for ring, w, sh in part]
    b.mat = CLOTH
    b.sheet(verts(rows[:NECKLINE + 1])[::-1], TOP, closed=False)
    b.mat = FACE_SKIN
    b.sheet(verts(rows[NECKLINE:])[::-1], CHEST_SKIN, closed=False)


def build_blazer(b):
    b.mat = CLOTH
    rng = np.random.default_rng(17)
    rows = []
    for i, row in enumerate(BLAZER):
        line = []
        angles = [row[5] if a is None else max(a, row[5] + 9 * k) for k, a in enumerate(TURN)]
        for k, a in enumerate(angles + [-a for a in angles[-2::-1]]):
            co = coat_point(row, a)
            if 0 < i < 5 and a != 180:          # loose cloth: no two folds alike
                out = Vector((co.x, co.y - row[3], 0)).normalized()
                co += out * rng.uniform(-0.006, 0.007) + Vector((0, 0, rng.uniform(-0.008, 0.008)))
            s = "l" if k < 6 else "r"
            w, shade = coat_weights(co), row[6]
            if k in (2, 3, 4, 8, 9, 10):
                grip = {5: (0.10, 0.18), 6: (0.35, 0.25), 7: (0.50, 0.12)}.get(i, (0.0, 0.0))
                w = {q: v * (1 - sum(grip)) for q, v in w.items()}
                w["shoulder_" + s], w["upper_arm_" + s] = grip
                if i == HOLE:
                    shade = 0.56                # armpit
            line.append(None if i == HOLE + 1 and k in (3, 9) else b.vert(co, w, shade))
        rows.append(line)
    holes = {"l": [rows[r][k] for r, k in ((6, 2), (7, 2), (7, 3), (7, 4), (6, 4), (5, 4), (5, 3), (5, 2))],
             "r": [rows[r][k] for r, k in ((6, 10), (7, 10), (7, 9), (7, 8), (6, 8), (5, 8), (5, 9), (5, 10))]}
    for k in (3, 9):
        rows[HOLE + 1][k] = rows[HOLE][k]
    ts = [(BLAZER[-1][0] - r[0]) / (BLAZER[-1][0] - BLAZER[0][0]) for r in BLAZER]
    b.sheet(rows[::-1], COAT, ts=ts[::-1], closed=False, skip={(j, k) for j in (len(rows) - 2 - HOLE, len(rows) - 3 - HOLE) for k in (2, 3, 8, 9)})
    # the cloth turns in at both front edges and at the hem, so that nobody looks through it
    for k, sign in ((0, 1), (-1, -1)):
        inner = []
        for i, row in enumerate(BLAZER[:-1]):
            if row[0] > 0.95:                   # down to the body: no gap to look through between chest and lapel
                near = sorted(FRONT + tuple((w[0], *w[1:4]) for w in WAIST))
                z, rx, ry, cy = (float(np.interp(row[0], [q[0] for q in near], [q[n] for q in near])) for n in range(4))
                co = K.oval(0, cy, z, rx + 0.004, ry + 0.004, [sign * (row[5] + 18)], 2.2)[0]
            else:
                co = coat_point((row[0] + (0.010 if i == 0 else 0), row[1] - 0.020, row[2] - 0.017, *row[3:5]), sign * (row[5] + 26))
            inner.append(b.vert(co, coat_weights(co), 0.42 if row[0] < 1.40 else 0.80))
        inner.append(b.vert(K.oval(0, 0.010, 1.474, 0.046, 0.049, [sign * 64])[0], {"chest": 1.0}, 0.80))
        b.sheet([[line[k] for line in rows], inner], LAPEL, closed=False)
    inner = []
    for v in rows[0]:
        co = Vector((v.co.x * 0.84, v.co.y * 0.84, v.co.z + 0.014))
        inner.append(b.vert(co, coat_weights(co), 0.40))
    b.sheet([rows[0], inner], LAPEL, closed=False)
    # lapels: a wedge that lies on the cloth, folded along the front edge. z, width in degrees, how far it stands off
    for sign in (1, -1):
        rings = []
        for z, wide, off in ((1.462, 16, 0.012), (1.418, 27, 0.013), (1.400, 20, 0.012), (1.385, 34, 0.013), (1.270, 21, 0.011), (1.120, 5, 0.006)):
            row = [float(np.interp(z, [r[0] for r in BLAZER], [r[q] for r in BLAZER])) for q in range(1, 6)]
            line = []
            for a, d, sh in ((row[4] - 1.5, 0.004, 0.94), (row[4] + wide, off, 1.06), (row[4] + wide + 1, -0.004, 0.55)):
                co = coat_point((z, row[0] + d, row[1] + d, row[2], row[3]), sign * a)
                line.append(b.vert(co, K.spine_weights(z), sh))
            rings.append(line)
        b.sheet(rings, LAPEL)
    # collar round the nape
    rings = []
    for a in (66, 105, 145, 180, -145, -105, -66):
        line = []
        for z, d, sh in ((1.492, -0.006, 0.70), (1.494, 0.008, 1.0), (1.452, 0.026, 0.95)):
            co = coat_point((z, 0.078 + d, 0.074 + d, 0.012, 2.0), a)
            line.append(b.vert(co, {"chest": 1.0}, sh))
        rings.append(line)
    b.sheet(rings, LAPEL, lengthwise=True)
    for end in (rings[0], rings[-1][::-1]):
        b.quad(end, [H.uv(LAPEL, 0.3, 0.3), H.uv(LAPEL, 0.3, 0.6), H.uv(LAPEL, 0.6, 0.6)])
    # lining from the shoulders up to the neck, behind: otherwise the open collar would show the room
    b.sheet([[b.vert(co, {"chest": 1.0}, 0.80 if k in (0, 1, 5, 6) else sh) for k, co in enumerate(K.oval(0, cy, z, rx, ry, [48 + 264 / 6 * k for k in range(7)]))] for z, rx, ry, cy, sh in ((1.480, 0.040, 0.044, 0.012, 0.50), (1.463, 0.094, 0.092, 0.012, 0.42))], LAPEL, closed=False)
    for s in "lr":
        sx = 1 if s == "l" else -1
        rings = [holes[s]]
        for x, z, lean, rt, ry, w in ((0.163, 1.358, 0.34, 0.060, 0.068, {"upper_arm": 0.48, "shoulder": 0.52}), (0.184, 1.326, 0.62, 0.058, 0.066, {"upper_arm": 0.82, "shoulder": 0.18})):
            rings.append(B.arm_ring(b, s, Vector((x, 0.003, z)), Vector((lean, 0, math.sqrt(1 - lean * lean))), rt, ry, w, 8, 0.96, 0.25))
        for i, (d, rt, ry, bone, nxt, share, sh) in enumerate(SLEEVES):
            j = 1 + (rng.uniform(-0.05, 0.05) if i < 4 else 0)
            rings.append(B.arm_ring(b, s, K.arm(d), K.ARM_OUT, rt * j, ry * j, {bone: 1 - share, nxt: share}, 8, sh))
        b.sheet(rings, SLEEVE, lengthwise=True)
        b.lid(rings[-1], SLEEVE, {"forearm_" + s: 1.0}, (-K.ARM_DIR.x * 0.02 * sx, 0, -K.ARM_DIR.z * 0.02), 0.36)
        b.mat = FACE_SKIN
        arm = B.arm_rows(b, BODY, s, 8, BODY["arm"])
        b.sheet(arm, CHEST_SKIN, lengthwise=True)
        B.hand(b, BODY, s, arm[-1])
        b.mat = CLOTH


def build_jeans(b):
    b.mat = CLOTH
    place = lambda z: (JEANS_Z[0] - z) / (JEANS_Z[0] - JEANS_Z[1])
    rings = []
    for z, rx, ry, cy, p, sh in WAIST:
        ring = []
        for k, co in enumerate(K.oval(0, cy, z, rx, ry, [30 * k for k in range(12)], p)):
            part = 0.45 * K.smoothstep((1.0 - z) / 0.115) * abs(co.x) / rx
            ring.append(b.vert(co, {"hips": 1 - part, "thigh_" + ("l" if 0 < k < 6 else "r"): part} if k % 6 else {"hips": 1.0}, sh))
        rings.append(ring)
    b.sheet(rings, JEANS, ts=[place(r[0]) for r in WAIST], lengthwise=True)
    last = B.legs(b, rings[-1], [r[:6] for r in WIDE_LEG], JEANS, crotch=((-0.076, 0.822), (0.012, 0.800), (0.094, 0.824)),
                  ts=[place(WAIST[-1][0])] + [place(r[0]) for r in WIDE_LEG], shades=[r[6] for r in WIDE_LEG])
    for s, ring in last.items():
        b.lid(ring, JEANS, {"shin_" + s: 1.0}, (0, 0, 0.035), 0.34, at=(0.5, 0.5), size=0.03)


def build_shoes(b):
    b.mat = CLOTH
    f = BODY["foot"]
    for s, sx in (("l", 1), ("r", -1)):
        shoe = []
        for y, hw, h, toe in LOAFER:
            section = ((0.94, 0.0), (1.0, 0.026), (0.84, 0.046), (0.40, h), (-0.40, h), (-0.84, 0.046), (-1.0, 0.026), (-0.94, 0.0))
            lean = -0.007 if y < -0.12 else 0.0
            shoe.append([b.vert((sx * (0.090 + lean + x * hw * f), y * f, min(zz, h)), {"foot_" + s: 1 - toe, "toe_" + s: toe}, 0.7 if zz == 0 else 1.0) for x, zz in section])
        b.sheet(shoe, SHOE, lengthwise=True)
        b.lid(shoe[0], SHOE, {"foot_" + s: 1.0}, (0, 0.004, 0), 0.9, at=(0.1, 0.5), size=0.15)
        b.lid(shoe[-1], SHOE, {"toe_" + s: 1.0}, (0, -0.005, 0), 0.9, at=(0.9, 0.5), size=0.10)


def build_bag(b, first):
    """A small bag at her left hip, its strap over the right shoulder. Both follow the surface of body and clothes; `first`: where their vertices begin."""
    b.mat = CLOTH
    b.bm.verts.index_update()
    tree = BVHTree.FromPolygons([v.co for v in b.bm.verts], [[v.index for v in f.verts] for f in b.bm.faces if min(v.index for v in f.verts) >= first])

    def surface(a, z):
        out = Vector((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0))
        hit = tree.ray_cast(Vector((0, 0.005, z)) + out * 0.6, -out, 0.6)[0]
        return out, (hit - Vector((0, 0.005, z))).length
    a, mid = 44, 0.855
    out, _ = surface(a, mid)
    far = max(surface(q, z)[1] for q in (24, 34, 44, 54, 64) for z in (0.79, 0.855, 0.92))
    side = Vector((-out.y, out.x, 0))
    w = {"hips": 0.46, "thigh_l": 0.54}
    rings = []
    for z, wide, deep, sh in ((0.922, 0.074, 0.014, 1.0), (0.900, 0.084, 0.024, 1.0), (0.794, 0.088, 0.028, 0.90)):
        rings.append([b.vert(Vector((0, 0.005, z)) + out * (far - 0.006 + 0.028 + deep * v) + side * (wide * u), w, sh * (1.0 if v > 0 else 0.7))
                      for u, v in ((-0.88, 1), (0.88, 1), (1, 0.5), (1, -1), (-1, -1), (-1, 0.5))])
    b.sheet(rings, BAG, closed=True)
    b.lid(rings[0], BAG, w, at=(0.16, 0.16), size=0.08)
    b.lid(rings[-1], BAG, w, shade=0.6, at=(0.16, 0.9), size=0.05)
    # strap: direction and height of each point, then lifted so that it stays taut where the blazer is open
    path = [(27, 0.945), (15, 1.035), (2, 1.130), (-12, 1.230), (-27, 1.330), None, None, None, (-149, 1.345), (-172, 1.215), (152, 1.070), (112, 0.985), (66, 0.935)]
    far_ = [surface(*p)[1] if p else 0 for p in path]
    points = []
    for i, p in enumerate(path):
        if p is None:                           # over the shoulder, close to the collar
            x, y, tip = ((-0.100, -0.050, -0.5), (-0.108, 0.008, 0.0), (-0.104, 0.070, 0.5))[i - 5]
            hit = tree.ray_cast(Vector((x, y, 1.7)), Vector((0, 0, -1)), 0.5)[0]
            points.append((hit + Vector((0, tip * 0.008, 0.008)), Vector((-0.25, tip, 0.9)).normalized()))
            continue
        o = Vector((math.sin(math.radians(p[0])), -math.cos(math.radians(p[0])), 0))
        r = far_[i]
        if 0 < i < 5:
            r = max(r, (far_[i - 1] + far_[i + 1]) / 2 - 0.004)
        points.append((Vector((0, 0.005, p[1])) + o * (r + (0.006 if i < 7 else 0.011)), o))
    rings = []
    for i, (co, up) in enumerate(points):
        along = (points[min(i + 1, len(points) - 1)][0] - points[max(i - 1, 0)][0]).normalized()
        across = along.cross(up).normalized()
        rings.append([b.vert(co + across * (0.011 * u) + up * (0.005 * v), coat_weights(co) if co.z > 0.95 else w, sh) for u, v, sh in ((-1, 0, 0.9), (0, 1, 1.0), (1, 0, 0.9), (0, -1.4, 0.6))])
    b.sheet(rings, (92, 98, 128, 103), lengthwise=True)


# ------------------------------------------------------------------ textures
def sheet_clothes(seed=41):
    r = np.random.default_rng(seed)
    out = np.zeros((128, 128, 3))
    fine = r.normal(0, 0.035, (128, 128))
    worn = C.smooth(r, 16)

    def area(region):
        x0, y0, x1, y1 = region
        yy, xx = np.mgrid[0:y1 - y0, 0:x1 - x0].astype(float)
        return out[y0:y1, x0:x1], xx, yy, fine[y0:y1, x0:x1], worn[y0:y1, x0:x1]

    wool, shiny = C.col((0.300, 0.318, 0.305)), C.col((0.465, 0.480, 0.455))

    def cloth(img, k):
        img[:] = wool[None, None, :] * k[:, :, None]
    # ---- blazer, unrolled: her left front edge at the left, the back in the middle, her right front edge at the right. 14 mm a pixel down
    img, xx, yy, n, big = area(COAT)
    side = np.minimum(xx, 127 - xx)                                                             # pixels from the nearer front edge
    folds = 0.10 * np.sin(xx * 0.27 + 1.9 * np.sin(yy * 0.10)) * np.clip(yy / 30, 0.3, 1) + 0.05 * np.sin(yy * 0.42 + 1.6 * np.sin(xx * 0.13))
    for x0 in (27.0, 48.0):                                                                     # pulled from the armpit
        for step in (0, 6):
            ridge = (side - x0) * (1 if x0 < 40 else -1) + (yy - 14 - step) * 0.7
            folds += 0.16 * np.exp(-(ridge / 1.3) ** 2) * np.clip((yy - 13 - step) / 2, 0, 1) * np.clip((28 + step - yy) / 9, 0, 1)
            folds -= 0.14 * np.exp(-((ridge - 2.6) / 1.4) ** 2) * np.clip((yy - 13 - step) / 2, 0, 1) * np.clip((28 + step - yy) / 9, 0, 1)
    twill = 0.030 * (((xx + yy) % 3) < 1)
    cloth(img, 1 + folds + twill + n + (big - 0.5) * 0.16)
    img[(np.abs(xx - 63.5) < 0.6) & (yy > 4)] *= 0.72                                          # seam and vent of the back
    img[(np.abs(xx - 64.5) < 0.6) & (yy > 38)] *= 0.60
    img[(np.abs(side - 21) < 0.6) & (yy > 15)] *= 0.84                                          # dart in front
    flap = (side > 9) & (side < 21) & (yy > 31) & (yy < 36)                                     # pockets with a flap
    img[flap] *= 1.10
    img[(side > 8) & (side < 22) & ((np.abs(yy - 31) < 0.6) | (np.abs(yy - 36) < 0.6))] *= 0.55
    over(img, 0.55 * ((side > 9) & (side < 21) & (np.abs(yy - 35) < 0.6)) * (0.6 + big * 0.7), shiny)              # edge of the flap, rubbed by the hand
    img[(xx > 13) & (xx < 21) & (np.abs(yy - 14) < 0.8)] *= 0.62                               # breast pocket, on her left only
    img[(np.abs(side - 2.0) < 0.6) & (yy > 8)] *= 0.86                                          # stitching along the edge
    over(img, 0.40 * (side < 1) * (0.5 + big), shiny)
    for x, y in ((4, 26), (4, 33)):                                                             # buttons, on her left
        img[y:y + 2, x:x + 2] = C.col((0.085, 0.080, 0.078))
        img[y:y + 1, x:x + 1] = C.col((0.30, 0.29, 0.28))
    img[50:] *= 0.70                                                                            # turned-up hem
    over(img[51:], np.full((1, 128), 0.35), shiny)
    # ---- sleeve: shoulder on the left, cuff on the right; round: front, outside, back, inside
    img, xx, yy, n, big = area(SLEEVE)
    cloth(img, 1 + 0.12 * np.sin(xx * 0.55 + 2.2 * np.sin(yy * 0.26)) * np.clip((xx - 14) / 12, 0.2, 1) + 0.030 * (((xx + yy) % 3) < 1) + n + (big - 0.5) * 0.16)
    img[:, 3:4] *= 0.66                                                                         # seam of the shoulder
    for x in (34, 41):                                                                          # creases in the bend of the elbow
        img *= (1 - 0.26 * np.exp(-((xx - x - 1.3 * np.sin(yy * 0.5)) / 1.0) ** 2) * ((yy < 7) | (yy > 18)))[:, :, None]
    over(img, 0.60 * np.exp(-((xx - 38) / 5.0) ** 2 - ((yy - 12.5) / 3.6) ** 2) * (0.7 + 0.6 * big), shiny)     # leaning on the desk
    img[9:10, 52:60:3] = C.col((0.085, 0.080, 0.078))                                           # buttons of the cuff
    img[:, 61:62] *= 0.66
    over(img[:, 62:], np.full((24, 2), 0.50) * (0.5 + 0.8 * big[:, 62:]), shiny)
    # ---- lapels, collar, inside: a shade lighter, the edge stitched
    img, xx, yy, n, big = area(LAPEL)
    cloth(img, 1.10 + 0.030 * (((xx + yy) % 3) < 1) + n + (big - 0.5) * 0.16)
    img[:, 10:11] *= 0.62
    over(img[:, 11:12], np.full((24, 1), 0.34), shiny)
    # ---- black top: fine ribs
    img, xx, yy, n, big = area(TOP)
    img[:] = C.col((0.098, 0.094, 0.108))[None, None, :] * (1 + 0.16 * (xx % 2 < 1) + 0.16 * np.sin(yy * 0.6 + 1.5 * np.sin(xx * 0.25)) + 1.6 * n)[:, :, None]
    over(img[1:2], np.full((1, 30), 0.35), (0.26, 0.25, 0.27))
    over(img, 0.20 * np.exp(-((xx - 14.5) / 8) ** 2 - ((yy - 6) / 3) ** 2), (0.26, 0.25, 0.27))
    # ---- jeans: waist on the left, hem on the right, 11 mm a pixel; round: 0.1 front, 0.3 outside, 0.5 back, 0.8 inside
    img, xx, yy, n, big = area(JEANS)
    h, w = xx.shape
    v = (yy + 0.5) / h
    denim, pale = C.col((0.285, 0.395, 0.480)), C.col((0.520, 0.620, 0.680))
    long = 0.09 * np.sin(v * 2 * math.pi * 5 + 1.4 * np.sin(xx * 0.07)) * np.clip((xx - 24) / 20, 0, 1)            # wide legs fall in long folds
    img[:] = denim[None, None, :] * (0.98 + long + 0.05 * (((xx + 2 * yy) % 4) < 2) + n + (big - 0.5) * 0.22)[:, :, None]

    def band(x, y, wide, high, a):
        off = np.abs(v - y)
        over(img, a * np.exp(-((xx - x) / wide) ** 2 - (np.minimum(off, 1 - off) / high) ** 2) * (0.75 + 0.5 * big), pale)
    band(33, 0.10, 15, 0.090, 0.52)                                                             # thigh: rubbed by sitting
    band(51, 0.10, 6, 0.090, 0.48)                                                              # knee
    band(17, 0.50, 11, 0.080, 0.34)                                                             # seat
    for x in (47, 54.5):                                                                        # folds of the knee, behind
        img *= (1 - 0.24 * np.exp(-((xx - x - 1.6 * np.sin(v * 12)) / 1.2) ** 2) * np.clip(np.abs(v - 0.1) * 8 - 1.0, 0, 1))[:, :, None]
    for x in (79, 84.5):                                                                        # the long legs break over the shoe
        img *= (1 - 0.20 * np.exp(-((xx - x - 2.2 * np.sin(v * 15 + x)) / 1.3) ** 2) * np.clip(0.55 + np.sin(v * 23 + x), 0, 1))[:, :, None]
    for y in (0.29, 0.79):                                                                      # side and inner seam, doubled
        img[int(y * h)] *= 0.62
        over(img[int(y * h) + 1:int(y * h) + 2], np.full((1, w), 0.24) * (xx[:1] > 14), pale)
    img[:, 3:4] *= 0.62                                                                         # waistband
    over(img[:, :1], np.full((h, 1), 0.40), pale)
    img[:, w - 4:w - 3] *= 0.70
    over(img[:, w - 12:w - 3], 0.34 * np.clip((xx[:, w - 12:w - 3] - (w - 12)) / 8, 0, 1), (0.235, 0.225, 0.205))  # street dirt, the hem drags
    fray = 0.45 + 0.25 * r.random((h, 3))
    over(img[:, w - 3:], fray * np.where((v[:, :3] > 0.34) & (v[:, :3] < 0.66), 1.0, 0.5), (0.66, 0.70, 0.71))     # trodden at the heel
    # ---- bag: smooth black leather, flap and clasp in front; the lowest rows are the strap
    img, xx, yy, n, big = area(BAG)
    img[:] = C.col((0.112, 0.106, 0.108))[None, None, :] * (1 + 1.2 * n + 0.34 * (big - 0.5))[:, :, None]
    over(img, 0.34 * np.exp(-((yy - 4) / 2.0) ** 2), (0.36, 0.35, 0.36))                       # light on the upper edge
    img[11:12, :12] *= 0.45                                                                     # lower edge of the flap
    over(img[10:11, :12], np.full((1, 12), 0.35), (0.38, 0.37, 0.38))
    img[9:13, 2:4] = C.col((0.66, 0.52, 0.25))
    img[9:10, 2:4] = C.col((0.88, 0.76, 0.46))
    over(img[18:21, :12], np.full((3, 12), 0.30) * (0.5 + big[18:21, :12]), (0.33, 0.31, 0.30))                    # lower corners, scuffed
    img[22:28] = C.col((0.118, 0.110, 0.110))[None, None, :] * (1 + n[22:28])[:, :, None]
    over(img[24:25], np.full((1, 36), 0.30), (0.34, 0.33, 0.33))
    # ---- loafers, heel on the left, toes on the right; round: sole edge, side, top, side, sole
    img, xx, yy, n, big = area(SHOE)
    img[:] = C.col((0.105, 0.088, 0.086))[None, None, :] * (1 + n * 1.5 + 0.3 * (big - 0.5))[:, :, None]
    for a, b_ in ((0, 3), (15, 18)):
        img[a:b_] = C.col((0.19, 0.160, 0.140)) * (1 + n[a:b_] * 1.5)[:, :, None]
    img[18:] *= 0.55
    img[3:15, 21:22] *= 0.45                                                                    # the strap across the instep
    over(img[3:15, 19:21], np.full((12, 2), 0.28), (0.32, 0.29, 0.28))
    over(img[3:15], 0.45 * np.clip((xx[3:15] - 29) / 6, 0, 1) * (0.4 + big[3:15]), (0.34, 0.30, 0.28))             # scuffed toes
    return out


def make(head):
    B.use(BODY)
    bpy.context.scene.render.fps = K.FPS
    f = B.scale(BODY)
    C.make_textures({"beatrice_face": H.sheet_head(head), "beatrice_modest": sheet_clothes()})
    rig = K.build_armature("Skeleton", f)
    b = H.Figure()
    b.mat = FACE_SKIN
    H.build_face(b, head, with_neck=False)
    head.build_hair(b)
    top = len(b.shade)                          # face and hair
    B.neck(b, BODY)
    build_front(b)
    build_jeans(b)
    build_shoes(b)
    build_blazer(b)
    build_bag(b, top)
    obj = K.skin(b, rig, "Body", [C.ctx.materials["beatrice_face"], C.ctx.materials["beatrice_modest"]], f, sharp=38, soft=top)
    tris = sum(len(p.vertices) - 2 for p in obj.data.polygons)
    high = max(v.co.z for v in obj.data.vertices)
    print("BUILD: beatrice triangles=%d vertices=%d bones=%d height=%.3f" % (tris, len(obj.data.vertices), len(rig.data.bones), high))
    assert abs(high - BODY["height"]) < 0.010
    K.add_action(rig, "idle-loop", K.IDLE_FRAMES, lambda t: K.pose_idle(t, BODY["arms_out"]), f)
    K.add_action(rig, "walk-loop", K.WALK_FRAMES, lambda t: K.pose_walk(t, BODY["arms_out"]), f)
    return obj, rig, tris


def stand(rig, name="idle-loop", frame=0):
    strip = rig.animation_data.nla_tracks[name].strips[0]
    rig.animation_data.action, rig.animation_data.action_slot = strip.action, strip.action_slot
    bpy.context.scene.frame_set(frame)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["modest"]
    if args[0] == "check":
        C.init(os.path.join(tempfile.gettempdir(), "beatrice_check"), "beatrice")
        number = args[1] if len(args) > 1 else CHOSEN
        obj, rig, _ = make(H.load("beatrice_%s" % number))
        stand(rig)
        out = os.path.join(K.ROOT, "blender", "previews", "beatrice")
        os.makedirs(out, exist_ok=True)
        B.silhouette(obj, os.path.join(out, "dang_%s.png" % number), BODY["height"], ("black", "clay", "texture"))
    else:
        for n in args:
            C.init(K.ROOT, "beatrice_" + n)
            tris = make(H.load("beatrice_%s" % (CHOSEN if n == "modest" else n)))[2]
            assert 1200 <= tris <= MAX_TRIS, tris
            K.export_character("beatrice_" + n)
            C.save_blend()
