"""Chapter 2 locations: L03 Kaine's flat, L06 restaurant, L10/L11 streets, L12 alley, L18 restaurant front."""
import math

import clippings as K
import common as C
import props as P
import shapes as S
from props import loc


@loc("l03_kaine_apartment", "L03 Căn hộ Kaine")
def kaine_apartment():
    """12 x 8 m, docs/ref/mat-bang/L03_can-ho-Kaine.png. South-west: bedroom. North-west: kitchen. North-east: entry.
    South-east: living room and balcony."""
    P.env(bg=(0.03, 0.04, 0.08), ambient=(0.34, 0.35, 0.40))
    H = 3.4
    ops = {"s": [(1.55, 1.8, 0.75, 2.5, "window", "glass_dark"), (8.5, 2.6, 0, 2.5, "gap")],
           "n": [(10.6, 0.95, 0, 2.1, "door", {"ident": "front", "locked": True}), (2.75, 1.3, 1.15, 2.5, "window", "glass_dark")]}
    P.room(0, 0, 12, 8, H, "wall_white", "floor_oak", "ceiling_white", ops=ops,
           inlays=[(1.0, 0.7, 3.4, 3.1, "fabric_grey", 1.0), (6.9, 0.9, 10.6, 3.6, "fabric_grey", 1.0),      # rugs
                   (1.9, 6.4, 3.5, 7.1, "fabric_charcoal", 1.0), (10.1, 7.2, 11.1, 7.85, "fabric_charcoal", 1.0),     # kitchen mat, door mat
                   (5, -1.8, 12, -0.12, "floor_oak", 3.0)])      # balcony
    P.wall("y", 5.0, 0, 4.86, H, "wall_white", [(3.6, 0.95, 0, 2.1, "door", {"ident": "bedroom", "hinge": 1, "angle": -90})])
    P.wall("x", 4.8, 0, 4.94, H, "wall_white", heights=[2.13])
    C.add_box(P.uid("AccentBed"), (0.05, 4.74, H), (0.025, 2.37, H / 2), P.M("wall_accent_blue"))
    C.add_box(P.uid("AccentTV"), (0.05, 3.6, H), (11.975, 2.3, H / 2), P.M("wall_charcoal"))
    # ---- bedroom
    P.bed(1.22, 1.58, 90, 1.5, 2.0, "fabric_grey", "fabric_charcoal", "wood_oak", made=False)
    for ny in (0.50, 2.66):
        P.nightstand(0.30, ny, 90, 0.42, 0.42, 0.5, "wood_oak")
    P.table_lamp(0.22, 2.70, 0.5)       # one lit lamp: the floor and ceiling meshes take 8 lights at most
    P.light((0.50, 2.80, 1.0), (1.0, 0.8, 0.55), 0.8, 3.2)
    P.cup(0.30, 0.55, 0.5)
    P.framed(P.F((0.40, 2.52, 0.60), 120, "photo"), "p", 0.17, 0.22, 0.018, -0.012, -0.006, 0.010, "wood_dark", "poster_b", rot=(-0.12, 0, 0))
    K.pinboard(0.05, 3.80, 1.62, 90)
    P.desk(2.2, 4.38, 0, 1.6, 0.7, "wood_oak", pc=True)
    P.office_chair(2.15, 3.80, 195, "fabric_charcoal")
    P.wall_shelf(2.2, 4.74, 1.60, 0, 1.2, 0.22, "wood_oak", 11)
    P.wardrobe(3.8, 0.33, 180, 1.6, 2.4, "wood_oak")
    P.plant(4.55, 2.45, 1.2, "plastic_white", spread=0.32)
    P.ceil_light(2.5, 2.4, H, 1.4, 0.2, "fluor", color=(1.0, 0.92, 0.8), energy=0.8, rng=6.0)
    # ---- kitchen (north wall)
    P.fridge(0.56, 7.62, 0, "metal", 1.9)
    P.counter(2.25, 7.66, 0, 2.6, 0.62, 0.92, "wall_charcoal", "chrome", basins=(0.5,))
    f = P.F((2.75, 7.66, 0.92), 0, "basin")
    f.add("tap", S.tube([(0, 0.2, -0.01), (0, 0.2, 0.18), (0, 0.17, 0.21), (0, 0.10, 0.20), (0, 0.08, 0.17)], 0.014, 5), (0, 0, 0), "metal")
    P.stove(3.99, 7.66, 0)
    P.counter(5.02, 7.66, 0, 1.2, 0.62, 0.92, "wall_charcoal", "chrome")
    P.wall_cabinet(1.44, 7.81, 1.55, 0, 1.0, 0.7, 0.35, "wall_white")
    P.wall_cabinet(5.02, 7.81, 1.55, 0, 1.2, 0.7, 0.35, "wall_white")
    P.hood(3.99, 7.72, 1.65, 0, 0.80, 0.50, "metal")
    P.coffee_machine(5.2, 7.70, 0.92, 0)
    P.cup(4.75, 7.55, 0.92)
    P.cup(1.35, 7.60, 0.92, "plastic_red")
    P.shelf(1.3, 5.04, 180, 1.2, 1.9, 0.32, "wood_oak", True, 4)
    P.poster(2.9, 4.86, 1.6, 180, 0.9, 0.6, "poster_c")
    P.trash_bin(5.95, 7.72)
    P.ceil_light(3.0, 6.3, H, 1.4, 0.2, "fluor", color=(1.0, 0.92, 0.8), energy=0.8, rng=6.0)
    # ---- entry
    P.shoe_rack(11.80, 6.7, -90, 1.0, 0.34, 0.5, "wood_oak")
    for sx, sy, sa, sz in ((11.78, 6.38, -90, 0.3225), (11.78, 6.52, -90, 0.3225), (11.78, 6.85, -90, 0.1325), (11.78, 6.99, -90, 0.1325), (11.55, 7.60, 160, 0), (11.38, 7.55, 185, 0)):
        P.shoes(sx, sy, sa, "fabric_charcoal" if sz else "leather_black", sz)
    P.mirror(9.2, 8.0, 1.35, 0, 0.5, 1.3)
    P.plant(7.0, 7.55, 1.3, "plastic_white", spread=0.36)
    P.ceil_light(9.6, 6.3, H, 1.4, 0.2, "fluor", color=(1.0, 0.92, 0.8), energy=0.7, rng=6.0)
    # ---- living room: sofa for two drinkers, low table, TV
    P.sofa(7.65, 2.2, 90, 2.0, "fabric_charcoal")
    P.table(9.0, 2.2, 90, 1.0, 0.6, 0.4, "wood_oak", "metal_dark")
    C.add_marker("seat_kaine", (7.55, 1.75, 0.49))
    C.add_marker("seat_kai", (7.55, 2.65, 0.49))
    P.bottle(9.02, 2.24, 0.40)
    P.tumbler(8.82, 1.86, 0.40)
    P.tumbler(8.84, 2.52, 0.40)
    P.can(8.98, 1.96, 0.40, "plastic_green")
    P.can(9.15, 2.42, 0.40, "plastic_green")
    P.can(9.16, 2.05, 0.40, "plastic_green", lying=True, yaw=35)
    P.can(8.95, 2.60, 0.40, "plastic_green")
    P.media_unit(11.72, 2.3, -90, 2.4, 0.42, 0.48, "wood_oak")
    P.tv(11.94, 2.3, 1.35, -90, 1.5, 0.85, True)
    P.light((11.4, 2.3, 1.3), (0.5, 0.7, 1.0), 0.5, 4.0)
    P.floor_lamp(6.75, 0.75)
    P.light((6.75, 0.75, 1.6), (1.0, 0.82, 0.58), 0.7, 4.5)
    P.wall_shelf(12.0, 5.0, 1.55, -90, 1.6, 0.24, "wood_oak", 7)
    P.poster(5.06, 1.7, 1.65, 90, 1.0, 0.75, "poster_a")
    P.plant(5.55, 0.5, 1.3, "wood_red", spread=0.36)
    P.ceil_light(8.7, 2.4, H, 1.4, 0.2, "fluor", color=(1.0, 0.92, 0.8), energy=0.8, rng=7.0)
    # ---- balcony (south of the living room): rail from wall to wall
    rail = ((5.03, -0.12), (5.03, -1.77), (11.97, -1.77), (11.97, -0.12))
    P.run_box(rail, 0.05, 0.05, 1.06, "glass_light", "GlassRail", collide=True)
    P.run_box(rail, 0.08, 1.06, 1.11, "metal_dark", "HandRail")
    P.table(10.85, -0.95, 0, 0.6, 0.6, 0.5, "metal_dark", "metal_dark", rnd=True)
    P.chair(10.15, -0.95, 90, "metal_dark", "fabric_charcoal")
    P.chair(11.55, -0.95, -90, "metal_dark", "fabric_charcoal")
    P.F((10.85, -0.95, 0.50), 0, "ash").add("tray", S.lathe([(0.055, 0), (0.075, 0.035), (0.066, 0.035), (0.050, 0.012)], 9), (0, 0, 0), "metal", ao=False)
    P.plant(5.55, -1.3, 1.2, "wood_red", spread=0.36)
    P.plant(6.5, -1.35, 1.0, "plastic_white", spread=0.32)
    for i in range(7):
        P.building(-22 + i * 9.5, -30 - (i % 3) * 9, 8, 7, 34 + (i * 7) % 20, 180, "wall_charcoal", 0.5, 40 + i)
    P.light((8.5, -1.0, 2.5), (0.6, 0.7, 1.0), 0.5, 7.0)
    # ---- lived-in details
    P.paper(1.68, 4.42, 0.76, 15, 3, 5)
    P.cup(2.78, 4.20, 0.76)
    P.clothes(3.1, 1.25, "fabric_blue")
    P.cable(11.62, 1.0, 11.62, 0.3)
    for i, (cx, cy) in enumerate(((0.75, 4.35), (1.05, 3.2), (3.3, 4.2))):      # thrown at the desk, not over the whole flat
        P.crumpled(cx, cy, 0, 3 + i)
    P.interact("photo", (0.4, 2.6, 0.7), "[E] Tấm ảnh cũ")
    P.interact("board", (0.15, 3.80, 1.5), "[E] Bảng ghim báo")
    P.interact("ashtray", (10.85, -0.95, 0.7), "[E] Gạt tàn thuốc")
    P.interact("books", (11.8, 5.0, 1.5), "[E] Sách tâm lý học tội phạm")
    P.interact("bed", (1.3, 1.6, 0.6), "[E] Nằm xuống")
    P.interact("sink", (2.75, 7.45, 1.0), "[E] Rửa tay")
    P.interact("computer", (2.2, 4.3, 0.95), "[E] Máy tính")
    P.interact("balcony", (8.5, 0.3, 1.1), "[E] Ra ban công")
    P.spawn(10.4, 6.5, look=(8.0, 2.4))


@loc("l06_restaurant", "L06 Quán ăn nhà Alice (diner kiểu Mỹ)")
def restaurant():
    P.env(bg=(0.03, 0.03, 0.06), ambient=(0.38, 0.35, 0.36))
    H = 3.8
    ops = {"s": [(1.6, 2.2, 0.85, 2.5, "window", "glass_dark"), (4.4, 2.2, 0.85, 2.5, "window", "glass_dark"),
                 (7.2, 2.2, 0.85, 2.5, "window", "glass_dark"), (11.0, 1.2, 0, 2.2, "door"),
                 (13.0, 1.0, 0.85, 2.5, "window", "glass_dark")],
           "n": [(1.5, 1.0, 0, 2.2, "door")],
           "e": [(2.0, 1.0, 0, 2.2, "gap")],
           "w": [(4.8, 2.0, 0.85, 2.5, "window", "glass_dark")]}
    P.room(0, 0, 14, 12, H, "wall_cream", "floor_checker", "ceiling_white", ops=ops)
    # kitchen partition with pass-through
    P.wall("x", 8.0, 0, 14, H, "wall_cream", [(7.0, 5.0, 1.0, 2.0, "gap"), (12.6, 1.0, 0, 2.2, "door")])
    # restroom (east annex, shares the east wall opening)
    P.wall("x", 4.06, 14.0, 18.1, H, "wall_tile")
    P.wall("x", -0.06, 14.0, 18.1, H, "wall_tile")
    P.wall("y", 18.06, 0, 4, H, "wall_tile")
    P.slab(14.0, 0, 18.0, 4.0, H, H + 0.1, "ceiling_white", name="RestCeil")
    P.slab(14.0, 0, 18.0, 4.0, -0.1, 0.0, "floor_tile", tile=1.5, name="RestFloor")
    P.toilet(17.3, 3.6, 0)
    P.toilet(16.2, 3.6, 0)
    P.sink(15.0, 3.6, 0)
    P.ceil_light(16.0, 2.0, H, 1.0, 0.25, "fluor", energy=0.7, rng=5.0)
    # wainscot + chrome rail
    for (x0, y0, x1, y1) in ((0.0, 0.03, 10.4, 0.03), (11.6, 0.03, 14.0, 0.03), (0.03, 0.0, 0.03, 8.0), (13.97, 3.0, 13.97, 8.0), (0.0, 7.97, 14.0, 7.97)):
        ln = max(abs(x1 - x0), abs(y1 - y0))
        sx = ln if y0 == y1 else 0.05
        sy = ln if x0 == x1 else 0.05
        mid = ((x0 + x1) / 2, (y0 + y1) / 2)
        z, hh = 0.5, 1.0
        C.add_box(P.uid("Wainscot"), (sx, sy, hh), (mid[0], mid[1], z), P.M("wall_teal"))
        C.add_box(P.uid("ChromeRail"), (sx + 0.01, sy + 0.01, 0.04), (mid[0], mid[1], hh), P.M("chrome"))
    # booths: south window row and west wall
    for bx in (1.6, 4.4, 7.2):
        P.booth(bx, 1.3, 90)
    P.booth(1.3, 3.6, 0)
    P.booth(1.3, 6.3, 0)
    P.table(12.2, 3.8, 0, 0.9, 0.9, 0.75, "plastic_white", "chrome", rnd=True)
    for cx, cy, cyaw in ((12.2, 3.1, 180), (12.2, 4.5, 0), (11.5, 3.8, 90), (12.9, 3.8, -90)):
        P.chair(cx, cy, cyaw, "chrome", "vinyl_red")
    # counter with stools, back bar
    P.counter(7.5, 5.7, 0, 6.5, 0.85, 1.05, "vinyl_red", "chrome")
    for sx in range(6):
        P.diner_stool(4.9 + sx * 1.04, 4.85)
    P.counter(7.5, 7.5, 180, 6.5, 0.6, 0.95, "wall_teal", "chrome")
    P.coffee_machine(5.0, 7.5, 0.95, 180)
    for mx in (6.6, 7.1):
        f = P.F((mx, 7.5, 0.95), 0, "shake")
        f.cyl("base", 0.12, 0.12, 0.05, (0, 0, 0.02), "chrome", seg=8)
        f.cyl("pole", 0.025, 0.025, 0.55, (0, 0, 0.3), "chrome", seg=5)
        f.cyl("cup", 0.1, 0.08, 0.18, (0, 0, 0.25), "plastic_white", seg=8)
    C.add_box(P.uid("PieCase"), (1.1, 0.5, 0.5), (9.0, 7.5, 1.2), P.M("glass_light"), bevel=0.02, bsegs=1)
    C.add_box(P.uid("PieBase"), (1.12, 0.52, 0.06), (9.0, 7.5, 0.97), P.M("chrome"))
    for i in range(3):
        f = P.F((8.65 + i * 0.35, 7.5, 1.03), 0, "pie")
        f.cyl("p", 0.14, 0.14, 0.06, (0, 0, 0.03), "food", seg=8)
    C.add_box(P.uid("Menu"), (4.0, 0.04, 0.8), (7.5, 7.95, 2.35), P.M("black"))
    for i in range(4):
        C.add_box(P.uid("MenuLine"), (3.4, 0.01, 0.04), (7.5, 7.92, 2.6 - i * 0.16), P.M("paper"))
    C.add_box(P.uid("Sill"), (5.0, 0.35, 0.05), (7.0, 7.8, 1.0), P.M("chrome"))
    # jukebox, neon, clock, posters
    P.jukebox(13.45, 6.2, -90)
    C.add_box(P.uid("NeonOpen"), (0.9, 0.04, 0.28), (7.2, 0.15, 2.7), P.M("neon_red"))
    C.add_box(P.uid("NeonBlue"), (13.0, 0.04, 0.06), (7.0, 7.94, 3.0), P.M("neon_blue"))
    C.add_box(P.uid("NeonPink"), (13.0, 0.04, 0.06), (7.0, 7.94, 2.9), P.M("neon_pink"))
    f = P.F((13.9, 4.2, 2.3), 0, "clock")
    f.cyl("face", 0.28, 0.28, 0.05, (0, 0, 0), "plastic_white", seg=12, rot=(0, math.pi / 2, 0))
    P.poster(0.04, 4.8, 1.9, 90, 0.9, 1.2, "poster_a")
    P.poster(13.94, 6.2, 1.9, -90, 0.9, 1.2, "poster_c")
    # kitchen
    for sx in (2.4, 3.4):
        P.stove(sx, 11.62, 0)
    C.add_box(P.uid("Grill"), (1.5, 0.75, 0.9), (5.4, 11.6, 0.45), P.M("metal"), collide=True)
    C.add_box(P.uid("GrillTop"), (1.4, 0.65, 0.03), (5.4, 11.6, 0.92), P.M("black"))
    P.hood(4.1, 11.5, 2.2, 0, 4.4, 1.0)
    C.add_box(P.uid("Vent"), (0.4, 0.4, 0.7), (4.1, 11.6, 3.0), P.M("chrome"))
    P.table(6.8, 9.6, 0, 2.6, 0.9, 0.9, "chrome", "metal_dark")
    P.fridge(12.6, 11.62, 0, "metal", 1.9)
    P.sink(9.8, 11.6, 0, mirror=False)
    P.shelf(13.7, 9.6, -90, 1.6, 1.9, 0.35, "metal_dark", False)
    C.add_box(P.uid("KitFloor"), (14.0, 4.0, 0.02), (7.0, 10.0, 0.01), P.M("floor_tile"), tile=1.5)
    # lights
    P.hang_lamp(5.5, 5.3, H, 0.8, (1.0, 0.8, 0.55), 0.9, 6.0)
    P.hang_lamp(9.5, 5.3, H, 0.8, (1.0, 0.8, 0.55), 0.9, 6.0)
    P.ceil_light(4.5, 2.2, H, 1.2, 0.3, "lamp_glow", color=(1.0, 0.85, 0.6), energy=0.9, rng=6.5)
    P.ceil_light(10.5, 2.2, H, 1.2, 0.3, "lamp_glow", color=(1.0, 0.85, 0.6), energy=0.9, rng=6.5)
    P.ceil_light(4.5, 10.0, H, 2.0, 0.3, "fluor", energy=0.9, rng=6.5)
    P.ceil_light(10.5, 10.0, H, 2.0, 0.3, "fluor", energy=0.9, rng=6.5)
    P.interact("stove", (2.9, 10.9, 1.0), "[E] Nấu ăn")
    P.interact("counter", (7.5, 4.9, 1.1), "[E] Quầy phục vụ")
    P.interact("jukebox", (12.7, 6.2, 1.0), "[E] Máy hát tự động")
    P.interact("restroom", (14.2, 2.0, 1.1), "[E] Nhà vệ sinh")
    P.interact("back_door", (1.5, 11.4, 1.1), "[E] Cửa sau quán")
    P.interact("front_door", (11.0, 0.6, 1.1), "[E] Cửa trước")
    P.interact("booth", (4.4, 1.3, 0.9), "[E] Ngồi vào bàn")
    for bx in (1.6, 4.4, 7.2):
        P.paper(bx, 1.3, 0.78, 30 * bx, 1, int(bx * 10))
        P.cup(bx + 0.2, 1.1, 0.78)
    P.paper(1.3, 3.6, 0.78, 10, 1, 61)
    P.cup(1.4, 6.3, 0.78, "plastic_red")
    P.cup(5.5, 5.7, 1.08)
    P.cup(7.0, 5.8, 1.08, "plastic_red")
    P.cup(9.1, 5.6, 1.08)
    P.paper(8.0, 5.7, 1.08, 20, 2, 62)
    P.trash_bin(0.45, 7.5)
    P.trash_bin(1.2, 10.8)
    P.litter(0.8, 0.8, 13.2, 7.4, 8, 22)
    P.spawn(11.0, 1.4, look=(6.5, 5.0))


@loc("l10_familiar_street", "L10 Con đường quen thuộc")
def familiar_street():
    P.env(bg=(0.03, 0.04, 0.07), ambient=(0.30, 0.32, 0.40), fog=((0.05, 0.06, 0.10), 0.025))
    P.road(-3.5, -60, 3.5, 60, width=7, sidewalk=3)
    P.ground(-45, -60, -6.5, 60, "dirt")
    P.ground(6.5, -60, 45, 60, "dirt")
    P.street_sides(-60, 56, 9, mats=("wall_brick", "wall_cream"), lit=0.55, shop_mod=2, lamp_gap=16, seed=3, sign="neon_blue")
    P.building(0, 62, 20, 8, 9, 180, "wall_dirty", 0.3, 99)
    P.car_ext(1.9, -20, 0, "car_blue")
    P.car_ext(-1.9, 8, 180, "car_white")
    P.interact("shop", (-6.0, -2.0, 1.2), "[E] Cửa hàng quen thuộc")
    P.spawn(0.0, -56.0, look=(0, 0))


@loc("l11_chase_street", "L11 Đường phố đuổi theo Alice")
def chase_street():
    P.env(bg=(0.04, 0.04, 0.07), ambient=(0.30, 0.31, 0.38), fog=((0.06, 0.06, 0.1), 0.02))
    P.road(-4.5, -80, 4.5, 80, width=9, sidewalk=3)
    P.ground(-50, -80, -7.5, 80, "dirt")
    P.ground(7.5, -80, 50, 80, "dirt")
    P.street_sides(-80, 76, 10, half=7.5, mats=("wall_dirty", "wall_brick_dark"), lit=0.25, shop_mod=4, lamp_gap=18, seed=7)
    P.car_ext(2.0, 55, 0, "car_red")
    P.car_ext(-2.4, -30, 180, "car_blue")
    P.barrel(7.9, 10, 0.8, 0.25, "plastic_green")
    P.interact("car_far", (2.0, 57, 1.0), "[E] Chạy theo xe")
    P.spawn(0.0, -76.0, look=(2, 55))


@loc("l12_alley_behind_restaurant", "L12 Ngõ sau quán")
def alley():
    P.env(bg=(0.02, 0.02, 0.04), ambient=(0.26, 0.26, 0.32), fog=((0.04, 0.04, 0.07), 0.04))
    P.ground(-2, -16, 2, 16, "gravel", tile=2.0)
    P.wall("y", -2.06, -16, 16, 7, "wall_brick_dark", [(-3.0, 0.9, 0, 2.0, "door")])
    P.wall("y", 2.06, -16, 16, 7, "wall_dirty")
    P.wall("x", 16.06, -2.1, 2.1, 7, "wall_dirty", [(0.0, 1.0, 0, 2.1, "door")])
    P.wall("x", -16.06, -2.1, 2.1, 7, "wall_dirty")
    P.dumpster(1.0, 4.0, 90)
    P.dumpster(-1.0, -6.0, -90)
    P.barrel(1.4, -3.0, 0.9, 0.3)
    P.barrel(-1.4, 9.0, 0.9, 0.3, "metal_dark")
    P.crate(1.3, 11.0, 20, 0.7)
    P.crate(-1.4, 12.2, -10, 0.6, "wood_dark")
    for i in range(4):
        P.pipe((-1.85, -15, 2.5 + i * 0.4), (-1.85, 15, 2.5 + i * 0.4))
    C.add_box(P.uid("LampBox"), (0.3, 0.2, 0.2), (0, 15.9, 2.5), P.M("lamp_glow"))
    P.light((0, 14.8, 2.4), (1.0, 0.8, 0.5), 1.4, 7.0)
    C.add_box(P.uid("Phone"), (0.35, 0.1, 0.55), (1.825, -8.0, 1.4), P.M("screen_glow"))
    P.light((1.5, -8.0, 1.8), (0.6, 0.8, 1.0), 0.8, 4.0)
    P.interact("phone", (1.6, -8.0, 1.3), "[E] Gọi điện cho đầu lĩnh")
    P.interact("back_door", (0.0, 15.2, 1.1), "[E] Cửa sau quán")
    P.spawn(0.0, -13.0, look=(0, 8))


@loc("l18_restaurant_front", "L18 Trước quán (nơi chia tay)")
def restaurant_front():
    P.env(bg=(0.03, 0.03, 0.06), ambient=(0.32, 0.31, 0.38), fog=((0.05, 0.05, 0.09), 0.03))
    P.road(-3.5, -30, 3.5, 30, width=7, sidewalk=3)
    P.ground(-40, -30, -6.5, 30, "dirt")
    P.ground(6.5, -30, 40, 30, "dirt")
    P.building(-11.0, 0, 14.0, 8.0, 6.0, 90, "wall_cream", 0.5, 4, shop=True, sign="neon_red")
    P.building(-11.0, -14, 8.0, 7.0, 8.0, 90, "wall_brick", 0.35, 5)
    P.building(-11.0, 14, 8.0, 7.0, 9.0, 90, "wall_dirty", 0.3, 6)
    P.building(10.8, 0, 8.0, 7.0, 8.0, -90, "wall_brick_dark", 0.3, 7)
    for y in (-16, -2, 12):
        P.streetlamp(-4.0, y, 0)
    P.streetlamp(4.0, 6, 180)
    P.table(-5.4, -3.0, 0, 0.7, 0.7, 0.7, "plastic_white", "metal", rnd=True)
    P.stool(-5.4, -3.6, "plastic_red")
    P.stool(-5.4, -2.4, "plastic_red")
    P.bench(5.6, -4.0, 90)
    P.interact("door", (-6.6, 0.0, 1.1), "[E] Cửa quán")
    P.interact("spot", (-4.8, 3.5, 1.0), "[E] Nơi hai người đứng nói chuyện")
    P.spawn(0.5, -12.0, look=(-4.8, 3.5))
