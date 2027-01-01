"""
Alice, outfit alice_now (docs/NHAN-VAT.md). Reference for clothes, build and colours: docs/ref/nhan-vat/alice_1_hien-tai.png.
Her heads (face, hair, hair colour) are numbered: heads/alice_1.py, heads/alice_2.py and so on. To add one, write the next file.

Run (from the project root), all heads or only some:
    "C:\\Program Files\\Blender Foundation\\Blender 5.1\\blender.exe" -b --python-exit-code 1 -P blender\\scripts\\char_alice.py
    "C:\\Program Files\\Blender Foundation\\Blender 5.1\\blender.exe" -b --python-exit-code 1 -P blender\\scripts\\char_alice.py -- 4 5

Outputs per head: assets/models/alice_<n>.glb, assets/textures/alice_<n>/{alice_face,alice_now}.png, blender/src/alice_<n>.blend.
"now" instead of a number (also part of "all") builds assets/models/alice_now.glb, the one for the game, with the head CHOSEN.

Skeleton, idle and walk come from characters.py. Like there, all numbers are for a body of 1.75 m; HEIGHT scales the result.
Two sheets of 128x128: alice_face (face, hair, skin: from the head) and alice_now (clothes).
"""
import glob
import math
import os
import re
import sys

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import characters as K  # noqa: E402
import common as C  # noqa: E402
import head_kit as H  # noqa: E402
from head_kit import over, uv  # noqa: E402

CHOSEN = 5                                      # the head alice_now.glb wears
HEIGHT = 1.65
SCALE = HEIGHT / K.HEIGHT
ARMS_OUT = 11.0                                 # the hoodie is wide, so the arms hang further out
K.SHOULDER.x = 0.152                            # narrower shoulders than the sample body

# ---- regions of the clothes sheet in pixels: left, top, right, bottom
TORSO, SLEEVE, KNIT = (0, 0, 128, 48), (0, 48, 64, 76), (64, 48, 128, 76)
PLAID, TIGHTS, SHOE, RIB = (0, 76, 128, 104), (0, 104, 48, 128), (48, 104, 96, 128), (96, 104, 128, 128)
FACE_SKIN, CLOTH = 0, 1                         # material slots

# z range the torso and the skirt cover on the sheet
TORSO_Z, SKIRT_Z = (0.845, 1.500), (0.610, 0.880)


# ------------------------------------------------------------------ clothes
# z, half width, half depth, centre y, squareness, shade. The cloth hangs over the tight band at the hem.
HOODIE = ((0.845, 0.172, 0.126, 0.010, 2.3, 0.60), (0.892, 0.170, 0.124, 0.010, 2.3, 0.80), (0.925, 0.185, 0.142, 0.008, 2.3, 0.90), (1.040, 0.172, 0.130, 0.004, 2.3, 1.0),
          (1.160, 0.166, 0.121, 0.002, 2.3, 1.0), (1.290, 0.168, 0.124, -0.002, 2.4, 0.80), (1.365, 0.162, 0.110, 0.003, 2.3, 0.95), (1.432, 0.132, 0.090, 0.008, 2.1, 0.90),
          (1.478, 0.080, 0.076, 0.010, 2.0, 0.60))
HOLE = 5                                        # the arm hole spans the rings 5, 6, 7
# distance below the shoulder, half thickness, half depth, bone, next bone, share of the next bone
SLEEVE_RINGS = ((0.140, 0.054, 0.061, "upper_arm", "shoulder", 0.04), (0.222, 0.046, 0.051, "upper_arm", "forearm", 0.05), (0.262, 0.054, 0.060, "upper_arm", "forearm", 0.30),
                (0.292, 0.043, 0.048, "upper_arm", "forearm", 0.62), (0.330, 0.051, 0.056, "forearm", "upper_arm", 0.05), (0.470, 0.051, 0.055, "forearm", "hand", 0.0),
                (0.492, 0.033, 0.038, "forearm", "hand", 0.10), (0.530, 0.032, 0.037, "forearm", "hand", 0.40))
HAND = ((0.515, 0.019, 0.026, "forearm", "hand", 0.35), (0.565, 0.018, 0.036, "forearm", "hand", 0.94), (0.604, 0.017, 0.041, "hand", "fingers", 0.10),
        (0.640, 0.015, 0.038, "hand", "fingers", 0.55), (0.700, 0.008, 0.024, "hand", "fingers", 1.0))
LEG = ((0.745, 0.082, 0.008, 0.060, 0.072, 0.0), (0.670, 0.087, 0.006, 0.062, 0.074, 0.0), (0.550, 0.087, 0.000, 0.051, 0.059, 0.10), (0.490, 0.088, -0.003, 0.046, 0.055, 0.50),
       (0.435, 0.088, 0.003, 0.043, 0.053, 0.90), (0.330, 0.088, 0.015, 0.045, 0.057, 1.0), (0.140, 0.088, 0.018, 0.031, 0.038, 1.0))
# y, half width, height, share of the toe bone
BOOT = ((0.072, 0.026, 0.066, 0.0), (0.050, 0.037, 0.104, 0.0), (-0.052, 0.040, 0.080, 0.0), (-0.100, 0.040, 0.054, 0.5), (-0.142, 0.036, 0.044, 1.0), (-0.166, 0.021, 0.032, 1.0))


def build_hoodie(b):
    b.mat = CLOTH
    rng = np.random.default_rng(7)
    torso = []
    for i, (z, rx, ry, cy, p, sh) in enumerate(HOODIE):
        ring = []
        for k, co in enumerate(K.oval(0, cy, z, rx, ry, [30 * k for k in range(12)], p)):
            w = K.spine_weights(z)
            s = "l" if 0 < k < 6 else "r"
            shade = sh
            if 1 < i < 5:                       # loose cloth: no two folds alike
                co += Vector((co.x, co.y - cy, 0)).normalized() * rng.uniform(-0.007, 0.007) + Vector((0, 0, rng.uniform(-0.010, 0.010)))
            if i in (2, 3) and k in (0, 1, 11):
                co.y -= 0.012                   # the pocket in front stands off a little
            if k in (2, 3, 4, 8, 9, 10):
                grip = {5: (0.10, 0.18), 6: (0.35, 0.25), 7: (0.50, 0.12)}.get(i, (0.0, 0.0))
                w = {q: v * (1 - sum(grip)) for q, v in w.items()}
                w["shoulder_" + s], w["upper_arm_" + s] = grip
                if i == HOLE:
                    shade = 0.58                # armpit
            if i < 3 and k % 6:                 # the hem gives way a little when the leg swings
                part = (0.22, 0.14, 0.08)[i] * abs(co.x) / rx
                w = {q: v * (1 - part) for q, v in w.items()}
                w["thigh_" + s] = part
            ring.append(None if i == HOLE + 1 and k in (3, 9) else b.vert(co, w, shade))
        torso.append(ring)
    ts = [(TORSO_Z[1] - r[0]) / (TORSO_Z[1] - TORSO_Z[0]) for r in HOODIE]
    holes = {"l": [torso[r][k] for r, k in ((6, 2), (7, 2), (7, 3), (7, 4), (6, 4), (5, 4), (5, 3), (5, 2))],
             "r": [torso[r][k] for r, k in ((6, 10), (7, 10), (7, 9), (7, 8), (6, 8), (5, 8), (5, 9), (5, 10))]}
    for k in (3, 9):
        torso[HOLE + 1][k] = torso[HOLE][k]
    b.sheet(torso, TORSO, ts=ts, start=0.5, skip={(j, k) for j in (HOLE, HOLE + 1) for k in (2, 3, 8, 9)})
    for s, sx in (("l", 1), ("r", -1)):
        def ring_at(centre, across, rt, ry, w, angles, sh=1.0, jitter=0.0):
            out = []
            for a in angles:
                q = math.radians(a)
                j = 1 + rng.uniform(-jitter, jitter)
                co = centre + across * (rt * j * math.sin(q)) + Vector((0, -ry * j * math.cos(q), 0))
                out.append(b.vert((co.x * sx, co.y, co.z), {"%s_%s" % (n, s): v for n, v in w.items()}, sh if a > 200 else max(sh, 0.90)))
            return out
        eight, six = [45 * k for k in range(8)], [60 * k for k in range(6)]
        rings = [holes[s], ring_at(Vector((0.172, 0.003, 1.358)), Vector((0.22, 0, 0.975)), 0.063, 0.066, {"upper_arm": 0.48, "shoulder": 0.52}, eight, 0.60),
                 ring_at(Vector((0.193, 0.003, 1.334)), Vector((0.55, 0, 0.835)), 0.060, 0.065, {"upper_arm": 0.82, "shoulder": 0.18}, eight, 0.66)]
        for i, (d, rt, ry, bone, nxt, share) in enumerate(SLEEVE_RINGS):
            rings.append(ring_at(K.arm(d), K.ARM_OUT, rt, ry, {bone: 1 - share, nxt: share}, eight, 0.72 if i == 0 else 0.92, 0.07 if i < 6 else 0.0))
        b.sheet(rings[:-1], SLEEVE, lengthwise=True)
        b.sheet(rings[-2:], RIB, start=0.5)
        b.lid(rings[-1], RIB, {"forearm_" + s: 0.6, "hand_" + s: 0.4}, shade=0.45)
        b.mat = FACE_SKIN
        rings = [ring_at(K.arm(d), K.ARM_OUT, rt, ry, {bone: 1 - share, nxt: share}, six) for d, rt, ry, bone, nxt, share in HAND]
        b.sheet(rings, (64, 97, 104, 127))
        tip = K.ARM_DIR * 0.006
        b.lid(rings[-1], (64, 97, 104, 127), {"fingers_" + s: 1.0}, (tip.x * sx, 0, tip.z), at=(0.5, 0.95), size=0.04)
        base, end = K.arm(0.553, 0, -0.020), K.arm(0.630, -0.004, -0.060)
        along = (end - base).normalized()
        across = along.cross(K.ARM_OUT).normalized()
        rings = []
        for t, r, thumb in ((0.0, 0.013, 0.3), (0.55, 0.012, 0.9), (1.0, 0.007, 1.0)):
            ring = []
            for k in range(4):
                a = math.pi / 2 * k
                co = base.lerp(end, t) + K.ARM_OUT * (r * math.cos(a)) + across * (r * math.sin(a))
                ring.append(b.vert((co.x * sx, co.y, co.z), {"hand_" + s: 1 - thumb, "thumb_" + s: thumb}))
            rings.append(ring)
        b.sheet(rings, (106, 97, 127, 127))
        b.lid(rings[-1], (106, 97, 127, 127), {"thumb_" + s: 1.0}, at=(0.5, 0.95), size=0.04)
        b.mat = CLOTH
    # the hood lies on the back, flat at the top where the scarf presses it
    hood = []
    for z, rx, front, back, sh in ((1.470, 0.085, 0.055, 0.110, 0.60), (1.425, 0.120, 0.060, 0.158, 0.90), (1.350, 0.098, 0.080, 0.158, 1.0), (1.292, 0.040, 0.095, 0.128, 0.72)):
        hood.append([b.vert(co, {"chest": 1.0}, sh) for co in K.oval(0, (front + back) / 2, z, rx, (back - front) / 2, [60 * k for k in range(6)], 2.4)])
    b.sheet(hood, (0, 50, 64, 74), start=0.5)
    b.lid(hood[-1], SLEEVE, {"chest": 1.0}, shade=0.6)


def build_scarf(b):
    """Two turns round the neck and one end hanging down in front, on the right side of the body."""
    b.mat = CLOTH
    # radius x, radius y, centre y, height at the back, drop in front, half thickness across and upright
    for rx, ry, cy, z, drop, tilt, th, up, sh in ((0.073, 0.084, 0.004, 1.488, 0.020, 0.004, 0.026, 0.030, 0.92), (0.120, 0.110, 0.002, 1.458, 0.078, -0.020, 0.037, 0.048, 1.0)):
        rings = []
        for k in range(10):
            a = math.radians(36 * k + 18)
            front = (0.5 + 0.5 * math.cos(a)) ** 1.5
            out = Vector((math.sin(a), -math.cos(a), 0))
            mid = Vector((rx * math.sin(a), cy - ry * math.cos(a), z - drop * front + tilt * math.sin(a)))
            fat = 1.0 + 0.05 * (-1) ** k + 0.15 * front
            ring = []
            for q in range(5):
                f = math.radians(72 * q + 90)
                inside = math.cos(f) < -0.3
                ring.append(b.vert(mid + out * (th * fat * math.cos(f)) + Vector((0, 0, up * fat * math.sin(f))), {"chest": 0.85, "neck": 0.15} if z > 1.48 else {"chest": 1.0},
                                   sh * (0.55 if inside else (0.72 if q in (3, 4) else 1.0))))
            rings.append(ring)
        rings.append(rings[0])
        b.sheet(rings, KNIT[:2] + (121, 76), lengthwise=True)                                      # without the fringe
    tail = []
    for z, x, wide, y, th, sh in ((1.385, -0.034, 0.048, -0.118, 0.024, 0.70), (1.310, -0.046, 0.056, -0.138, 0.020, 0.92), (1.220, -0.050, 0.060, -0.135, 0.016, 1.0),
                                  (1.120, -0.056, 0.063, -0.134, 0.014, 1.0), (1.085, -0.057, 0.061, -0.133, 0.006, 0.85)):
        w = K.spine_weights(z)
        tail.append([b.vert((x + dx * wide, y + dy * (th + 0.012 if dy > 0 else th), z - 0.010 * dx), w, sh * (0.6 if dy > 0 else 1.0)) for dx, dy in ((-1, 0), (-0.72, -1), (0.72, -1), (1, 0), (0, 1))])
    b.sheet(tail, KNIT, lengthwise=True)
    b.lid(tail[-1], KNIT, {"spine": 0.7, "chest": 0.3}, shade=0.6)


def build_skirt(b):
    b.mat = CLOTH
    n = 20
    rings = []
    for z, rx, ry, cy, pleat, sh in ((0.880, 0.160, 0.114, 0.010, 0.0, 0.55), (0.790, 0.180, 0.138, 0.008, 0.003, 0.80), (0.700, 0.196, 0.160, 0.006, 0.006, 1.0), (0.610, 0.208, 0.176, 0.006, 0.008, 0.82)):
        ring = []
        for k in range(n):
            out = pleat * (1 if k % 2 else -1)
            co = K.oval(0, cy, z, rx + out, ry + out, [360 / n * k], 2.1)[0]
            leg = 0.80 * K.smoothstep((0.900 - z) / 0.22)
            left = K.smoothstep(0.5 + co.x / 0.11)
            ring.append(b.vert(co, {"hips": 1 - leg, "thigh_l": leg * left, "thigh_r": leg * (1 - left)}, sh * (1.0 if k % 2 else 0.62)))
        rings.append(ring)
    b.sheet(rings, PLAID, ts=[(SKIRT_Z[1] - z) / (SKIRT_Z[1] - SKIRT_Z[0]) for z in (0.880, 0.790, 0.700, 0.610)])
    b.lid(rings[-1], TIGHTS, {"hips": 0.4, "thigh_l": 0.3, "thigh_r": 0.3}, (0, 0, 0.11), 0.45)


def build_legs(b):
    b.mat = CLOTH
    for s, sx in (("l", 1), ("r", -1)):
        rings = []
        for z, cx, cy, rx, ry, shin in LEG:
            sh = 0.5 if z > 0.70 else (0.72 if z > 0.65 else 1.0)
            rings.append([b.vert((co.x * sx, co.y, co.z), {"thigh_" + s: 1 - shin, "shin_" + s: shin}, sh) for co in K.oval(cx, cy, z, rx, ry, [45 * k for k in range(8)], 2.1)])
        b.sheet(rings, TIGHTS)
        shaft = [[b.vert((co.x * sx, co.y, co.z), {"shin_" + s: w, "foot_" + s: 1 - w}, sh) for co in K.oval(0.088, cy, z, rx, ry, [45 * k for k in range(8)], 2.2)]
                 for z, cy, rx, ry, w, sh in ((0.168, 0.019, 0.041, 0.049, 0.95, 0.90), (0.072, 0.018, 0.035, 0.046, 0.15, 0.80))]
        b.sheet(shaft, SHOE, ts=(0.0, 0.55))
        b.lid(shaft[0], SHOE, {"shin_" + s: 1.0}, (0, 0, -0.01), 0.45, at=(0.5, 0.3), size=0.1)
        shoe = []
        for y, hw, h, toe in BOOT:
            section = ((0.90, 0.0), (1.0, 0.030), (0.90, 0.055), (0.42, h), (-0.42, h), (-0.90, 0.055), (-1.0, 0.030), (-0.90, 0.0))
            lean = -0.008 if y < -0.12 else 0.0
            # the sole stays 3 cm high all along: its edge is drawn on the sheet
            shoe.append([b.vert((sx * (0.090 + lean + x * hw), y, min(zz, h)), {"foot_" + s: 1 - toe, "toe_" + s: toe}, 0.7 if zz == 0 else 1.0) for x, zz in section])
        b.sheet(shoe, SHOE, lengthwise=True)
        b.lid(shoe[0], SHOE, {"foot_" + s: 1.0}, (0, 0.004, 0), 0.9, at=(0.1, 0.5), size=0.15)
        b.lid(shoe[-1], SHOE, {"toe_" + s: 1.0}, (0, -0.005, 0), 0.9, at=(0.9, 0.5), size=0.15)


# ------------------------------------------------------------------ textures
def sheet_clothes(seed=22):
    r = np.random.default_rng(seed)
    out = np.zeros((128, 128, 3))
    fine = r.normal(0, 0.035, (128, 128))
    worn = C.smooth(r, 16)

    def area(region):
        x0, y0, x1, y1 = region
        yy, xx = np.mgrid[0:y1 - y0, 0:x1 - x0].astype(float)
        return out[y0:y1, x0:x1], xx, yy, fine[y0:y1, x0:x1], worn[y0:y1, x0:x1]

    wine, faded = C.col((0.315, 0.120, 0.138)), C.col((0.50, 0.290, 0.280))

    def cloth(img, k):
        img[:] = wine[None, None, :] * k[:, :, None]
    # ---- hoodie, unrolled: the front is the middle, 8.6 mm a pixel across, 13.6 mm down
    img, xx, yy, n, big = area(TORSO)
    folds = 0.10 * np.sin(xx * 0.33 + 2.2 * np.sin(yy * 0.11) + yy * 0.10) + 0.06 * np.sin(xx * 0.71 - yy * 0.21)
    cloth(img, 1 + folds * np.clip(yy / 30, 0.3, 1) + n + (big - 0.5) * 0.12)
    mid = np.abs(xx - 63.5)
    top, low = 31.5, 42.5                                                                       # pocket, just above the band
    edge = 13 + np.clip(yy - top, 0, 6) * 1.1                                                   # slanted openings
    inside = (mid < edge) & (yy > top) & (yy < low)
    img[inside] *= 1.10
    line = (np.abs(mid - edge) < 1.0) & (yy > top) & (yy < low) | (np.abs(yy - top) < 0.9) & (mid < 14)
    img[line] *= 0.50
    rub = (np.abs(mid - edge + 2.0) < 1.1) & (yy > top + 1) & (yy < top + 8)                    # hands go in and out here
    img[rub] = img[rub] * 0.2 + faded * 0.8
    img[44:] *= (0.78 + 0.28 * (xx[44:] % 3 < 1.5))[:, :, None]                                # ribbed band at the hem
    img[44:45] *= 0.62
    img[47:] = img[47:] * 0.6 + faded * 0.4                                                     # its lower edge is worn
    # ---- sleeve, shoulder on the left, wrist on the right; round: front, outside, back, inside
    img, xx, yy, n, big = area(SLEEVE)
    cloth(img, 1 + 0.07 * np.sin(xx * 0.62 + 2.6 * np.sin(yy * 0.25)) * np.clip((xx - 12) / 14, 0.2, 1) + n + (big - 0.5) * 0.12)
    elbow = np.exp(-((xx - 37) / 5.5) ** 2 - ((yy - 13) / 4.5) ** 2)
    over(img, 0.95 * elbow * (0.8 + 2.5 * np.abs(n)), faded)                                    # rubbed on tables
    img[:, 10:12] *= 0.66                                                                       # seam of the sleeve
    img[:, 60:] *= 0.8
    # ---- scarf: thick ribs along its length
    img, xx, yy, n, big = area(KNIT)
    rib = np.abs((yy % 4) - 1.5) / 1.5
    stitch = ((xx + (yy // 4) * 2) % 4 < 1)
    img[:] = C.col((0.86, 0.066, 0.066))[None, None, :] * (1.10 - 0.34 * np.clip(rib, 0, 1) - 0.05 * stitch + n + (big - 0.5) * 0.16)[:, :, None]
    img[:, 58:] *= (0.55 + 0.6 * ((yy[:, 58:] % 3) < 1.5))[:, :, None]                          # fringe at the end
    # ---- skirt: blue and green tartan, a red line, a thin pale one. 16 pixels a repeat, 8 repeats
    img, xx, yy, n, big = area(PLAID)
    navy, green = C.col((0.085, 0.105, 0.20)), C.col((0.075, 0.185, 0.155))
    across, down = (xx % 16 < 8), ((yy + 3) % 14 < 7)
    img[:] = np.where(across[:, :, None], navy, green) * 0.5 + np.where(down[:, :, None], navy, green) * 0.5
    img *= (1 + 0.25 * (across == down))[:, :, None]
    for hit, rgb, a in ((xx % 16 // 2 == 2, (0.50, 0.085, 0.085), 0.62), ((yy + 3) % 14 // 2 == 1, (0.50, 0.085, 0.085), 0.62),
                        (xx % 16 == 12, (0.55, 0.52, 0.40), 0.40), ((yy + 3) % 14 == 10, (0.55, 0.52, 0.40), 0.40)):
        over(img, hit * a, rgb)
    img *= (1 + n * 1.5 + (big - 0.5) * 0.14)[:, :, None]
    img[26:] *= 0.72                                                                            # turned-up hem
    # ---- tights: thinner and lighter over knee and calf
    img, xx, yy, n, big = area(TIGHTS)
    img[:] = C.col((0.070, 0.064, 0.075))[None, None, :] * (1 + n * 2.5 + 0.20 * (big - 0.5))[:, :, None]
    over(img, 0.50 * np.exp(-((yy - 10.5) / 2.6) ** 2) * np.clip(np.cos(xx / 48 * 2 * math.pi), 0, 1), (0.21, 0.165, 0.165))       # stretched at the knee
    over(img, 0.28 * np.exp(-((yy - 16) / 3.0) ** 2) * np.clip(-np.cos(xx / 48 * 2 * math.pi), 0, 1), (0.19, 0.15, 0.15))
    # ---- boots, heel on the left, toes on the right; round: sole edge, side, top, side, sole
    img, xx, yy, n, big = area(SHOE)
    img[:] = C.col((0.115, 0.088, 0.078))[None, None, :] * (1 + n * 2 + 0.3 * (big - 0.5))[:, :, None]
    for a, b_ in ((0, 3), (18, 21)):
        img[a:b_] = C.col((0.27, 0.215, 0.165)) * (1 + n[a:b_] * 2)[:, :, None]
    img[21:] *= 0.55
    over(img[3:18], 0.55 * np.clip((xx[3:18] - 39) / 8, 0, 1) * (0.6 + big[3:18] * 0.6), (0.30, 0.235, 0.20))                      # scuffed toes
    img[3:18, 15:16] *= 0.6
    img[3:18, 29:31] *= 0.6                                                                     # crease where the foot bends
    # ---- ribbed cuffs
    img, xx, yy, n, big = area(RIB)
    cloth(img, 0.78 + 0.28 * (xx % 3 < 1.5) + n)
    img[20:] = img[20:] * 0.55 + faded * 0.45
    return out


def build(name, head):
    C.init(K.ROOT, name)
    bpy.context.scene.render.fps = K.FPS
    C.make_textures({"alice_face": H.sheet_head(head), "alice_now": sheet_clothes()})
    rig = K.build_armature("Skeleton", SCALE)
    b = H.Figure()
    b.mat = FACE_SKIN
    H.build_face(b, head)
    head.build_hair(b)
    soft = len(b.shade)                         # face and hair
    for part in (build_hoodie, build_scarf, build_skirt, build_legs):
        part(b)
    obj = K.skin(b, rig, "Body", [C.ctx.materials["alice_face"], C.ctx.materials["alice_now"]], SCALE, sharp=38, soft=soft)
    top = max(v.co.z for v in obj.data.vertices)
    tris = sum(len(p.vertices) - 2 for p in obj.data.polygons)
    print("BUILD: %s triangles=%d vertices=%d bones=%d height=%.3f" % (name, tris, len(obj.data.vertices), len(rig.data.bones), top))
    assert abs(top - HEIGHT) < 0.005 and 1200 <= tris <= 2000
    K.add_action(rig, "idle-loop", K.IDLE_FRAMES, lambda t: K.pose_idle(t, ARMS_OUT), SCALE)
    K.add_action(rig, "walk-loop", K.WALK_FRAMES, lambda t: K.pose_walk(t, ARMS_OUT), SCALE)
    K.export_character(name)
    C.save_blend()


if __name__ == "__main__":
    wanted = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if not wanted:
        here = os.path.dirname(os.path.abspath(__file__))
        wanted = sorted((re.search(r"_(\d+)\.py$", p).group(1) for p in glob.glob(os.path.join(here, "heads", "alice_*.py"))), key=int) + ["now"]
    for n in wanted:
        build("alice_" + n, H.load("alice_%s" % (CHOSEN if n == "now" else n)))
