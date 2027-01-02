"""
Placeholder models of the three outfits of Chapter 1, day 1 (data/ch1/outfits.json), for the mirror in L02.
Beatrice's real head on the sample body of characters.py, clothes are only areas of colour and a plain skirt.
To be replaced by real models with the same names.

Run (from the project root):
    "C:\\Program Files\\Blender Foundation\\Blender 5.1\\blender.exe" -b --python-exit-code 1 -P blender\\scripts\\char_outfits.py

Outputs: assets/models/beatrice_<outfit id>.glb, assets/textures/beatrice_<outfit id>/*.png, blender/src/beatrice_<outfit id>.blend
"""
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import body_kit as B  # noqa: E402
import char_beatrice as BE  # noqa: E402
import characters as K  # noqa: E402
import common as C  # noqa: E402
import head_kit as H  # noqa: E402

SKIN, TOP, BOTTOM, BLACK = 1, 2, 3, 4           # material slots, 0 is the head
# top, bottom: colour. cloth: heights of the top on the chest. sleeves. legs: how far down the cloth on the legs goes.
# skirt: (z, half width, half depth) from the waist down
OUTFITS = {
    "lace": dict(top=(0.86, 0.84, 0.82), bottom=(0.07, 0.07, 0.08), cloth=(1.03, 1.45), sleeves=True, legs=0.70, skirt=()),
    "slip_dress": dict(top=(0.07, 0.07, 0.08), bottom=(0.07, 0.07, 0.08), cloth=(0.90, 1.36), sleeves=False, legs=0.80,
                       skirt=((1.000, 0.166, 0.118), (0.880, 0.192, 0.142), (0.740, 0.205, 0.158), (0.590, 0.216, 0.170))),
    "red_top": dict(top=(0.62, 0.08, 0.09), bottom=(0.13, 0.12, 0.15), cloth=(1.03, 1.36), sleeves=False, legs=0.80,
                    skirt=((1.060, 0.142, 0.100), (0.960, 0.176, 0.122), (0.820, 0.196, 0.148), (0.690, 0.204, 0.158))),
}
WAIST = {1.050: 0.88, 1.130: 0.85, 1.215: 0.90}


def cloth(color, seed):
    grey = K.tex_sample(seed)
    return grey / grey.mean() * C.col(color)[None, None, :]


def slot(f, o):
    """Material of a face of the sample body, by where it is in the bind pose."""
    c = f.calc_center_median()
    if abs(c.x) > 0.185:                        # arm
        return TOP if o["sleeves"] and abs(c.x) < 0.47 else SKIN
    if c.z > o["cloth"][0]:
        return TOP if c.z < o["cloth"][1] else SKIN
    if c.z < 0.10:
        return BLACK                            # shoes
    return BOTTOM if c.z > o["legs"] else SKIN


def skirt(b, rows):
    b.mat = BOTTOM
    rings = []
    for z, rx, ry in rows:
        ring = []
        for co in K.oval(0, 0.008, z, rx, ry, [30 * k for k in range(12)], 2.2):
            leg = 0.85 * K.smoothstep((1.0 - z) / 0.30)
            left = K.smoothstep(0.5 + co.x / 0.16)
            ring.append(b.vert(co, {"hips": 1 - leg, "thigh_l": leg * left, "thigh_r": leg * (1 - left)}, 1.0 if z > 0.7 else 0.9))
        rings.append(ring)
    b.tube(rings, reps=2.0)


def make(ident, o):
    name = "beatrice_" + ident
    C.init(K.ROOT, name)
    bpy.context.scene.render.fps = K.FPS
    head = H.load("beatrice_%s" % BE.CHOSEN)
    C.make_textures({"beatrice_face": H.sheet_head(head), "khung_skin": cloth(head.SKIN_TONE, 5), "khung_top": cloth(o["top"], 6),
                     "khung_bottom": cloth(o["bottom"], 7), "khung_black": cloth((0.08, 0.07, 0.07), 8)})
    f = B.scale(BE.BODY)
    rig = K.build_armature("Skeleton", f)
    b = H.Figure()
    b.mat = 0
    H.build_face(b, head, with_neck=False)
    head.build_hair(b)
    soft = len(b.shade)
    B.neck(b, BE.BODY)
    before = set(b.bm.faces)
    full, K.Body, torso = K.Body, lambda: b, K.TORSO
    K.TORSO = tuple((r[0], r[1] * WAIST.get(r[0], 1.0), r[2] * WAIST.get(r[0], 1.0), *r[3:]) for r in torso[:9])      # up to the neck
    K.build_body()
    K.Body, K.TORSO = full, torso
    for face in b.bm.faces:
        if face not in before:
            face.material_index = slot(face, o)
    if o["skirt"]:
        skirt(b, o["skirt"])
    obj = K.skin(b, rig, "Body", [C.ctx.materials[m] for m in ("beatrice_face", "khung_skin", "khung_top", "khung_bottom", "khung_black")], f, sharp=38, soft=soft)
    print("BUILD: %s triangles=%d" % (name, sum(len(p.vertices) - 2 for p in obj.data.polygons)))
    K.add_action(rig, "idle-loop", K.IDLE_FRAMES, K.pose_idle, f)
    K.add_action(rig, "walk-loop", K.WALK_FRAMES, K.pose_walk, f)
    K.export_character(name)
    C.save_blend()


if __name__ == "__main__":
    for ident, o in OUTFITS.items():
        make(ident, o)
