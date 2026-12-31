"""Chapter 1 locations: L01 office, L05 parents' house, L08 roadside."""
import math

import common as C
import props as P
import shapes as S
from props import loc


@loc("l08_roadside_alice", "L08 Lề đường (Alice đứng chờ)")
def roadside():
    P.env(bg=(0.03, 0.04, 0.08), ambient=(0.30, 0.32, 0.42), fog=((0.05, 0.06, 0.11), 0.03))
    P.road(-3.5, -34, 3.5, 34, width=7, sidewalk=3)
    P.ground(-40, -34, -6.5, 34, "dirt")
    P.ground(6.5, -34, 40, 34, "dirt")
    for i, yy in enumerate(range(-28, 32, 9)):
        P.building(-10.8, yy, 8.0, 7.0, 7 + (i % 3) * 3, yaw=90, mat="wall_brick" if i % 2 else "wall_dirty", lit=0.35, seed=i, shop=(i % 3 == 0))
        P.building(10.8, yy + 4, 8.0, 7.0, 6 + (i % 2) * 4, yaw=-90, mat="wall_dirty" if i % 2 else "wall_brick", lit=0.35, seed=10 + i, shop=(i % 4 == 1))
    for yy in (-22, -8, 6, 20):
        P.streetlamp(-4.0, yy, 0)
        P.streetlamp(4.0, yy + 7, 180)
    P.tree_round(5.6, -14, 4.5)
    P.tree_round(-5.6, 12, 4.5)
    P.bench(5.6, -1.0, 90)
    P.barrel(5.9, 9.0, 0.8, 0.25, "plastic_green")
    P.car_ext(1.9, -3.0, 0, "car_red")
    P.person(4.9, 4.5, 90, shirt="cloth_red", pants="cloth_dark")
    P.interact("alice", (4.9, 4.5, 1.0), "[E] Nói chuyện với Alice")
    P.interact("car", (2.7, -3.0, 1.0), "[E] Lên xe")
    for bx, by in ((6.1, 14.0), (-6.0, -6.0), (-5.9, 21.0), (6.0, -20.5), (5.9, 24.0)):
        P.trash_bag(bx, by, 0.3, 0.15)
    P.dumpster(-7.7, -23.5, 90)
    P.litter(-3.2, -30, 3.2, 30, 10, 51)
    for px, py, prx, pry in ((1.0, -12, 0.9, 0.6), (-1.6, 5.0, 1.1, 0.7), (2.2, 16, 0.8, 0.5), (-0.6, -22, 1.0, 0.6), (1.3, 26, 0.9, 0.6)):
        P.puddle(px, py, prx, pry)
    P.manhole(0.0, -14)
    P.manhole(-0.9, 10)
    for gx, gy in ((3.3, -15), (-3.3, 3), (3.3, 18)):
        C.add_box(P.uid("Drain"), (0.3, 0.6, 0.012), (gx, gy, 0.01), P.M("metal_dark"))
    P.sign_post(5.9, -8, 90, 0.15)
    P.sign_post(-5.9, 16, -90, 0.15, "plastic_red")
    P.street_extend(-34, 34)
    P.boundary([(-7.2, -32), (7.2, -32), (7.2, 32), (-7.2, 32)])
    P.spawn(1.9, -9.0, look=(4.9, 4.5))


@loc("l05_parents_house", "L05 Nhà bố mẹ Alice và Beatrice")
def parents_house():
    P.env(bg=(0.03, 0.03, 0.05), ambient=(0.34, 0.31, 0.32), title="")
    ops = {"s": [(2.0, 1.0, 0, 2.1, "door"), (5.5, 1.6, 0.9, 2.1, "window", "glass_dark"), (10.0, 1.6, 0.9, 2.1, "window", "glass_dark")],
           "e": [(3.0, 1.0, 0, 2.1, "door")],
           "n": [(3.5, 1.6, 0.9, 2.1, "window", "glass_dark")]}
    P.room(0, 0, 12, 6, 3.5, "wall_stripes", "floor_wood", ops=ops)
    P.wall("y", 7.0, 0, 6, 3.5, "wall_stripes", [(3.0, 1.4, 0, 2.2, "gap")])
    # living room
    P.sofa(3.0, 2.4, 180, 2.0, "fabric_green")
    P.table(3.0, 3.7, 0, 1.1, 0.6, 0.42, "wood_light")
    P.rug(3.0, 3.4, 3.0, 2.2, "fabric_red")
    P.counter(3.0, 5.65, 0, 1.6, 0.5, 0.5, "wood_dark", "wood_dark")
    P.tv(3.0, 5.74, 1.1, 0, 1.1, 0.65, False)
    P.shelf(0.25, 4.2, 90, 1.6, 1.9, 0.35, "wood_dark", True, 5)
    for i, (py, pm) in enumerate(((1.4, "poster_a"), (2.4, "poster_b"), (3.0, "poster_c"))):
        P.poster(0.04, py, 1.6, 90, 0.4, 0.5, pm)
    P.plant(6.4, 5.4, 1.0)
    P.chair(5.2, 1.0, 0, "wood_dark", "fabric_red")
    # kitchen
    P.counter(9.2, 5.69, 0, 3.0, 0.62, 0.9, "wood_light", "metal")
    P.stove(8.0, 5.65, 0)
    P.fridge(11.5, 5.65, 0, "plastic_white", 1.85)
    P.table(9.6, 2.5, 0, 1.2, 1.2, 0.75, "wood_light", "wood_dark", rnd=True)
    P.chair(9.6, 3.35, 0, "wood_dark", "fabric_beige")
    P.chair(9.6, 1.65, 180, "wood_dark", "fabric_beige")
    P.chair(8.75, 2.5, 90, "wood_dark", "fabric_beige")
    P.chair(10.45, 2.5, -90, "wood_dark", "fabric_beige")
    P.ceil_light(3.5, 3.0, 3.5, 1.0, 0.4, "lamp_glow", color=(1.0, 0.85, 0.6), energy=1.0, rng=7.5)
    P.ceil_light(9.5, 3.0, 3.5, 1.0, 0.4, "fluor", color=(1.0, 0.95, 0.85), energy=1.0, rng=7.0)
    P.interact("fridge", (11.5, 4.9, 1.2), "[E] Mở tủ lạnh")
    P.interact("cup", (9.2, 5.0, 1.0), "[E] Lấy cốc nước")
    P.interact("sofa", (3.0, 2.6, 0.6), "[E] Ngồi xuống sofa")
    P.interact("photos", (0.6, 2.2, 1.5), "[E] Xem ảnh gia đình")
    P.interact("front_door", (2.0, 0.5, 1.1), "[E] Cửa chính")
    P.interact("tv", (3.0, 5.0, 1.0), "[E] Tivi")
    P.paper(3.0, 3.7, 0.43, 25, 4, 31)
    P.cup(3.3, 3.5, 0.43)
    P.cup(9.2, 5.6, 0.91)
    P.cup(9.9, 5.7, 0.91, "plastic_blue")
    P.paper(8.6, 5.6, 0.91, 10, 2, 32)
    P.paper(9.6, 2.5, 0.76, 40, 3, 33)
    P.cup(9.9, 2.7, 0.76)
    for sx, sy, sa in ((1.4, 0.7, 20), (1.6, 0.95, -10)):
        P.shoes(sx, sy, sa, "leather_black")
    P.trash_bin(11.4, 4.2)
    P.cable(3.6, 5.55, 5.0, 5.9)
    P.litter(0.5, 0.5, 11.5, 5.5, 6, 42)
    P.spawn(2.0, 1.0, look=(4.0, 4.0))


def _bench(x, y, yaw=0.0, on=(True, True, True, True)):
    """Modern benching desk: white top, glass divider, 2 seats per side."""
    f = P.F((x, y, 0), yaw, "bench")
    f.add("top", S.cushion((3.2, 1.5, 0.04), 0.018, (0, 0, 0), (0, 0, 0)), (0, 0, 0.74), "wall_white")
    f.hit("c", (3.2, 1.4, 0.76), (0, 0, 0.38))
    for sx in (-1.5, 1.5):
        f.add("leg%d" % int(sx * 10), S.tube([(sx, -0.62, 0), (sx, -0.52, 0.70), (sx, 0.52, 0.70), (sx, 0.62, 0)], 0.028, 6), (0, 0, 0), "metal_dark")
    f.box("div", (3.1, 0.02, 0.35), (0, 0, 0.94), "glass_light")
    for i, sx in enumerate((-0.8, 0.8)):
        for j, sy in enumerate((-1, 1)):
            k = i * 2 + j
            P.monitor(f, sx, sy * 0.24, 0.76, 0.55, 0.33, on[k], "mon%d" % k, face=-sy)
            P.keyboard(f, sx, sy * 0.55, 0.76, "kb%d" % k, face=-sy)
            cx, cy, _ = f.w((sx, sy * 1.15, 0))
            P.office_chair(cx, cy, yaw + (180 if sy < 0 else 0), "fabric_charcoal")


@loc("l01_office", "L01 Văn phòng")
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
            _bench(bx, by, 0, on=(k % 3 != 0, True, k % 4 != 1, True))
            k += 1
    # glass meeting room (north middle). The walls stop inside the walls they meet, never on their far face.
    P.wall("x", 9.0, 6.94, 16.47, H, "glass_wall", [(8.4, 1.0, 0, 2.1, "door", {"ident": "meeting", "mat": "metal_dark", "trim": "metal_dark", "glass": "glass_light"})])
    P.wall("y", 7.0, 9.06, 13.03, H, "glass_wall", heights=(2.13,))
    P.wall("x", 13.06, 7.03, 16.47, H, "wall_accent_blue")      # fills the gap in the north wall: a panel on top of a wall flickers
    P.table(11.75, 11.2, 0, 4.4, 1.0, 0.75, "wood_oak", "metal_dark")
    for cx in (9.95, 10.85, 11.75, 12.65, 13.55):
        P.office_chair(cx, 10.42, 180, "fabric_blue")
        P.office_chair(cx, 11.98, 0, "fabric_blue")
    P.tv(11.75, 12.985, 1.6, 0, 2.0, 1.1, True)
    # restroom (NE): 3 basins + mirror, 4 cubicles
    P.wall("x", 7.0, 16.44, 22.03, H, "wall_tile", heights=(2.13,))
    P.wall("y", 16.5, 7.06, 13.03, H, "wall_tile", [(7.9, 1.0, 0, 2.1, "door", {"ident": "restroom", "angle": -90})])
    P.counter(21.68, 9.35, -90, 3.4, 0.55, 0.9, "plastic_white", "metal", basins=(-1.1, 0.0, 1.1))
    P.mirror(21.97, 9.35, 1.6, -90, 3.3, 1.1)
    for by in (8.25, 9.35, 10.45):
        f = P.F((21.68, by, 0.9), 0, "basin")
        f.add("tap", S.tube([(0.2, 0, -0.01), (0.2, 0, 0.18), (0.17, 0, 0.21), (0.10, 0, 0.20), (0.08, 0, 0.17)], 0.014, 5), (0, 0, 0), "metal")
        f.box("soap", (0.06, 0.06, 0.12), (0.18, 0.28, 0.06), "plastic_teal")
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
    P.interact("computer", (3.7, 2.0, 1.0), "[E] Làm việc trên máy tính")
    P.interact("desk_beatrice", (3.7, 2.6, 0.9), "[E] Bàn của Beatrice")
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
            P.paper(bx + 0.35, by + 0.5, 0.76, 10 * k, 2, k)
            P.paper(bx - 0.55, by - 0.5, 0.76, -15 * k, 3, 20 + k)
            P.cable(bx - 0.9, by, bx - 0.9, 0.3 if by < 4 else 8.5)
    for bx, by in ((2.7, 2.3), (15.4, 2.3), (2.7, 6.5), (15.4, 6.5)):
        P.trash_bin(bx, by)
    P.copier(21.5, 6.4, -90)
    P.litter(1.0, 1.0, 21.0, 12.0, 8, 4)
    P.spawn(3.0, 12.0, look=(6.0, 5.0))
