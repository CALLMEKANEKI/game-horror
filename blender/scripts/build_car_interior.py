"""
L04 - Car interior (sedan, night). Right-hand traffic: driver sits on the +X side, car faces +Y.

Run:  "C:\\Program Files\\Blender Foundation\\Blender 5.1\\blender.exe" -b -P blender\\scripts\\build_car_interior.py
Out:  assets/models/car_interior.glb, blender/src/car_interior.blend, blender/previews/car_interior_*.png

Cabin: x in [-0.9, 0.9], y in [-1.5, 1.5] (windshield at y~0.55..1.3), z in [0, 1.3].
Markers: cam_driver, cam_rear, light_dome, interact_wheel, interact_mirror, interact_rear_seat.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import common as C
import props as P  # noqa: E402
import props_v2 as V  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
C.init(ROOT, "car_interior")

C.make_textures({
    "plastic": C.tex_flat((0.36, 0.36, 0.42), 3, 0.02),
    "door_panel": C.tex_fabric((0.32, 0.30, 0.34), 4, 0.02),
    "pillar": C.tex_flat((0.28, 0.28, 0.32), 5, 0.015),
    "roof_liner": C.tex_paint((0.70, 0.66, 0.58), 6, 0.04),
    "floor_carpet": C.tex_fabric((0.13, 0.13, 0.15), 7, 0.04),
})

add_box, add_marker = C.add_box, C.add_marker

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

# ------------------------------------------------------------------ everything on the shell: props_v2 (v2_cars.py)
P.reset()
V.car_dash()
V.car_wheel(0.45, 0.58, 0.95)
V.car_roof_trim()
V.car_seat(0.45, 0.10, 180, worn=1.0)           # built facing -Y, the car faces +Y
V.car_seat(-0.45, 0.10, 180, worn=0.4)
V.car_bench(0, -1.10, 180)
V.car_console()
V.car_door_trim()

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
