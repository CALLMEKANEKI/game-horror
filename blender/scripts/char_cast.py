"""
Characters needed for the rest of Chapter 1 (docs/NHAN-VAT.md): alice_diner, beatrice_young, beatrice_night, kai_casual, father, mother, father_past, mother_past.
They share the cutting patterns here; each has its own head (heads/), body and painted sheet.
References for clothes: docs/ref/nhan-vat/alice_2, beatrice_3, kai_1. Father and mother have none. No logos, no lettering.

Run (from the project root). First the shape, nothing is exported, pictures in blender/previews/cast/:
    "C:\\Program Files\\Blender Foundation\\Blender 5.1\\blender.exe" -b --python-exit-code 1 -P blender\\scripts\\char_cast.py -- check kai_casual
Then export:
    "C:\\Program Files\\Blender Foundation\\Blender 5.1\\blender.exe" -b --python-exit-code 1 -P blender\\scripts\\char_cast.py -- kai_casual father

Outputs: assets/models/<id>.glb, assets/textures/<id>/{<id>_face,<id>}.png, blender/src/<id>.blend
Parts that can be hidden are meshes of their own: "Apron" (alice_diner), "Bag" (beatrice_young), "Jacket" (kai_casual).
"""
import copy
import math
import os
import sys
import tempfile
import types

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import body_kit as B  # noqa: E402
import char_kaine as Home  # noqa: E402
import char_kaine_out as Coat  # noqa: E402
import characters as K  # noqa: E402
import common as C  # noqa: E402
import head_kit as H  # noqa: E402
from head_kit import over  # noqa: E402

SKIN, CLOTH = 0, 1                              # material slots
# the regions of char_kaine, so that its shirt, jeans and shoes can be used as they are
TORSO, SLEEVE, RIB, LEGS, SHOE, EXTRA = Home.TORSO, Home.SLEEVE, Home.RIB, Home.JEANS, Home.SHOE, Home.SEAT
FLAP = (64, 62, 128, 76)                        # collars, cuffs, belts
MAX_TRIS = 3200                                 # with the extra meshes

# ------------------------------------------------------------------ bodies, same layout as body_kit.BODIES
WOMAN = dict(
    height=1.65, head=1.0, shoulder=(0.150, 0.000, 1.390), arm_long=0.97, arms_out=11.0, hand=0.88, foot=0.92,
    torso=((0.905, 0.160, 0.114, 0.014, 2.3, 0.0, 0.0, 0.0, 0.92), (0.975, 0.151, 0.106, 0.012, 2.3, 0.0, 0.0, 0.002, 1.0), (1.040, 0.127, 0.092, 0.007, 2.2, 0.0, 0.0, 0.002, 0.97),
           (1.100, 0.114, 0.084, 0.003, 2.1, 0.0, 0.0, 0.002, 0.95), (1.175, 0.125, 0.090, 0.001, 2.1, 0.002, 0.0, 0.002, 1.0), (1.235, 0.139, 0.098, -0.001, 2.2, 0.012, 0.002, 0.002, 0.92),
           (1.285, 0.144, 0.101, -0.002, 2.3, 0.021, 0.002, 0.002, 0.96), (1.355, 0.144, 0.096, 0.000, 2.3, 0.009, 0.0, 0.002, 1.0), (1.424, 0.129, 0.081, 0.005, 2.1, 0.0, 0.0, 0.0, 1.0),
           (1.458, 0.086, 0.066, 0.010, 2.0, 0.0, 0.0, 0.0, 0.97)),
    hole=(6, 3),
    neck=((1.458, 0.086, 0.066, 0.010, 0.90), (1.488, 0.051, 0.052, 0.011, 0.86), (1.560, 0.0400, 0.046, 0.014, 0.76), (1.650, 0.045, 0.046, 0.022, 0.62)),
    delt=((0.010, -0.034, 0.051, 0.056), (0.030, -0.050, 0.050, 0.055)),
    arm=((0.100, 0.041, 0.047, 0.002, 0.0, "upper_arm", "shoulder", 0.05, 0.98), (0.150, 0.036, 0.041, 0.0, 0.0, "upper_arm", "forearm", 0.0, 0.92),
         (0.205, 0.035, 0.041, 0.0, 0.0, "upper_arm", "forearm", 0.03, 1.0), (0.252, 0.032, 0.036, 0.0, 0.0, "upper_arm", "forearm", 0.16, 0.96),
         (0.285, 0.031, 0.034, 0.0, 0.002, "upper_arm", "forearm", 0.50, 0.96), (0.332, 0.034, 0.037, 0.001, 0.0, "upper_arm", "forearm", 0.92, 1.0),
         (0.400, 0.030, 0.033, 0.0, 0.0, "forearm", "hand", 0.0, 0.98), (0.480, 0.022, 0.026, 0.0, 0.0, "forearm", "hand", 0.04, 0.95), (0.532, 0.0195, 0.0245, 0.0, 0.0, "forearm", "hand", 0.50, 0.92)),
    leg=((0.800, 0.086, 0.008, 0.083, 0.100, 0.0), (0.680, 0.090, 0.000, 0.073, 0.083, 0.0), (0.570, 0.088, -0.002, 0.056, 0.063, 0.03), (0.525, 0.087, -0.004, 0.050, 0.056, 0.14),
         (0.488, 0.087, -0.006, 0.049, 0.055, 0.50), (0.440, 0.087, 0.003, 0.044, 0.050, 0.88), (0.355, 0.089, 0.015, 0.050, 0.058, 1.0), (0.250, 0.088, 0.018, 0.038, 0.045, 1.0),
         (0.120, 0.087, 0.017, 0.029, 0.035, 1.0), (0.060, 0.087, 0.016, 0.030, 0.037, 1.0)),
)


def changed(body, torso=lambda z: (1.0, 1.0, 0.0), chest=1.0, **more):
    """A copy of a body. torso: height -> width, depth, how far the belly moves to the front. chest: how much of its bulge is left."""
    out = copy.deepcopy(body)
    rows = []
    for r in out["torso"]:
        w, d, belly = torso(r[0])
        rows.append((r[0], r[1] * w, r[2] * d, r[3] - belly, r[4], r[5] * chest, *r[6:]))
    out["torso"] = tuple(rows)
    out["neck"] = ((*rows[-1][:4], out["neck"][0][4]),) + tuple(out["neck"][1:])
    out.update(more)
    return out


def kai_trunk(z):
    return (float(np.interp(z, (0.90, 1.10, 1.23, 1.33), (1.12, 1.30, 1.04, 1.00))), float(np.interp(z, (0.90, 1.08, 1.23, 1.33), (1.14, 1.42, 1.16, 1.04))), float(np.interp(z, (0.88, 1.06, 1.20, 1.33), (0.008, 0.034, 0.016, 0.000))))


def mother_trunk(z):
    return float(np.interp(z, (0.90, 1.10, 1.28, 1.42), (1.12, 1.28, 1.14, 1.05))), float(np.interp(z, (0.90, 1.10, 1.28, 1.42), (1.14, 1.34, 1.14, 1.04))), float(np.interp(z, (0.90, 1.08, 1.30), (0.0, 0.012, 0.004)))


BODIES = {
    "alice_diner": changed(WOMAN),
    "beatrice_young": changed(WOMAN, height=1.67),
    "beatrice_night": changed(WOMAN, height=1.67),
    "mother": changed(WOMAN, mother_trunk, height=1.57, arms_out=14.0),
    "father": changed(B.BODIES["A"], lambda z: (float(np.interp(z, (0.9, 1.10, 1.24, 1.40), (1.0, 1.06, 0.95, 0.94))), float(np.interp(z, (0.9, 1.1, 1.3), (1.04, 1.12, 0.94))), 0.004), height=1.70,
                      shoulder=(0.157, -0.002, 1.382), hand=1.0),
    "kai_casual": changed(B.BODIES["C"], kai_trunk, chest=0.35, height=1.80, arms_out=17.0, hand=1.02, foot=1.03),
}


# ------------------------------------------------------------------ parts
def top(b, body, hem, loose, sleeve, region_ts=None, neck_drop=0.014, collar=True):
    """Shirt, sweater or the upper half of a dress. hem: height. loose: height -> how far it stands off. sleeve: (distance, looser by, shade) down to its end."""
    b.mat = CLOTH
    rows = [r for r in body["torso"] if r[0] > hem + 0.012]
    at = [float(np.interp(hem, [r[0] for r in body["torso"]], [r[i] for r in body["torso"]])) for i in range(1, 5)]
    hem_row = (hem, *at, 0.0, 0.0, 0.0, 0.84)
    under = (hem + 0.010, at[0] - 0.008, at[1] - 0.008, at[2], at[3], 0.0, 0.0, 0.0, 0.42)
    rings, holes, gaps = B.torso(b, body, [under, hem_row] + rows, [0.42, 0.84] + [r[8] for r in rows], [loose(hem)] * 2 + [loose(r[0]) for r in rows])
    high = rows[-1][0]
    B.loft(b, rings, TORSO, ts=[(high - max(r[0], hem)) / (high - hem) for r in [under, hem_row] + rows], start=0.5, gaps=gaps)
    B.hem(b, rings[1])
    if collar:
        z, rx, ry, cy, _ = body["neck"][1]
        last, mid = rows[-1], high + (body["neck"][1][0] - high) * 0.45
        band = [rings[-1]]
        for height, wx, wy, sh in ((mid, (last[1] + rx) / 2 + 0.004, (last[2] + ry) / 2 + 0.005, 0.95), (mid - 0.010, rx * 0.86, ry * 0.90, 0.45)):
            ring = [b.vert(co, K.spine_weights(height), sh) for co in K.oval(0, (last[3] + cy) / 2, height, wx, wy, [30 * k for k in range(12)])]
            for v in ring:
                v.co.z -= neck_drop * max(0.0, -v.co.y / 0.07)
            band.append(ring)
        B.loft(b, band, RIB, ts=(1.0, 0.1, 0.0), start=0.5)
        B.hem(b, band[1])
    n = {3: 8, 4: 10}[body["hole"][1]]
    end = sleeve[-1][0]
    for s in "lr":
        b.mat = CLOTH
        arm = [holes[s]] + B.shoulder_rings(b, body, s, n, sleeve[0][1] * 0.8)
        for d, more, sh in sleeve:
            rt, ry, out, y = B.arm_at(body, d)
            bend = float(np.interp(d, (0.17, 0.245, 0.285, 0.335), (0.0, 0.16, 0.50, 0.92)))
            wrist = 0.5 * K.smoothstep((d - 0.45) / 0.12)
            w = {"upper_arm": 1 - bend, "forearm": bend} if d < 0.40 else {"forearm": 1 - wrist, "hand": wrist}
            arm.append(B.arm_ring(b, s, K.arm(d, out, y), K.ARM_OUT, rt + more, ry + more, w, n, sh))
        B.loft(b, arm, SLEEVE, lengthwise=True)
        B.hem(b, arm[-1])
        b.lid(arm[-1], SLEEVE, {("forearm_" if end > 0.3 else "upper_arm_") + s: 1.0}, shade=0.40)
        b.mat = SKIN
        start = end - 0.012
        rt, ry, out, y = B.arm_at(body, start)
        first = (start, rt, ry, out, y, "upper_arm" if start < 0.3 else "forearm", "forearm" if start < 0.3 else "hand", 0.02 if start < 0.3 else 0.3, 0.62)
        skin = (first,) + tuple(r for r in body["arm"] if r[0] > end + 0.006)
        arm = B.arm_rows(b, body, s, n, skin)
        B.loft(b, arm, Home.ARM_SKIN, lengthwise=True)
        B.hand(b, body, s, arm[-1])
    b.mat = CLOTH


def turned_collar(b, body, open_deg, points=0.020, wide=0.016, region=FLAP):
    """A collar that stands at the nape and folds over, its points beside an opening of open_deg on each side of the middle."""
    b.mat = CLOTH
    low, up = body["torso"][-1], body["neck"][1]
    turns = [open_deg + (180 - open_deg) * k / 4 for k in range(5)]
    rings = []
    for a in turns + [-t for t in turns[-2::-1]]:
        tip = 1.0 if abs(a) == open_deg else 0.0
        line = []
        for z, rx, ry, sh in ((1.462, low[1] - 0.004, low[2] - 0.002, 0.50), (1.494 - 0.012 * tip, up[1] + 0.009, up[2] + 0.010, 0.70), (1.501 - 0.012 * tip, up[1] + 0.018, up[2] + 0.019, 1.06),
                              (1.452 - points * tip, low[1] + wide, low[2] + wide + 0.010 * tip, 0.98)):
            line.append(b.vert(K.oval(0, (low[3] + up[3]) / 2, z, rx, ry, [a])[0], {"chest": 1.0}, sh))
        rings.append(line)
    b.sheet(rings, region, lengthwise=True, closed=False)
    for line in zip(*rings):
        if line[0].co.z < 1.46:
            B.hem_line(b, list(line))


def skirt_rows(rows, n, pleat):
    out = []
    for i, (z, rx, ry, cy, sh) in enumerate(rows):
        ring = []
        for k in range(n):
            fold = pleat * (1 if k % 2 else -1) * i / (len(rows) - 1)
            co = K.oval(0, cy, z, rx + fold, ry + fold, [360 / n * k], 2.1)[0]
            leg = 0.82 * K.smoothstep((0.930 - z) / 0.28)
            left = K.smoothstep(0.5 + co.x / 0.13)
            ring.append((co, {"hips": 1 - leg, "thigh_l": leg * left, "thigh_r": leg * (1 - left)}, sh * (1.0 if k % 2 or i == 0 else 0.80)))
        out.append(ring)
    return out


def skirt(b, rows, n=18, pleat=0.006, region=LEGS):
    b.mat = CLOTH
    rings = [[b.vert(*v) for v in ring] for ring in skirt_rows(rows, n, pleat)]
    b.sheet(rings, region, start=0.5)
    B.hem(b, rings[-1])
    b.lid(rings[-1], region, {"hips": 0.4, "thigh_l": 0.3, "thigh_r": 0.3}, (0, 0, 0.13), 0.40, at=(0.5, 0.5), size=0.04)


def stockings(b, body, upto, mat=SKIN, region=Home.ARM_SKIN):
    """Legs that come out of a skirt."""
    b.mat = mat
    rows = [r for r in body["leg"] if r[0] < upto]
    for s, sx in (("l", 1), ("r", -1)):
        rings = [[b.vert((co.x * sx, co.y, co.z), {"thigh_" + s: 1 - shin, "shin_" + s: shin}, 0.60 if i == 0 else 1.0) for co in K.oval(cx, cy, z, rx, ry, [45 * k for k in range(8)], 2.1)]
                 for i, (z, cx, cy, rx, ry, shin) in enumerate(rows)]
        B.loft(b, rings, region)
    b.mat = CLOTH


def shoes(b, body, rows, sole=0.022):
    """rows: y, half width, height, share of the toe bone. sole: thickness of the painted edge."""
    b.mat = CLOTH
    f = body["foot"]
    for s, sx in (("l", 1), ("r", -1)):
        shoe = []
        for y, hw, h, toe in rows:
            section = ((0.94, 0.0), (1.0, sole), (0.88, sole + 0.018), (0.42, h), (-0.42, h), (-0.88, sole + 0.018), (-1.0, sole), (-0.94, 0.0))
            shoe.append([b.vert((sx * (0.088 - (0.007 if y < -0.12 else 0.0) + x * hw * f), y * f, min(zz, h)), {"foot_" + s: 1 - toe, "toe_" + s: toe}, 0.7 if zz == 0 else 1.0) for x, zz in section])
        b.sheet(shoe, SHOE, lengthwise=True)
        for k in (1, 6):
            B.hem_line(b, [ring[k] for ring in shoe])
        b.lid(shoe[0], SHOE, {"foot_" + s: 1.0}, (0, 0.004, 0), 0.9, at=(0.1, 0.5), size=0.15)
        b.lid(shoe[-1], SHOE, {"toe_" + s: 1.0}, (0, -0.005, 0), 0.9, at=(0.9, 0.06), size=0.05)


PUMPS = ((0.070, 0.027, 0.066, 0.0), (0.040, 0.034, 0.070, 0.0), (-0.050, 0.038, 0.058, 0.0), (-0.104, 0.042, 0.048, 0.5), (-0.156, 0.038, 0.040, 1.0), (-0.182, 0.022, 0.030, 1.0))
CHUNKY = ((0.084, 0.034, 0.100, 0.0), (0.054, 0.045, 0.122, 0.0), (-0.050, 0.049, 0.106, 0.0), (-0.104, 0.052, 0.088, 0.5), (-0.160, 0.048, 0.076, 1.0), (-0.192, 0.030, 0.058, 1.0))


# ------------------------------------------------------------------ the people
DRESS = ((1.055, 0.126, 0.096, 0.006, 0.80), (0.960, 0.166, 0.122, 0.010, 0.94), (0.800, 0.198, 0.158, 0.010, 1.0), (0.640, 0.220, 0.184, 0.010, 1.0), (0.500, 0.234, 0.200, 0.010, 0.92))


def alice_diner(b, body):
    top(b, body, 1.050, lambda z: 0.006, ((0.100, 0.007, 0.98), (0.150, 0.013, 0.92), (0.185, 0.015, 0.96)), collar=False)
    turned_collar(b, body, 22, 0.050, 0.016)
    skirt(b, DRESS)
    stockings(b, body, 0.70)
    shoes(b, body, PUMPS)


NIGHTGOWN = ((1.055, 0.130, 0.100, 0.006, 0.84), (0.960, 0.168, 0.126, 0.010, 0.96), (0.800, 0.196, 0.160, 0.010, 1.0), (0.620, 0.212, 0.182, 0.010, 1.0), (0.430, 0.224, 0.198, 0.012, 0.92))


def beatrice_night(b, body):
    """Nightgown with cap sleeves: both arms are bare. Her feet too."""
    top(b, body, 1.050, lambda z: 0.008, ((0.074, 0.006, 1.0), (0.098, 0.012, 0.94)), neck_drop=0.030)
    skirt(b, NIGHTGOWN, pleat=0.008)
    stockings(b, body, 0.66)
    shoes(b, body, PUMPS, sole=0.008)


def headband(b):
    """A white band over the crown, from ear to ear."""
    b.mat = CLOTH
    rings = []
    for k in range(11):
        a = math.radians(180 * k / 10)
        side, up = math.cos(a), math.sin(a)
        mid = H.HAIR_MID + Vector((side * (H.HAIR_R[0] + 0.006), -0.030 + 0.006 * up, up * (H.HAIR_R[2] + 0.008) - 0.004))
        out = Vector((side, 0, up)).normalized()
        rings.append([b.vert(mid + Vector((0, y, 0)) + out * o, {"head": 1.0}, sh) for y, o, sh in ((-0.014, -0.010, 0.8), (-0.011, 0.002, 1.0), (0.011, 0.002, 1.0), (0.014, -0.010, 0.8))])
    b.sheet(rings, (98, 108, 124, 124), lengthwise=True, closed=False)


def apron(b, body):
    """Half apron tied at the waist. Outside the diner this mesh is hidden."""
    b.mat = 0
    rows = [(z, rx + 0.009, ry + 0.010, cy, sh) for z, rx, ry, cy, sh in ((1.050, 0.130, 0.100, 0.006, 0.9),) + DRESS[1:3] + ((0.610, 0.224, 0.188, 0.010, 0.96),)]
    rings = []
    for z, rx, ry, cy, sh in rows:
        line = []
        for a in (-84, -63, -42, -21, 0, 21, 42, 63, 84):
            co = K.oval(0, cy, z, rx, ry, [a], 2.1)[0]
            leg, left = 0.82 * K.smoothstep((0.930 - z) / 0.28), K.smoothstep(0.5 + co.x / 0.13)
            line.append(b.vert(co, {"hips": 1 - leg, "thigh_l": leg * left, "thigh_r": leg * (1 - left)}, sh))
        rings.append(line)
    b.sheet(rings, EXTRA, closed=False)
    band = [[b.vert(co, {"spine": 0.6, "hips": 0.4}, sh) for co in K.oval(0, 0.006, z, rx, ry, [30 * k for k in range(12)], 2.2)] for z, rx, ry, sh in ((1.066, 0.134, 0.105, 1.0), (1.036, 0.146, 0.113, 0.94))]
    b.sheet(band, EXTRA)


def beatrice_young(b, body):
    top(b, body, 1.120, lambda z: 0.005 + 0.010 * max(0.0, (1.20 - z) / 0.08), ((0.100, 0.006, 0.98), (0.140, 0.010, 0.94)), neck_drop=0.020)
    b.mat = SKIN                                # the waist between shirt and jeans
    belly = [r for r in body["torso"] if 0.95 < r[0] < 1.20]
    rings = [[b.vert(co, K.spine_weights(r[0]), 0.66 if r[0] > 1.15 else 1.0) for co in B.torso_ring(r, -0.002)] for r in belly]
    B.loft(b, rings, Home.ARM_SKIN)
    b.mat = CLOTH
    belt = [[b.vert(co, {"hips": 1.0}, sh) for co in K.oval(0, 0.012, z, rx, ry, [30 * k for k in range(12)], 2.3)] for z, rx, ry, sh in ((1.004, 0.140, 0.100, 0.5), (1.006, 0.149, 0.108, 1.0), (0.968, 0.160, 0.116, 1.0), (0.960, 0.155, 0.110, 0.6))]
    B.loft(b, belt, FLAP)
    yoke = [[b.vert(co, {"hips": 1.0}, sh) for co in K.oval(0, 0.013, z, rx, ry, [30 * k for k in range(12)], 2.35)] for z, rx, ry, sh in ((0.974, 0.155, 0.111, 0.9), (0.925, 0.166, 0.119, 1.0), (0.874, 0.164, 0.118, 1.0))]
    B.loft(b, yoke, YOKE, start=0.5)
    rows, seat = Home.JEANS_ROWS, Home.SEAT
    Home.SEAT = YOKE
    Home.JEANS_ROWS = ((0.785, 0.010, 0.0, 0.0, 0.94), (0.680, 0.014, 0.0, 0.0, 1.0), (0.575, 0.024, 0.0, 0.03, 1.0), (0.488, 0.030, 0.0, 0.50, 0.96), (0.400, 0.036, 0.0, 0.94, 1.0),
                       (0.250, 0.046, 0.0, 1.0, 1.0), (0.120, 0.058, 0.0, 1.03, 0.94), (0.052, 0.062, 0.0, 1.22, 0.84))
    Home.build_jeans(b, body)
    Home.JEANS_ROWS, Home.SEAT = rows, seat
    shoes(b, body, CHUNKY, sole=0.046)


YOKE, PINK = (92, 104, 128, 113), (92, 114, 128, 128)      # on the sheet of beatrice_young


def bag(b, body):
    """Pink bag at her right hip, strap over the left shoulder."""
    b.mat = 0
    w = {"hips": 0.6, "thigh_r": 0.4}
    out = Vector((-0.95, 0.10, 0)).normalized()
    side = Vector((out.y, -out.x, 0))
    rings = []
    for z, wide, deep, sh in ((0.960, 0.070, 0.020, 1.0), (0.935, 0.092, 0.034, 1.0), (0.845, 0.092, 0.038, 0.94), (0.822, 0.076, 0.028, 0.8)):
        mid = Vector((0, 0.010, z)) + out * 0.214
        rings.append([b.vert(mid + side * (wide * u) + out * (deep * v), w, sh) for u, v in ((-0.8, 1), (0.8, 1), (1, 0.4), (1, -0.8), (-1, -0.8), (-1, 0.4))])
    b.sheet(rings, PINK)
    b.lid(rings[0], PINK, w, at=(0.5, 0.1), size=0.05)
    b.lid(rings[-1], PINK, w, shade=0.7, at=(0.5, 0.9), size=0.05)
    body_rows = [(z, rx, ry, cy) for z, rx, ry, cy, *_ in body["torso"]]
    points = []
    path = [(-82, 0.950), (-62, 1.030), (-40, 1.110), (-16, 1.200), (6, 1.290), (24, 1.370), (48, 1.425), (90, 1.452), (132, 1.425), (165, 1.340), (-165, 1.210), (-128, 1.080), (-100, 0.955)]
    for a, z in path:
        rx, ry, cy = (float(np.interp(z, [r[0] for r in body_rows], [r[i] for r in body_rows])) for i in (1, 2, 3))
        bust = 0.012 * math.exp(-((z - 1.285) / 0.07) ** 2) * max(0.0, math.cos(math.radians(a)))
        co = K.oval(0, cy, z, rx + 0.010, ry + 0.007 + bust, [a], 2.2)[0]
        points.append((co, Vector((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0.9 if z > 1.42 else 0)).normalized(), z))
    rings = []
    for i, (co, up, z) in enumerate(points):
        along = (points[min(i + 1, len(points) - 1)][0] - points[max(i - 1, 0)][0]).normalized()
        across = along.cross(up).normalized()
        rings.append([b.vert(co + across * (0.013 * u) + up * (0.004 * v), K.spine_weights(z), sh) for u, v, sh in ((-1, 0, 0.9), (0, 1, 1.0), (1, 0, 0.9), (0, -1.2, 0.6))])
    b.sheet(rings, (94, 114, 126, 117), lengthwise=True)


def mother(b, body):
    top(b, body, 0.880, lambda z: float(np.interp(z, (0.88, 1.0, 1.2, 1.3), (0.018, 0.016, 0.012, 0.009))), ((0.100, 0.011, 0.98), (0.160, 0.014, 0.90), (0.245, 0.013, 1.0), (0.285, 0.016, 0.88), (0.335, 0.012, 1.0), (0.470, 0.012, 0.96), (0.512, 0.009, 0.90)))
    turned_collar(b, body, 30, 0.018, 0.008)
    low = body["torso"][0]
    skirt(b, ((0.930, low[1] + 0.002, low[2] + 0.002, low[3], 0.6), (0.860, low[1] + 0.014, low[2] + 0.018, 0.012, 0.86), (0.640, 0.206, 0.170, 0.012, 1.0), (0.420, 0.214, 0.182, 0.012, 1.0), (0.300, 0.216, 0.186, 0.012, 0.9)), 16, 0.003)
    stockings(b, body, 0.50, CLOTH, (100, 110, 124, 124))
    shoes(b, body, PUMPS, sole=0.016)


def father(b, body):
    top(b, body, 0.872, lambda z: float(np.interp(z, (0.87, 1.0, 1.3), (0.012, 0.011, 0.009))), ((0.108, 0.012, 0.98), (0.172, 0.015, 0.90), (0.245, 0.013, 1.0), (0.285, 0.018, 0.86), (0.335, 0.012, 1.0), (0.470, 0.014, 0.94), (0.520, 0.008, 0.90)))
    turned_collar(b, body, 16, 0.030, 0.006)
    Home.build_jeans(b, body)
    shoes(b, body, tuple((y, hw * 1.12, h * 1.15, t) for y, hw, h, t in PUMPS))


def kai_casual(b, body):
    Home.build_shirt(b, body)
    Home.build_jeans(b, body)
    Home.build_shoes(b, body)


# ------------------------------------------------------------------ sheets
class Paint:
    def __init__(self, seed):
        self.r = np.random.default_rng(seed)
        self.out = np.zeros((128, 128, 3))
        self.fine = self.r.normal(0, 0.035, (128, 128))
        self.worn = C.smooth(self.r, 16)

    def area(self, region):
        x0, y0, x1, y1 = region
        yy, xx = np.mgrid[0:y1 - y0, 0:x1 - x0].astype(float)
        return self.out[y0:y1, x0:x1], xx, yy, self.fine[y0:y1, x0:x1], self.worn[y0:y1, x0:x1]

    def cloth(self, region, rgb, folds=0.10, along=False, grain=1.0):
        """Base colour with soft folds. along: the long side of the part runs across the sheet."""
        img, xx, yy, n, big = self.area(region)
        u, v = (yy, xx) if along else (xx, yy)
        f = folds * np.sin(u * 0.34 + 1.9 * np.sin(v * 0.12)) + folds * 0.5 * np.sin(v * 0.55 + 1.8 * np.sin(u * 0.13))
        img[:] = C.col(rgb)[None, None, :] * (1 + f + n * grain + (big - 0.5) * 0.18)[:, :, None]
        return img, xx, yy, n, big

    def armpits(self, img, xx, yy, a=0.18):
        """Cloth pulled from the armpits towards the middle, front and back. For TORSO."""
        k = np.zeros(xx.shape)
        for middle, towards in ((22.0, -1), (41.5, 1), (86.5, -1), (105.0, 1)):
            for step in (0, 6):
                ridge = (xx - middle) * towards - (yy - 15 - step) * 0.75
                reach = np.clip((yy - 14 - step) / 2, 0, 1) * np.clip((30 + step - yy) / 9, 0, 1)
                k += reach * (a * np.exp(-(ridge / 1.1) ** 2) - a * 0.75 * np.exp(-((ridge - 2.4) / 1.3) ** 2))
        img *= (1 + k)[:, :, None]

    def shoe(self, upper, sole, shine=0.3):
        img, xx, yy, n, big = self.area(SHOE)
        img[:] = C.col(upper)[None, None, :] * (1 + n * 1.3 + shine * (big - 0.5))[:, :, None]
        for a, b_ in ((0, 4), (16, 20)):
            img[a:b_] = C.col(sole) * (1 + n[a:b_] * 1.4)[:, :, None]
        img[20:] = C.col(sole) * 0.6
        img[3:4] *= 0.7
        img[16:17] *= 0.7
        over(img[4:16], 0.40 * np.clip((xx[4:16] - 29) / 5, 0, 1) * (0.5 + big[4:16]), np.array(upper) * 0.55 + 0.12)
        return img, xx, yy, n, big


def legs_wear(p, pale, knee=0.5, thigh=0.3):
    """Trousers: rubbed at thigh and knee, creased behind the knee and over the shoe. Returns place round the leg as well."""
    img, xx, yy, n, big = p.area(LEGS)
    v = (yy + 0.5) / xx.shape[0]
    off = np.minimum(np.abs(v - 0.10), 1 - np.abs(v - 0.10))
    for x, wide, a in ((24, 15, thigh), (43, 6, knee)):
        over(img, a * np.exp(-((xx - x) / wide) ** 2 - (off / 0.09) ** 2) * (0.7 + 0.5 * big), pale)
    for x in (39, 48.5):
        img *= (1 - 0.26 * np.exp(-((xx - x - 1.6 * np.sin(v * 12)) / 1.2) ** 2) * np.clip(np.abs(v - 0.1) * 8 - 0.5, 0, 1))[:, :, None]
    for x in (79, 84):
        img *= (1 - 0.26 * np.exp(-((xx - x - 1.4 * np.sin(v * 15)) / 1.1) ** 2))[:, :, None]
    for y in (0.30, 0.80):
        img[int(y * xx.shape[0])] *= 0.62
    return img, xx, v, n, big


def sheet_diner():
    p = Paint(51)
    blue, pale, white = (0.475, 0.625, 0.705), (0.66, 0.775, 0.83), (0.84, 0.825, 0.79)
    img, xx, yy, n, big = p.cloth(TORSO, blue, 0.07)
    p.armpits(img, xx, yy, 0.13)
    mid = np.abs(xx - 63.5)
    img[(mid < 0.6) & (yy > 7)] *= 0.62                                                         # front closing
    for y in (12, 20, 28, 36, 44):
        img[y:y + 2, 63:65] = C.col((0.90, 0.89, 0.85))
    img[(mid < 6 - yy * 0.75) & (yy < 8)] = C.col((0.82, 0.69, 0.60))                           # skin in the open neck
    for s in (-1, 1):                                                                           # seams from shoulder to waist
        img[np.abs(xx - 63.5 - s * (12 - yy * 0.06)) < 0.5] *= 0.82
    over(img[48:], np.full((2, 128), 0.5), pale)
    img, xx, yy, n, big = p.cloth(SLEEVE, blue, 0.06, True)
    img[:, 54:55] *= 0.66
    over(img[:, 56:], np.full((24, 8), 0.75), (0.80, 0.84, 0.85))                               # turned-up cuff
    img[:, 56:57] *= 0.72
    img, xx, yy, n, big = p.cloth(FLAP, (0.78, 0.83, 0.845), 0.03)
    img[:, 46:47] *= 0.78
    img, xx, yy, n, big = p.cloth(LEGS, blue, 0.05)
    img *= (1 + 0.10 * np.sin(xx / 92 * 2 * math.pi * 9) * np.clip(yy / 30, 0, 1))[:, :, None]
    img[47:48] *= 0.66                                                                          # hem
    over(img[51:], np.full((1, 92), 0.5), pale)
    over(img, 0.20 * np.exp(-((xx - 46) / 14) ** 2 - ((yy - 30) / 9) ** 2) * big, (0.40, 0.40, 0.36))      # wiped hands
    img, xx, yy, n, big = p.cloth(EXTRA, white, 0.05, grain=0.7)
    img[2:3, 6:] *= 0.74
    over(img, 0.45 * np.clip(big * 2.4 - 1.5, 0, 1) * (yy > 6) * (yy < 20) * (xx < 30), (0.62, 0.47, 0.30))         # old stains of the kitchen
    p.shoe((0.80, 0.78, 0.74), (0.56, 0.53, 0.48))
    return np.clip(p.out, 0, 1)


def sheet_night():
    """Washed-out cotton, lace at the neck and the hem. The shoe region is the skin of her feet."""
    p = Paint(83)
    white, lace = (0.700, 0.675, 0.665), (0.800, 0.775, 0.750)
    img, xx, yy, n, big = p.cloth(TORSO, white, 0.06)
    p.armpits(img, xx, yy, 0.10)
    over(img[:6], 0.8 * ((xx[:6] + yy[:6]) % 3 < 2), lace)
    for x in (52, 75):
        img[6:30, x:x + 1] *= 0.84                                                              # two tucks below the neck
    img, xx, yy, n, big = p.cloth(SLEEVE, white, 0.05, True)
    p.cloth(RIB, lace, 0.03)
    img, xx, yy, n, big = p.cloth(LEGS, white, 0.06)
    img *= (1 + 0.09 * np.sin(xx / 92 * 2 * math.pi * 9) * np.clip(yy / 30, 0, 1))[:, :, None]
    over(img[46:], 0.9 * ((xx[46:] + yy[46:]) % 3 < 2), lace)
    img[45:46] *= 0.72
    p.shoe((0.80, 0.61, 0.52), (0.66, 0.47, 0.40))
    return np.clip(p.out, 0, 1)


def sheet_young():
    p = Paint(53)
    black, pink, pale = (0.115, 0.108, 0.122), (0.88, 0.26, 0.48), (0.50, 0.49, 0.53)
    img, xx, yy, n, big = p.cloth(TORSO, black, 0.10)
    p.armpits(img, xx, yy, 0.30)
    over(img, 0.16 * np.exp(-((xx - 64) / 16) ** 2 - ((yy - 22) / 8) ** 2), pale)
    u, w = (xx - 63.5) / 8.0, -(yy - 21.5) / 6.0                                                # print: a cracked heart
    heart = (u * u + w * w - 0.72) ** 3 - u * u * w ** 3 < 0
    crack = np.abs(xx - 63.5 - 1.8 * np.sign(np.sin(yy * 1.5))) < 0.9
    over(img, 0.90 * (heart & ~crack) * (0.72 + 0.5 * big), pink)
    img[47:48, ::2] = C.col(pink)                                                               # pink thread
    img, xx, yy, n, big = p.cloth(SLEEVE, black, 0.08, True)
    img[::2, 59:60] = C.col(pink)
    img, xx, yy, n, big = p.cloth(RIB, black, 0.0)
    img *= (0.9 + 0.3 * (xx % 2 < 1))[:, :, None]
    img[2:3, ::2] = C.col(pink)
    img, xx, yy, n, big = p.cloth(FLAP, (0.085, 0.075, 0.072), 0.03)                            # belt
    img[5:9, 2::5] = C.col((0.62, 0.62, 0.64))
    img[3:11, :3] = C.col((0.66, 0.65, 0.62))
    img[3:11, 61:] = C.col((0.66, 0.65, 0.62))
    p.cloth(LEGS, (0.150, 0.150, 0.168), 0.07, True, 1.3)
    img, xx, v, n, big = legs_wear(p, pale, 0.25, 0.25)
    off = np.minimum(np.abs(v - 0.12), 1 - np.abs(v - 0.12))
    ragged = 1.6 * np.sin(v * 70) + 1.1 * np.sin(v * 131 + 1)
    for x, wide, high, seed in ((27, 8.5, 0.150, 0.0), (47, 6.0, 0.125, 1.0), (69, 4.0, 0.100, 2.0)):   # torn open, white threads across
        d = np.hypot((xx - x + ragged * 0.5) / wide, off / high)
        over(img, 1.0 * (d < 1.28) * (d >= 0.9), (0.60, 0.58, 0.58))
        over(img, 1.0 * (d < 0.95), (0.80, 0.655, 0.56))
        over(img, 0.85 * (d < 1.0) * (np.sin((xx + 1.5 * np.sin(v * 30 + seed)) * 1.55) > 0.72), (0.80, 0.78, 0.77))
    p.cloth(YOKE, (0.150, 0.150, 0.168), 0.05, grain=1.3)
    img, xx, yy, n, big = p.cloth(PINK, pink, 0.04, grain=0.7)
    over(img[:3], np.full((3, 36), 0.30), (0.98, 0.66, 0.78))
    img[5:6, 8:] *= 0.55
    img[7:11, 15:18] = C.col((0.90, 0.88, 0.88))
    img, xx, yy, n, big = p.shoe((0.86, 0.47, 0.60), (0.12, 0.11, 0.12))
    for x in (13, 17, 21):
        img[8:12, x:x + 2] = C.col((0.12, 0.11, 0.12))
    return np.clip(p.out, 0, 1)


def sheet_mother():
    p = Paint(57)
    rose, pale, skirt_c = (0.475, 0.275, 0.290), (0.63, 0.44, 0.44), (0.265, 0.250, 0.268)
    img, xx, yy, n, big = p.cloth(TORSO, rose, 0.07)
    p.armpits(img, xx, yy, 0.13)
    img *= (0.94 + 0.12 * (xx % 3 < 1.5))[:, :, None]                                           # knitted ribs
    mid = np.abs(xx - 63.5)
    img[(mid < 7 - yy * 0.5) & (yy < 14)] = C.col((0.78, 0.745, 0.69))                          # blouse in the neck
    img[(np.abs(mid - 3.5) < 0.5) & (yy > 8)] *= 0.66
    img[(mid < 0.5) & (yy > 13)] *= 0.55
    for y in range(15, 48, 7):
        img[y:y + 2, 61:63] = C.col((0.80, 0.72, 0.60))
    for s in (-1, 1):                                                                           # pockets that have lost their shape
        hit = (np.abs(xx - 63.5 - s * 17) < 6) & (yy > 32) & (yy < 42)
        img[hit] *= 1.08
        img[hit & (yy < 33.5)] *= 0.6
    img[45:] *= (0.82 + 0.25 * (xx[45:] % 2 < 1))[:, :, None]
    over(img[49:], np.full((1, 128), 0.5), pale)
    img, xx, yy, n, big = p.cloth(SLEEVE, rose, 0.08, True)
    over(img, 0.55 * np.exp(-((xx - 37) / 5) ** 2 - ((yy - 12) / 4) ** 2), pale)
    img[:, 58:] *= (0.82 + 0.25 * (yy[:, 58:] % 2 < 1))[:, :, None]
    p.cloth(RIB, (0.78, 0.745, 0.69), 0.02)
    p.cloth(FLAP, (0.80, 0.765, 0.71), 0.02)
    img, xx, yy, n, big = p.cloth(LEGS, skirt_c, 0.06)
    check = ((xx % 11 < 1) | (yy % 11 < 1))
    over(img, 0.30 * check, (0.46, 0.40, 0.38))
    img[49:50] *= 0.6
    img, xx, yy, n, big = p.cloth(EXTRA, (0.56, 0.435, 0.355), 0.03, grain=0.6)                 # stockings
    p.shoe((0.20, 0.135, 0.12), (0.33, 0.25, 0.19))
    return np.clip(p.out, 0, 1)


def sheet_father():
    p = Paint(59)
    vest, pale, shirt = (0.300, 0.325, 0.260), (0.45, 0.47, 0.385), (0.725, 0.715, 0.675)
    img, xx, yy, n, big = p.cloth(TORSO, vest, 0.06)
    p.armpits(img, xx, yy, 0.12)
    cable = (np.abs((xx - 63.5) % 16 - 8) < 1.0)
    img *= (0.92 + 0.14 * (((xx + yy) % 3) < 1.5) - 0.12 * cable)[:, :, None]
    mid = np.abs(xx - 63.5)
    neck = (mid < 11 - yy * 0.62) & (yy < 18)
    img[neck] = (C.col(shirt)[None, :] * (1 + n[neck])[:, None])
    img[(np.abs(mid - 11.6 + yy * 0.62) < 1.0) & (yy < 19)] *= 0.62                             # ribbed edge of the neck
    img[(mid < 0.5) & (yy < 17)] *= 0.70
    for y in (5, 11):
        img[y, 63:65] = C.col((0.50, 0.48, 0.44))
    for middle in (32, 96):                                                                     # edge of the arm hole: shirt beyond it
        edge = np.abs(xx - middle)
        out = (edge < 5) & (yy < 21)
        img[out] = C.col(shirt)[None, :] * (1 + n[out])[:, None]
        img[(np.abs(edge - 5.5) < 0.8) & (yy < 22)] *= 0.62
    img[45:] *= (0.82 + 0.25 * (xx[45:] % 2 < 1))[:, :, None]
    over(img[49:], np.full((1, 128), 0.5), pale)
    img, xx, yy, n, big = p.cloth(SLEEVE, shirt, 0.09, True)
    img *= (1 - 0.10 * (yy % 4 < 1))[:, :, None]                                                # thin stripes
    img[:, 57:58] *= 0.66
    over(img[:, 61:], np.full((24, 3), 0.35), (0.52, 0.49, 0.43))                               # grubby cuffs
    p.cloth(RIB, shirt, 0.02)
    p.cloth(FLAP, (0.755, 0.745, 0.705), 0.02)
    p.cloth(LEGS, (0.235, 0.215, 0.200), 0.06, True)
    legs_wear(p, (0.40, 0.375, 0.345), 0.42, 0.25)
    p.cloth(EXTRA, (0.20, 0.18, 0.17), 0.03)
    p.shoe((0.155, 0.110, 0.088), (0.10, 0.085, 0.075))
    return np.clip(p.out, 0, 1)


def sheet_kai():
    p = Paint(61)
    grey, pale = (0.335, 0.335, 0.335), (0.52, 0.52, 0.51)
    img, xx, yy, n, big = p.cloth(TORSO, grey, 0.05, grain=2.4)                                 # coarse wool, flecked
    over(img, 0.55 * (p.r.random((50, 128)) > 0.80), pale)
    over(img, 0.45 * (p.r.random((50, 128)) > 0.84), (0.15, 0.15, 0.16))
    img[:9] = C.col((0.115, 0.115, 0.125)) * (1 + n[:9] * 1.5)[:, :, None]                      # smooth yoke
    img[9:10] *= 0.55
    mid = np.abs(xx - 63.5)
    img[(mid < 2.5)] = C.col((0.115, 0.115, 0.125))
    img[(mid < 1) & (yy % 2 < 1)] = C.col((0.62, 0.61, 0.58))                                   # zip
    img[10:14, 64:66] = C.col((0.74, 0.72, 0.68))
    img[46:] *= (0.72 + 0.25 * (xx[46:] % 2 < 1))[:, :, None]
    p.cloth(SLEEVE, grey, 0.05, True, 2.0)
    p.cloth(RIB, (0.115, 0.115, 0.125), 0.02)
    p.cloth(LEGS, (0.155, 0.155, 0.172), 0.06, True)
    legs_wear(p, (0.32, 0.32, 0.345), 0.42, 0.30)
    p.cloth(EXTRA, (0.14, 0.14, 0.155), 0.03)
    p.shoe((0.135, 0.118, 0.110), (0.095, 0.088, 0.084))
    return np.clip(p.out, 0, 1)


def sheet_kai_jacket():
    """The pattern of Kaine's jacket in black, its leather shine taken off."""
    img = Coat.sheet_jacket(67)
    grey = img.mean(2, keepdims=True)
    return np.clip(0.030 + grey * C.col((0.46, 0.47, 0.52)) * 0.85, 0, 1)


# id -> body, head, build function, sheet, {extra mesh: function(b, body)}
PEOPLE = {
    "alice_diner": ("alice_diner", "alice_5", alice_diner, sheet_diner, {"Apron": apron}),
    "beatrice_young": ("beatrice_young", "beatrice_young", beatrice_young, sheet_young, {"Bag": bag}),
    "beatrice_night": ("beatrice_night", "beatrice_2", beatrice_night, sheet_night, {}),
    "kai_casual": ("kai_casual", "kai_2", kai_casual, sheet_kai, {}),                          # the one in the game: change the head here
    "kai_1": ("kai_casual", "kai_1", kai_casual, sheet_kai, {}),
    "kai_2": ("kai_casual", "kai_2", kai_casual, sheet_kai, {}),
    "kai_3": ("kai_casual", "kai_3", kai_casual, sheet_kai, {}),
    "father": ("father", "father_1", father, sheet_father, {}),
    "father_past": ("father", "father_past", father, sheet_father, {}),
    "mother": ("mother", "mother_1", mother, sheet_mother, {}),
    "mother_past": ("mother", "mother_past", mother, sheet_mother, {}),
}


def make(name):
    key, head_name, clothes, sheet, extras = PEOPLE[name]
    body, head = BODIES[key], H.load(head_name)
    B.use(body)
    bpy.context.scene.render.fps = K.FPS
    face = name + "_face"
    textures = {face: H.sheet_head(head), name: sheet()}
    if key == "kai_casual":
        textures["kai_jacket"] = sheet_kai_jacket()
    if name == "beatrice_young":                # not in the GLB: scripts/ch1_b/flashback_2.gd puts it on her
        textures["beatrice_young_smirk"] = H.sheet_head(types.SimpleNamespace(**{**vars(head), "paint": head.paint_smirk}))
    C.make_textures(textures)
    mats = C.ctx.materials
    f = B.scale(body)
    rig = K.build_armature("Skeleton", f)
    b = H.Figure()
    b.mat = SKIN
    H.build_face(b, head, with_neck=False)
    head.build_hair(b)
    if name == "alice_diner":
        headband(b)
        b.mat = SKIN
    soft = len(b.shade)
    B.resize_head(b, body, soft)
    B.neck(b, body)
    clothes(b, body)
    hard = getattr(b, "hard", set())
    obj = K.skin(b, rig, "Body", [mats[face], mats[name]], f, sharp=38, soft=soft)
    B.mark_hems(hard, obj, soft)
    parts = [obj]
    for part, build in extras.items():
        e = H.Figure()
        build(e, body)
        parts.append(K.skin(e, rig, part, [mats[name]], f, sharp=50))
    if key == "kai_casual":
        old = Coat.SKIRT                        # cut for Kaine: wider for this belly
        torso = body["torso"]
        Coat.SKIRT = tuple((z, *(float(np.interp(z, [r[0] for r in torso], [r[i] for r in torso])) + d for i, d in ((1, 0.030), (2, 0.032), (3, 0.0))), p, edge + 6, sh) for z, _, _, _, p, edge, sh in old)
        parts.append(Coat.build_jacket(body, rig, mats["kai_jacket"], f))
        Coat.SKIRT = old
    tris = sum(len(p.vertices) - 2 for o in parts for p in o.data.polygons)
    high = max(v.co.z for v in obj.data.vertices)
    print("BUILD: %s triangles=%d height=%.3f" % (name, tris, high))
    assert tris <= MAX_TRIS, tris
    out = body["arms_out"]
    K.add_action(rig, "idle-loop", K.IDLE_FRAMES, lambda t: K.pose_idle(t, out), f)
    K.add_action(rig, "walk-loop", K.WALK_FRAMES, lambda t: K.pose_walk(t, out), f)
    if name == "alice_diner":                   # the nightmare of Chapter 1
        K.add_action(rig, "run-loop", K.RUN_FRAMES, lambda t: K.pose_run(t, out), f)
    return obj, rig, body


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else list(PEOPLE)
    check = args[0] == "check"
    for name in args[1:] if check else args:
        C.init(os.path.join(tempfile.gettempdir(), "cast_check") if check else K.ROOT, name)
        obj, rig, body = make(name)
        if check:
            out = os.path.join(K.ROOT, "blender", "previews", "cast")
            os.makedirs(out, exist_ok=True)
            Home.stand(rig)
            B.silhouette(obj, os.path.join(out, name + ".png"), body["height"], ("black", "texture"))
        else:
            K.export_character(name)
            C.save_blend()
