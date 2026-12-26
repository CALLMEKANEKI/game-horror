"""Chapter 2 locations: L03 Kaine's flat, L06 restaurant, L10/L11 streets, L12 alley, L18 restaurant front."""
import math

import common as C
import props as P
from props import loc


@loc("l03_kaine_apartment", "L03 Căn hộ Kaine")
def kaine_apartment():
    P.env(bg=(0.03, 0.04, 0.08), ambient=(0.34, 0.35, 0.40))
    H = 2.8
    ops = {"s": [(2.2, 2.2, 0.3, 2.5, "window", "glass_dark"), (6.4, 2.6, 0, 2.5, "gap")],
           "e": [(0.9, 0.95, 0, 2.1, "door")]}
    P.room(0, 0, 8, 6, H, "wall_white", "floor_oak", "ceiling_white", ops=ops)
    C.add_box(P.uid("Accent"), (0.05, 3.6, H), (7.97, 3.6, H / 2), P.M("wall_charcoal"))
    # sleeping zone (north)
    P.wardrobe(1.2, 5.6, 0, 1.8, 2.4, "wood_oak")
    P.bed(3.8, 4.95, 0, 1.6, 2.0, "fabric_grey", "fabric_charcoal", "wood_oak", made=True)
    for nx in (2.55, 5.05):
        C.add_box(P.uid("Nightstand"), (0.4, 0.4, 0.45), (nx, 5.75, 0.225), P.M("wood_oak"), bevel=0.02, bsegs=1, collide=True)
    P.light((2.55, 5.7, 0.9), (1.0, 0.8, 0.55), 0.5, 3.0)
    P.desk(6.9, 5.6, 0, 1.6, 0.7, "wood_oak", pc=True)
    P.office_chair(6.9, 5.0, 180, "fabric_charcoal")
    C.add_box(P.uid("Photo"), (0.18, 0.02, 0.24), (7.5, 5.85, 0.9), P.M("poster_b"), rot=(0.2, 0, 0))
    # living zone (east)
    P.sofa(5.4, 2.6, 90, 2.2, "fabric_charcoal")
    P.table(6.6, 2.6, 90, 1.0, 0.6, 0.4, "wood_oak", "metal_dark")
    P.rug(6.0, 2.6, 3.6, 2.6, "fabric_grey")
    C.add_box(P.uid("TVunit"), (0.4, 2.4, 0.45), (7.75, 2.6, 0.25), P.M("wood_oak"), collide=True)
    C.add_box(P.uid("TV"), (0.06, 1.5, 0.85), (7.93, 2.6, 1.35), P.M("black"))
    C.add_box(P.uid("TVscr"), (0.02, 1.4, 0.75), (7.89, 2.6, 1.35), P.M("screen_glow"))
    P.light((7.4, 2.6, 1.3), (0.5, 0.7, 1.0), 0.5, 4.0)
    f = P.F((7.5, 1.0, 0), 0, "floorlamp")
    f.cyl("pole", 0.015, 0.015, 1.6, (0, 0, 0.8), "metal_dark", seg=5)
    f.cyl("shade", 0.2, 0.14, 0.3, (0, 0, 1.65), "lamp_glow", seg=8)
    P.light((7.5, 1.0, 1.6), (1.0, 0.82, 0.58), 0.7, 4.5)
    # floating shelf with books on the charcoal wall
    C.add_box(P.uid("Shelf"), (0.25, 2.0, 0.05), (7.85, 4.6, 1.6), P.M("wood_oak"))
    for i in range(7):
        C.add_box(P.uid("Book"), (0.18, 0.04, 0.24), (7.85, 4.0 + i * 0.12, 1.77), P.M("fabric_beige" if i % 2 else "fabric_blue"))
    # kitchen (west) with island
    P.fridge(0.4, 0.6, 90, "metal", 1.9)
    P.counter(0.35, 2.1, 90, 2.0, 0.62, 0.92, "wall_charcoal", "chrome")
    P.sink(0.5, 3.3, 90, mirror=False)
    P.counter(2.8, 2.4, 0, 2.0, 0.8, 0.98, "wall_charcoal", "white")
    for sx in (2.2, 3.4):
        P.stool(sx, 1.7, "plastic_teal", 0.68, 0.17)
    P.hang_lamp(2.8, 2.4, H, 0.9, (1.0, 0.85, 0.6), 0.9, 5.0)
    # dining nook
    P.poster(3.9, 0.04, 1.7, 0, 1.2, 0.8, "poster_c")
    # entry
    P.plant(4.8, 0.7, 1.4, "plastic_white")
    # balcony
    P.slab(0, -1.8, 8, 0, -0.1, 0.0, "floor_oak", name="Balcony")
    for x0, y0, x1, y1 in ((0, -1.8, 8, -1.8), (0, -1.8, 0, 0), (8, -1.8, 8, 0)):
        ln = max(abs(x1 - x0), abs(y1 - y0))
        sx = ln if y0 == y1 else 0.05
        sy = ln if x0 == x1 else 0.05
        C.add_box(P.uid("GlassRail"), (sx, sy, 1.0), ((x0 + x1) / 2, (y0 + y1) / 2, 0.55), P.M("glass_light"), collide=True)
        C.add_box(P.uid("HandRail"), (sx + 0.06 if y0 == y1 else 0.08, sy + 0.06 if x0 == x1 else 0.08, 0.05),
                  ((x0 + x1) / 2, (y0 + y1) / 2, 1.08), P.M("metal_dark"))
    P.table(5.8, -0.9, 0, 0.6, 0.6, 0.5, "metal_dark", "metal_dark", rnd=True)
    P.chair(5.1, -0.9, -90, "metal_dark", "fabric_charcoal")
    P.chair(6.5, -0.9, 90, "metal_dark", "fabric_charcoal")
    f2 = P.F((5.8, -0.9, 0.52), 0, "ash")
    f2.cyl("tray", 0.08, 0.08, 0.03, (0, 0, 0), "metal", seg=8)
    P.plant(1.0, -1.3, 1.2, "wood_red")
    P.plant(7.3, -1.3, 1.2, "plastic_white")
    # night city backdrop
    for i in range(7):
        P.building(-26 + i * 9.5, -30 - (i % 3) * 9, 8, 7, 34 + (i * 7) % 20, 180, "wall_charcoal", 0.5, 40 + i)
    P.light((4, -1.0, 2.5), (0.6, 0.7, 1.0), 0.5, 7.0)
    P.ceil_light(2.2, 4.5, H, 1.4, 0.2, "fluor", color=(1.0, 0.92, 0.8), energy=0.8, rng=7.0)
    P.ceil_light(5.5, 3.0, H, 1.4, 0.2, "fluor", color=(1.0, 0.92, 0.8), energy=0.8, rng=7.0)
    P.interact("photo", (7.5, 5.5, 1.0), "[E] Tấm ảnh cũ")
    P.interact("ashtray", (5.8, -0.9, 0.7), "[E] Gạt tàn thuốc")
    P.interact("newspaper", (6.6, 2.6, 0.6), "[E] Bài báo vụ du thuyền")
    P.interact("books", (7.4, 4.6, 1.5), "[E] Sách tâm lý học tội phạm")
    P.interact("bed", (3.8, 4.5, 0.6), "[E] Nằm xuống")
    P.interact("sink", (0.9, 3.3, 1.0), "[E] Rửa tay")
    P.interact("balcony", (6.4, 0.3, 1.1), "[E] Ra ban công")
    P.spawn(1.8, 0.9, look=(5.5, 3.5))


def _booth(x, y, yaw=0.0, seat="vinyl_red"):
    """US diner booth: two high-backed vinyl benches facing each other across a formica table."""
    f = P.F((x, y, 0), yaw, "booth")
    for sx in (-1, 1):
        f.box("seat%d" % sx, (0.55, 1.3, 0.45), (sx * 0.95, 0, 0.225), seat, bevel=0.05, bsegs=2, collide=True)
        f.box("back%d" % sx, (0.12, 1.3, 0.72), (sx * 1.19, 0, 0.8), seat, bevel=0.05, bsegs=2)
        f.box("trim%d" % sx, (0.05, 1.34, 0.04), (sx * 1.19, 0, 1.17), "chrome")
        f.box("band%d" % sx, (0.02, 1.2, 0.03), (sx * 0.67, 0, 0.45), "chrome")
    f.box("top", (1.0, 0.9, 0.05), (0, 0, 0.75), "plastic_white", bevel=0.01, bsegs=1, collide=True)
    f.box("edge", (1.04, 0.94, 0.02), (0, 0, 0.73), "chrome")
    f.cyl("post", 0.05, 0.05, 0.72, (0, 0, 0.36), "chrome", seg=6)
    f.box("ketchup", (0.06, 0.06, 0.16), (0.15, 0.1, 0.86), "plastic_red")
    f.box("mustard", (0.06, 0.06, 0.16), (0.25, 0.1, 0.86), "wall_yellow")
    f.box("napkin", (0.1, 0.1, 0.14), (0.0, -0.15, 0.85), "chrome")


def _diner_stool(x, y):
    f = P.F((x, y, 0), 0, "dstool")
    f.cyl("seat", 0.21, 0.21, 0.09, (0, 0, 0.72), "vinyl_red", seg=10, collide=True)
    f.cyl("pole", 0.04, 0.04, 0.68, (0, 0, 0.36), "chrome", seg=6)
    f.cyl("foot", 0.2, 0.2, 0.03, (0, 0, 0.02), "chrome", seg=10)
    f.cyl("ring", 0.17, 0.17, 0.02, (0, 0, 0.3), "chrome", seg=10)


def _jukebox(x, y, yaw):
    f = P.F((x, y, 0), yaw, "juke")
    f.box("body", (0.9, 0.55, 1.35), (0, 0, 0.675), "vinyl_red", bevel=0.05, bsegs=2, collide=True)
    f.ell("top", (0.45, 0.28, 0.35), (0, 0, 1.4), "vinyl_red", segs=10, rings=5)
    f.box("glow", (0.7, 0.02, 0.8), (0, -0.28, 0.9), "neon_blue")
    f.box("strip", (0.8, 0.02, 0.05), (0, -0.28, 1.35), "neon_pink")
    f.box("speaker", (0.6, 0.02, 0.25), (0, -0.28, 0.3), "chrome")
    P.light(f.w((0, -0.8, 1.0)), (0.5, 0.6, 1.0), 0.8, 4.5)


@loc("l06_restaurant", "L06 Quán ăn nhà Alice (diner kiểu Mỹ)")
def restaurant():
    P.env(bg=(0.03, 0.03, 0.06), ambient=(0.38, 0.35, 0.36))
    H = 3.2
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
        _booth(bx, 1.3, 90)
    _booth(1.3, 3.6, 0)
    _booth(1.3, 6.3, 0)
    P.table(12.2, 3.8, 0, 0.9, 0.9, 0.75, "plastic_white", "chrome", rnd=True)
    for cx, cy, cyaw in ((12.2, 3.1, 0), (12.2, 4.5, 180), (11.5, 3.8, 90), (12.9, 3.8, -90)):
        P.chair(cx, cy, cyaw, "chrome", "vinyl_red")
    # counter with stools, back bar
    P.counter(7.5, 5.7, 0, 6.5, 0.85, 1.05, "vinyl_red", "chrome")
    for sx in range(6):
        _diner_stool(4.9 + sx * 1.04, 4.85)
    P.counter(7.5, 7.5, 180, 6.5, 0.6, 0.95, "wall_teal", "chrome")
    C.add_box(P.uid("Espresso"), (0.5, 0.4, 0.55), (5.0, 7.5, 1.22), P.M("black"), bevel=0.02, bsegs=1)
    C.add_box(P.uid("EspressoTop"), (0.5, 0.4, 0.06), (5.0, 7.5, 1.52), P.M("chrome"))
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
    _jukebox(13.45, 6.2, -90)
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
    C.add_box(P.uid("Hood"), (4.4, 1.0, 0.55), (4.1, 11.5, 2.5), P.M("chrome"), bevel=0.03, bsegs=1)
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
        C.add_box(P.uid("Pipe"), (0.12, 30, 0.12), (-1.85, 0, 2.5 + i * 0.4), P.M("metal_rust"))
    C.add_box(P.uid("LampBox"), (0.3, 0.2, 0.2), (0, 15.9, 2.5), P.M("lamp_glow"))
    P.light((0, 14.8, 2.4), (1.0, 0.8, 0.5), 1.4, 7.0)
    C.add_box(P.uid("Phone"), (0.35, 0.1, 0.55), (1.95, -8.0, 1.4), P.M("screen_glow"))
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
