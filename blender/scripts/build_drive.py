"""
Two models for the drive of Chapter 1, day 1 (scripts/ch1_b/evening_drive.gd).

drive_street: one piece of street, exactly TILE metres long along Y, same style as L08. Every piece is the same, so the
              game can put them in a row and jump back by one piece without anyone seeing it: a road without end.
truck:        cab-over lorry for the nightmare, front at +Y. Seen from the front, at night.

Run: "C:\\Program Files\\Blender Foundation\\Blender 5.1\\blender.exe" -b --python-exit-code 1 -P blender\\scripts\\build_drive.py -- drive_street
     (or: truck)
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import props as P  # noqa: E402
import props_v2 as V  # noqa: E402
import shapes as S  # noqa: E402
from props import F  # noqa: E402
from props_v2 import FACE, Quads, _planar, _tube, _wrap, sheet  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
TILE = 56.0                     # 7 houses of 8 m, 4 lamps of 14 m, 7 lane marks of 8 m
HALF = TILE / 2


def street():
    marks = [(-0.075, -HALF + 3 + 8 * i, 0.075, -HALF + 5 + 8 * i, "plastic_white", 1.0) for i in range(7)]
    P.floor_patches([(-3.5, -HALF, 3.5, HALF, "asphalt", 4.0)] + marks, cell=14.0, collide=False)
    for sx in (-1, 1):
        x0, x1 = sorted((sx * 3.5, sx * 6.5))
        P.slab(x0, -HALF, x1, HALF, -0.2, 0.15, "sidewalk", collide=False, name="Walk")
        x0, x1 = sorted((sx * 6.5, sx * 8.3))
        P.ground(x0, -HALF, x1, HALF, "dirt", collide=False)
        for i in range(7):
            y = -HALF + 4 + 8 * i
            k = i + (3 if sx > 0 else 0)
            P.building(sx * 9.8, y, 7.5, 5.0, 6 + (k * 2 % 3) * 3, yaw=-90 * sx, mat=("wall_brick", "wall_dirty")[k % 2], lit=0.35, seed=300 + k, shop=(k % 7 == 2))
        for i in range(4):
            P.streetlamp(sx * 4.0, -HALF + 3.5 + 14 * i + (7 if sx > 0 else 0), 180 if sx > 0 else 0)
    P.trash_bag(6.0, 9.0, 0.3, 0.15)
    P.trash_bag(-6.1, -13.0, 0.3, 0.15)


def truck():
    P.LIB["truck_paint"] = lambda: C.tex_paint((0.40, 0.37, 0.31), 901, 0.05)
    P.LIB["truck_box"] = lambda: C.tex_paint((0.34, 0.35, 0.37), 902, 0.06)
    f = F((0, 0, 0), 0, "truck")
    dark, black, chrome = sheet("metal_dark"), sheet("black"), sheet("chrome")
    f.add("cab", S.prism([(1.62, 0.55), (1.72, 0.75), (1.72, 1.50), (1.44, 2.72), (1.20, 2.90), (0.10, 2.94), (0.0, 2.80), (0.0, 0.55)], 2.30, 0.05), (0, 0, 0), "truck_paint", tile=2.0, smooth=0, ao=False)
    q = Quads()
    q.rect([(-1.02, 1.716, 1.60), (1.02, 1.716, 1.60), (0.96, 1.506, 2.52), (-0.96, 1.506, 2.52)], (0, 0, 128, 128), (0, 1, 0.2))
    f.add("glass", q.done(), (0, 0, 0), "glass_dark", smooth=0, ao=False)
    f.add("bar", S.move(S.box((0.06, 0.03, 0.95)), (0, 0, 0)), (0, 1.625, 2.06), black, rot=(0.225, 0, 0), smooth=0, ao=False)
    f.add("grille", _planar(S.box((1.15, 0.05, 0.50)), FACE), (0, 1.735, 1.14), black, smooth=0, ao=False)
    for i in range(4):
        f.add("slat%d" % i, S.box((1.10, 0.03, 0.035)), (0, 1.775, 0.96 + 0.12 * i), chrome, smooth=0, ao=False)
    f.add("bumper", _planar(S.prism([(1.60, 0.38), (1.88, 0.42), (1.90, 0.72), (1.64, 0.78)], 2.42, 0.04), FACE), (0, 0, 0), dark, smooth=0, ao=False)
    f.add("visor", _planar(S.prism([(1.46, 2.60), (1.80, 2.52), (1.80, 2.56), (1.42, 2.76)], 2.10), FACE), (0, 0, 0), dark, smooth=0, ao=False)
    lamp = P.M("v2_lamps")
    for sx in (-1, 1):
        q = Quads()
        q.rect([(sx * 0.66, 1.75, 0.92), (sx * 1.06, 1.75, 0.92), (sx * 1.06, 1.75, 1.20), (sx * 0.66, 1.75, 1.20)], (4, 8, 46, 120), (0, 1, 0))
        f.add("lamp%d" % sx, q.done(), (0, 0, 0), lamp, smooth=0, ao=False)
        f.add("rim%d" % sx, _planar(S.box((0.50, 0.04, 0.38)), FACE), (sx * 0.86, 1.725, 1.06), black, smooth=0, ao=False)
        f.add("arm%d" % sx, _tube([(sx * 1.13, 1.40, 2.45), (sx * 1.42, 1.62, 2.42), (sx * 1.42, 1.62, 1.75)], 0.02, 4), (0, 0, 0), black, smooth=0, ao=False)
        f.add("mirror%d" % sx, _planar(S.box((0.22, 0.08, 0.50)), FACE), (sx * 1.42, 1.62, 2.05), black, smooth=0, ao=False)
        f.add("step%d" % sx, _planar(S.box((0.20, 0.60, 0.10)), FACE), (sx * 1.08, 0.75, 0.50), dark, smooth=0, ao=False)
        for wy in (0.75, -3.6, -4.7):
            f.add("wheel%d%d" % (sx, int(wy * 10)), _wrap(S.lathe([(0.20, -0.10), (0.44, -0.14), (0.50, -0.09), (0.50, 0.09), (0.44, 0.14), (0.20, 0.10)], 12), (0, 0, 128, 64)), (sx * 0.98, wy, 0.50), sheet("rubber"), rot=(0, V.PI / 2, 0), smooth=0, ao=False)
    for x in (-0.8, 0.0, 0.8):
        q = Quads()
        q.rect([(x - 0.07, 1.30, 2.93), (x + 0.07, 1.30, 2.93), (x + 0.07, 1.30, 3.00), (x - 0.07, 1.30, 3.00)], (50, 20, 60, 100), (0, 1, 0))
        f.add("roof%d" % (x * 10), q.done(), (0, 0, 0), lamp, smooth=0, ao=False)
    f.add("frame", _planar(S.box((0.90, 6.4, 0.22)), FACE), (0, -2.6, 0.72), dark, smooth=0, ao=False)
    f.add("box", S.box((2.44, 5.60, 2.60)), (0, -3.05, 2.20), "truck_box", tile=2.0, smooth=0, ao=False)
    for sx in (-1, 1):
        f.add("edge%d" % sx, _planar(S.box((0.07, 0.07, 2.64)), FACE), (sx * 1.21, -0.25, 2.20), dark, smooth=0, ao=False)


name = sys.argv[sys.argv.index("--") + 1]
C.init(ROOT, name)
P.reset()
P._with_v2({"drive_street": street, "truck": truck}[name])()
C.bpy.context.view_layer.update()
C.merge_static(14.0)
C.stats()
C.export_glb()
C.save_blend()
C.setup_preview()
if name == "truck":
    C.render_view("front", (3.0, 7.0, 1.6), (0, 0, 1.5), lens=28.0)
else:
    C.render_view("eye", (1.9, -26, 1.5), (1.0, 20, 1.6), lens=20.0)
