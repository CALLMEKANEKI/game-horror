"""Chapter 1 locations: L01 office, L05 parents' house, L08 roadside, L09 bar."""
import math

import common as C
import props as P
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
    P.spawn(1.9, -9.0, look=(4.9, 4.5))


@loc("l09_bar", "L09 Quán nhậu")
def bar():
    P.env(bg=(0.03, 0.03, 0.06), ambient=(0.32, 0.30, 0.34), fog=((0.06, 0.05, 0.08), 0.02))
    P.road(-22, -12, 22, -4, width=8, sidewalk=0.1, dashed=False) if False else None
    P.ground(-24, -14, 24, -3, "asphalt")
    P.slab(-8, -3, 8, 6, -0.05, 0.05, "floor_concrete", name="BarFloor")
    # back wall + side walls
    P.wall("x", 6.06, -8, 8, 4.2, "wall_brick_dark", [(-4.5, 1.2, 0, 2.1, "door")])
    P.wall("y", -8.06, -3, 6, 4.2, "wall_brick_dark")
    P.wall("y", 8.06, -3, 6, 4.2, "wall_brick_dark")
    P.slab(-8.3, -3.3, 8.3, 6.3, 4.2, 4.35, "metal_rust", name="Roof")
    for px in (-8, 0, 8):
        P.pillar(px, -3.0, 4.2, 0.25, "metal_dark")
    P.counter(4.5, 5.4, 0, 5.0, 0.7, 1.0, "wood_dark", "metal")
    P.fridge(7.2, 5.4, 0, "plastic_blue", 2.0)
    P.fridge(0.3, 5.4, 0, "plastic_white", 2.0)
    P.barrel(-1.0, 5.2, 0.9, 0.3, "metal_rust", fire=True)
    for i, (tx, ty) in enumerate(((-5.5, 0.5), (-2.0, 1.5), (2.5, 0.0), (6.0, 1.2), (-4.0, -1.8), (4.0, -1.8))):
        P.table(tx, ty, 0, 0.8, 0.8, 0.6, "plastic_white", "metal")
        for sx, sy in ((-0.6, 0), (0.6, 0), (0, -0.6), (0, 0.6)):
            P.stool(tx + sx, ty + sy, ("plastic_blue", "plastic_red", "plastic_green")[(i + int(sx * 3)) % 3])
        P.crate(tx + 0.9, ty + 0.9, 0, 0.4, "plastic_red")
    for lx in (-6, -2, 2, 6):
        P.ceil_light(lx, 0.5, 4.2, 0.5, 0.5, "lamp_glow", lit=(lx in (-6, 2)), color=(1.0, 0.8, 0.5), energy=1.0, rng=6.5)
    P.poster(-7.9, 2.0, 1.8, 90, 1.0, 1.4, "poster_c")
    P.interact("table", (-2.0, 1.5, 0.9), "[E] Ngồi nhậu cùng bạn")
    P.interact("fridge", (7.2, 4.8, 1.2), "[E] Lấy bia")
    P.spawn(-4.5, -2.0, look=(-2.0, 1.5))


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
    C.add_box(P.uid("TV"), (1.1, 0.1, 0.65), (3.0, 5.7, 1.1), P.M("black"), bevel=0.02, bsegs=1)
    C.add_box(P.uid("TVscr"), (1.0, 0.02, 0.55), (3.0, 5.64, 1.1), P.M("glass_dark"))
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
        C.add_box(P.uid("Shoe"), (0.12, 0.3, 0.1), (sx, sy, 0.05), P.M("leather_black"), rot=(0, 0, math.radians(sa)), bevel=0.03, bsegs=2)
    P.trash_bin(11.4, 4.2)
    P.cable(3.6, 5.55, 5.0, 5.9)
    P.litter(0.5, 0.5, 11.5, 5.5, 6, 42)
    P.spawn(2.0, 1.0, look=(4.0, 4.0))


def _bench(x, y, yaw=0.0, on=(True, True, True, True)):
    """Modern benching desk: white top, glass divider, 2 seats per side."""
    f = P.F((x, y, 0), yaw, "bench")
    f.box("top", (3.2, 1.5, 0.04), (0, 0, 0.74), "wall_white", bevel=0.018, bsegs=2, collide=True)
    for sx in (-1.5, 1.5):
        f.box("leg%d" % int(sx * 10), (0.05, 1.3, 0.72), (sx, 0, 0.36), "metal_dark")
    f.box("div", (3.1, 0.02, 0.35), (0, 0, 0.94), "glass_light")
    for i, sx in enumerate((-0.8, 0.8)):
        for j, sy in enumerate((-1, 1)):
            k = i * 2 + j
            f.box("mon%d" % k, (0.55, 0.04, 0.33), (sx, sy * 0.22, 1.1), "black")
            f.box("scr%d" % k, (0.5, 0.01, 0.28), (sx, sy * 0.245, 1.1), "screen_glow" if on[k] else "glass_dark")
            f.box("kb%d" % k, (0.4, 0.14, 0.015), (sx, sy * 0.55, 0.77), "metal_dark")
            cx, cy, _ = f.w((sx, sy * 1.15, 0))
            P.office_chair(cx, cy, yaw + (180 if sy < 0 else 0), "fabric_charcoal")


@loc("l01_office", "L01 Văn phòng")
def office():
    P.env(bg=(0.05, 0.06, 0.09), ambient=(0.46, 0.47, 0.50))
    H = 4.0
    ops = {"s": [(x, 3.0, 0.15, 3.4, "window", "sky_glow") for x in (2.5, 6.5, 10.5, 14.5, 18.5)],
           "n": [(3.0, 1.2, 0, 2.4, "door")]}
    P.room(0, 0, 22, 13, H, "wall_white", "floor_polished", "ceiling_white", ops=ops, floor_tile=3.0)
    C.add_box(P.uid("Accent"), (10.0, 0.05, H), (11.5, 12.97, H / 2), P.M("wall_accent_blue"))
    # reception
    P.plant(0.6, 12.3, 1.6, "plastic_white")
    # open-plan benches
    k = 0
    for by in (2.3, 6.5):
        for bx in (4.5, 9.0, 13.5):
            _bench(bx, by, 0, on=(k % 3 != 0, True, k % 4 != 1, True))
            k += 1
    P.rug(9.0, 4.7, 13.0, 6.3, "fabric_grey")
    # glass meeting room (north middle)
    P.wall("x", 9.0, 7.0, 16.56, H, "glass_light", [(8.4, 1.1, 0, 2.2, "gap")])
    P.wall("y", 7.0, 9.0, 13.0, H, "glass_light")
    P.table(11.75, 11.0, 0, 4.4, 1.3, 0.75, "wood_oak", "metal_dark")
    for cx in (9.95, 10.85, 11.75, 12.65, 13.55):
        P.office_chair(cx, 9.95, 180, "fabric_blue")
        P.office_chair(cx, 12.05, 0, "fabric_blue")
    C.add_box(P.uid("MeetTV"), (2.0, 0.06, 1.1), (11.75, 12.92, 1.6), P.M("black"))
    C.add_box(P.uid("MeetScr"), (1.9, 0.02, 1.0), (11.75, 12.88, 1.6), P.M("screen_glow"))
    # restroom (NE): 3 basins + mirror, stalls with doors
    P.wall("y", 16.5, 7.0, 13.0, H, "wall_tile", [(7.9, 1.0, 0, 2.2, "door")])
    P.wall("x", 7.0, 16.5, 22.1, H, "wall_tile")
    C.add_box(P.uid("RestFloor"), (5.6, 6.0, 0.02), (19.3, 10.0, 0.01), P.M("floor_tile"), tile=1.5, collide=True)
    P.counter(21.6, 9.9, -90, 4.0, 0.55, 0.9, "plastic_white", "metal")
    C.add_box(P.uid("Mirror"), (0.03, 3.8, 1.1), (21.97, 9.9, 1.6), P.M("mirror"))
    for by in (8.8, 9.9, 11.0):
        f = P.F((21.6, by, 0.9), 0, "basin")
        f.cyl("bowl", 0.19, 0.15, 0.04, (-0.02, 0, 0.0), "metal", seg=8)
        f.cyl("tap", 0.015, 0.015, 0.2, (0.2, 0, 0.12), "metal", seg=5)
        f.box("soap", (0.06, 0.06, 0.12), (0.18, 0.28, 0.06), "plastic_teal")
    for i, sx in enumerate((17.0, 18.0, 19.0, 20.0, 21.0)):
        C.add_box(P.uid("StallWall"), (0.04, 1.6, 1.9), (sx, 12.2, 1.1), P.M("plastic_teal"), collide=True)
    for i, cx in enumerate((17.5, 18.5, 19.5, 20.5)):
        C.add_box(P.uid("StallDoor"), (0.92, 0.04, 1.8), (cx, 11.4, 1.05), P.M("plastic_teal"), collide=True)
        P.toilet(cx, 12.75, 0)
    C.add_box(P.uid("Dryer"), (0.3, 0.12, 0.3), (17.2, 7.14, 1.3), P.M("metal"))
    P.barrel(21.4, 7.5, 0.5, 0.2, "metal")
    # break area (SE)
    P.counter(19.6, 3.4, 0, 3.0, 0.8, 1.0, "wood_oak", "white")
    for sx in (18.7, 19.6, 20.5):
        P.stool(sx, 2.7, "plastic_teal", 0.68, 0.18)
    C.add_box(P.uid("Coffee"), (0.4, 0.35, 0.45), (20.4, 3.45, 1.25), P.M("black"), bevel=0.02, bsegs=1)
    P.fridge(21.5, 0.9, -90, "metal", 1.9)
    P.sofa(18.0, 0.95, 180, 2.0, "fabric_charcoal")
    P.table(18.0, 2.0, 0, 0.9, 0.6, 0.4, "wood_oak", "metal_dark")
    C.add_box(P.uid("Vending"), (0.9, 0.8, 1.8), (21.45, 5.2, 0.9), P.M("plastic_blue"), bevel=0.03, bsegs=1, collide=True)
    for lx, ly in ((4.5, 5.0), (9.0, 5.0), (13.5, 5.0), (9.5, 11.0), (14.0, 11.0), (19.0, 3.0), (19.2, 10.0)):
        P.ceil_light(lx, ly, H, 2.6, 0.22, "fluor", energy=0.9, rng=8.5)
    P.poster(0.04, 5.0, 1.7, 90, 1.4, 1.0, "poster_b")
    P.interact("computer", (3.7, 2.0, 1.0), "[E] Làm việc trên máy tính")
    P.interact("desk_beatrice", (3.7, 2.6, 0.9), "[E] Bàn của Beatrice")
    P.interact("desk_kaine", (9.8, 7.7, 0.9), "[E] Bàn của Kaine")
    P.interact("lunch", (19.6, 3.4, 1.0), "[E] Ăn trưa")
    P.interact("restroom_door", (16.5, 7.9, 1.1), "[E] Nhà vệ sinh")
    P.interact("sink", (21.0, 9.9, 1.0), "[E] Rửa tay")
    P.interact("mirror", (21.2, 9.0, 1.5), "[E] Soi gương")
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
    C.add_box(P.uid("Copier"), (0.8, 0.7, 1.0), (21.5, 6.4, 0.5), P.M("plastic_white"), bevel=0.03, bsegs=2, collide=True)
    C.add_box(P.uid("CopierTop"), (0.8, 0.7, 0.08), (21.5, 6.4, 1.04), P.M("black"), bevel=0.02, bsegs=1)
    P.litter(1.0, 1.0, 21.0, 12.0, 8, 4)
    P.spawn(3.0, 12.0, look=(6.0, 5.0))
