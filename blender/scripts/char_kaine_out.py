"""
Kaine, outfit kaine_out (docs/NHAN-VAT.md): kaine_home with a brown leather jacket, worn open. Body, head, clothes and shoes come from char_kaine.py, unchanged.
The jacket is a mesh of its own ("Jacket", on the same skeleton) with an outer side and a lining. Hide it and kaine_home is left.
No reference picture shows the jacket: its cut is our own. The dark stains of the crime scenes are a separate texture layer and not built here.

Run (from the project root). First the shape, nothing is exported, then the export:
    "C:\\Program Files\\Blender Foundation\\Blender 5.1\\blender.exe" -b --python-exit-code 1 -P blender\\scripts\\char_kaine_out.py -- check
    "C:\\Program Files\\Blender Foundation\\Blender 5.1\\blender.exe" -b --python-exit-code 1 -P blender\\scripts\\char_kaine_out.py

Outputs: check writes blender/previews/kaine/kaine_out_dang.png. Export writes assets/models/kaine_out.glb,
assets/textures/kaine_out/{kaine_face,kaine_home,kaine_jacket}.png, blender/src/kaine_out.blend.
"""
import os
import sys
import tempfile

import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import body_kit as B  # noqa: E402
import char_kaine as Home  # noqa: E402
import characters as K  # noqa: E402
import common as C  # noqa: E402
import head_kit as H  # noqa: E402
from head_kit import over  # noqa: E402

# ---- regions of the sheet of the jacket
JACKET, SLEEVE, FLAP, LINING = (0, 0, 128, 64), (0, 64, 76, 100), (76, 64, 128, 100), (0, 100, 128, 128)

# below the chest the leather hangs straight and ends above the hem of the shirt. z, half width, half depth, centre y, squareness, front edge (degrees), shade
SKIRT = ((0.896, 0.182, 0.143, 0.012, 2.5, 27, 0.80), (0.940, 0.188, 0.147, 0.011, 2.5, 25, 1.0), (1.045, 0.180, 0.138, 0.008, 2.4, 23, 0.96), (1.150, 0.187, 0.136, 0.004, 2.4, 23, 1.0))
# from there on it follows the body: row of its torso, how far it stands off, front edge, shade
CHEST = ((5, 0.023, 25, 0.90), (6, 0.023, 27, 0.94), (7, 0.022, 30, 1.0), (8, 0.021, 34, 1.0), (9, 0.018, 42, 1.0), (10, 0.012, 56, 0.90))
HOLE = len(SKIRT) + 1                           # the arm hole spans four rows from here
TURN = (None, 36, 62, 90, 120, 150, 180)        # columns of one half: front edge, then degrees
THICK = 0.008                                   # outer side to lining
# distance below the shoulder, looser than the arm by, shade
SLEEVES = ((0.108, 0.018, 1.0), (0.172, 0.022, 0.92), (0.245, 0.020, 1.0), (0.285, 0.026, 0.86), (0.335, 0.018, 1.0), (0.440, 0.021, 0.94), (0.528, 0.021, 0.96))


def jacket_rows(body):
    """All rows bottom to top: z, half width, half depth, centre y, squareness, front edge, shade, chest, lats."""
    rows = [r + (0.0, 0.0) for r in SKIRT]
    for i, ease, edge, sh in CHEST:
        z, rx, ry, cy, p, chest, lats, _, _ = body["torso"][i]
        rows.append((z, rx + ease, ry + ease, cy, p, edge, sh, chest, lats))
    return rows


def point(row, a, off=0.0):
    z, rx, ry, cy, p, _, _, chest, lats = row
    co = K.oval(0, cy, z, rx + off, ry + off, [a], p)[0]
    far = abs(a)
    co.y -= chest * float(np.interp(far, (0, 30, 60, 90), (0.8, 1.0, 0.55, 0.0)))
    co.y += lats * float(np.interp(far, (90, 120, 150, 180), (0.0, 0.7, 0.7, 0.0)))
    return co


def weights(co):
    """Like the hem of the shirt: gives way a little when the leg swings."""
    w = K.spine_weights(co.z)
    part = 0.45 * min(1.0, max(0.0, (0.985 - co.z) / 0.08)) * min(1.0, abs(co.x) / 0.165)
    if part > 0:
        w = {k: v * (1 - part) for k, v in w.items()}
        w["thigh_" + ("l" if co.x > 0 else "r")] = part
    return w


def build_jacket(body, rig, mat, f):
    b = H.Figure()
    b.mat = 0
    rng = np.random.default_rng(23)
    spec = jacket_rows(body)
    grips = ((0.10, 0.20), (0.26, 0.28), (0.40, 0.24), (0.50, 0.12))                            # as in body_kit.torso: shirt and jacket move together
    outer, lining = [], []
    for i, row in enumerate(spec):
        out_line, in_line = [], []
        angles = [row[5] if a is None else max(a, row[5] + 9 * k) for k, a in enumerate(TURN)]
        step = i - HOLE
        for k, a in enumerate(angles + [-a for a in angles[-2::-1]]):
            s, shade = "l" if k < 6 else "r", row[6]
            stand = {0: 0.014, 1: 0.006}.get(min(k, 12 - k), 0.0) * (1.0 if i < 8 else 0.3)     # the open front swings away from the shirt
            co = point(row, a, stand)
            if 0 < i < HOLE and k != 6:         # loose leather: no two folds alike
                out = Vector((co.x, co.y - row[3], 0)).normalized()
                co += out * rng.uniform(-0.004, 0.006) + Vector((0, 0, rng.uniform(-0.006, 0.006)))
            if i == 0:
                co.z += rng.uniform(-0.004, 0.004)
            w = weights(co)
            if 0 <= step < 4 and k in (2, 3, 4, 8, 9, 10):
                w = {q: v * (1 - sum(grips[step])) for q, v in w.items()}
                w["shoulder_" + s], w["upper_arm_" + s] = grips[step]
                if step == 0:
                    shade = 0.58                # armpit
            out_line.append(None if step in (1, 2) and k in (3, 9) else b.vert(co, w, shade))
            back = Vector((-co.x, row[3] - co.y, 0)).normalized()
            edge = 0.35 if min(k, 12 - k) == 0 else 1.0
            in_line.append(b.vert(co + back * (THICK * edge), w, 0.62 if min(k, 12 - k) == 0 else 0.44))
        outer.append(out_line)
        lining.append(in_line)
    holes = {}
    for s, (fr, m, r) in (("l", (2, 3, 4)), ("r", (10, 9, 8))):
        loop = [outer[i][fr] for i in range(HOLE, HOLE + 4)] + [outer[HOLE + 3][m]] + [outer[i][r] for i in range(HOLE + 3, HOLE - 1, -1)] + [outer[HOLE][m]]
        holes[s] = loop[2:] + loop[:2]          # up in front, over the shoulder, down behind
    for i in (1, 2):
        for k in (3, 9):
            outer[HOLE + i][k] = outer[HOLE][k]                                                 # never used: these faces are skipped
    high, low, n = spec[-1][0], spec[0][0], len(spec)
    ts = [(high - r[0]) / (high - low) for r in spec][::-1]
    b.sheet(outer[::-1], JACKET, ts=ts, closed=False, skip={(n - 2 - i, k) for i in range(HOLE, HOLE + 3) for k in (2, 3, 8, 9)})
    b.sheet(lining[::-1], LINING, ts=ts, closed=False)
    for k in (0, -1):                           # the cut edges: front, hem, neck
        b.sheet([[line[k] for line in outer], [line[k] for line in lining]], FLAP, closed=False)
    b.sheet([outer[0], lining[0]], FLAP, closed=False)
    b.sheet([outer[-1], lining[-1]], FLAP, closed=False)
    # collar: stands at the nape, folded over, its points in front
    rings = []
    for a in (42, 72, 108, 145, 180, -145, -108, -72, -42):
        line = []
        tip = 1.0 if abs(a) == 42 else 0.0
        for z, rx, ry, sh in ((1.478, 0.108, 0.088, 0.40), (1.514 - 0.016 * tip, 0.092, 0.085, 0.60), (1.523 - 0.016 * tip, 0.103, 0.096, 1.06), (1.458 - 0.018 * tip, 0.134 + 0.004 * tip, 0.108 + 0.018 * tip, 0.96)):
            line.append(b.vert(K.oval(0, 0.014, z, rx, ry, [a])[0], {"chest": 1.0}, sh))
        rings.append(line)
    b.sheet(rings, FLAP, lengthwise=True, closed=False)
    for s in "lr":
        rings = [holes[s]] + B.shoulder_rings(b, body, s, 10, 0.019)
        for d, loose, sh in SLEEVES + ((0.478, 0.014, 0.34),):                                  # the last one: back up inside the cuff
            rt, ry, out, y = B.arm_at(body, d)
            if d == SLEEVES[-1][0]:
                rt, ry = rt + 0.003, ry + 0.003
            bend = float(np.interp(d, (0.17, 0.245, 0.285, 0.335), (0.0, 0.16, 0.50, 0.92)))
            hand = 0.5 * K.smoothstep((d - 0.45) / 0.12)
            w = {"upper_arm": 1 - bend, "forearm": bend} if d < 0.40 else {"forearm": 1 - hand, "hand": hand}
            j = 1 + rng.uniform(-0.03, 0.03)
            rings.append(B.arm_ring(b, s, K.arm(d, out, y), K.ARM_OUT, (rt + loose) * j, (ry + loose) * j, w, 10, sh))
        B.loft(b, rings[:-1], SLEEVE, lengthwise=True)
        B.loft(b, rings[-2:], LINING, lengthwise=True)
    return K.skin(b, rig, "Jacket", [mat], f, sharp=50)


# ------------------------------------------------------------------ texture
def sheet_jacket(seed=37):
    out = np.zeros((128, 128, 3))
    r = np.random.default_rng(seed)
    fine = r.normal(0, 0.040, (128, 128))
    worn = C.smooth(r, 12)

    def area(region):
        x0, y0, x1, y1 = region
        yy, xx = np.mgrid[0:y1 - y0, 0:x1 - x0].astype(float)
        return out[y0:y1, x0:x1], xx, yy, fine[y0:y1, x0:x1], worn[y0:y1, x0:x1]
    leather, pale, metal = C.col((0.262, 0.188, 0.142)), C.col((0.455, 0.350, 0.270)), C.col((0.62, 0.60, 0.56))

    def hide(img, k, big, n):
        img[:] = leather[None, None, :] * (k + n + (big - 0.5) * 0.24)[:, :, None]
    # ---- jacket, unrolled: his left front edge at the left, the back in the middle, his right front edge at the right. 9 mm a pixel
    img, xx, yy, n, big = area(JACKET)
    side = np.minimum(xx, 127 - xx)                                                             # pixels from the nearer front edge
    folds = 0.13 * np.sin(yy * 0.40 + 1.8 * np.sin(xx * 0.16)) * np.clip((yy - 20) / 18, 0, 1)  # leather breaks across, above the hem band
    for start, towards in ((26.0, 1), (47.0, -1)):                                              # pulled from the armpit
        for step in (0, 8):
            ridge = (side - start) * towards + (yy - 22 - step) * 0.6
            reach = np.clip((yy - 21 - step) / 2, 0, 1) * np.clip((38 + step - yy) / 11, 0, 1)
            folds += reach * (0.20 * np.exp(-(ridge / 1.2) ** 2) - 0.18 * np.exp(-((ridge - 2.5) / 1.3) ** 2))
    hide(img, 1 + folds, big, n)
    over(img, 0.24 * np.exp(-((side - 30) / 13) ** 2 - ((yy - 4) / 5) ** 2), pale)              # light on the shoulders
    yoke = (np.abs(yy - 14) < 0.6) & (side > 42)                                                # seam across the back
    img[yoke] *= 0.55
    over(img, 0.45 * np.roll(yoke, 1, 0), pale)
    img[(np.abs(xx - 63.5) < 0.6) & (yy > 14) & (yy < 57)] *= 0.72
    slit = (np.abs(side - 11 - (yy - 36) * 0.36) < 0.9) & (yy > 35) & (yy < 50)                 # slanted pockets, rubbed by the hand
    img[slit] *= 0.35
    over(img, 0.75 * (np.roll(slit, 1, 1) | np.roll(slit, -1, 1)) * ~slit * (0.6 + big * 0.7), pale)
    img[(np.abs(yy - 57) < 0.6)] *= 0.50                                                        # band of the hem
    over(img[58:59], np.full((1, 128), 0.40), pale)
    over(img[62:], np.full((2, 128), 0.62) * (0.5 + 0.8 * big[62:]), pale)
    img[side < 1] = C.col((0.13, 0.115, 0.105))                                                 # zip: tape and teeth
    img[(side >= 1) & (side < 2) & (yy % 2 < 1)] = metal
    img[(side >= 1) & (side < 2) & (yy % 2 >= 1)] = metal * 0.35
    img[(np.abs(side - 3) < 0.6)] *= 0.70
    # ---- sleeve: shoulder on the left, cuff on the right; round: front, outside, back, inside
    img, xx, yy, n, big = area(SLEEVE)
    hide(img, 1 + 0.10 * np.sin(xx * 0.47 + 2.0 * np.sin(yy * 0.2)), big, n)
    img[:, 2:3] *= 0.55                                                                         # seam of the shoulder
    for x in (36, 42, 48):                                                                      # creases in the bend of the elbow
        bend = 1.4 * np.sin(yy * 0.37 + x)
        inside = (yy < 12) | (yy > 27)
        img *= (1 - 0.34 * np.exp(-((xx - x - bend) / 1.0) ** 2) * inside)[:, :, None]
        over(img, 0.42 * np.exp(-((xx - x - 2.0 - bend) / 0.9) ** 2) * inside, pale)
    over(img, 0.70 * np.exp(-((xx - 42) / 6.5) ** 2 - ((yy - 19) / 5.7) ** 2) * (0.6 + 0.8 * big), pale)         # elbow
    over(img, 0.30 * np.exp(-((xx - 11) / 8) ** 2 - ((yy - 10) / 6) ** 2), pale)
    img[:, 69:70] *= 0.50                                                                       # cuff
    over(img[:, 73:], np.full((36, 3), 0.62) * (0.5 + 0.8 * big[:, 73:]), pale)
    # ---- collar and cut edges: the grain a shade lighter, the edge stitched and rubbed
    img, xx, yy, n, big = area(FLAP)
    hide(img, 1.06 + 0.06 * np.sin(yy * 0.9 + xx * 0.3), big, n)
    img[:, 46:47] *= 0.62
    over(img[:, 50:], np.full((36, 2), 0.50), pale)
    # ---- lining: dark quilted cloth
    img, xx, yy, n, big = area(LINING)
    img[:] = C.col((0.150, 0.118, 0.105))[None, None, :] * (1 + 1.3 * n + 0.2 * (big - 0.5))[:, :, None]
    img[((xx + yy) % 12 < 1) | ((xx - yy) % 12 < 1)] *= 0.70
    return np.clip(out, 0, 1)


def make(check=False):
    key, number = Home.CHOSEN.split("_")
    head = H.load("kaine_" + number)
    if check:
        C.init(os.path.join(tempfile.gettempdir(), "kaine_check"), "kaine_out")
    else:
        C.init(K.ROOT, "kaine_out")
    C.make_textures({"kaine_face": H.sheet_head(head), "kaine_home": Home.sheet_clothes(), "kaine_jacket": sheet_jacket()})
    obj, rig, _ = Home.make(key, head)
    body = B.BODIES[key]
    jacket = build_jacket(body, rig, C.ctx.materials["kaine_jacket"], B.scale(body))
    print("BUILD: jacket triangles=%d" % sum(len(p.vertices) - 2 for p in jacket.data.polygons))
    return obj, rig, body


if __name__ == "__main__":
    if "check" in sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else False:
        obj, rig, body = make(check=True)
        Home.stand(rig)
        B.silhouette(obj, os.path.join(K.ROOT, "blender", "previews", "kaine", "kaine_out_dang.png"), body["height"], ("black", "clay", "texture"))
    else:
        make()
        K.export_character("kaine_out")
        C.save_blend()
