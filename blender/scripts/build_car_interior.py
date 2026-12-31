"""
L04 - Car interior (sedan, night). Right-hand traffic: driver sits on the +X side, car faces +Y.

Run:  "C:\\Program Files\\Blender Foundation\\Blender 5.1\\blender.exe" -b -P blender\\scripts\\build_car_interior.py
Out:  assets/models/car_interior.glb, blender/src/car_interior.blend, blender/previews/car_interior_*.png

Cabin: x in [-0.9, 0.9], y in [-1.5, 1.5] (windshield at y~0.55..1.3), z in [0, 1.3].
Markers: cam_driver, cam_rear, light_dome, interact_wheel, interact_mirror, interact_rear_seat.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import common as C
import props as P  # noqa: E402
import shapes as S  # noqa: E402
from mathutils import Euler, Quaternion, Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
C.init(ROOT, "car_interior")

C.make_textures({
    "seat_fabric": C.tex_fabric((0.30, 0.33, 0.42), 1, 0.03),
    "dash": C.tex_flat((0.26, 0.26, 0.31), 2, 0.015),
    "plastic": C.tex_flat((0.36, 0.36, 0.42), 3, 0.02),
    "door_panel": C.tex_fabric((0.32, 0.30, 0.34), 4, 0.02),
    "pillar": C.tex_flat((0.28, 0.28, 0.32), 5, 0.015),
    "roof_liner": C.tex_paint((0.70, 0.66, 0.58), 6, 0.04),
    "floor_carpet": C.tex_fabric((0.13, 0.13, 0.15), 7, 0.04),
    "rubber": C.tex_flat((0.05, 0.05, 0.06), 8, 0.01),
    "metal": C.tex_flat((0.72, 0.74, 0.77), 9, 0.03),
    "black": C.tex_flat((0.06, 0.06, 0.07), 10, 0.008),
    "mirror": C.tex_mirror(),
    "gauge_glow": C.tex_flat((0.45, 0.85, 0.60), 11, 0.01),
    "dome_glow": C.tex_flat((1.0, 0.88, 0.62), 12, 0.01),
}, emissive={"gauge_glow": 1.6, "dome_glow": 2.0})

add_box, add_cyl, add_ell, add_marker = C.add_box, C.add_cyl, C.add_ellipsoid, C.add_marker

# ------------------------------------------------------------------ shell
add_box("Floor", (1.9, 3.1, 0.08), (0, 0, -0.04), "floor_carpet", tile=0.8, collide=True)
add_box("Floor_Tunnel", (0.3, 2.2, 0.08), (0, 0.2, 0.04), "floor_carpet", tile=0.8, bevel=0.03, bsegs=2)
add_box("Roof", (1.9, 2.1, 0.06), (0, -0.5, 1.3), "roof_liner", tile=1.0, collide=True, bevel=0.02, bsegs=1)
add_box("Header", (1.84, 0.1, 0.08), (0, 0.55, 1.27), "pillar", bevel=0.02, bsegs=1)
add_box("Rear_Panel", (1.9, 0.08, 0.78), (0, -1.54, 0.4), "door_panel", tile=0.8, collide=True)
add_box("Rear_Shelf", (1.8, 0.14, 0.04), (0, -1.46, 0.82), "plastic", bevel=0.01, bsegs=1)

for tag, sx in (("L", -1), ("R", 1)):
    x = sx * 0.94
    add_box("Door_%s_Panel" % tag, (0.08, 2.6, 0.75), (x, -0.2, 0.4), "door_panel", tile=0.8, collide=True, bevel=0.015, bsegs=1)
    add_box("Door_%s_Sill" % tag, (0.12, 2.6, 0.05), (sx * 0.92, -0.2, 0.8), "plastic", bevel=0.015, bsegs=1)
    # pillars
    add_box("Pillar_%s_A" % tag, (0.1, 0.1, 0.86), (sx * 0.88, 0.925, 1.09), "pillar", rot=(-0.51, 0, 0), bevel=0.02, bsegs=1)
    add_box("Pillar_%s_B" % tag, (0.1, 0.14, 0.52), (sx * 0.9, -0.35, 1.04), "pillar", bevel=0.02, bsegs=1)
    add_box("Pillar_%s_C" % tag, (0.1, 0.14, 0.55), (sx * 0.9, -1.5, 1.04), "pillar", bevel=0.02, bsegs=1)
    add_box("Rail_%s" % tag, (0.08, 2.1, 0.05), (sx * 0.9, -0.5, 1.28), "pillar", bevel=0.015, bsegs=1)

# ------------------------------------------------------------------ dashboard
P.reset()
car = P.F((0, 0, 0), 0, "car")
FLAT = dict(ao=False)
# one moulded silhouette instead of stacked slabs: padded top, slanted face, knee roll
dash = [(1.44, 0.10), (1.40, 0.88), (1.10, 0.885), (0.86, 0.862), (0.775, 0.825), (0.760, 0.775), (0.835, 0.735), (0.870, 0.60), (0.850, 0.46), (0.900, 0.36), (1.10, 0.26)]
car.add("dash", S.prism(dash, 1.80, 0.02), (0, 0, 0), "dash", smooth=50, **FLAT)
car.hit("dash", (1.80, 0.60, 0.80), (0, 1.13, 0.45))
hood = [(0.72, 0.86), (0.70, 0.93), (0.74, 0.985), (0.86, 1.000), (1.02, 0.955), (1.12, 0.86)]
car.add("hood", S.prism(hood, 0.46, 0.05), (0.45, 0.04, 0), "black", smooth=60, **FLAT)
for sx in (-1, 1):          # two round gauges
    car.add("gr%d" % sx, S.lathe([(0.058, 0), (0.058, 0.012), (0.049, 0.016)], 14), (0.45 + sx * 0.085, 0.765, 0.925), "metal", rot=(math.pi / 2 - 0.12, 0, 0), **FLAT)
    car.add("gg%d" % sx, S.lathe([(0.047, 0.010), (0.047, 0.015)], 14), (0.45 + sx * 0.085, 0.762, 0.925), "gauge_glow", rot=(math.pi / 2 - 0.12, 0, 0), **FLAT)
    car.add("gn%d" % sx, S.box((0.004, 0.004, 0.040)), (0.45 + sx * 0.085 + 0.010, 0.744, 0.940), "black", rot=(-0.12, 0.6 * sx, 0), **FLAT)
car.add("stack", S.prism([(0.90, 0.40), (0.900, 0.74), (0.795, 0.725), (0.775, 0.44)], 0.36, 0.015), (0, 0, 0), "plastic", **FLAT)
for sx in (-1, 1):
    for k in range(4):      # slatted vents
        car.box("vt%d%d" % (sx, k), (0.135, 0.02, 0.010), (sx * 0.082, 0.783, 0.665 + k * 0.018), "black", bevel=0, **FLAT)
        car.box("vs%d%d" % (sx, k), (0.17, 0.02, 0.010), (sx * 0.76, 0.795, 0.755 + k * 0.016), "black", bevel=0, **FLAT)
car.add("radio", S.box((0.30, 0.03, 0.085), 0.008), (0, 0.782, 0.592), "black", rot=(-0.07, 0, 0), **FLAT)
car.box("rdsp", (0.13, 0.006, 0.024), (0, 0.765, 0.608), "gauge_glow", bevel=0, **FLAT)
for i in range(5):
    car.box("rb%d" % i, (0.022, 0.008, 0.013), (-0.056 + i * 0.028, 0.766, 0.576), "metal", bevel=0, **FLAT)
for sx in (-1, 1):
    car.add("rk%d" % sx, S.lathe([(0.018, 0), (0.016, 0.022)], 9), (sx * 0.115, 0.768, 0.592), "metal", rot=(math.pi / 2, 0, 0), **FLAT)
for i in range(3):
    car.add("hk%d" % i, S.lathe([(0.024, 0), (0.021, 0.024)], 9), (-0.09 + i * 0.09, 0.780, 0.490), "black", rot=(math.pi / 2, 0, 0), **FLAT)
car.add("glove", S.cushion((0.54, 0.05, 0.19), 0.02, (0, 0.008, 0), (1, 0, 1)), (-0.47, 0.862, 0.60), "plastic", rot=(-0.12, 0, 0), **FLAT)
car.box("glat", (0.07, 0.012, 0.022), (-0.47, 0.828, 0.665), "metal", bevel=0, **FLAT)
for n, px, w, h in (("gas", 0.53, 0.055, 0.14), ("brk", 0.40, 0.085, 0.075), ("clt", 0.28, 0.080, 0.075)):
    car.add("pd" + n, S.box((w, 0.018, h), 0.006), (px, 1.02, 0.17), "rubber", rot=(0.5, 0, 0), **FLAT)
    car.add("pa" + n, S.tube([(px, 1.03, 0.18), (px, 1.14, 0.34)], 0.010, 5), (0, 0, 0), "metal", **FLAT)

# ------------------------------------------------------------------ steering wheel (real torus, tilted)
WC = Vector((0.45, 0.58, 0.95))
THETA = -0.39
wheel = P.F(tuple(WC), 0, "wheel")
ROT = (THETA, 0, 0)
N, RING_R = 20, 0.185
rim = [(RING_R * math.cos(i * 2 * math.pi / N), 0, RING_R * math.sin(i * 2 * math.pi / N)) for i in range(N + 1)]
wheel.add("rim", S.tube(rim, 0.0155, 7, cap=False), (0, 0, 0), "rubber", rot=ROT, **FLAT)
for i, a in enumerate((0.12, math.pi - 0.12, -math.pi / 2)):
    c, s = math.cos(a), math.sin(a)
    wheel.add("sp%d" % i, S.tube([(c * 0.045, 0.016, s * 0.045), (c * 0.11, 0.022, s * 0.11), (c * 0.180, 0.0, s * 0.180)], 0.017, 5, 0.012), (0, 0, 0), "plastic", rot=ROT, **FLAT)
wheel.add("hub", S.move(S.cushion((0.135, 0.055, 0.105), 0.022, (0, 0.012, 0), (1, 0, 1)), (0, 0.012, -0.008)), (0, 0, 0), "rubber", rot=ROT, **FLAT)
wheel.add("bdg", S.move(S.lathe([(0.018, 0), (0.016, 0.005)], 9), (0, -0.025, 0), (math.pi / 2, 0, 0)), (0, 0, 0), "metal", rot=ROT, **FLAT)
wheel.add("col", S.move(S.lathe([(0.048, 0), (0.042, 0.10), (0.050, 0.34)], 9), (0, 0.03, 0), (-math.pi / 2, 0, 0)), (0, 0, 0), "black", rot=ROT, **FLAT)
for sx in (-1, 1):
    wheel.add("st%d" % sx, S.tube([(sx * 0.03, 0.10, 0.0), (sx * 0.155, 0.085, 0.030)], 0.008, 5, 0.011), (0, 0, 0), "black", rot=ROT, **FLAT)

# ------------------------------------------------------------------ mirror, visors, dome light
car.add("mst", S.tube([(0, 0.60, 1.275), (0, 0.615, 1.20), (0, 0.61, 1.165)], 0.012, 6), (0, 0, 0), "black", **FLAT)
car.add("mfr", S.cushion((0.30, 0.040, 0.085), 0.018, (0, 0, 0.008), (2, 0, 0)), (0, 0.60, 1.155), "black", **FLAT)
car.box("mgl", (0.262, 0.004, 0.060), (0, 0.578, 1.156), "mirror", bevel=0, **FLAT)
for sx in (-1, 1):
    car.add("vis%d" % sx, S.cushion((0.44, 0.16, 0.022), 0.010, (0, 0, 0.004), (1, 0, 0)), (sx * 0.45, 0.45, 1.238), "roof_liner", rot=(-0.10, 0, 0), **FLAT)
car.add("dome", S.loft([S.ring(0, 0, zz, rx, ry, 12, 4.0) for zz, rx, ry in ((0.0, 0.11, 0.075), (-0.016, 0.105, 0.070), (-0.026, 0.080, 0.050))]), (0, -0.4, 1.272), "dome_glow", **FLAT)


# ------------------------------------------------------------------ seats
def seat(x, y, tag, w=0.50):
    """Bucket seat: soft base with side bolsters, reclined back that narrows at the shoulders, headrest on posts."""
    f = P.F((x, y, 0), 180, tag)            # built facing local -Y, the car faces +Y
    f.add("rail", S.box((w - 0.12, 0.44, 0.16), 0.02), (0, 0, 0.10), "black")
    f.add("base", S.cushion((w - 0.11, 0.50, 0.135), 0.045, (0, 0.012, 0.012), (1, 2, 0), sag=0.012), (0, -0.01, 0.345), "seat_fabric", tile=0.6)
    f.add("back", S.cushion((w - 0.13, 0.115, 0.60), 0.045, (0, 0.016, 0.012), (1, 0, 2), (0.92, 1.0)), (0, 0.285, 0.715), "seat_fabric", tile=0.6, rot=(-0.20, 0, 0))
    for sx in (-1, 1):
        f.add("bb%d" % sx, S.cushion((0.095, 0.51, 0.165), 0.042, (0.008, 0, 0.010), (0, 1, 0)), (sx * (w / 2 - 0.045), -0.01, 0.360), "seat_fabric", tile=0.6)
        f.add("bs%d" % sx, S.cushion((0.090, 0.155, 0.50), 0.042, (0.006, 0.010, 0), (0, 0, 1), (0.95, 0.75)), (sx * (w / 2 - 0.055), 0.262, 0.670), "seat_fabric", tile=0.6, rot=(-0.20, -0.05 * sx, 0))
        f.add("hp%d" % sx, S.tube([(sx * 0.055, 0.345, 1.00), (sx * 0.055, 0.362, 1.09)], 0.007, 5), (0, 0, 0), "metal", **FLAT)
    f.add("head", S.cushion((0.27, 0.100, 0.165), 0.045, (0.004, 0.012, 0.010), (1, 0, 1), (0.88, 0.85)), (0, 0.358, 1.125), "seat_fabric", tile=0.6, rot=(-0.14, 0, 0))
    f.hit("c", (w, 0.52, 0.42), (0, 0, 0.21))


seat(0.45, 0.10, "driver")
seat(-0.45, 0.10, "pass")
f = P.F((0, -1.10, 0), 180, "rear")
f.box("bx", (1.62, 0.48, 0.24), (0, 0.02, 0.16), "black", bevel=0)
for i in range(3):
    cx, cw = (i - 1) * 0.565, 0.560
    f.add("b%d" % i, S.cushion((cw, 0.56, 0.145), 0.050, (0.003, 0.012, 0.016), (1, 2, 0)), (cx, 0, 0.345), "seat_fabric", tile=0.6)
    f.add("k%d" % i, S.cushion((cw, 0.125, 0.58), 0.050, (0.003, 0.020, 0.008), (1, 0, 2)), (cx, 0.300, 0.700), "seat_fabric", tile=0.6, rot=(-0.17, 0, 0))
for sx in (-1, 1):
    f.add("h%d" % sx, S.cushion((0.27, 0.095, 0.150), 0.042, (0.004, 0.010, 0.010), (1, 0, 0), (0.88, 0.85)), (sx * 0.45, 0.365, 1.065), "seat_fabric", tile=0.6, rot=(-0.14, 0, 0))
f.hit("c", (1.7, 0.56, 0.42), (0, 0, 0.21))

# ------------------------------------------------------------------ console, gear stick, handbrake
car.add("cons", S.prism([(-0.28, 0.08), (0.82, 0.08), (0.80, 0.46), (0.55, 0.40), (0.10, 0.365), (-0.05, 0.43), (-0.27, 0.43)], 0.21, 0.025), (0, 0, 0), "plastic", **FLAT)
car.hit("cons", (0.2, 1.0, 0.36), (0, 0.27, 0.22))
car.add("boot", S.loft([S.ring(0, 0.56, zz, r, r, 9, 3.0) for zz, r in ((0.405, 0.062), (0.435, 0.050), (0.450, 0.040), (0.475, 0.026), (0.490, 0.018))]), (0, 0, 0), "black", smooth=30, **FLAT)
car.add("gear", S.tube([(0, 0.56, 0.47), (0, 0.55, 0.60)], 0.009, 6), (0, 0, 0), "metal", **FLAT)
car.add("knob", S.lathe([(0.014, -0.012), (0.026, 0.008), (0.030, 0.028), (0.024, 0.048), (0.010, 0.056)], 9), (0, 0.55, 0.60), "black", **FLAT)
car.add("hbrk", S.tube([(0.055, 0.02, 0.40), (0.055, 0.16, 0.455), (0.055, 0.33, 0.475)], 0.014, 6, 0.018), (0, 0, 0), "black", **FLAT)
car.add("hbtn", S.lathe([(0.008, 0), (0.007, 0.014)], 6), (0.055, 0.33, 0.475), "metal", rot=(-math.pi / 2, 0, 0), **FLAT)

# ------------------------------------------------------------------ door furniture
for sx in (-1, 1):
    for k, yy in (("f", 0.12), ("b", -0.98)):
        car.add("ar%d%s" % (sx, k), S.cushion((0.105, 0.52, 0.065), 0.028, (0, 0, 0.006), (0, 2, 0), (0.85, 0.95)), (sx * 0.860, yy, 0.60), "plastic", **FLAT)
        car.add("dh%d%s" % (sx, k), S.tube([(sx * 0.885, yy + 0.30, 0.69), (sx * 0.855, yy + 0.32, 0.695), (sx * 0.855, yy + 0.42, 0.695), (sx * 0.885, yy + 0.44, 0.69)], 0.010, 5), (0, 0, 0), "metal", **FLAT)
        car.add("wc%d%s" % (sx, k), S.lathe([(0.024, 0), (0.020, 0.018)], 8), (sx * 0.900, yy + 0.06, 0.46), "black", rot=(0, -sx * math.pi / 2, 0), **FLAT)
        car.add("wa%d%s" % (sx, k), S.tube([(sx * 0.875, yy + 0.06, 0.46), (sx * 0.868, yy + 0.13, 0.50)], 0.008, 5), (0, 0, 0), "metal", **FLAT)
        car.add("mp%d%s" % (sx, k), S.prism([(-0.30, 0.10), (0.34, 0.10), (0.34, 0.26), (-0.30, 0.21)], 0.055, 0.012), (sx * 0.885, yy, 0), "plastic", **FLAT)
    car.add("spk%d" % sx, S.lathe([(0.090, 0), (0.086, 0.010), (0.060, 0.006), (0.025, 0.014)], 14), (sx * 0.900, 0.52, 0.36), "black", rot=(0, -sx * math.pi / 2, 0), **FLAT)

# ------------------------------------------------------------------ markers
add_marker("cam_driver", (0.45, -0.02, 1.12))
add_marker("cam_rear", (-0.42, -1.1, 1.05))
add_marker("light_dome", (0, -0.4, 1.2))
add_marker("interact_wheel", (0.45, 0.62, 0.95))
add_marker("interact_mirror", (0, 0.6, 1.16))
add_marker("interact_rear_seat", (0, -1.1, 0.65))

bpy.context.view_layer.update()
C.merge_static()
C.stats()
C.export_glb()
C.save_blend()

# ------------------------------------------------------------------ previews
C.setup_preview()
C.render_view("cutaway", (3.4, -2.2, 3.2), (0.0, 0.0, 0.7), lens=24.0,
              hide_prefix=("Roof", "Header", "Door_R", "Pillar_R", "Rail_R"))
C.render_view("driver_view", (0.45, -0.02, 1.12), (0.45, 1.5, 0.85), lens=18.0)
C.render_view("back_seat_view", (0.0, 0.2, 1.1), (0.0, -1.5, 0.7), lens=18.0)
C.render_view("top", (0.0, 0.0, 5.0), (0.0, 0.0, 0.0), lens=28.0, hide_prefix=("Roof", "Header"))
