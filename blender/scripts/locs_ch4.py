"""Chapter 4 and endings: L07 mall, L19 school gate, L20 meeting room, L21 meadow, L22 visiting booth,
L23 prison yard, L24 hospital, L25 snow forest."""
import math
import random

import common as C
import props as P
from props import loc


@loc("l07_mall", "L07 Trung tâm thương mại")
def mall():
    P.env(bg=(0.05, 0.05, 0.08), ambient=(0.50, 0.50, 0.55))
    P.room(0, 0, 28, 28, 9.0, "wall_cream", "floor_checker", "sky_glow",
           ops={"s": [(14.0, 5.0, 0, 3.4, "gap")]}, floor_tile=2.0)
    # upper ring floor with a void in the middle
    for a in ((0, 0, 28, 8), (0, 20, 28, 28), (0, 8, 8, 20), (20, 8, 28, 20)):
        P.slab(a[0], a[1], a[2], a[3], 4.2, 4.5, "floor_checker", name="Upper")
    # railings around the void
    for (x0, y0, x1, y1) in ((8, 8, 20, 8), (8, 20, 20, 20), (8, 8, 8, 20), (20, 8, 20, 20)):
        P.fence_bars(x0, y0, x1, y1, 1.1, "metal", 0.35, z=4.5)
        C.add_box(P.uid("Rail"), (abs(x1 - x0) + 0.06 if y0 == y1 else 0.06, abs(y1 - y0) + 0.06 if x0 == x1 else 0.06, 0.05),
                  ((x0 + x1) / 2, (y0 + y1) / 2, 4.5 + 1.1), P.M("metal"))
    # escalator: collidable ramp + step lines
    ang = math.atan2(4.5, 11.0)
    C.add_box(P.uid("Escalator"), (12.0, 1.8, 0.25), (14.0, 14.0, 2.25), P.M("metal_dark"), rot=(0, -ang, 0), collide=True)
    for i in range(14):
        t = i / 13
        C.add_box(P.uid("Step"), (0.05, 1.7, 0.03), (8.5 + t * 11.0, 14.0, 0.2 + t * 4.5 + 0.14), P.M("metal"), rot=(0, -ang, 0))
    for sy in (-0.95, 0.95):
        C.add_box(P.uid("Handrail"), (12.0, 0.08, 0.08), (14.0, 14.0 + sy, 2.25 + 0.95), P.M("rubber"), rot=(0, -ang, 0))
    # pillars
    for px in (6, 22):
        for py in (6, 22):
            P.pillar(px, py, 9.0, 0.8, "wall_cream")
    # shop fronts on both floors
    rnd = random.Random(7)
    for floor, z in ((0, 0.0), (1, 4.5)):
        for i, x in enumerate((3.0, 7.5, 12.0, 16.5, 21.0, 25.0)):
            if floor == 0 and i in (2, 3):
                continue
            mat = rnd.choice(("window_warm", "screen_glow", "neon_blue", "neon_red", "lamp_glow"))
            C.add_box(P.uid("Shop"), (3.6, 0.15, 2.6), (x, 27.8, z + 1.5), P.M(mat))
            C.add_box(P.uid("ShopSign"), (3.8, 0.2, 0.5), (x, 27.7, z + 3.1), P.M("wood_dark"))
    for floor, z in ((0, 0.0), (1, 4.5)):
        for y in (6.0, 14.0, 22.0):
            if floor == 1 and 8 < y < 20:
                pass
            C.add_box(P.uid("ShopW"), (0.15, 3.6, 2.6), (0.2, y, z + 1.5), P.M(rnd.choice(("window_warm", "screen_glow", "neon_red"))))
    P.bench(4.0, 4.0, 0)
    P.bench(24.0, 4.0, 0)
    P.plant(10.0, 3.0, 1.3)
    P.plant(18.0, 3.0, 1.3)
    for lx, ly in ((7, 7), (21, 7), (7, 21), (21, 21)):
        P.light((lx, ly, 3.6), (1.0, 0.95, 0.88), 0.9, 10.0)
    P.interact("escalator", (8.5, 14.0, 0.9), "[E] Thang cuốn")
    P.interact("exit", (14.0, 0.8, 1.1), "[E] Lối ra")
    P.spawn(14.0, 3.0, look=(14, 14))


@loc("l19_school_gate", "L19 Cổng trường ban đêm")
def school_gate():
    P.env(bg=(0.02, 0.02, 0.04), ambient=(0.27, 0.28, 0.34), fog=((0.04, 0.04, 0.07), 0.04))
    P.ground(-30, -20, 30, 6.5, "asphalt")
    P.slab(-30, 6.5, 30, 9.5, -0.2, 0.15, "sidewalk", name="Walk")
    P.ground(-30, 9.5, 30, 40, "gravel")
    P.wall("x", 10.0, -30, 30, 3.0, "wall_brick", [(0.0, 5.0, 0, 3.0, "gap")])
    P.pillar(-2.8, 10.0, 3.6, 0.7, "wall_brick")
    P.pillar(2.8, 10.0, 3.6, 0.7, "wall_brick")
    P.fence_bars(-2.5, 10.0, 2.5, 10.0, 2.6, "metal_dark", 0.16)
    C.add_box(P.uid("Sign"), (3.2, 0.1, 0.6), (0, 9.95, 3.3), P.M("wood_dark"))
    P.building(0, 28, 26, 10, 12, 0, "wall_dirty", 0.05, 3)
    P.streetlamp(-8, 7.5, 0, lit=True)
    P.streetlamp(8, 7.5, 180, lit=False)
    P.person(3.0, 3.0, 90, "cloth_dark", "cloth_dark")
    P.interact("leader", (3.0, 3.0, 1.0), "[E] Nói chuyện với đầu lĩnh")
    P.interact("gate", (0.0, 9.0, 1.2), "[E] Cổng trường")
    P.spawn(-3.0, -2.0, look=(3.0, 3.0))


@loc("l20_meeting_room", "L20 Phòng gặp đầu lĩnh")
def meeting_room():
    P.env(bg=(0.02, 0.02, 0.03), ambient=(0.16, 0.16, 0.2))
    P.room(0, 0, 6, 5, 2.8, "wall_dark", "floor_wood_dark", "ceiling_dark",
           ops={"s": [(1.2, 0.95, 0, 2.1, "door")], "n": [(3.0, 1.6, 1.0, 2.2, "window", "glass_dark")]})
    P.table(3.0, 2.5, 0, 1.6, 0.9, 0.75, "wood_dark", "metal_dark")
    P.chair(3.0, 3.3, 180, "wood_dark", "leather_black")
    P.chair(3.0, 1.7, 0, "wood_dark", "leather_black")
    C.add_box(P.uid("Phone"), (0.08, 0.16, 0.015), (3.3, 2.5, 0.78), P.M("screen_glow"))
    P.hang_lamp(3.0, 2.5, 2.8, 1.1, (1.0, 0.8, 0.5), 1.4, 5.5)
    P.shelf(5.8, 4.2, -90, 1.0, 1.9, 0.3, "metal_dark", False)
    P.interact("phone", (3.3, 2.5, 0.9), "[E] Điện thoại")
    P.spawn(1.2, 0.8, look=(3.0, 2.5))


@loc("l21_meadow", "L21 Bãi cỏ xanh (ký ức)")
def meadow():
    P.env(bg=(0.55, 0.76, 0.95), ambient=(0.80, 0.82, 0.86), fog=((0.68, 0.82, 0.95), 0.008))
    P.ground(-45, -45, 45, 45, "grass", tile=4.0)
    rnd = random.Random(21)
    for i in range(14):
        a = rnd.uniform(0, 2 * math.pi)
        r = rnd.uniform(14, 36)
        P.tree_round(math.cos(a) * r, math.sin(a) * r, rnd.uniform(4.5, 7.0))
    for i in range(90):
        x, y = rnd.uniform(-20, 20), rnd.uniform(-20, 20)
        if abs(x) < 3 and abs(y - 4) < 3:
            continue
        C.add_ellipsoid(P.uid("Flower"), (0.07, 0.07, 0.07), (x, y, 0.12), P.M(rnd.choice(("flower_a", "flower_b", "white"))), segs=5, rings=4)
    C.add_box(P.uid("Blanket"), (2.4, 1.8, 0.02), (0, 4, 0.01), P.M("cloth_red"))
    P.person(-0.5, 4.0, 90, "cloth_dark", "cloth_dark", lying=True)
    P.person(0.5, 4.0, 90, "cloth_red", "cloth_blue", lying=True)
    P.light((12, -8, 35), (1.0, 0.97, 0.9), 1.4, 120.0)
    P.interact("sky", (0.0, 3.0, 0.6), "[E] Nằm xuống ngắm trời")
    P.spawn(0.0, -4.0, look=(0, 4))


@loc("l22_visiting_booth", "L22 Buồng thăm giam")
def visiting_booth():
    P.env(bg=(0.02, 0.02, 0.03), ambient=(0.34, 0.36, 0.40))
    P.room(0, 0, 6, 4, 2.8, "wall_grey", "floor_tile", "ceiling_white",
           ops={"s": [(1.0, 0.95, 0, 2.1, "door")]})
    P.wall("y", 3.0, 0, 4, 2.8, "wall_grey", [(2.0, 2.6, 1.0, 2.2, "gap")])
    C.add_box(P.uid("Glass"), (0.04, 2.6, 1.2), (3.0, 2.0, 1.6), P.M("glass_light"), collide=True)
    P.counter(2.55, 2.0, 90, 2.6, 0.4, 0.95, "metal", "metal")
    P.counter(3.45, 2.0, 90, 2.6, 0.4, 0.95, "metal", "metal")
    P.stool(1.8, 2.0, "metal_dark", 0.45)
    P.stool(4.2, 2.0, "metal_dark", 0.45)
    P.ceil_light(1.5, 2.0, 2.8, 1.4, 0.3, "fluor", color=(0.85, 0.95, 1.0), energy=0.9, rng=6.0)
    P.ceil_light(4.5, 2.0, 2.8, 1.4, 0.3, "fluor", color=(0.85, 0.95, 1.0), energy=0.9, rng=6.0)
    C.add_box(P.uid("Phone"), (0.12, 0.2, 0.1), (3.2, 1.2, 1.05), P.M("black"))
    P.interact("door", (1.0, 0.6, 1.1), "[E] Cánh cửa sắt")
    P.interact("glass", (2.6, 2.0, 1.4), "[E] Tấm kính ngăn")
    P.spawn(1.2, 1.0, look=(4.2, 2.0))


@loc("l23_prison_yard", "L23 Hành lang và sân nắng trại giam")
def prison_yard():
    P.env(bg=(0.82, 0.88, 0.95), ambient=(0.72, 0.74, 0.78), fog=((0.85, 0.88, 0.92), 0.006))
    P.room(0, 0, 14, 4, 3.0, "wall_grey", "floor_concrete", "ceiling_white",
           ops={"e": [(2.0, 2.4, 0, 2.6, "gap")], "w": [(2.0, 1.2, 0, 2.2, "door")]})
    P.ceil_light(3.0, 2.0, 3.0, 1.2, 0.3, "fluor", color=(0.85, 0.95, 1.0), energy=0.8, rng=6.0)
    P.ceil_light(9.0, 2.0, 3.0, 1.2, 0.3, "fluor", color=(0.85, 0.95, 1.0), energy=0.8, rng=6.0)
    P.ground(14, -10, 44, 14, "floor_concrete")
    P.wall("y", 44.06, -10, 14, 8.0, "wall_concrete")
    P.wall("x", 14.06, 14.0, 44.1, 8.0, "wall_concrete")
    P.wall("x", -10.06, 14.0, 44.1, 8.0, "wall_concrete")
    P.wall("y", 14.0, 4.0, 14.0, 8.0, "wall_concrete")
    P.wall("y", 14.0, -10.0, 0.0, 8.0, "wall_concrete")
    P.fence_bars(24, -10, 24, 14, 4.0, "metal", 0.3)
    C.add_box(P.uid("Tower"), (3.0, 3.0, 9.0), (40, -7, 4.5), P.M("wall_concrete"), collide=True)
    P.bench(26.0, 2.0, 90)
    P.light((20, 2, 6), (1.0, 0.98, 0.92), 1.3, 40.0)
    P.light((34, 2, 6), (1.0, 0.98, 0.92), 1.3, 40.0)
    P.interact("prison_door", (0.8, 2.0, 1.2), "[E] Nhìn lại cửa trại giam")
    P.interact("sun", (20.0, 2.0, 1.5), "[E] Ngước nhìn ánh nắng")
    P.spawn(4.0, 2.0, look=(20, 2))


@loc("l24_hospital", "L24 Bệnh viện")
def hospital():
    P.env(bg=(0.04, 0.05, 0.07), ambient=(0.48, 0.52, 0.52))
    P.room(0, 0, 5, 4.2, 2.8, "wall_hospital", "floor_lino", "ceiling_white",
           ops={"s": [(2.5, 1.8, 0.9, 2.2, "window", "sky_glow")], "n": [(4.0, 1.0, 0, 2.1, "door")]})
    P.bed(2.0, 2.6, 0, 1.0, 2.0, "cloth_white", "cloth_white", "metal", made=True)
    C.add_box(P.uid("Curtain"), (0.05, 3.0, 2.2), (4.9, 1.6, 1.2), P.M("fabric_green"))
    C.add_box(P.uid("Curtain"), (2.2, 0.05, 2.2), (3.6, 1.3, 1.2), P.M("fabric_green"))
    P.table(3.6, 3.6, 0, 0.7, 0.5, 0.75, "metal", "metal")
    C.add_box(P.uid("Tray"), (0.35, 0.25, 0.03), (3.6, 3.6, 0.8), P.M("metal"))
    f = P.F((0.8, 2.6, 0), 0, "iv")
    f.cyl("pole", 0.015, 0.015, 1.9, (0, 0, 0.95), "metal", seg=5)
    f.cyl("foot", 0.25, 0.25, 0.03, (0, 0, 0.02), "metal_dark", seg=5)
    f.box("bag", (0.12, 0.05, 0.22), (0, 0, 1.8), "glass_light")
    f2 = P.F((0.9, 3.8, 0), 0, "mon")
    f2.box("stand", (0.05, 0.05, 1.2), (0, 0, 0.6), "metal_dark")
    f2.box("mon", (0.5, 0.1, 0.35), (0, 0, 1.3), "black")
    f2.box("scr", (0.44, 0.02, 0.28), (0, -0.06, 1.3), "neon_green")
    P.chair(4.3, 1.6, 90, "metal", "fabric_blue")
    P.ceil_light(2.5, 2.1, 2.8, 1.2, 0.3, "fluor", color=(0.9, 1.0, 0.95), energy=0.9, rng=6.5)
    P.interact("evidence", (3.6, 3.6, 0.9), "[E] Vật chứng")
    P.interact("monitor", (0.9, 3.5, 1.3), "[E] Màn hình theo dõi")
    P.interact("window", (2.5, 0.5, 1.4), "[E] Nhìn ra cửa sổ")
    P.spawn(2.4, 1.0, look=(2.0, 3.0))


@loc("l25_snow_forest", "L25 Rừng thông phủ tuyết")
def snow_forest():
    P.env(bg=(0.10, 0.13, 0.22), ambient=(0.46, 0.52, 0.64), fog=((0.42, 0.50, 0.65), 0.035))
    P.ground(-50, -50, 50, 50, "snow", tile=4.0)
    rnd = random.Random(25)
    placed = 0
    while placed < 75:
        x, y = rnd.uniform(-45, 45), rnd.uniform(-45, 45)
        if math.hypot(x, y - 3) < 7 or (abs(x) < 2.2 and y < 0):
            continue
        P.tree_pine(x, y, rnd.uniform(5.0, 9.0), snow=True)
        placed += 1
    P.person(0.0, 6.0, 180, "cloth_dark", "cloth_dark")
    P.light((0, 0, 20), (0.6, 0.7, 1.0), 1.4, 60.0)
    P.light((0, 5.5, 2.5), (1.0, 0.8, 0.6), 0.6, 6.0)
    P.interact("woman", (0.0, 6.0, 1.0), "[E] Người phụ nữ lạ")
    P.spawn(0.0, -10.0, look=(0, 6))
