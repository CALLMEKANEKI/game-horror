"""Chapter 1 locations: L01 office, L05 parents' house, L08 roadside."""
import math
import random

import bmesh
import numpy as np
from mathutils import Vector

import common as C
import props as P
import shapes as S
from props import loc
from props_v2 import _tube


@loc("l08_roadside_alice", "L08 Lề đường (Alice đứng chờ)", v2=True)
def roadside():
    P.env(bg=(0.03, 0.04, 0.08), ambient=(0.30, 0.32, 0.42), fog=((0.05, 0.06, 0.11), 0.03))
    wet = ((1.0, -12, 0.9, 0.6), (-1.6, 5.0, 1.1, 0.7), (2.2, 16, 0.8, 0.5), (-0.7, -21.5, 0.55, 0.6), (1.3, 26, 0.9, 0.6))
    P.road(-3.5, -34, 3.5, 34, width=7, sidewalk=3,
           inlays=[P.puddle_shape(*w, seed=i) for i, w in enumerate(wet)] + [P.manhole_shape(0.65, -14), P.manhole_shape(-0.9, 10)]
           + [P.drain_shape(x, y) for x, y in ((3.3, -15), (-3.3, 3), (3.3, 18))] + P.sheets(-3.1, -30, 3.1, 30, 8, 51))
    P.ground(-40, -34, -6.5, 34, "dirt")
    P.ground(6.5, -34, 40, 34, "dirt")
    for i, yy in enumerate(range(-28, 32, 9)):
        P.building(-10.8, yy, 8.0, 7.0, 7 + (i % 3) * 3, yaw=90, mat="wall_brick" if i % 2 else "wall_dirty", lit=0.35, seed=i, shop=(i % 3 == 0))
        P.building(10.8, yy + 4, 8.0, 7.0, 6 + (i % 2) * 4, yaw=-90, mat="wall_dirty" if i % 2 else "wall_brick", lit=0.35, seed=10 + i, shop=(i % 4 == 1))
    for yy in (-22, -8, 6, 20):
        P.streetlamp(-4.0, yy, 0)
        P.streetlamp(4.0, yy + 7, 180)
    P.tree_round(5.0, -20.9, 4.5)
    P.tree_round(-5.6, 12, 4.5)
    P.barrel(5.9, 9.0, 0.8, 0.25, "plastic_green")
    # Alice and the car are not built here: scripts/ch1_b/evening_drive.gd drives through this street and puts her at (4.9, 4.5)
    for bx, by in ((6.1, 14.0), (-6.0, -6.0), (-5.9, 21.0), (6.3, -24.5), (5.9, 24.0)):
        P.trash_bag(bx, by, 0.3, 0.15)
    P.dumpster(-6.65, -23.5, 90)
    P.sign_post(5.9, -8, 90, 0.15)
    P.sign_post(-5.9, 16, -90, 0.15, "plastic_red")
    P.street_extend(-34, 34)
    P.boundary([(-7.2, -32), (7.2, -32), (7.2, 32), (-7.2, 32)])
    P.spawn(1.9, -9.0, look=(4.9, 4.5))


# dining table of L05: middle, and the chairs round it as (x, y from the middle, side of the table in degrees: 0 = east, 90 = north).
# Day 1: Beatrice and Kaine on the south side, mother and Alice across from them, father at the east end. The chair at the west end stays empty. Same numbers in scripts/ch1_b/family_dinner.gd
DINING = (12.0, 2.1)
DINNER_SEATS = ((-1.25, 0.0, 180), (-0.48, 0.77, 90), (0.48, 0.77, 90), (1.25, 0.0, 0), (-0.48, -0.77, -90), (0.48, -0.77, -90))


# ------------------------------------------------------------------ L05: two storeys after docs/ref/mat-bang/L05_*
STOREY, L05_H = 3.75, 3.5                       # floor to floor, floor to ceiling
RISE, TREAD, RISERS = 0.1875, 0.29, 10          # one flight = half a storey
STAIR_Y = 3.60                                  # first riser of the west flight, last one of the east flight


def _flight(x0, x1, y, way, z):
    """Steps of one flight. y: first riser, way: +1 climbs to the north. The last tread is part of the landing."""
    pts = [(y, z - 0.02)]
    for k in range(RISERS):
        at = y + way * TREAD * k
        pts += [(at, z + RISE * k if k else z - 0.02), (at, z + RISE * (k + 1))]
    end = y + way * TREAD * (RISERS - 1)
    pts += [(end + way * 0.02, z + RISE * RISERS), (end + way * 0.02, z + RISE * RISERS - 0.25)]
    pts += [(y + way * TREAD, z - 0.02)]
    pts = [p for i, p in enumerate(pts) if i == 0 or p != pts[i - 1]]
    bm = bmesh.new()
    sides = [[bm.verts.new((x, py, pz)) for py, pz in pts] for x in (x0, x1)]
    for a, b, c, d in zip(sides[0], sides[0][1:] + sides[0][:1], sides[1][1:] + sides[1][:1], sides[1]):
        bm.faces.new((a, b, c, d))
    for s in sides:
        bm.faces.new(s)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    C.add_bmesh(P.uid("Stair"), bm, (0, 0, 0), P.M("wood_dark"), tile=1.0, smooth=0)
    # the player walks on a smooth slope from nosing to nosing, never on the steps themselves
    low, high = (y - way * TREAD, z), (end, z + RISE * RISERS)
    run, up = abs(high[0] - low[0]), high[1] - low[1]
    ang, long = math.atan2(up, run), math.hypot(run, up)
    mid = ((low[0] + high[0]) / 2 + way * 0.1 * math.sin(ang), (low[1] + high[1]) / 2 - 0.1 * math.cos(ang))
    C.add_collider(P.uid("StairSlope"), (x1 - x0, long, 0.2), ((x0 + x1) / 2, *mid), (way * ang, 0, 0))


def _stairs():
    """U-shaped, in the shaft x 7-9.4, y 3.4-7.6. Up the west flight from the hall, round the landing, up the east flight to the gallery."""
    west, east = (7.06, 8.17), (8.23, 9.34)
    half = RISE * RISERS
    last = STAIR_Y + TREAD * (RISERS - 1)
    _flight(*west, STAIR_Y, 1, 0.0)
    _flight(*east, last, -1, half)
    C.add_box(P.uid("Landing"), (2.28, 7.54 - last - 0.02, 0.25), (8.2, (7.54 + last + 0.02) / 2, half - 0.125), P.M("wood_dark"), tile=1.0, collide=True)
    C.add_box(P.uid("StairHead"), (1.11, STAIR_Y - 3.48, 0.25), (8.785, (STAIR_Y + 3.44) / 2, STOREY - 0.125), P.M("wood_dark"), tile=1.0, collide=True)
    # panel between the flights: closed under the east one (a store), balusters and a rail above it
    bm = bmesh.new()
    prof = [(3.46, 0.0), (last, 0.0), (last, half + 0.06), (STAIR_Y, STOREY + 0.06), (3.46, STOREY + 0.06)]
    sides = [[bm.verts.new((x, y, z)) for y, z in prof] for x in (8.17, 8.23)]
    for a, b, c, d in zip(sides[0], sides[0][1:] + sides[0][:1], sides[1][1:] + sides[1][:1], sides[1]):
        bm.faces.new((a, b, c, d))
    for s in sides:
        bm.faces.new(s)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    C.add_bmesh(P.uid("StairPanel"), bm, (0, 0, 0), P.M("wood_light"), tile=1.0, smooth=0)
    C.add_collider(P.uid("StairPanel"), (0.06, last - 3.46, STOREY + 0.95), (8.2, (last + 3.46) / 2, (STOREY + 0.95) / 2))
    for k in range(10):
        y = last - 0.10 - k * 0.27
        z = half + 0.05 + (last - y) * RISE / TREAD
        C.add_box(P.uid("Baluster"), (0.035, 0.035, 0.88), (8.2, y, z + 0.44), P.M("wood_dark"))
    for post_y, z in ((last + 0.03, half), (3.52, STOREY)):
        C.add_box(P.uid("Newel"), (0.09, 0.09, 1.10), (8.2, post_y, z + 0.55), P.M("wood_dark"))
    P.hand_rail((8.2, last, half + 0.97), (8.2, STAIR_Y - 0.05, STOREY + 0.97), mat="wood_dark")


def _lamp(room, x, y, z, energy, rng, hang=0.0, both=False, color=(1.0, 0.86, 0.62)):
    """Lamp of a room. light_<room> and the meshes Lamp_<room>* stay apart, so that a scene script can switch them off."""
    before = {o.name for o in C.bpy.data.objects}
    if hang:
        P.hang_lamp(x, y, z + L05_H, hang, energy=0)
    else:
        P.ceil_light(x, y, z + L05_H, 0.5, 0.5, "lamp_glow", energy=0)
    for o in [o for o in C.bpy.data.objects if o.name not in before]:
        o.name, o["keep"] = "Lamp_%s" % room, True
    P.light((x, y, z + L05_H - (hang + 0.35 if hang else 0.3)), color, energy, rng, name=room)
    if both:
        P.CFG["lights"]["light_" + room]["both_storeys"] = True


@loc("l05_parents_house", "L05 Nhà bố mẹ Alice và Beatrice", v2=True)
def parents_house():
    P.env(bg=(0.03, 0.03, 0.05), ambient=(0.40, 0.37, 0.37))
    P.CFG["storey"] = C.ctx.storey = STOREY
    H, U, t, G = L05_H, STOREY, 0.12, "glass_dark"

    def win(c, w=1.4):
        return (c, w, 0.9, 2.2, "window", G)

    def way(c, w=1.6):
        return (c, w, 0, 2.4, "gap")

    def door(c, ident, w=0.9, **more):
        return (c, w, 0, 2.1, "door", dict(ident=ident, **more))

    # ---- outer walls of both storeys
    for z0, mat, ops in (
            (0.0, "wall_stripes", {"s": [win(1.5), win(4.0), door(7.4, "front", 1.0, locked=True), win(11.7, 1.8)], "n": [win(2.7, 1.8), (8.6, 1.4, 1.1, 2.3, "window", G), door(11.5, "back", locked=True)],
                                   "e": [win(2.2), win(6.0), win(9.5)], "w": [win(2.4, 1.8), win(7.0)]}),
            (U, "wall_cream", {"s": [win(2.7, 1.8), win(8.2), win(11.7, 1.8)], "n": [win(4.1), win(11.0)], "e": [win(2.2, 1.8), win(6.5, 0.7), win(9.3)], "w": [win(2.7, 1.8), win(7.0), win(9.9, 0.7)]})):
        h = STOREY if z0 == 0 else H
        cuts = [v for side in "nsew" for v in P.wall_grid(-1e3, 1e3, h, ops[side])[1]]
        P.wall("x", 11 + t / 2, -t, 14 + t, h, mat, ops["n"], t, z0, heights=cuts)
        P.wall("x", -t / 2, -t, 14 + t, h, mat, ops["s"], t, z0, heights=cuts)
        P.wall("y", 14 + t / 2, 0, 11, h, mat, ops["e"], t, z0, heights=cuts)
        P.wall("y", -t / 2, 0, 11, h, mat, ops["w"], t, z0, heights=cuts)
    # ---- shaft of the stairs: one wall over both storeys, so that there is no seam to look through
    south = [(7.615, 1.11, 0, 2.6, "gap"), (8.79, 0.9, 0, 2.1, "door", dict(ident="store", locked=True)), (8.785, 1.11, U, U + 2.6, "gap")]
    P.wall("y", 7.0, 3.34, 7.66, U + H, "wall_cream", t=t)
    P.wall("y", 9.4, 3.34, 7.66, U + H, "wall_cream", t=t)
    P.wall("x", 3.4, 7.06, 9.34, U + H, "wall_cream", south, t)
    P.wall("x", 7.6, 7.06, 9.34, U + H, "wall_cream", t=t)
    # ---- ground floor
    W = "wall_stripes"
    P.wall("y", 5.5, 0, 11, H, W, [way(2.0), way(8.0)])
    P.wall("x", 5.5, 0, 5.44, H, W)
    P.wall("y", 7.0, 7.66, 11, H, W, [way(9.2, 1.4)])
    P.wall("y", 9.4, 0, 3.34, H, W, [way(1.7)])
    P.wall("x", 4.4, 9.46, 14, H, W)
    # ---- upper floor
    W = "wall_cream"
    P.wall("y", 5.5, 0, 11, H, W, [way(2.7), door(7.0, "parents")], z0=U)
    P.wall("x", 5.5, 0, 5.44, H, W, z0=U)
    P.wall("x", 8.7, 0, 2.66, H, W, [door(1.3, "bath_parents", 0.8)], z0=U)
    P.wall("y", 2.6, 8.76, 11, H, W, z0=U)
    P.wall("y", 7.0, 8.74, 11, H, W, z0=U)
    P.wall("x", 8.8, 7.06, 9.34, H, W, z0=U)
    P.wall("y", 9.4, 0, 3.34, H, W, [door(1.7, "beatrice")], z0=U)
    P.wall("y", 9.4, 7.66, 11, H, W, [door(8.2, "alice", hinge=1), door(10.0, "bath_alice", 0.8)], z0=U)
    P.wall("x", 7.6, 9.46, 14, H, W, z0=U)
    P.wall("x", 5.4, 9.46, 14, H, W, [door(11.6, "bath_beatrice", 0.8)], z0=U)
    # ---- floors and ceilings. The hole of the shaft is covered by its walls
    P.floor_patches([(-t, -t, 14 + t, 11 + t, "floor_wood", 2.0), (7.0, 7.6, 14, 11, "floor_tile", 1.5)])
    around = ((-t, -t, 7.0, 11 + t), (7.0, -t, 9.4, 3.4), (7.0, 7.6, 9.4, 11 + t), (9.4, -t, 14 + t, 11 + t))
    # two meshes: a mesh takes 8 lamps at most
    P.floor_patches([(*around[0], "floor_oak", 2.0), (0, 8.7, 2.6, 11, "floor_tile", 1.5)], U)
    P.floor_patches([(*r, "floor_oak", 2.0) for r in around[1:]] + [(7.0, 8.8, 9.4, 11, "floor_tile", 1.5), (9.4, 5.4, 14, 7.6, "floor_tile", 1.5)], U)
    for r in around:
        P.slab(*r, H, U - 0.06, "ceiling_white", 2.0, name="Ceiling")
        P.slab(*r, U + H, U + H + 0.1, "ceiling_white", 2.0, name="Ceiling")
    _stairs()
    for room, x, y, z, e, r in (("living", 2.75, 2.75, 0, 0.9, 6), ("family", 2.75, 8.2, 0, 0.9, 6), ("hall", 7.4, 1.6, 0, 0.9, 5), ("corridor", 6.25, 7.5, 0, 0.6, 4.5), ("kitchen", 10.1, 8.95, 0, 1.0, 6),
                                ("open", 2.75, 2.75, U, 0.8, 5.2), ("parents", 2.75, 7.1, U, 0.8, 5.0), ("landing", 6.25, 5.5, U, 0.6, 5), ("gallery", 8.2, 1.7, U, 0.7, 4.5), ("beatrice", 11.7, 2.7, U, 1.0, 6),
                                ("alice", 11.7, 9.3, U, 0.6, 5), ("bath_parents", 1.3, 9.9, U, 0.5, 3.4), ("bath_alice", 8.2, 9.9, U, 0.5, 3.4), ("bath_beatrice", 11.7, 6.5, U, 0.6, 4)):
        _lamp(room, x, y, z, e, r)
    _lamp("dining", *DINING, 0, 1.1, 5, hang=1.45)
    _lamp("nook", *NOOK, 0, 0.9, 4.5, hang=1.55)
    P.light((8.2, 6.8, U + 2.2), (1.0, 0.86, 0.62), 0.9, 5.0, name="stairs")
    P.CFG["lights"]["light_stairs"]["both_storeys"] = True
    _ground_floor()
    with P.upstairs(U):
        _upper_floor(U)
    P.spawn(7.4, 1.0, look=(7.4, 4.0))
    P.spawn(10.9, 1.75, look=(13.0, 2.3), name="beatrice_room", z=U)
    P.spawn(6.25, 2.7, look=(8.5, 2.5), name="upstairs", z=U)


NOOK = (11.8, 5.85)


def _ground_floor():
    # ---- living room. South half free: flashback 2 is played there, under the photographs of Beatrice
    P.sofa(0.62, 4.05, 90, 2.0, "fabric_green")
    P.table(1.95, 4.05, 90, 1.1, 0.55, 0.42, "wood_light")
    P.rug(1.85, 4.05, 1.9, 2.5, "fabric_red")
    P.media_unit(5.20, 4.15, -90, 1.9, 0.42, 0.48, "wood_dark")
    P.tv(5.24, 4.15, 1.08, -90, 1.1, 0.65, False, stand=0.275)
    P.paper(1.95, 3.9, 0.43, 25, 4, 31)
    P.cup(1.85, 4.4, 0.43)
    P.shelf(0.24, 0.85, 90, 1.2, 1.9, 0.35, "wood_dark", True, 5)
    P.plant(5.0, 0.50, 1.2)
    for px, pm, w, h in ((2.47, "bea_school", 0.38, 0.48), (3.00, "bea_parents", 0.48, 0.40)):
        P.poster(px, 0.0, 1.62, 180, w, h, pm)
    for px, pm, w, h in ((1.6, "bea_child", 0.36, 0.46), (2.25, "award", 0.42, 0.32), (2.9, "award", 0.42, 0.32), (3.5, "bea_birthday", 0.46, 0.38)):
        P.poster(px, 5.44, 1.62, 0, w, h, pm)
    # ---- family room
    P.fireplace(0.0, 8.58, 90, 1.4)
    P.poster(0.0, 8.58, 1.72, 90, 0.80, 0.60, "family")
    P.photo(0.20, 8.18, 1.215, 75)
    P.cup(0.22, 8.98, 1.215, "plastic_blue")
    P.sofa(2.70, 6.06, 180, 2.1, "fabric_beige")
    P.armchair(4.35, 9.55, -40, "fabric_beige")
    P.table(2.70, 7.55, 0, 1.0, 0.55, 0.42, "wood_dark")
    P.rug(2.70, 7.75, 2.6, 1.8, "fabric_green")
    P.shelf(0.95, 10.80, 0, 1.2, 1.9, 0.35, "wood_dark", True, 8)
    P.floor_lamp(5.10, 10.55)
    P.curtain(2.7, 10.86, 0, 2.1, 0.15, 2.45, "fabric_green")
    for px, pm in ((2.1, "award"), (2.75, "bea_parents"), (3.4, "award")):
        P.poster(px, 5.56, 1.75, 180, 0.42, 0.34, pm)
    # ---- hall and corridor
    P.shoe_rack(8.65, 0.20, 180, 0.9, 0.34, 0.50, "wood_dark")
    for sx, sa in ((8.40, 176), (8.55, 184), (8.85, 180)):
        P.shoes(sx, 0.22, sa, "leather_brown" if sx > 8.6 else "leather_black", 0.3225)
    P.shoes(6.75, 0.35, 165, "leather_black")
    P.coat_hooks(6.25, 0.0, 1.62, 180, "wood_dark", "fabric_grey")
    P.rug(7.4, 0.62, 1.0, 0.6, "fabric_charcoal")
    P.poster(8.05, 3.34, 2.95, 0, 0.5, 0.4, "poster_a")
    P.poster(6.94, 5.2, 1.62, -90, 0.40, 0.50, "bea_child")
    P.poster(6.94, 6.3, 1.62, -90, 0.40, 0.50, "bea_school")
    P.plant(6.60, 10.55, 1.2, "wood_red", spread=0.30)
    # ---- dining room
    P.table(*DINING, 0, 2.0, 1.0, 0.75, "wood_light", "wood_dark")
    for dx, dy, side in DINNER_SEATS:
        P.chair(DINING[0] + dx, DINING[1] + dy, side - 90, "wood_dark", "fabric_beige")
    P.counter(10.05, 4.11, 0, 1.0, 0.42, 0.85, "wood_dark", "wood_dark")
    P.photo(9.80, 4.10, 0.855, 10)
    P.bottle(10.30, 4.12, 0.855)
    P.poster(12.3, 4.34, 1.65, 0, 0.9, 0.65, "poster_c")
    # ---- kitchen and breakfast nook
    P.fridge(7.42, 10.66, 0, "plastic_white", 1.85)
    P.counter(8.82, 10.69, 0, 2.12, 0.62, 0.9, "wood_light", "metal", basins=(-0.22,))
    P.tap(8.60, 10.90, 0.9)
    P.soap(8.90, 10.88, 0.9)
    P.stove(10.29, 10.69, 0)
    P.hood(10.29, 10.75, 1.65, 0, 0.80, 0.50, "metal")
    P.wall_cabinet(9.64, 10.83, 1.55, 0, 0.4, 0.7, 0.33, "wood_light")
    P.trash_bin(12.35, 10.78)
    P.counter(10.10, 8.95, 0, 2.2, 0.70, 0.9, "wood_light", "wood_light")
    for cx, cy, m in ((9.30, 10.66, "plastic_white"), (9.44, 10.72, "plastic_blue"), (9.35, 8.95, "plastic_white")):
        P.cup(cx, cy, 0.905, m)
    P.paper(10.6, 9.0, 0.905, 10, 2, 32)
    P.table(*NOOK, 0, 1.0, 1.0, 0.75, "wood_light", "wood_dark", rnd=True)
    for a in NOOK_SEATS:
        P.chair(NOOK[0] + 0.80 * math.cos(math.radians(a)), NOOK[1] + 0.80 * math.sin(math.radians(a)), a - 90, "wood_dark", "fabric_red")
    P.poster(10.5, 4.46, 1.62, 180, 0.42, 0.32, "award")
    P.poster(13.1, 4.46, 1.62, 180, 0.40, 0.50, "bea_school")
    P.interact("fridge", (7.42, 10.25, 1.2), "[E] Mở tủ lạnh")
    P.interact("cup", (9.25, 10.45, 1.0), "[E] Lấy cốc nước")
    P.interact("photos", (0.35, 8.58, 1.6), "[E] Xem ảnh gia đình")
    P.interact("sofa", (0.75, 4.05, 0.6), "[E] Ngồi xuống sofa")
    P.interact("tv", (5.0, 4.15, 0.9), "[E] Tivi")


# flashback 1: father with his back to the kitchen, mother next to Alice. Same numbers in scripts/ch1_b/flashback_1.gd
NOOK_SEATS = (195, 20, -60)


def _upper_floor(U):
    # ---- open space: the old sofa and more photographs
    P.sofa(0.62, 2.7, 90, 1.9, "fabric_grey")
    P.table(1.80, 2.7, 90, 0.9, 0.5, 0.40, "wood_light")
    P.shelf(4.55, 5.26, 0, 1.2, 1.9, 0.35, "wood_light", True, 12)
    P.carton(4.95, 0.45, 8)
    P.carton(4.45, 0.36, -12, 0.40, 0.34, 0.30)
    P.plant(0.50, 5.00, 1.1, "wood_red", spread=0.34)
    for px, pm, w, h in ((1.3, "bea_child", 0.36, 0.46), (1.95, "bea_birthday", 0.46, 0.38), (2.65, "bea_school", 0.38, 0.48), (3.35, "bea_parents", 0.48, 0.40)):
        P.poster(px, 5.44, 1.62, 0, w, h, pm)
    # ---- parents
    P.bed(1.24, 7.0, 90, 1.6, 2.0, "fabric_beige", "fabric_green", "wood_dark", made=True)
    for ny in (5.90, 8.12):
        P.nightstand(0.30, ny, 90, 0.42, 0.40, 0.5, "wood_dark")
    P.table_lamp(0.28, 5.90, 0.5)
    P.photo(0.36, 8.12, 0.5, 80)
    P.rug(2.75, 7.0, 1.0, 1.8, "fabric_green")
    P.wardrobe(2.99, 10.0, 90, 1.7, 2.3, "wood_dark")
    P.chair(4.95, 10.35, -30, "wood_dark", "fabric_beige")
    P.clothes(4.25, 6.0, "fabric_grey", 0.28)
    P.poster(3.6, 5.56, 1.65, 180, 0.48, 0.40, "bea_parents")
    P.toilet(0.50, 10.60, 0)
    P.paper_roll(0.0, 10.45, 0.72, 90)
    P.sink(1.95, 10.76, 0)
    P.towel_rail(2.54, 9.7, 1.30, -90, "fabric_beige")
    P.rug(1.3, 9.9, 0.75, 0.45, "fabric_beige")
    # ---- Beatrice: big, bright, full
    P.bed(12.64, 2.2, -90, 1.6, 2.0, "fabric_beige", "fabric_purple", "wood_oak", made=False)
    for ny in (1.08, 3.32):
        P.nightstand(13.72, ny, -90, 0.42, 0.40, 0.5, "wood_oak")
    P.table_lamp(13.74, 1.08, 0.5)
    P.photo(13.66, 3.32, 0.5, -70)
    P.pillow(11.85, 2.55, 0.70, -60, "fabric_red", lean=0.2)
    P.round_rug(11.2, 2.9, 1.05, 1.05, "fabric_purple")
    P.table(13.70, 4.45, -90, 1.15, 0.45, 0.75, "wood_oak", "wood_oak")
    P.oval_mirror(14.0, 4.45, 1.38, -90, 0.62, 0.90, "wood_oak")
    P.stool(13.12, 4.45, "plastic_white", 0.45, 0.18)
    P.jewel_box(13.72, 4.10, 0.755, -80)
    for py, hh, m in ((4.72, 0.12, "plastic_red"), (4.82, 0.16, "plastic_teal"), (4.62, 0.10, "plastic_white")):
        P.perfume(13.78, py, 0.755, hh, m)
    P.wardrobe(10.25, 5.00, 0, 1.5, 2.4, "wood_oak")
    P.desk(10.72, 0.40, 180, 1.3, 0.62, "plastic_white", pc=False)
    P.chair(10.72, 1.00, 0, "wood_oak", "fabric_purple")
    P.paper(10.95, 0.45, 0.755, 170, 4, 40)
    P.shelf(13.35, 0.24, 180, 1.0, 1.9, 0.34, "wood_oak", True, 21)
    P.plant(9.80, 0.42, 1.1, "plastic_white", spread=0.30)
    P.curtain(13.86, 2.2, -90, 2.1, 0.55, 2.45, "fabric_purple")
    P.poster(9.46, 3.3, 1.62, 90, 0.48, 0.40, "bea_birthday")
    P.poster(9.46, 2.65, 1.75, 90, 0.36, 0.46, "bea_child")
    for px in (12.35, 12.95):
        P.poster(px, 5.34, 1.70, 0, 0.42, 0.32, "award")
    P.bathtub(13.13, 7.14, 0, 1.7, 0.75)
    P.sink(10.55, 7.30, 0)
    P.toilet(9.95, 7.14, 0)
    P.towel_rail(9.46, 6.2, 1.30, 90, "fabric_purple")
    P.rug(11.6, 6.4, 0.9, 0.5, "fabric_purple")
    # ---- Alice: small, what the others had no use for, boxes she never unpacked
    P.bed(12.80, 10.36, -90, 0.9, 1.9, "fabric_grey", "fabric_grey", "wood_light", made=True)
    P.table(13.0, 7.97, 0, 1.2, 0.55, 0.75, "wood_light", "wood_light")
    P.chair(13.0, 8.62, 0, "wood_light", "fabric_grey")
    P.paper(12.8, 7.95, 0.755, 15, 3, 50)
    P.cup(13.4, 7.90, 0.755)
    P.carton(11.55, 7.98, 5)
    P.carton(11.02, 7.96, -8, 0.42, 0.36, 0.32)
    P.carton(11.28, 7.97, 14, 0.40, 0.32, 0.28, z=0.343, open_=True)
    P.carton(9.78, 9.05, 88, 0.44, 0.36, 0.34, open_=True)
    P.coat_hooks(14.0, 8.35, 1.60, -90, "wood_light", None)
    P.clothes(11.55, 10.55, "fabric_grey", 0.28)
    P.toilet(7.50, 10.60, 0)
    P.sink(8.45, 10.76, 0)
    P.trash_bin(7.98, 10.80)


def _bench(x, y, yaw=0.0, on=(True, True, True, True)):
    """Benching desk with 2 screens, keyboards and chairs per side."""
    P.office_bench(x, y, yaw)
    f = P.F((x, y, 0), yaw, "bench")
    for i, sx in enumerate((-0.8, 0.8)):
        for j, sy in enumerate((-1, 1)):
            k = i * 2 + j
            P.monitor(f, sx, sy * 0.24, 0.76, 0.55, 0.33, on[k], "mon%d" % k, face=-sy)
            P.keyboard(f, sx, sy * 0.55, 0.76, "kb%d" % k, face=-sy)
            cx, cy, _ = f.w((sx, sy * 1.15, 0))
            P.office_chair(cx, cy, yaw + (180 if sy < 0 else 0), "fabric_charcoal")


@loc("l01_office", "L01 Văn phòng", v2=True)
def office():
    P.env(bg=(0.05, 0.06, 0.09), ambient=(0.46, 0.47, 0.50))
    H = 4.0
    ops = {"s": [(x, 3.0, 0.15, 3.4, "window", "sky_glow") for x in (2.5, 6.5, 10.5, 14.5, 18.5)],
           "n": [(3.0, 1.2, 0, 2.1, "door", {"ident": "front", "locked": True}), (11.75, 9.44, 0, H, "gap")]}
    P.room(0, 0, 22, 13, H, "wall_white", "floor_polished", "ceiling_white", ops=ops, floor_tile=3.0,
           inlays=[(2.5, 1.55, 15.5, 7.85, "fabric_grey", 1.0), (16.5, 7.0, 22.1, 13.0, "floor_tile", 1.5), (2.2, 12.0, 3.8, 12.85, "door_mat", 0.8)])
    # entrance
    P.shoe_rack(5.1, 12.81, 0, 1.8, 0.34, 0.50)
    for sx, sz, mat in ((4.45, 0.134, "leather_black"), (4.95, 0.134, "leather_brown"), (5.70, 0.134, "leather_black"), (4.70, 0.324, "cloth_red"), (5.45, 0.324, "leather_brown")):
        for d in (-0.06, 0.06):
            P.shoes(sx + d, 12.80, 0, mat, sz)
    P.picture(4.55, 13.0, 1.65, 0, 0.80, 0.60, "art_0")
    P.picture(5.65, 13.0, 1.65, 0, 0.80, 0.60, "art_1")
    P.picture(0.0, 10.9, 1.65, 90, 0.90, 0.90, "art_2")
    P.plant(0.62, 12.38, 1.6, "plastic_white", spread=0.50)
    P.plant(6.46, 12.50, 1.4, "plastic_white", spread=0.38)
    # open-plan benches
    k = 0
    for by in (2.3, 6.5):
        for bx in (4.5, 9.0, 13.5):
            _bench(bx, by, 0, on=(True, k != 0, k % 4 != 1, True))      # bench 0: Beatrice sits at the window, the screen across from her is off
            k += 1
    # glass meeting room (north middle). The walls stop inside the walls they meet, never on their far face.
    P.wall("x", 9.0, 6.94, 16.47, H, "glass_wall", [(8.4, 1.0, 0, 2.1, "door", {"ident": "meeting", "mat": "metal_dark", "trim": "metal_dark", "glass": "glass_light"})])
    P.wall("y", 7.0, 9.06, 13.03, H, "glass_wall", heights=(2.13,))
    P.wall("x", 13.06, 7.03, 16.47, H, "wall_accent_blue")      # fills the gap in the north wall: a panel on top of a wall flickers
    P.table(11.75, 11.2, 0, 4.4, 1.0, 0.75, "wood_oak", "metal_dark")
    for cx in (9.95, 10.85, 11.75, 12.65, 13.55):
        P.office_chair(cx, 10.42, 180, "fabric_blue")
        P.office_chair(cx, 11.98, 0, "fabric_blue")
    P.tv(11.75, 12.985, 1.6, 0, 2.0, 1.1, True, "v2_standby")
    # restroom (NE): 3 basins + mirror, 4 cubicles
    P.wall("x", 7.0, 16.44, 22.03, H, "wall_tile", heights=(2.13,))
    P.wall("y", 16.5, 7.06, 13.03, H, "wall_tile", [(7.9, 1.0, 0, 2.1, "door", {"ident": "restroom", "angle": -90})])
    P.counter(21.68, 9.35, -90, 3.4, 0.55, 0.9, "plastic_white", "metal", basins=(-1.1, 0.0, 1.1))
    P.mirror(21.97, 9.35, 1.6, -90, 3.3, 1.1)
    for by in (8.25, 9.35, 10.45):
        P.tap(21.88, by, 0.9, -90)
        P.soap(21.86, by + 0.28, 0.9, -90)
    P.stalls(16.56, 22.0, 11.35, 13.0, 4, 1.1)
    for i in range(4):
        P.toilet(16.56 + 1.1 * (i + 0.5), 12.59, 0)
    P.hand_dryer(18.4, 7.06, 1.3, 180)
    P.barrel(21.6, 7.36, 0.5, 0.2, "metal")
    # break area (SE): counter along the east wall between fridge and vending machine, two sofas face to face
    P.counter(21.67, 3.1, -90, 3.0, 0.62, 0.92, "wood_oak", "white")
    P.coffee_machine(21.72, 2.05, 0.92, -90)
    for cy, mat in ((2.50, "plastic_white"), (2.62, "plastic_blue"), (4.15, "plastic_white")):
        P.cup(21.70, cy, 0.92, mat)
    for sy in (2.75, 3.75):
        P.stool(20.98, sy, "plastic_teal", 0.68, 0.18)
    P.fridge(21.655, 0.85, -90, "metal", 1.9)
    P.vending(21.58, 5.25, -90)
    P.sofa(18.0, 0.95, 180, 2.0, "fabric_charcoal")
    P.sofa(18.0, 4.15, 0, 2.0, "fabric_charcoal")
    P.table(18.0, 2.55, 0, 0.9, 0.6, 0.4, "wood_oak", "metal_dark")
    for lx, ly in ((3.6, 11.0), (4.5, 5.0), (9.0, 5.0), (13.5, 5.0), (9.5, 11.0), (14.0, 11.0), (19.0, 3.0), (19.2, 9.6)):
        P.ceil_light(lx, ly, H, 2.6, 0.22, "fluor", energy=0.9, rng=8.5)
    P.poster(0.04, 5.0, 1.7, 90, 1.4, 1.0, "poster_b")
    # Beatrice's seat is the window side of the front row: she faces Kaine. Too far to press from the aisle.
    P.interact("computer", (3.7, 1.65, 0.95), "[E] Làm việc trên máy tính")
    P.interact("desk_beatrice", (3.1, 1.65, 0.9), "[E] Bàn của Beatrice")
    P.interact("desk_kaine", (9.8, 7.7, 0.9), "[E] Bàn của Kaine")
    P.interact("lunch", (21.4, 3.2, 1.0), "[E] Ăn trưa")
    P.interact("sink", (21.3, 9.35, 1.0), "[E] Rửa tay")
    P.interact("mirror", (21.4, 8.25, 1.5), "[E] Soi gương")
    # lived-in details
    k = 0
    for by in (2.3, 6.5):
        for bx in (4.5, 9.0, 13.5):
            k += 1
            if k % 2:
                P.cup(bx - 1.2, by + 0.15, 0.76)
            if k % 3 != 0:
                P.cup(bx + 1.25, by - 0.25, 0.76, "plastic_blue")
            # outer ends of the desk: keyboards reach 1.01 m from the middle, the mouse lies on their inner side
            P.paper(bx + 1.28, by + 0.52, 0.76, 4 * k - 12, 2, k)
            P.paper(bx - 1.28, by - 0.52, 0.76, 10 - 4 * k, 3, 20 + k)
            P.cable(bx - 0.9, by, bx - 0.9, 0.3 if by < 4 else 8.5)
    for bx, by in ((2.7, 2.3), (15.4, 2.3), (2.7, 6.5), (15.36, 6.46)):      # the last one leaves 1.0 m to the restroom corner
        P.trash_bin(bx, by)
    P.copier(21.5, 6.4, -90)
    P.litter(1.0, 1.0, 21.0, 12.0, 8, 4)
    P.spawn(3.0, 12.0, look=(6.0, 5.0))


# ------------------------------------------------------------------ L26: nightmare of day 2
CHASE_TURNS = "RRLRRLRRL"                                # written in docs/script/CH1-DAY2-3.md
CHASE_LEGS = (20, 15, 15, 15, 13, 14, 15, 14, 13, 14)    # metres between the turns. Found by search: no two corridors touch
CHASE_HALF, CHASE_H, CHASE_BACK, CHASE_BLIND = 1.2, 2.5, 8.0, 5.0    # half width, height, corridor behind the start, length of a wrong way


def chase_route():
    """Corner points of the way, and for each corner (x, y, direction of arrival, direction to turn to)."""
    x, y, d = 0.0, 0.0, (0, 1)
    points, corners = [(x, y)], []
    for i, leg in enumerate(CHASE_LEGS):
        x, y = x + d[0] * leg, y + d[1] * leg
        points.append((x, y))
        if i < len(CHASE_TURNS):
            new = (d[1], -d[0]) if CHASE_TURNS[i] == "R" else (-d[1], d[0])
            corners.append((x, y, d, new))
            d = new
    return points, corners


def tunnel(rects, h, wallm, floorm, ceilm):
    """Floor, ceiling and the walls around the union of overlapping rectangles (x0, y0, x1, y1). Everything is cut on one grid, so
    vertex snapping opens no cracks. One set of meshes per rectangle: a mesh is lit by eight lamps at most."""
    xs, ys = (sorted({round(r[k], 3) for r in rects for k in ks}) for ks in ((0, 2), (1, 3)))

    def owner(i, j):
        if not (0 <= i < len(xs) - 1 and 0 <= j < len(ys) - 1):
            return None
        mx, my = (xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2
        return next((k for k, r in enumerate(rects) if r[0] < mx < r[2] and r[1] < my < r[3]), None)

    parts = [{n: bmesh.new() for n in ("Floor", "Ceiling", "Wall", "Skirting")} for _ in rects]

    def quad(bm, *corners):
        bm.faces.new([bm.verts.new(c) for c in corners])

    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            k = owner(i, j)
            if k is None:
                continue
            x0, x1, y0, y1 = xs[i], xs[i + 1], ys[j], ys[j + 1]
            quad(parts[k]["Floor"], (x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0))
            quad(parts[k]["Ceiling"], (x0, y1, h), (x1, y1, h), (x1, y0, h), (x0, y0, h))
            # a to b: the inside is on the left hand
            for ni, nj, a, b in ((i, j - 1, (x0, y0), (x1, y0)), (i + 1, j, (x1, y0), (x1, y1)), (i, j + 1, (x1, y1), (x0, y1)), (i - 1, j, (x0, y1), (x0, y0))):
                if owner(ni, nj) is not None:
                    continue
                n = (Vector((a[1] - b[1], b[0] - a[0]))).normalized() * 0.015
                for name, lo, hi, o in (("Wall", 0.0, h, Vector((0, 0))), ("Skirting", 0.0, 0.12, n)):
                    p, q = Vector(a) + o, Vector(b) + o
                    quad(parts[k][name], (q.x, q.y, lo), (p.x, p.y, lo), (p.x, p.y, hi), (q.x, q.y, hi))
    for k, (meshes, r) in enumerate(zip(parts, rects)):
        for name, bm in meshes.items():
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)
            obj = C.add_bmesh(P.uid(name), bm, (0, 0, 0), P.M({"Floor": floorm, "Ceiling": ceilm, "Wall": wallm, "Skirting": "wood_dark"}[name]), tile=2.0, smooth=0, collide=name == "Wall")
            C.shade(obj, 0.0, name == "Wall")
            obj["keep"] = True
        C.add_collider(P.uid("Ground"), (r[2] - r[0], r[3] - r[1], 0.1), ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2, -0.05))


def painted_arrow(x, y, z, way, seed):
    """An arrow somebody painted with a wide brush, paint running down. (x, y) on the wall, way: where it points."""
    rnd = random.Random(seed)
    f = P.F((x, y, z), math.degrees(math.atan2(way[1], way[0])) - 90, "Arrow")

    def stroke(name, a, b, wide, depth):
        a, b = Vector(a), Vector(b)
        side = Vector((a.y - b.y, b.x - a.x)).normalized() * wide / 2
        up = [a.lerp(b, t) + side * rnd.uniform(0.75, 1.1) for t in (0, 0.25, 0.5, 0.75, 1)]
        down = [a.lerp(b, t) - side * rnd.uniform(0.75, 1.1) for t in (1, 0.75, 0.5, 0.25, 0)]
        f.add(name, S.prism([tuple(p) for p in up + down], depth), (0, 0, 0), "paint_red", smooth=0, ao=False)

    stroke("shaft", (-0.72, rnd.uniform(-0.03, 0.03)), (0.62, 0.0), 0.15, 0.010)
    stroke("up", (0.70, -0.03), (0.30, 0.34), 0.14, 0.014)
    stroke("low", (0.70, 0.03), (0.30, -0.34), 0.14, 0.018)
    for i in range(5):
        at = rnd.uniform(-0.65, 0.5)
        stroke("run%d" % i, (at, -0.02), (at + rnd.uniform(-0.01, 0.01), -rnd.uniform(0.18, 0.5)), 0.022, 0.008)


def _rope():
    r = np.random.default_rng(261)
    xx, yy = C.grid()
    twist = 0.72 + 0.28 * np.sin((xx + yy) / 128 * 2 * math.pi * 12)
    return C.col((0.56, 0.45, 0.30)) * (twist + r.normal(0, 0.05, (C.SIZE, C.SIZE)))[:, :, None]


@loc("l26_nightmare_corridor", "L26 Hành lang ác mộng", v2=True)
def nightmare_corridor():
    """Beatrice runs from the black figure (scripts/ch1_b/nightmare.gd). Every corner is a T: one way is right, the other is a dead end."""
    P.env(bg=(0.0, 0.0, 0.0), ambient=(0.20, 0.18, 0.21), fog=((0.0, 0.0, 0.0), 0.045))
    P.LIB["paint_red"] = lambda: C.tex_paint((0.50, 0.03, 0.03), 260, 0.16)
    P.EMIT["paint_red"] = 1.0
    w = CHASE_HALF
    points, corners = chase_route()

    def box(a, b):
        return (min(a[0], b[0]) - w, min(a[1], b[1]) - w, max(a[0], b[0]) + w, max(a[1], b[1]) + w)

    rects = [box((0, w - CHASE_BACK), points[1])] + [box(a, b) for a, b in zip(points[1:], points[2:])]
    rects += [box((x, y), (x - new[0] * CHASE_BLIND, y - new[1] * CHASE_BLIND)) for x, y, _, new in corners]
    ex, ey = points[-1]
    rects.append((ex - 6.0, ey - 3.0, ex, ey + 3.0))
    tunnel(rects, CHASE_H, "wall_stripes", "floor_wood", "wall_dark")

    for i, (x, y, d, new) in enumerate(corners):
        painted_arrow(x + d[0] * (w - 0.004), y + d[1] * (w - 0.004), 2.05, new, 30 + i)
    lamp = 0
    P.dome_light(0.0, -CHASE_BACK + w + 0.9, CHASE_H)         # behind the black figure: only its outline can be seen
    P.light((0.0, -CHASE_BACK + w + 0.9, CHASE_H - 0.35), (1.0, 0.72, 0.45), 1.1, 5.0, name="back")
    for (ax, ay), (bx, by) in zip(points, points[1:]):        # the corner itself is always lit: the arrow must be readable
        long = math.hypot(bx - ax, by - ay)
        for t in ((0.5, 1.0) if long < 18 else (0.12, 0.55, 1.0)):
            x, y = ax + (bx - ax) * t, ay + (by - ay) * t
            if (x, y) == points[-1]:
                x -= 3.0
            lamp += 1
            P.dome_light(x, y, CHASE_H)
            P.light((x, y, CHASE_H - 0.35), (1.0, 0.78, 0.52), 1.0 if t == 1.0 else 0.75, 7.0, name="hall%d" % lamp)
        rnd = random.Random(int(ax * 7 + ay * 3))             # family pictures with nothing in them
        nx, ny = -(by - ay) / long, (bx - ax) / long
        for t in (0.28, 0.42, 0.70):
            s = rnd.choice((-1, 1))
            x, y = ax + (bx - ax) * t + nx * s * w, ay + (by - ay) * t + ny * s * w
            P.poster(x, y, rnd.uniform(1.45, 1.70), math.degrees(math.atan2(-ny * s, -nx * s)) + 90, 0.34, 0.44, "glass_dark")
    P.chair(ex - 3.4, ey, 90)
    P.dome_light(ex + 1.6, ey, CHASE_H)                        # behind the second figure, which stands in the doorway
    P.light((ex + 1.6, ey, CHASE_H - 0.35), (1.0, 0.78, 0.52), 1.0, 5.0, name="door")
    P.LIB["rope"] = lambda: _rope()
    f = P.F((ex - 3.4, ey, 0), 90, "Rope")
    loop = [(0.13 * math.sin(a) * (1 - 0.25 * math.cos(a)), 0, 1.70 - 0.20 * math.cos(a)) for a in (math.radians(30 * k - 180) for k in range(13))]
    f.add("line", _tube([(0, 0, CHASE_H), (0.004, 0, 2.2), (0, 0, 1.89)], 0.013, 6), (0, 0, 0), "rope", smooth=60, ao=False)
    f.add("loop", _tube(loop, 0.013, 6), (0, 0, 0), "rope", smooth=60, ao=False)
    f.add("knot", S.lathe([(0.012, 0.0), (0.026, 0.02), (0.027, 0.10), (0.014, 0.12)], 7), (0, 0, 1.88), "rope", ao=False)

    # a dark room somewhere else, with the window to the past. The picture in the window is put in by nightmare.gd
    wx, wy, wz, ww, wh = 40.0, 38.0, 1.50, 2.0, 1.125
    tunnel([(wx - 3, wy - 7, wx + 3, wy)], 3.0, "wall_dark", "floor_wood", "wall_dark")
    f = P.F((wx, wy, wz), 0, "PastWindow")
    for sx in (-1, 1):
        f.box("side%d" % sx, (0.10, 0.09, wh + 0.20), (sx * (ww / 2 + 0.05), -0.045, 0), "wood_dark", ao=False)
    f.box("head", (ww + 0.28, 0.10, 0.10), (0, -0.05, wh / 2 + 0.05), "wood_dark", ao=False)
    f.box("sill", (ww + 0.36, 0.17, 0.06), (0, -0.085, -wh / 2 - 0.03), "wood_dark", ao=False)
    for sx in (-1, 1):                                         # three panes, her face is in the middle one
        f.box("bar%d" % sx, (0.035, 0.03, wh), (sx * ww / 6, -0.03, 0), "wood_dark", ao=False)
    P.light((wx, wy - 0.7, wz), (1.0, 0.80, 0.58), 1.2, 5.0, name="past")
    P.CFG["window"] = [wx, wy, wz, ww, wh]
    P.CFG["route"] = [list(p) for p in points]
    P.spawn(0.0, 0.0, look=(0, 10))
