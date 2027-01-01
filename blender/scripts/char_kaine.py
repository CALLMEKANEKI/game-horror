"""
Kaine, outfit kaine_home (docs/NHAN-VAT.md), on three bodies: A lean fighter, B heavy, C = A with more muscle (BODIES in body_kit.py).
Reference for the clothes: docs/ref/nhan-vat/kaine_1_ao-thun-den.png, without the bandages. That picture ends at the knees: the shoes are our own choice.
His heads (face, hair, hair colour) are numbered: heads/kaine_1.py, heads/kaine_2.py and so on. To add one, write the next file.

Run (from the project root). First look at the shape, nothing is exported:
    "C:\\Program Files\\Blender Foundation\\Blender 5.1\\blender.exe" -b --python-exit-code 1 -P blender\\scripts\\char_kaine.py -- check A B
Then export, body and head:
    "C:\\Program Files\\Blender Foundation\\Blender 5.1\\blender.exe" -b --python-exit-code 1 -P blender\\scripts\\char_kaine.py -- C_1 home

home = the chosen one (CHOSEN), saved as kaine_home.glb for the scenes.

Outputs: check writes blender/previews/kaine/than_<body>.png. Export writes assets/models/Kaine_<body>_<n>.glb,
assets/textures/Kaine_<body>_<n>/{kaine_face,kaine_home}.png, blender/src/Kaine_<body>_<n>.blend.

Skeleton, idle and walk come from characters.py. Like there, all numbers are for a body of 1.75 m.
Two sheets of 128x128: kaine_face (face, hair, skin: from the head) and kaine_home (clothes).
"""
import math
import os
import sys
import tempfile

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import body_kit as B  # noqa: E402
import characters as K  # noqa: E402
import common as C  # noqa: E402
import head_kit as H  # noqa: E402
from head_kit import over  # noqa: E402

# ---- regions of the clothes sheet in pixels: left, top, right, bottom
TORSO, SLEEVE, RIB = (0, 0, 128, 50), (0, 50, 64, 74), (64, 50, 128, 62)
JEANS, SHOE, SEAT = (0, 76, 92, 128), (92, 76, 128, 104), (92, 104, 128, 128)
FACE_SKIN, CLOTH = 0, 1                         # material slots
ARM_SKIN = (4, 100, 60, 124)                    # on the sheet of the head
JEANS_Z = (0.878, 0.036)                        # height of hip and ankle on the sheet
CHOSEN = "C_4"                                  # body_head that kaine_home.glb wears
MAX_TRIS = {"A": 2200, "B": 2600, "C": 2300}

SLEEVE_END = 0.190                              # how far below the shoulder the sleeve reaches
# height, how far the cloth stands off the leg, narrowest half width, share of the shin (above 1: of the foot), shade
JEANS_ROWS = ((0.785, 0.007, 0.0, 0.0, 0.94), (0.680, 0.006, 0.0, 0.0, 1.0), (0.575, 0.008, 0.0, 0.03, 1.0), (0.525, 0.011, 0.0, 0.14, 0.93), (0.488, 0.007, 0.0, 0.50, 1.0),
              (0.440, 0.009, 0.056, 0.88, 0.95), (0.345, 0.007, 0.0, 1.0, 1.0), (0.170, 0.012, 0.052, 1.0, 1.0), (0.098, 0.012, 0.058, 1.05, 0.90), (0.040, 0.012, 0.064, 1.26, 0.88))
# y, half width, height, share of the toe bone
SNEAKER = ((0.078, 0.030, 0.070, 0.0), (0.054, 0.041, 0.100, 0.0), (-0.050, 0.045, 0.086, 0.0), (-0.104, 0.048, 0.062, 0.5), (-0.156, 0.044, 0.050, 1.0), (-0.186, 0.026, 0.035, 1.0))


def build_shirt(b, body):
    """Close on chest, back and shoulders, loose over the waist. It follows the body ring by ring."""
    b.mat = CLOTH
    rows = list(body["torso"])
    low = rows[0]
    hem_row = (0.868, low[1] + 0.005, low[2] + 0.006, low[3], 2.4, 0.0, 0.0, 0.0, 0.74)
    under = (0.876, low[1] - 0.012, low[2] - 0.010, low[3], 2.4, 0.0, 0.0, 0.0, 0.42)
    ease = [0.008, 0.008] + [float(np.interp(r[0], (0.905, 1.10, 1.24, 1.30), (0.006, 0.003 if body.get("slim") else 0.006, 0.004, 0.004))) for r in rows]
    shades = [0.42, 0.74] + [r[8] for r in rows]
    rings, holes, gaps = B.torso(b, body, [under, hem_row] + rows, shades, ease)
    top = rows[-1][0]
    ts = [(top - max(r[0], 0.868)) / (top - 0.868) for r in [under, hem_row] + rows]
    B.loft(b, rings, TORSO, ts=ts, start=0.5, gaps=gaps)
    B.hem(b, rings[1])
    z, rx, ry, cy, _ = body["neck"][1]
    last = rows[-1]
    mid = top + (z - top) * 0.45
    collar = [rings[-1]]
    for height, wx, wy, sh in ((mid, (last[1] + rx) / 2 + 0.004, (last[2] + ry) / 2 + 0.005, 0.95), (mid - 0.010, rx * 0.86, ry * 0.90, 0.45)):
        ring = [b.vert(co, K.spine_weights(height), sh) for co in K.oval(0, (last[3] + cy) / 2, height, wx, wy, [30 * k for k in range(12)])]
        for v in ring:                          # the neckline drops in front
            v.co.z -= 0.014 * max(0.0, -v.co.y / 0.07)
        collar.append(ring)
    B.loft(b, collar, RIB, ts=(1.0, 0.1, 0.0), start=0.5)
    B.hem(b, collar[1])
    n = {3: 8, 4: 10}[body["hole"][1]]
    for s in "lr":
        rings = [holes[s]] + B.shoulder_rings(b, body, s, n, 0.003)
        for d, loose, sh in ((0.100, 0.004, 0.96), (0.148, 0.007, 0.90), (SLEEVE_END, 0.006, 0.94)):
            rt, ry, out, y = B.arm_at(body, d)
            rings.append(B.arm_ring(b, s, K.arm(d, out, y), K.ARM_OUT, rt + loose, ry + loose, {"upper_arm": 0.97, "forearm": 0.03}, n, sh, cut=0.6 * B.arm_cut(body, d)))
        B.loft(b, rings, SLEEVE, lengthwise=True)
        B.hem(b, rings[-1])
        b.lid(rings[-1], SLEEVE, {"upper_arm_" + s: 1.0}, shade=0.40)
        b.mat = FACE_SKIN
        rt, ry, out, y = B.arm_at(body, 0.180)
        skin = ((0.180, rt, ry, out, y, "upper_arm", "forearm", 0.02, 0.62),) + tuple(r for r in body["arm"] if r[0] > SLEEVE_END + 0.02)
        arm = B.arm_rows(b, body, s, n, skin)
        B.loft(b, arm, ARM_SKIN, lengthwise=True)
        B.hand(b, body, s, arm[-1])
        b.mat = CLOTH


def build_jeans(b, body):
    b.mat = CLOTH
    low = body["torso"][0]
    seat = []
    for z, more, sh in ((0.950, -0.006, 0.6), (0.880, -0.001, 0.62)):
        ring = []
        for k, co in enumerate(K.oval(0, low[3], z, low[1] + more, low[2] + more, [30 * k for k in range(12)], 2.4)):
            part = (0.10 if z > 0.9 else 0.45) * abs(co.x) / low[1]
            ring.append(b.vert(co, {"hips": 1 - part, "thigh_" + ("l" if 0 < k < 6 else "r"): part} if k % 6 else {"hips": 1.0}, sh))
        seat.append(ring)
    B.loft(b, seat, SEAT, start=0.5)
    rows = []
    for z, ease, least, shin, _ in JEANS_ROWS:
        if body.get("slim"):
            ease, least = ease * 0.65, least - 0.003
        cx, cy, rx, ry = B.leg_at(body, z)
        if z < 0.2:
            cy = 0.011
        rows.append((z, cx, cy, max(rx + ease, least), max(ry + ease, least * 1.24), shin))
    ts = [0.0] + [(JEANS_Z[0] - r[0]) / (JEANS_Z[0] - JEANS_Z[1]) for r in rows]
    last = B.legs(b, seat[1], rows, JEANS, crotch=((-0.076, 0.826), (0.012, 0.804), (0.094, 0.828)), ts=ts, shades=[r[4] for r in JEANS_ROWS])
    for s, ring in last.items():
        for v in ring[4:7]:
            v.co.z -= 0.010                     # trodden down at the heel
        B.hem(b, ring)
        b.lid(ring, SEAT, {"shin_" + s: 1.0}, (0, 0, 0.03), 0.35)


def build_shoes(b, body):
    b.mat = CLOTH
    f = body["foot"]
    for s, sx in (("l", 1), ("r", -1)):
        shoe = []
        for y, hw, h, toe in SNEAKER:
            section = ((0.92, 0.0), (1.0, 0.030), (0.90, 0.050), (0.42, h), (-0.42, h), (-0.90, 0.050), (-1.0, 0.030), (-0.92, 0.0))
            lean = -0.008 if y < -0.12 else 0.0
            shoe.append([b.vert((sx * (0.090 + lean + x * hw * f), y * f, min(zz, h)), {"foot_" + s: 1 - toe, "toe_" + s: toe}, 0.7 if zz == 0 else 1.0) for x, zz in section])
        b.sheet(shoe, SHOE, lengthwise=True)
        for k in (1, 6):                        # upper edge of the sole
            B.hem_line(b, [ring[k] for ring in shoe])
        b.lid(shoe[0], SHOE, {"foot_" + s: 1.0}, (0, 0.004, 0), 0.9, at=(0.1, 0.5), size=0.15)
        b.lid(shoe[-1], SHOE, {"toe_" + s: 1.0}, (0, -0.005, 0), 0.9, at=(0.9, 0.06), size=0.05)


# ------------------------------------------------------------------ textures
def sheet_clothes(seed=31):
    r = np.random.default_rng(seed)
    out = np.zeros((128, 128, 3))
    fine = r.normal(0, 0.045, (128, 128))
    worn = C.smooth(r, 16)

    def area(region):
        x0, y0, x1, y1 = region
        yy, xx = np.mgrid[0:y1 - y0, 0:x1 - x0].astype(float)
        return out[y0:y1, x0:x1], xx, yy, fine[y0:y1, x0:x1], worn[y0:y1, x0:x1]

    black, washed = C.col((0.172, 0.170, 0.184)), C.col((0.330, 0.326, 0.345))
    # ---- shirt, unrolled: the front is the middle. 8.7 mm a pixel across, 12.5 mm down
    img, xx, yy, n, big = area(TORSO)
    low = np.clip((yy - 12) / 30, 0, 1)
    folds = 0.20 * low * np.sin(xx * 0.30 + 1.8 * np.sin(yy * 0.12)) + 0.05 * np.sin(yy * 0.55 + 2.0 * np.sin(xx * 0.10))
    for middle in (22.0, 41.5, 86.5, 105.0):                                                    # pulled from the armpits towards the middle
        towards = 1 if middle in (41.5, 105.0) else -1
        for step in (0, 5, 10):
            ridge = (xx - middle) * towards - (yy - 15 - step) * 0.75
            folds += (0.40 - 0.016 * step) * np.exp(-(ridge / 1.1) ** 2) * np.clip((yy - 14 - step) / 2, 0, 1) * np.clip((31 + step - yy) / 9, 0, 1)
            folds -= 0.26 * np.exp(-((ridge - 2.4) / 1.3) ** 2) * np.clip((yy - 14 - step) / 2, 0, 1) * np.clip((31 + step - yy) / 9, 0, 1)
    img[:] = black[None, None, :] * (1 + folds + n + (big - 0.5) * 0.22)[:, :, None]
    for middle in (64.0, 0.0, 128.0):                                                           # raglan seams, front and back: collar to armpit
        seam = np.abs(xx - middle) - (13.0 + yy * 0.52)
        img[(np.abs(seam) < 0.6) & (yy < 16)] *= 0.76
        over(img, 0.16 * ((np.abs(seam - 1.1) < 0.6) & (yy < 16)), washed)
    img[46:47] *= 0.55                                                                          # hem: stitching, then an edge gone pale with washing
    over(img[48:], np.full((2, 128), 0.45) * (0.6 + 0.8 * big[48:]), washed)
    over(img, 0.20 * np.exp(-((xx - 64) / 15) ** 2 - ((yy - 15) / 7) ** 2), washed)             # thinner over the chest
    # ---- sleeve: shoulder on the left, hem on the right; round: front, outside, back, inside
    img, xx, yy, n, big = area(SLEEVE)
    img[:] = black[None, None, :] * (1 + 0.15 * np.sin(yy * 0.8 + 1.5 * np.sin(xx * 0.13)) * np.clip((xx - 18) / 20, 0, 1) + n + (big - 0.5) * 0.22)[:, :, None]
    over(img, 0.26 * np.exp(-((xx - 16) / 9) ** 2 - ((yy - 6) / 4) ** 2), washed)               # top of the shoulder
    img[:, 57:58] *= 0.55
    over(img[:, 61:], np.full((24, 3), 0.45) * (0.6 + 0.8 * big[:, 61:]), washed)
    # ---- collar: fine ribs, the edge rubbed pale
    img, xx, yy, n, big = area(RIB)
    img[:] = black[None, None, :] * (0.86 + 0.34 * (xx % 2 < 1) + n)[:, :, None]
    over(img[1:4], np.full((3, 64), 0.40), washed)
    img[10:] *= 0.55
    # ---- jeans: hip on the left, ankle on the right, 9.4 mm a pixel; round: 0.1 front, 0.3 outside, 0.5 back, 0.8 inside
    img, xx, yy, n, big = area(JEANS)
    h, w = xx.shape
    v = (yy + 0.5) / h
    denim, pale = C.col((0.205, 0.207, 0.232)), C.col((0.445, 0.450, 0.480))
    twill = 0.04 * (((xx + 2 * yy) % 4) < 2)
    img[:] = denim[None, None, :] * (0.97 + twill + 0.8 * n + (big - 0.5) * 0.26)[:, :, None]

    def band(x, y, wide, high, a, rgb=pale):
        off = np.abs(v - y)
        over(img, a * np.exp(-((xx - x) / wide) ** 2 - (np.minimum(off, 1 - off) / high) ** 2) * (0.75 + 0.5 * big), rgb)
    band(24, 0.10, 15, 0.085, 0.42)                                                             # thigh: rubbed by sitting
    band(43, 0.10, 5.5, 0.095, 0.80)                                                            # knee
    band(18, 0.50, 12, 0.075, 0.30)                                                             # seat
    for x, slope in ((8, 0.9), (11, 0.7), (14.5, 0.5)):                                         # whiskers from the crotch
        crease = xx - x - np.minimum(yy, 52 - yy) * slope * 0.35
        over(img, 0.38 * np.exp(-(crease / 0.8) ** 2) * (np.minimum(v, 1 - v) < 0.20), pale)
    for x in (48.5, 39):                                                                        # folds of the knee, all round but the front
        img *= (1 - 0.30 * np.exp(-((xx - x - 1.6 * np.sin(v * 12)) / 1.2) ** 2) * np.clip(np.abs(v - 0.1) * 8 - 0.5, 0, 1))[:, :, None]
    for x in (78, 82.5):                                                                        # stacked above the shoe
        img *= (1 - 0.34 * np.exp(-((xx - x - 1.2 * np.sin(v * 15)) / 1.0) ** 2))[:, :, None]
    centre = int(0.10 * h)                                                                      # the seam down the middle of the leg
    img[centre] *= 0.52
    over(img[centre - 1:centre], np.full((1, w), 0.34), pale)
    over(img[centre + 1:centre + 2], np.full((1, w), 0.20), pale)
    for y in (0.30, 0.80):                                                                      # side and inner seam
        img[int(y * h)] *= 0.55
    pocket = np.abs(xx - 2 - (v - 0.13) * 52 * 0.75) < 0.8                                      # slanted pocket, worn by the hand
    hit = pocket & (v > 0.13) & (v < 0.28)
    img[hit] *= 0.4
    over(img, 0.75 * np.roll(hit, -1, 1), pale)
    img[:, w - 4:w - 3] *= 0.72                                                                 # hem
    fray = 0.40 + 0.25 * r.random((h, 2))
    over(img[:, w - 2:], fray * np.where((v[:, :2] > 0.36) & (v[:, :2] < 0.66), 1.0, 0.55), pale)   # worst at the heel
    over(img[:, w - 9:w - 2], 0.35 * np.clip((xx[:, w - 9:w - 2] - (w - 9)) / 6, 0, 1), (0.20, 0.165, 0.135))      # street dirt
    # ---- seat and the dark inside of the legs
    img, xx, yy, n, big = area(SEAT)
    img[:] = denim[None, None, :] * (0.9 + 1.3 * n)[:, :, None]
    # ---- sneakers, heel on the left, toes on the right; round: sole edge, side, top, side, sole
    img, xx, yy, n, big = area(SHOE)
    img[:] = C.col((0.130, 0.124, 0.128))[None, None, :] * (1 + n * 1.6 + 0.3 * (big - 0.5))[:, :, None]
    for a, b_ in ((0, 4), (16, 20)):
        img[a:b_] = C.col((0.56, 0.54, 0.495)) * (1 + n[a:b_] * 1.2)[:, :, None]
        over(img[a:b_], 0.50 * np.clip(big[a:b_] * 1.3 - 0.5, 0, 1) + 0.35 * (xx[a:b_] > 28), (0.33, 0.28, 0.225))    # dirt on the rubber, most at the toes
    img[3:4] *= 0.75
    img[16:17] *= 0.75
    img[20:] = C.col((0.20, 0.185, 0.17))
    for x in (13, 17, 21):                                                                      # laces
        img[8:12, x:x + 2] = C.col((0.33, 0.315, 0.295))
    over(img[4:16], 0.55 * np.clip((xx[4:16] - 30) / 4, 0, 1), (0.27, 0.25, 0.245))             # scuffed toes
    img[5:15, 26:27] *= 0.6                                                                     # crease where the foot bends
    return out


def make(key, head, clothed=True):
    """Mesh, skeleton and animations of one body with one head. Returns the object, the rig and where head and trunk lie among the vertices."""
    body = B.BODIES[key]
    B.use(body)
    bpy.context.scene.render.fps = K.FPS
    f = B.scale(body)
    rig = K.build_armature("Skeleton", f)
    b = H.Figure()
    b.mat = FACE_SKIN
    H.build_face(b, head, with_neck=False)
    head.build_hair(b)
    top = len(b.shade)
    B.resize_head(b, body, top)
    if clothed:
        B.neck(b, body)
        build_shirt(b, body)
        build_jeans(b, body)
    else:
        B.bare(b, body)
    build_shoes(b, body)
    hard = b.hard
    obj = K.skin(b, rig, "Body", [C.ctx.materials["kaine_face"], C.ctx.materials["kaine_home"]], f, sharp=38, soft=top)
    B.mark_hems(hard, obj, top)
    B.check_mirror(obj, top)
    tris = sum(len(p.vertices) - 2 for p in obj.data.polygons)
    high = max(v.co.z for v in obj.data.vertices)
    print("BUILD: %s %s triangles=%d vertices=%d bones=%d height=%.3f" % (key, "clothed" if clothed else "bare", tris, len(obj.data.vertices), len(rig.data.bones), high))
    assert abs(high - body["height"]) < 0.012
    assert not clothed or tris <= MAX_TRIS[key], tris
    out = body["arms_out"]
    K.add_action(rig, "idle-loop", K.IDLE_FRAMES, lambda t: K.pose_idle(t, out), f)
    K.add_action(rig, "walk-loop", K.WALK_FRAMES, lambda t: K.pose_walk(t, out), f)
    return obj, rig, top


def textures(head):
    C.make_textures({"kaine_face": H.sheet_head(head), "kaine_home": sheet_clothes()})


def stand(rig, name="idle-loop", frame=0):
    strip = rig.animation_data.nla_tracks[name].strips[0]
    rig.animation_data.action, rig.animation_data.action_slot = strip.action, strip.action_slot
    bpy.context.scene.frame_set(frame)


def check(key, number=1):
    """The shape before anything is exported: bare body in black and clay, then dressed."""
    out = os.path.join(K.ROOT, "blender", "previews", "kaine", "than_" + key)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    head = H.load("kaine_%d" % number)
    for clothed in (False, True):
        C.init(os.path.join(tempfile.gettempdir(), "kaine_check"), key)
        textures(head)
        obj, rig, top = make(key, head, clothed)
        stand(rig)
        if not clothed:
            B.measure(key, B.BODIES[key], obj, rig, (top, top + 12 * len(B.BODIES[key]["torso"])), (0, top))
        B.silhouette(obj, out + ("_mac_do.png" if clothed else "_tran.png"), B.BODIES[key]["height"], ("clay", "texture") if clothed else ("black", "clay"))


def export(name):
    """name: body_head such as C_1, or home = the chosen one under the name the scenes use."""
    key, number = (CHOSEN if name == "home" else name).split("_")
    name = "kaine_home" if name == "home" else "Kaine_" + name
    head = H.load("kaine_" + number)
    C.init(K.ROOT, name)
    textures(head)
    make(key, head)
    K.export_character(name)
    C.save_blend()


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["check", "A", "B"]
    if args[0] == "check":
        for key in args[1:]:
            check(key)
    else:
        for name in args:
            export(name)
