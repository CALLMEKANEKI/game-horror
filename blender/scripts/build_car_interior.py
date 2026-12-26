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
import common as C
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
    add_box("Door_%s_Armrest_F" % tag, (0.14, 0.55, 0.07), (sx * 0.85, 0.15, 0.6), "plastic", bevel=0.025, bsegs=2, jitter=0.004)
    add_box("Door_%s_Armrest_B" % tag, (0.14, 0.55, 0.07), (sx * 0.85, -0.95, 0.6), "plastic", bevel=0.025, bsegs=2, jitter=0.004)
    add_box("Door_%s_Handle_F" % tag, (0.05, 0.2, 0.04), (sx * 0.88, 0.5, 0.7), "metal", bevel=0.01, bsegs=1)
    add_box("Door_%s_Handle_B" % tag, (0.05, 0.2, 0.04), (sx * 0.88, -0.6, 0.7), "metal", bevel=0.01, bsegs=1)
    add_box("Door_%s_Speaker" % tag, (0.03, 0.2, 0.2), (sx * 0.895, 0.3, 0.35), "black", bevel=0.01, bsegs=1)
    # pillars
    add_box("Pillar_%s_A" % tag, (0.1, 0.1, 0.86), (sx * 0.88, 0.925, 1.09), "pillar", rot=(-0.51, 0, 0), bevel=0.02, bsegs=1)
    add_box("Pillar_%s_B" % tag, (0.1, 0.14, 0.52), (sx * 0.9, -0.35, 1.04), "pillar", bevel=0.02, bsegs=1)
    add_box("Pillar_%s_C" % tag, (0.1, 0.14, 0.55), (sx * 0.9, -1.5, 1.04), "pillar", bevel=0.02, bsegs=1)
    add_box("Rail_%s" % tag, (0.08, 2.1, 0.05), (sx * 0.9, -0.5, 1.28), "pillar", bevel=0.015, bsegs=1)

# ------------------------------------------------------------------ dashboard
add_box("Dash_Top", (1.78, 0.62, 0.1), (0, 1.05, 0.82), "dash", collide=True, bevel=0.035, bsegs=3, jitter=0.004)
add_box("Dash_Lower", (1.8, 0.5, 0.5), (0, 1.15, 0.5), "dash", collide=True, bevel=0.03, bsegs=2, jitter=0.004)
add_box("Dash_Firewall", (1.8, 0.1, 0.9), (0, 1.45, 0.45), "dash", bevel=0.02, bsegs=1)
add_box("Dash_Vent", (0.32, 0.03, 0.1), (0, 0.885, 0.70), "black", bevel=0.01, bsegs=1)
add_box("Dash_Radio", (0.32, 0.03, 0.15), (0, 0.885, 0.52), "black", bevel=0.01, bsegs=1)
add_box("Dash_Glovebox", (0.5, 0.03, 0.22), (-0.45, 0.885, 0.55), "plastic", bevel=0.015, bsegs=1)
add_box("Gauge_Hood", (0.42, 0.14, 0.1), (0.45, 1.05, 0.93), "black", bevel=0.03, bsegs=2)
add_box("Gauge_Glow", (0.3, 0.01, 0.06), (0.45, 0.975, 0.93), "gauge_glow")
add_box("Pedal_Gas", (0.07, 0.02, 0.12), (0.52, 1.27, 0.2), "rubber", rot=(0.5, 0, 0), bevel=0.005, bsegs=1)
add_box("Pedal_Brake", (0.1, 0.02, 0.1), (0.36, 1.27, 0.2), "rubber", rot=(0.5, 0, 0), bevel=0.005, bsegs=1)

# Steering wheel: ring of boxes in a tilted plane (axis +Y tilted by theta about X)
WC = Vector((0.45, 0.58, 0.95))
THETA = -0.39
RX = Quaternion((1, 0, 0), THETA)
N = 14
RING_R = 0.19
for i in range(N):
    phi = i * 2 * math.pi / N
    local = Vector((RING_R * math.cos(phi), 0.0, RING_R * math.sin(phi)))
    q = RX @ Quaternion((0, 1, 0), -(phi + math.pi / 2))
    add_box("Wheel_Seg_%d" % i, (2 * math.pi * RING_R / N * 1.15, 0.04, 0.04), tuple(WC + RX @ local),
            "rubber", rot=q.to_euler())
add_box("Wheel_Spoke_H", (0.36, 0.03, 0.04), tuple(WC), "rubber", rot=Euler((THETA, 0, 0)))
add_box("Wheel_Spoke_V", (0.04, 0.03, 0.17), tuple(WC + RX @ Vector((0, 0, -0.09))), "rubber", rot=Euler((THETA, 0, 0)))
add_cyl("Wheel_Hub", 0.06, 0.06, 0.07, tuple(WC), "plastic", seg=8, rot=(math.pi / 2 + THETA, 0, 0))
add_box("Wheel_Column", (0.08, 0.4, 0.08), (0.45, 0.78, 0.89), "black", rot=(THETA, 0, 0), bevel=0.015, bsegs=1)

# Rear-view mirror + visors + dome light
add_box("Mirror_Stem", (0.03, 0.03, 0.1), (0, 0.6, 1.23), "black")
add_box("Mirror_Rear_Frame", (0.32, 0.05, 0.1), (0, 0.6, 1.16), "black", bevel=0.015, bsegs=1)
add_box("Mirror_Rear_Glass", (0.28, 0.01, 0.07), (0, 0.572, 1.16), "mirror")
add_box("Dome", (0.22, 0.15, 0.04), (0, -0.4, 1.27), "dome_glow", bevel=0.01, bsegs=1)

# ------------------------------------------------------------------ seats
for tag, x in (("Driver", 0.45), ("Pass", -0.45)):
    add_box("Seat_%s_Rail" % tag, (0.38, 0.45, 0.18), (x, 0.1, 0.1), "black")
    add_box("Seat_%s_Base" % tag, (0.48, 0.52, 0.14), (x, 0.1, 0.35), "seat_fabric", tile=0.6, collide=True,
            bevel=0.05, bsegs=3, jitter=0.006)
    add_box("Seat_%s_Back" % tag, (0.48, 0.13, 0.62), (x, -0.17, 0.72), "seat_fabric", tile=0.6, rot=(0.2, 0, 0),
            bevel=0.05, bsegs=3, jitter=0.006)
    add_box("Seat_%s_Head" % tag, (0.26, 0.1, 0.18), (x, -0.25, 1.08), "seat_fabric", tile=0.6, rot=(0.2, 0, 0),
            bevel=0.04, bsegs=2)
add_box("Rear_Base", (1.7, 0.56, 0.14), (0, -1.1, 0.35), "seat_fabric", tile=0.6, collide=True, bevel=0.05, bsegs=3, jitter=0.006)
add_box("Rear_Back", (1.7, 0.13, 0.62), (0, -1.38, 0.72), "seat_fabric", tile=0.6, rot=(0.15, 0, 0), bevel=0.05, bsegs=3, jitter=0.006)
for tag, x in (("L", -0.45), ("R", 0.45)):
    add_box("Rear_Head_%s" % tag, (0.26, 0.1, 0.18), (x, -1.43, 1.08), "seat_fabric", tile=0.6, rot=(0.15, 0, 0), bevel=0.04, bsegs=2)

# Center console + gear stick + handbrake
add_box("Console", (0.2, 0.85, 0.3), (0, 0.5, 0.3), "plastic", collide=True, bevel=0.04, bsegs=2, jitter=0.004)
add_cyl("Gear_Stem", 0.012, 0.012, 0.2, (0, 0.62, 0.55), "metal", seg=6)
add_ell("Gear_Knob", (0.03, 0.03, 0.035), (0, 0.62, 0.67), "black", segs=7, rings=5)
add_box("Handbrake", (0.04, 0.28, 0.05), (0.07, 0.2, 0.5), "black", rot=(0.25, 0, 0), bevel=0.01, bsegs=1)

# ------------------------------------------------------------------ markers
add_marker("cam_driver", (0.45, -0.02, 1.12))
add_marker("cam_rear", (-0.42, -1.1, 1.05))
add_marker("light_dome", (0, -0.4, 1.2))
add_marker("interact_wheel", (0.45, 0.62, 0.95))
add_marker("interact_mirror", (0, 0.6, 1.16))
add_marker("interact_rear_seat", (0, -1.1, 0.65))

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
