"""
dinner_set: bowls, chopsticks and dishes for the dinner of Chapter 1, day 1 (scripts/ch1_b/family_dinner.gd).
The origin is the middle of the table top. One bowl for each of the five people, in front of the chairs of L05 (DINNER_SEATS in locs_ch1.py).

Run: "C:\\Program Files\\Blender Foundation\\Blender 5.1\\blender.exe" -b --python-exit-code 1 -P blender\\scripts\\build_dinner.py
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import furniture  # noqa: E402,F401  (adds "ceramic" to the library)
import props as P  # noqa: E402
import shapes as S  # noqa: E402
from locs_ch1 import DINNER_SEATS  # noqa: E402
from props import F  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
COLORS = {"rice": (0.86, 0.84, 0.76), "greens": (0.20, 0.34, 0.12), "meat": (0.42, 0.20, 0.10), "egg": (0.78, 0.60, 0.22), "soup": (0.52, 0.42, 0.20)}


def bowl(x, y, r, h, content, seed):
    f = F((x, y, 0), seed * 40, "bowl")
    f.add("b", S.lathe([(r * 0.45, 0), (r * 0.50, h * 0.12), (r * 0.86, h * 0.55), (r, h), (r * 0.93, h), (r * 0.80, h * 0.62)], 10), (0, 0, 0), "ceramic", ao=False)
    f.add("in", S.lathe([(r * 0.84, h * 0.70), (r * 0.55, h * 0.98), (r * 0.2, h * 1.08)], 8), (0, 0, 0), content, ao=False)


def dish(x, y, r, content, seed):
    f = F((x, y, 0), seed * 35, "dish")
    f.add("p", S.lathe([(r * 0.55, 0), (r * 0.65, 0.008), (r, 0.026), (r * 0.96, 0.030), (r * 0.62, 0.014)], 12), (0, 0, 0), "ceramic", ao=False)
    for i in range(7):
        a, d = i * 2.4, r * 0.48 * math.sqrt(i / 6)
        f.add("f%d" % i, S.lathe([(0.030, 0), (0.034, 0.014), (0.016, 0.030)], 5), (d * math.cos(a), d * math.sin(a), 0.012 + 0.004 * (i % 3)), content, ao=False)


def dinner():
    for i, (dx, dy, a) in enumerate(DINNER_SEATS[1:]):
        x, y = dx - 0.45 * math.cos(math.radians(a)), dy - 0.45 * math.sin(math.radians(a))
        bowl(x, y, 0.058, 0.055, "rice", i)
        f = F((x, y, 0), a + 90, "sticks")          # to the right hand of whoever sits there
        for k in (0, 1):
            f.add("s%d" % k, S.box((0.006, 0.20, 0.006)), (0.090 + 0.014 * k, 0.0, 0.003), "wood_dark", rot=(0, 0, 0.05 * k), ao=False)
    bowl(0.0, 0.02, 0.125, 0.095, "soup", 7)
    dish(-0.21, 0.13, 0.105, "greens", 1)
    dish(0.20, 0.15, 0.105, "meat", 2)
    dish(0.02, -0.20, 0.095, "egg", 3)


if __name__ == "__main__":
    for i, (name, rgb) in enumerate(COLORS.items()):
        P.LIB[name] = lambda rgb=rgb, i=i: C.tex_flat(rgb, 940 + i, 0.07)
    C.init(ROOT, "dinner_set")
    P.reset()
    P._with_v2(dinner)()
    C.bpy.context.view_layer.update()
    C.merge_static(14.0)
    C.stats()
    C.export_glb()
    C.save_blend()
