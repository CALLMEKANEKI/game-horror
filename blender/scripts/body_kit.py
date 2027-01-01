"""
Bodies lofted from ovals: every part is a row of rings along a bone, joined with bmesh.ops.bridge_loops. No boxes, no loose cylinders.

A body is one entry of BODIES. All numbers are for a body of 1.75 m (see characters.py); `height` scales the result.
Angles round a ring: 0 = front, 90 = the character's left, 180 = back.
Left and right come from the same numbers, mirrored across X; both halves share the vertices on the middle line.
"""
import math
import os

import bmesh
import bpy
import numpy as np
from mathutils import Vector

import characters as K
import head_kit as H

# torso: z, half width, half depth, centre y, squareness, chest (pushes the front out, both sides of the breastbone),
#        lats (pushes the back of the sides out), groove (depth of the line down the spine and the breastbone), shade
# hole: first torso row of the arm hole and how many rows it spans. 3 rows = 8 vertices round the arm, 4 rows = 10
# neck: z, half width, half depth, centre y, shade
# arm: distance below the shoulder, half thickness, half depth, shift outwards, shift to the back, bone, next bone, share of the next bone, shade
# leg: z, centre x, centre y, half width, half depth, share of the shin
BODIES = {
    # lean fighter: wide round shoulders, narrow waist, bony wrists and ankles
    "A": dict(
        height=1.78, head=1.020, shoulder=(0.165, -0.006, 1.388), arm_long=1.060, arms_out=14.0, hand=1.06, foot=1.0,
        torso=((0.905, 0.1525, 0.108, 0.013, 2.3, 0.0, 0.0, 0.0, 0.92), (0.975, 0.147, 0.101, 0.010, 2.3, 0.0, 0.0, 0.003, 1.0), (1.040, 0.134, 0.092, 0.006, 2.2, 0.0, 0.0, 0.004, 0.97),
               (1.100, 0.1275, 0.087, 0.003, 2.1, 0.0, 0.0, 0.005, 0.95), (1.175, 0.146, 0.096, 0.001, 2.1, 0.0, 0.003, 0.005, 1.0), (1.235, 0.171, 0.109, -0.001, 2.2, 0.002, 0.008, 0.005, 0.90),
               (1.285, 0.168, 0.115, -0.003, 2.3, 0.020, 0.008, 0.006, 0.92), (1.355, 0.163, 0.114, -0.001, 2.3, 0.016, 0.005, 0.006, 1.0), (1.424, 0.146, 0.092, 0.005, 2.1, 0.004, 0.002, 0.002, 1.0),
               (1.458, 0.104, 0.074, 0.011, 2.0, 0.0, 0.0, 0.0, 0.97)),
        hole=(6, 3),
        neck=((1.458, 0.104, 0.074, 0.011, 0.90), (1.488, 0.069, 0.064, 0.013, 0.86), (1.522, 0.0585, 0.059, 0.012, 0.80), (1.650, 0.058, 0.052, 0.026, 0.70)),
        delt=((0.012, -0.037, 0.061, 0.066), (0.034, -0.056, 0.061, 0.066)),
        arm=((0.100, 0.051, 0.058, 0.002, 0.0, "upper_arm", "shoulder", 0.05, 0.98), (0.150, 0.042, 0.049, 0.0, 0.0, "upper_arm", "forearm", 0.0, 0.84),
             (0.205, 0.044, 0.053, 0.0, -0.002, "upper_arm", "forearm", 0.03, 1.0), (0.252, 0.038, 0.044, 0.0, 0.0, "upper_arm", "forearm", 0.16, 0.92),
             (0.285, 0.037, 0.041, 0.0, 0.002, "upper_arm", "forearm", 0.50, 0.94), (0.332, 0.045, 0.048, 0.003, 0.0, "upper_arm", "forearm", 0.92, 1.0),
             (0.400, 0.039, 0.042, 0.001, 0.0, "forearm", "hand", 0.0, 0.98), (0.480, 0.027, 0.031, 0.0, 0.0, "forearm", "hand", 0.04, 0.95), (0.532, 0.0235, 0.029, 0.0, 0.0, "forearm", "hand", 0.50, 0.92)),
        leg=((0.800, 0.085, 0.006, 0.080, 0.095, 0.0), (0.680, 0.092, -0.003, 0.079, 0.088, 0.0), (0.570, 0.089, -0.003, 0.061, 0.067, 0.03), (0.525, 0.088, -0.005, 0.054, 0.060, 0.14),
             (0.488, 0.088, -0.007, 0.054, 0.060, 0.50), (0.440, 0.088, 0.003, 0.048, 0.053, 0.88), (0.355, 0.092, 0.017, 0.056, 0.064, 1.0), (0.250, 0.090, 0.020, 0.043, 0.049, 1.0),
             (0.120, 0.088, 0.018, 0.032, 0.039, 1.0), (0.060, 0.088, 0.016, 0.033, 0.040, 1.0)),
    ),
    # heavy and thick: traps from under the jaw, barrel chest, wide back, big arms, hard waist
    "B": dict(
        height=1.88, head=0.970, shoulder=(0.182, -0.002, 1.390), arm_long=1.080, arms_out=18.0, hand=1.14, foot=1.05,
        torso=((0.905, 0.163, 0.120, 0.016, 2.4, 0.0, 0.0, 0.0, 0.92), (0.975, 0.156, 0.111, 0.011, 2.4, 0.0, 0.0, 0.003, 1.0), (1.040, 0.141, 0.099, 0.006, 2.3, 0.0, 0.0, 0.005, 0.97),
               (1.098, 0.135, 0.094, 0.003, 2.2, 0.0, 0.0, 0.006, 0.93), (1.165, 0.160, 0.103, 0.003, 2.2, 0.0, 0.006, 0.006, 0.98), (1.228, 0.199, 0.114, 0.002, 2.3, 0.000, 0.014, 0.006, 0.84),
               (1.270, 0.198, 0.124, -0.003, 2.4, 0.028, 0.014, 0.008, 0.94), (1.325, 0.193, 0.125, -0.004, 2.4, 0.027, 0.010, 0.008, 1.0), (1.382, 0.184, 0.115, 0.001, 2.3, 0.015, 0.006, 0.006, 1.0),
               (1.434, 0.166, 0.099, 0.009, 2.1, 0.004, 0.004, 0.002, 1.0), (1.480, 0.120, 0.082, 0.018, 2.0, 0.0, 0.0, 0.0, 0.97)),
        hole=(6, 4),
        neck=((1.480, 0.120, 0.082, 0.018, 0.90), (1.512, 0.087, 0.073, 0.019, 0.86), (1.545, 0.070, 0.067, 0.016, 0.80), (1.658, 0.060, 0.054, 0.028, 0.70)),
        delt=((0.012, -0.042, 0.072, 0.080), (0.039, -0.064, 0.073, 0.082)),
        arm=((0.105, 0.064, 0.073, 0.003, 0.0, "upper_arm", "shoulder", 0.05, 0.98), (0.152, 0.054, 0.062, 0.0, 0.0, "upper_arm", "forearm", 0.0, 0.84),
             (0.200, 0.059, 0.071, 0.0, -0.002, "upper_arm", "forearm", 0.03, 1.0), (0.250, 0.049, 0.057, 0.0, 0.0, "upper_arm", "forearm", 0.16, 0.92),
             (0.285, 0.046, 0.051, 0.0, 0.002, "upper_arm", "forearm", 0.50, 0.94), (0.335, 0.058, 0.061, 0.004, 0.0, "upper_arm", "forearm", 0.92, 1.0),
             (0.400, 0.051, 0.054, 0.002, 0.0, "forearm", "hand", 0.0, 0.98), (0.480, 0.036, 0.040, 0.0, 0.0, "forearm", "hand", 0.04, 0.95), (0.532, 0.030, 0.035, 0.0, 0.0, "forearm", "hand", 0.50, 0.92)),
        leg=((0.800, 0.091, 0.008, 0.087, 0.108, 0.0), (0.680, 0.100, -0.003, 0.093, 0.104, 0.0), (0.570, 0.095, -0.004, 0.073, 0.080, 0.03), (0.525, 0.093, -0.006, 0.064, 0.070, 0.14),
             (0.488, 0.092, -0.008, 0.063, 0.069, 0.50), (0.440, 0.092, 0.004, 0.057, 0.063, 0.88), (0.355, 0.097, 0.019, 0.068, 0.077, 1.0), (0.250, 0.093, 0.022, 0.052, 0.059, 1.0),
             (0.120, 0.090, 0.018, 0.037, 0.044, 1.0), (0.060, 0.090, 0.016, 0.037, 0.045, 1.0)),
    ),
}
# A with more muscle: strong V from shoulders to waist, thighs and calves grown along with it so that the lower half carries the upper one.
# cut: depth of the groove between the muscles of the arm. slim: the jeans follow the leg
BODIES["C"] = dict(
    height=1.78, head=1.010, shoulder=(0.173, -0.006, 1.389), arm_long=1.060, arms_out=16.0, hand=1.09, foot=1.03, cut=0.17, slim=True,
    torso=((0.905, 0.157, 0.114, 0.015, 2.4, 0.0, 0.0, 0.0, 0.92), (0.975, 0.149, 0.105, 0.011, 2.4, 0.0, 0.0, 0.003, 1.0), (1.040, 0.134, 0.094, 0.006, 2.3, 0.0, 0.0, 0.006, 0.97),
           (1.098, 0.1275, 0.089, 0.003, 2.2, 0.0, 0.0, 0.007, 0.92), (1.165, 0.152, 0.099, 0.002, 2.2, 0.0, 0.006, 0.007, 0.98), (1.228, 0.187, 0.109, 0.001, 2.3, 0.0, 0.013, 0.006, 0.84),
           (1.270, 0.185, 0.117, -0.003, 2.4, 0.025, 0.013, 0.008, 0.94), (1.325, 0.180, 0.118, -0.003, 2.4, 0.024, 0.009, 0.008, 1.0), (1.382, 0.172, 0.108, 0.001, 2.3, 0.013, 0.005, 0.006, 1.0),
           (1.432, 0.154, 0.094, 0.007, 2.1, 0.003, 0.003, 0.002, 1.0), (1.470, 0.111, 0.077, 0.014, 2.0, 0.0, 0.0, 0.0, 0.97)),
    hole=(6, 4),
    neck=((1.470, 0.111, 0.077, 0.014, 0.90), (1.500, 0.077, 0.068, 0.015, 0.86), (1.534, 0.064, 0.063, 0.013, 0.80), (1.650, 0.059, 0.053, 0.026, 0.70)),
    delt=((0.012, -0.040, 0.068, 0.074), (0.038, -0.061, 0.069, 0.076)),
    arm=((0.105, 0.060, 0.068, 0.003, 0.0, "upper_arm", "shoulder", 0.05, 0.98), (0.152, 0.050, 0.058, 0.0, 0.0, "upper_arm", "forearm", 0.0, 0.86),
         (0.200, 0.055, 0.066, 0.0, -0.002, "upper_arm", "forearm", 0.03, 1.0), (0.250, 0.045, 0.053, 0.0, 0.0, "upper_arm", "forearm", 0.16, 0.92),
         (0.285, 0.042, 0.047, 0.0, 0.002, "upper_arm", "forearm", 0.50, 0.94), (0.335, 0.054, 0.057, 0.004, 0.0, "upper_arm", "forearm", 0.92, 1.0),
         (0.400, 0.047, 0.050, 0.002, 0.0, "forearm", "hand", 0.0, 0.98), (0.480, 0.031, 0.036, 0.0, 0.0, "forearm", "hand", 0.04, 0.95), (0.532, 0.026, 0.032, 0.0, 0.0, "forearm", "hand", 0.50, 0.92)),
    leg=((0.800, 0.090, 0.007, 0.087, 0.105, 0.0), (0.680, 0.099, -0.003, 0.091, 0.101, 0.0), (0.570, 0.094, -0.004, 0.070, 0.077, 0.03), (0.525, 0.092, -0.006, 0.060, 0.066, 0.14),
         (0.488, 0.091, -0.008, 0.060, 0.066, 0.50), (0.440, 0.092, 0.004, 0.055, 0.061, 0.88), (0.355, 0.097, 0.020, 0.068, 0.076, 1.0), (0.250, 0.093, 0.022, 0.051, 0.058, 1.0),
         (0.120, 0.090, 0.018, 0.035, 0.042, 1.0), (0.060, 0.090, 0.016, 0.035, 0.043, 1.0)),
)
# what the description of each body asks for, in metres of the finished character
TARGETS = {
    "A": dict(height=1.78, head=0.24, neck=0.12, shoulders=0.46, chest=0.35, chest_depth=0.24, waist=0.26, hips=0.31, arm=0.77, leg=0.92),
    "C": dict(height=1.78, head=0.24, neck=0.13, shoulders=0.50, chest=0.38, chest_depth=0.26, waist=0.26, hips=0.32, arm=0.77, leg=0.93),      # our own numbers, between A and B
    "B": dict(height=1.88, head=0.24, neck=0.15, shoulders=0.55, chest=0.43, chest_depth=0.28, waist=0.29, hips=0.35, arm=0.83, leg=0.98),
}


def use(body):
    """Skeleton proportions of a body. Call before anything is built."""
    K.SHOULDER[:] = body["shoulder"]
    K.ARM_LONG = body["arm_long"]


def scale(body):
    return body["height"] / K.HEIGHT


# ------------------------------------------------------------------ loft
def loft(b, rings, region, ts=None, start=0.0, lengthwise=False, gaps=None):
    """
    Joins rings of the same size with bridge_loops; the region of the sheet goes once round.
    ts: place of each ring, 0 = top (or left when lengthwise) of the region
    gaps: {band: (from, to)}: an opening between these two places of the ring on her left, the same mirrored on the right
    """
    n = len(rings[0])
    if ts is None:
        d = [0.0]
        for p, q in zip(rings, rings[1:]):
            d.append(d[-1] + sum((x.co - y.co).length for x, y in zip(p, q) if x and y) / n)
        ts = [x / d[-1] for x in d]
    for j, (p, q) in enumerate(zip(rings, rings[1:])):
        chains = [list(range(n + 1))]
        if gaps and j in gaps:
            lo, hi = gaps[j]
            chains = [list(range(hi, n - hi + 1)), [k % n for k in range(n - lo, n + lo + 1)]]
        for chain in chains:
            edges = []
            for ring in (p, q):
                for k, m in zip(chain, chain[1:]):
                    u, v = ring[k % n], ring[m % n]
                    edges.append(b.bm.edges.get((u, v)) or b.bm.edges.new((u, v)))
            faces = bmesh.ops.bridge_loops(b.bm, edges=edges)["faces"]
            assert len(faces) == len(chain) - 1, (j, len(faces), len(chain) - 1)
            where = {ring[k % n]: (k % n, t) for ring, t in ((p, ts[j]), (q, ts[j + 1])) for k in chain}
            for f in faces:
                f.material_index = b.mat
                ks = [where[v][0] for v in f.verts]
                wrap = max(ks) - min(ks) > n / 2
                ks = [k + n if wrap and k < n / 2 else k for k in ks]
                assert max(ks) - min(ks) == 1, "twisted band"
                base = math.floor(min(ks) / n + start + 1e-6)
                for lp, k in zip(f.loops, ks):
                    s, t = k / n + start - base, where[lp.vert][1]
                    assert -1e-5 <= s <= 1 + 1e-5, "outside its region of the sheet"
                    lp[b.uv].uv = H.uv(region, *((t, s) if lengthwise else (s, t)))


def hem(b, *rings):
    """These rings keep a hard edge; everything else is shaded round."""
    b.hard = getattr(b, "hard", set())
    b.bm.verts.index_update()
    for ring in rings:
        b.hard |= {frozenset((u.index, v.index)) for u, v in zip(ring, ring[1:] + ring[:1])}


def hem_line(b, line):
    """The same for an open line of vertices."""
    b.hard = getattr(b, "hard", set())
    b.bm.verts.index_update()
    b.hard |= {frozenset((u.index, v.index)) for u, v in zip(line, line[1:])}


def mark_hems(b_hard, obj, first):
    """From vertex `first` on (the body) only the hems are hard; the head keeps its own hard edges."""
    for e in obj.data.edges:
        if min(e.vertices) >= first:
            e.use_edge_sharp = frozenset(e.vertices) in b_hard


# ------------------------------------------------------------------ parts
def torso_ring(row, ease=0.0):
    z, rx, ry, cy, p, chest, lats, groove, _ = row
    ring = K.oval(0, cy, z, rx + ease, ry + ease, [30 * k for k in range(12)], p)
    for k, co in enumerate(ring):
        if k in (1, 2, 10, 11):
            co.y -= chest * (1.0 if k in (1, 11) else 0.55)
        elif k in (4, 5, 7, 8):
            co.y += lats * 0.7
            if k in (4, 8):
                co.x += math.copysign(lats * 0.5, co.x)
        elif k == 0:
            co.y += groove
        elif k == 6:
            co.y -= groove
    return ring


def torso(b, body, rows, shades=None, ease=None, hips=True):
    """Rings of the trunk with both arm holes left open. Returns the rings and the vertices round each hole, front first."""
    first, span = body["hole"]
    grips = {3: ((0.10, 0.18), (0.35, 0.25), (0.50, 0.12)), 4: ((0.10, 0.20), (0.26, 0.28), (0.40, 0.24), (0.50, 0.12))}[span]
    rings = []
    for i, row in enumerate(rows):
        ring, z = [], row[0]
        at = body["torso"].index(row) - first if row in body["torso"] else -9
        for k, co in enumerate(torso_ring(row, ease[i] if ease else 0.0)):
            s = "l" if 0 < k < 6 else "r"
            w = K.spine_weights(z)
            if z < 1.0 and k % 6 and hips:      # gives way when the leg swings
                part = 0.45 * min(1.0, max(0.0, (0.985 - z) / 0.08)) * abs(co.x) / row[1]
                w = {q: v * (1 - part) for q, v in w.items()}
                w["thigh_" + s] = part
            shade = shades[i] if shades else row[8]
            if 0 <= at < span and k in (2, 3, 4, 8, 9, 10):
                w = {q: v * (1 - sum(grips[at])) for q, v in w.items()}
                w["shoulder_" + s], w["upper_arm_" + s] = grips[at]
                if at == 0:
                    shade = 0.62                # armpit
            inner = 0 < at < span - 1 and k in (3, 9)
            ring.append(None if inner else b.vert(co, w, shade))
        rings.append(ring)
    lo = next(i for i, r in enumerate(rows) if r == body["torso"][first])
    hi = lo + span - 1
    holes = {}
    for s, (f, m, r) in (("l", (2, 3, 4)), ("r", (10, 9, 8))):
        front = [rings[i][f] for i in range(lo, hi + 1)]
        back = [rings[i][r] for i in range(hi, lo - 1, -1)]
        loop = front + [rings[hi][m]] + back + [rings[lo][m]]                                   # up in front, over the shoulder, down behind
        holes[s] = loop[span // 2:] + loop[:span // 2]
    return rings, holes, {j: (2, 4) for j in range(lo, hi)}


def arm_ring(b, s, centre, across, rt, ry, w, n, sh=1.0, top=0.0, cut=0.0):
    """top: how much less of the upper arm the outer side follows, so that a hanging arm does not push up a corner.
    cut: a groove down the outer and the inner side, between the muscle in front and the one behind."""
    sx = 1 if s == "l" else -1
    out = []
    for k in range(n):
        q = 2 * math.pi * (k + (0.5 if n == 10 else 0.0)) / n                                   # 0 front, a quarter: outer side, half: back
        groove = cut if abs(math.sin(q)) > 0.9 else 0.0
        co = centre + across * (rt * (1 - groove) * math.sin(q)) + Vector((0, -ry * math.cos(q), 0))
        inside = math.sin(q) < -0.3
        up = top * max(0.0, math.sin(q))
        out.append(b.vert((co.x * sx, co.y, co.z), {"%s_%s" % (bone, s): v + (-up if bone == "upper_arm" else up) for bone, v in w.items()}, sh * (0.84 if inside else 1.0) * (1 - 2.2 * groove)))
    return out


def shoulder_rings(b, body, s, n, ease=0.0, shade=1.0):
    (x1, z1, t1, y1), (x2, z2, t2, y2) = body["delt"]
    base = K.SHOULDER
    return [arm_ring(b, s, base + Vector((x1, 0, z1)), Vector((0.20, 0, 0.98)), t1 + ease, y1 + ease, {"upper_arm": 0.48, "shoulder": 0.52}, n, 0.94 * shade, 0.30),
            arm_ring(b, s, base + Vector((x2, 0, z2)), Vector((0.54, 0, 0.842)), t2 + ease, y2 + ease, {"upper_arm": 0.82, "shoulder": 0.18}, n, 0.96 * shade, 0.22)]


def arm_at(body, d):
    """Arm measures at any distance below the shoulder: half thickness, half depth, shift outwards, shift to the back."""
    rows = body["arm"]
    return [float(np.interp(d, [r[0] for r in rows], [r[i] for r in rows])) for i in (1, 2, 3, 4)]


def arm_cut(body, d):
    return body.get("cut", 0.0) * float(np.interp(d, (0.08, 0.15, 0.21, 0.27, 0.34, 0.40, 0.46), (0.3, 1.0, 1.0, 0.2, 0.8, 0.6, 0.0)))


def arm_rows(b, body, s, n, rows):
    return [arm_ring(b, s, K.arm(d, out, y), K.ARM_OUT, rt, ry, {bone: 1 - share, nxt: share}, n, sh, cut=arm_cut(body, d)) for d, rt, ry, out, y, bone, nxt, share, sh in rows]


HAND = ((0.570, 0.021, 0.041, "forearm", "hand", 0.94), (0.606, 0.0215, 0.046, "hand", "fingers", 0.10), (0.648, 0.016, 0.041, "hand", "fingers", 0.60), (0.708, 0.009, 0.027, "hand", "fingers", 1.0))


def hand(b, body, s, wrist, skin_hand=(64, 97, 104, 127), skin_thumb=(106, 97, 127, 127)):
    """A mitten with big knuckles and a thumb of its own. wrist: the last ring of the arm."""
    n, big, sx = len(wrist), body["hand"], 1 if s == "l" else -1
    rings = [wrist] + [arm_ring(b, s, K.arm(d), K.ARM_OUT, rt * big, ry * big, {bone: 1 - share, nxt: share}, n) for d, rt, ry, bone, nxt, share in HAND]
    loft(b, rings, skin_hand)
    tip = K.ARM_DIR * 0.007
    b.lid(rings[-1], skin_hand, {"fingers_" + s: 1.0}, (tip.x * sx, 0, tip.z), at=(0.5, 0.95), size=0.04)
    base, end = K.arm(0.553, 0, -0.022 * big), K.arm(0.634, -0.004, -0.068 * big)
    along = (end - base).normalized()
    across = along.cross(K.ARM_OUT).normalized()
    rings = []
    for t, r, thumb in ((0.0, 0.015, 0.3), (0.55, 0.014, 0.9), (1.0, 0.008, 1.0)):
        ring = []
        for k in range(4):
            a = math.pi / 2 * k
            co = base.lerp(end, t) + K.ARM_OUT * (r * big * math.cos(a)) + across * (r * big * math.sin(a))
            ring.append(b.vert((co.x * sx, co.y, co.z), {"hand_" + s: 1 - thumb, "thumb_" + s: thumb}))
        rings.append(ring)
    loft(b, rings, skin_thumb)
    b.lid(rings[-1], skin_thumb, {"thumb_" + s: 1.0}, at=(0.5, 0.95), size=0.04)


def leg_at(body, z):
    """Leg measures at any height: centre x, centre y, half width, half depth."""
    rows = body["leg"][::-1]
    return [float(np.interp(z, [r[0] for r in rows], [r[i] for r in rows])) for i in (1, 2, 3, 4)]


def legs(b, pelvis, rows, region, crotch=((-0.070, 0.840), (0.012, 0.820), (0.088, 0.842)), ts=None, shades=None):
    """pelvis: the lowest ring of the trunk. Each leg starts on half of it and on three vertices both legs share.
    rows: as `leg` of a body. Returns the last ring of each leg."""
    mid = [b.vert((0, y, z), {"hips": 1.0}, 0.66) for y, z in crotch]
    last = {}
    for s, sx in (("l", 1), ("r", -1)):
        rings = [[pelvis[k if sx > 0 else -k % 12] for k in range(7)] + mid[::-1]]
        for i, (z, cx, cy, rx, ry, shin) in enumerate(rows):
            ring = []
            for k, co in enumerate(K.oval(cx, cy, z, rx, ry, K.LEG_ANGLES, 2.1)):
                inner = k in (0, 6, 7, 8, 9)
                w = {"thigh_" + s: 1 - shin, "shin_" + s: shin} if shin <= 1 else {"shin_" + s: 2 - shin, "foot_" + s: shin - 1}
                if i == 0:
                    w = {"thigh_" + s: 0.78 if inner else 0.90, "hips": 0.22 if inner else 0.10}
                sh = (shades[i] if shades else 1.0) * (0.80 if inner and i == 0 else (0.90 if inner and i < 3 else 1.0))
                ring.append(b.vert((co.x * sx, co.y, co.z), w, sh))
            rings.append(ring)
        loft(b, rings, region, lengthwise=True, ts=ts)
        last[s] = rings[-1]
    return last


def bare(b, body, region=(4, 100, 60, 124)):
    """The whole body without clothes, one closed skin from the neck to the feet: for checking the shape."""
    b.mat = 0
    n = {3: 8, 4: 10}[body["hole"][1]]
    rings, holes, gaps = torso(b, body, body["torso"])
    loft(b, rings, region, gaps=gaps)
    neck(b, body, rings[-1])
    for s in "lr":
        arm = [holes[s]] + shoulder_rings(b, body, s, n) + arm_rows(b, body, s, n, body["arm"])
        loft(b, arm, region)
        hand(b, body, s, arm[-1])
    for s, ring in legs(b, rings[0], body["leg"], region).items():
        b.lid(ring, region, {"shin_" + s: 1.0})


def neck(b, body, first=None, region=(4, 100, 60, 124)):
    rows = body["neck"]
    rings = [first] if first else []
    for z, rx, ry, cy, sh in rows[len(rings):]:
        rings.append([b.vert(co, K.spine_weights(z), sh) for co in K.oval(0, cy, z, rx, ry, [30 * k for k in range(12)], 2.0)])
    loft(b, rings, region)


def resize_head(b, body, upto):
    """Scales the first `upto` vertices (face, hair, ears) about the crown."""
    b.bm.verts.ensure_lookup_table()
    top = Vector((0, 0, K.HEIGHT))
    for v in b.bm.verts[:upto]:
        v.co = top + (v.co - top) * body["head"]


# ------------------------------------------------------------------ checks
def check_mirror(obj, first, tolerance=1e-4):
    """Every vertex after `first` has its twin on the other side."""
    at = {(round(v.co.x / tolerance), round(v.co.y / tolerance), round(v.co.z / tolerance)) for v in obj.data.vertices[first:]}
    lone = [v.index for v in obj.data.vertices[first:] if not any((round(-v.co.x / tolerance) + dx, round(v.co.y / tolerance) + dy, round(v.co.z / tolerance) + dz) in at
                                                                 for dx in (-1, 0, 1) for dy in (-1, 0, 1) for dz in (-1, 0, 1))]
    assert not lone, "%d vertices without a twin" % len(lone)


def measure(name, body, obj, rig, torso_range, head_range):
    """Prints the finished sizes beside the wanted ones. The body stands in the first picture of idle."""
    mesh = obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    co = np.array([v.co[:] for v in mesh.vertices])
    f = scale(body)
    trunk = co[slice(*torso_range)]

    def across(z, half=0.022, axis=0):
        part = trunk[np.abs(trunk[:, 2] - z * f) < half * f]
        return float(np.ptp(part[:, axis]))
    group = {g.index: g.name for g in obj.vertex_groups}
    main = [group[max(v.groups, key=lambda g: g.weight).group] for v in obj.data.vertices]
    cap = np.array([c for c, g in zip(co, main) if g.startswith(("shoulder", "upper_arm")) and c[2] > (K.SHOULDER.z - 0.085) * f])
    rows = {r[0]: r for r in body["torso"]}
    first = body["hole"][0]
    got = dict(height=co[:, 2].max() - co[:, 2].min(), head=co[slice(*head_range)][:, 2].max() - co[slice(*head_range)][:, 2].min(), neck=2 * body["neck"][2][1] * f,
               shoulders=float(np.ptp(cap[:, 0])), chest=across(body["torso"][first - 1][0], 0.012), chest_depth=max(across(z, 0.012, 1) for z in list(rows)[first:first + 2]),
               waist=across(body["torso"][3][0], 0.012), hips=across(body["torso"][0][0], 0.012), arm=(K.arm(0.715) - K.SHOULDER).length * f, leg=K.HIP.z * f)
    for key, want in TARGETS[name].items():
        print("MEASURE %s %-12s %.3f wanted %.2f  %+.0f%%" % (name, key, got[key], want, (got[key] / want - 1) * 100))
    print("MEASURE %s shoulders / waist %.2f" % (name, got["shoulders"] / got["waist"]))


def silhouette(obj, path, height, modes=("black", "clay"), tile=(300, 640)):
    """Orthographic pictures: front, three quarters, side, back. One row per mode, black on white, clay or textured."""
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = *tile, 100
    sc.view_settings.view_transform = "Standard"
    sc.render.image_settings.file_format = "PNG"
    sc.render.film_transparent = True
    sc.render.image_settings.color_mode = "RGBA"
    sc.display.render_aa = "8"
    cam = bpy.data.objects.new("check", bpy.data.cameras.new("check"))
    sc.collection.objects.link(cam)
    cam.data.type, cam.data.ortho_scale = "ORTHO", 2.0
    sc.camera = cam
    rows = []
    for mode in modes:
        sh = sc.display.shading
        sh.light = "FLAT" if mode == "black" else "STUDIO"
        sh.color_type = "TEXTURE" if mode == "texture" else "SINGLE"
        sh.single_color = (0.02, 0.02, 0.02) if mode == "black" else (0.62, 0.60, 0.58)
        sh.show_cavity = mode == "clay"
        sh.show_specular_highlight = False
        line = []
        for turn in (0, 40, 90, 180):
            a = math.radians(turn)
            at = Vector((0, 0, 0.94))
            cam.location = at + Vector((math.sin(a), -math.cos(a), 0)) * 6
            cam.rotation_euler = (at - cam.location).to_track_quat("-Z", "Y").to_euler()
            sc.render.filepath = path + "_tmp.png"
            bpy.ops.render.render(write_still=True)
            img = bpy.data.images.load(path + "_tmp.png")
            px = np.array(img.pixels[:]).reshape(tile[1], tile[0], 4)[::-1]
            px[:, :, :3] = px[:, :, :3] * px[:, :, 3:] + 0.93 * (1 - px[:, :, 3:])
            px[:, :, 3] = 1.0
            line.append(px)
            bpy.data.images.remove(img)
        rows.append(np.concatenate(line, 1))
    os.remove(path + "_tmp.png")
    out = np.concatenate(rows, 0)
    img = bpy.data.images.new("sheet", out.shape[1], out.shape[0])
    img.colorspace_settings.name = "sRGB"
    img.pixels = out[::-1].ravel().tolist()
    img.filepath_raw, img.file_format = path, "PNG"
    img.save()
    bpy.data.objects.remove(cam)
