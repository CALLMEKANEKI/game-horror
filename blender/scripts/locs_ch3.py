"""Chapter 3 locations: L13 store in the rain, L14 warehouse, L15 bully house, L16 disposal lane, L17 nightmare."""
import math
import random

import common as C
import props as P
from props import loc


@loc("l13_store_rain", "L13 Cửa hàng tiện lợi (trời mưa)")
def store_rain():
    P.env(bg=(0.03, 0.04, 0.07), ambient=(0.34, 0.36, 0.44), fog=((0.06, 0.07, 0.11), 0.03), rain=True)
    P.ground(-14, -12, 24, -3, "asphalt")
    P.slab(-14, -3, 24, 0, -0.2, 0.15, "sidewalk", name="Walk")
    P.room(0, 0, 9, 6, 3.8, "wall_yellow", "floor_lino", ops={"s": [(4.5, 7.0, 0, 2.6, "gap")]})
    for i, sx in enumerate((2.2, 4.4, 6.6)):
        P.shelf(sx, 3.0, 0, 1.6, 1.7, 0.45, "metal", True, 20 + i)
        P.shelf(sx, 3.45, 180, 1.6, 1.7, 0.45, "metal", True, 30 + i)
    for i, fx in enumerate((1.0, 1.7, 2.4, 3.1, 3.8)):
        P.fridge(fx, 5.65, 0, "plastic_blue" if i % 2 else "plastic_white", 2.0)
    P.counter(7.6, 1.6, 90, 2.0, 0.6, 1.0, "wood_light", "metal")
    C.add_box(P.uid("Register"), (0.35, 0.3, 0.3), (7.6, 1.6, 1.15), P.M("black"), bevel=0.02, bsegs=1)
    P.poster(0.04, 3.0, 1.8, 90, 0.9, 1.2, "poster_c")
    for lx, ly in ((2.5, 2.0), (6.0, 2.0), (4.5, 4.5)):
        P.ceil_light(lx, ly, 3.8, 1.4, 0.3, "fluor", energy=0.9, rng=7.0)
    P.streetlamp(-4.0, -1.8, 0)
    P.streetlamp(11.0, -1.8, 180)
    # awning over the pavement
    C.add_box(P.uid("Awning"), (9.5, 1.8, 0.1), (4.5, -0.9, 3.0), P.M("fabric_red"), rot=(0.1, 0, 0))
    P.car_ext(14.0, -7.5, 90, "car_white")
    P.interact("alcohol", (4.4, 3.2, 1.0), "[E] Lấy rượu")
    P.interact("counter", (7.1, 1.6, 1.0), "[E] Thanh toán")
    P.interact("rain", (4.5, -1.0, 1.0), "[E] Đứng dưới mưa")
    P.spawn(4.5, -2.5, look=(4.5, 3.0))


@loc("l14_warehouse", "L14 Nhà kho bỏ hoang")
def warehouse():
    P.env(bg=(0.02, 0.02, 0.04), ambient=(0.22, 0.24, 0.30), fog=((0.04, 0.05, 0.08), 0.035))
    ops = {"s": [(11.0, 4.0, 0, 3.6, "gap")],
           "n": [(4.0, 1.6, 4.0, 5.2, "window", "screen_glow"), (11.0, 1.6, 4.0, 5.2, "window", "screen_glow"), (18.0, 1.6, 4.0, 5.2, "window", "screen_glow")],
           "w": [(7.0, 1.6, 4.0, 5.2, "window", "screen_glow")]}
    P.room(0, 0, 22, 15, 6.0, "wall_concrete", "floor_concrete", ops=ops, ceiling=False)
    for px in (5.5, 11.0, 16.5):
        for py in (4.5, 10.5):
            P.pillar(px, py, 6.0, 0.6)
    rnd = random.Random(14)
    for i in range(9):
        P.crate(rnd.uniform(1, 21), rnd.uniform(9, 14), rnd.uniform(0, 90), rnd.uniform(0.6, 1.2), rnd.choice(("wood_light", "wood_dark")))
    P.crate(19.5, 13.5, 0, 1.0, "wood_dark")
    P.crate(19.5, 13.5, 20, 0.8, "wood_light", z=1.0)
    for bx, by in ((2.0, 3.0), (2.8, 3.6), (20.0, 2.0), (3.0, 6.5)):
        P.barrel(bx, by, 0.9, 0.3, "metal_rust")
    for px, py in ((9.0, 7.0), (14.0, 3.0), (6.0, 11.0)):
        C.add_box(P.uid("Puddle"), (2.0, 1.4, 0.012), (px, py, 0.006), P.M("glass_dark"))
    P.person(13.5, 7.5, 70, "cloth_dark", "cloth_dark", lying=True, blood=True)
    P.hang_lamp(11.0, 7.5, 6.0, 2.5, (1.0, 0.8, 0.5), 1.3, 9.0)
    P.light((11.0, 7.5, 5.5), (0.5, 0.65, 1.0), 0.8, 14.0)
    P.interact("body", (13.5, 7.5, 0.5), "[E] Kiểm tra thi thể")
    P.interact("exit", (11.0, 0.8, 1.2), "[E] Rời khỏi nhà kho")
    P.spawn(11.0, 1.5, look=(13.5, 7.5))


@loc("l15_bully_house", "L15 Nhà kẻ từng bắt nạt Alice")
def bully_house():
    P.env(bg=(0.03, 0.02, 0.03), ambient=(0.26, 0.2, 0.2))
    ops = {"s": [(1.4, 1.0, 0, 2.1, "door"), (5.5, 1.6, 0.9, 2.1, "window", "glass_dark")],
           "e": [(3.0, 1.0, 0, 2.1, "door")]}
    P.room(0, 0, 8, 6, 3.5, "wall_pink", "floor_wood", ops=ops)
    P.sofa(2.0, 3.0, -90, 2.0, "fabric_beige")
    P.table(4.0, 3.0, 0, 1.3, 0.7, 0.42, "wood_light")
    P.rug(4.0, 3.0, 3.2, 2.4, "fabric_blue")
    C.add_box(P.uid("TV"), (1.2, 0.1, 0.7), (6.5, 5.7, 1.1), P.M("black"), bevel=0.02, bsegs=1)
    C.add_box(P.uid("TVscr"), (1.1, 0.02, 0.6), (6.5, 5.64, 1.1), P.M("screen_glow"))
    P.counter(6.5, 5.65, 0, 1.6, 0.5, 0.5, "wood_dark", "wood_dark")
    P.shelf(0.25, 4.8, 90, 1.2, 1.9, 0.35, "wood_dark", True, 4)
    P.plant(7.4, 0.8, 1.1)
    P.person(3.2, 1.8, 15, "cloth_blue", "cloth_dark", lying=True, blood=True)
    P.person(5.2, 4.3, 100, "cloth_orange", "cloth_dark", lying=True, blood=True)
    P.person(1.4, 4.7, 70, "cloth_white", "cloth_dark", lying=True, blood=True, scale=0.85)
    for i in range(5):
        C.add_box(P.uid("Splat"), (0.6 + 0.2 * i, 0.02, 0.5), (1.5 + i * 1.3, 5.93, 1.2 + (i % 2) * 0.4), P.M("blood"))
    P.ceil_light(4.0, 3.0, 3.5, 0.6, 0.6, "lamp_glow", color=(1.0, 0.6, 0.45), energy=0.9, rng=8.0)
    P.light((6.5, 5.0, 1.3), (0.5, 0.8, 1.0), 0.5, 4.0)
    P.interact("bodies", (3.2, 1.8, 0.5), "[E] Nhìn")
    P.interact("exit", (1.4, 0.6, 1.1), "[E] Rời khỏi nhà")
    P.spawn(1.4, 1.0, look=(4.0, 3.5))


@loc("l16_disposal_lane", "L16 Ngõ tiêu hủy (mưa)")
def disposal_lane():
    P.env(bg=(0.02, 0.03, 0.05), ambient=(0.26, 0.28, 0.34), fog=((0.04, 0.05, 0.08), 0.04), rain=True)
    P.ground(-3, -26, 3, 26, "gravel", tile=2.0)
    P.wall("y", -3.06, -26, 26, 7, "wall_dirty", [(-12.0, 1.0, 0, 2.2, "gap"), (8.0, 1.2, 0, 2.4, "door")])
    P.wall("y", 3.06, -26, 26, 7, "wall_brick_dark")
    P.wall("x", 26.06, -3.1, 3.1, 7, "wall_dirty")
    P.wall("x", -26.06, -3.1, 3.1, 7, "wall_dirty")
    rnd = random.Random(16)
    for i in range(6):
        P.barrel(rnd.choice((-2.2, 2.2)), -20 + i * 7 + rnd.uniform(-1, 1), 0.9, 0.3, "metal_rust", fire=(i == 2))
    P.dumpster(2.0, -8.0, 90)
    P.dumpster(-2.0, 14.0, -90)
    for i in range(8):
        P.crate(rnd.uniform(-2.2, 2.2), rnd.uniform(-22, 22), rnd.uniform(0, 90), rnd.uniform(0.4, 0.7), "wood_dark")
    for i in range(5):
        C.add_box(P.uid("Puddle"), (rnd.uniform(1.5, 2.5), rnd.uniform(1.5, 3.0), 0.012), (rnd.uniform(-1.5, 1.5), -20 + i * 9, 0.006), P.M("glass_dark"))
    for y in (-14, 0, 14):
        C.add_box(P.uid("Lamp"), (0.4, 0.25, 0.2), (2.9, y, 3.2), P.M("lamp_glow"))
        P.light((2.4, y, 3.0), (1.0, 0.78, 0.45), 1.2, 8.0)
    P.interact("barrel", (2.2, -8.0, 1.0), "[E] Tiêu hủy")
    P.interact("exit", (0.0, 25.0, 1.1), "[E] Chạy tiếp")
    P.spawn(0.0, -23.0, look=(0, 8))


@loc("l17_nightmare", "L17 Không gian ác mộng")
def nightmare():
    P.env(bg=(0.12, 0.02, 0.03), ambient=(0.42, 0.15, 0.17), fog=((0.18, 0.03, 0.05), 0.07))
    P.room(-8, -8, 8, 8, 5.0, "wall_flesh", "wall_flesh", "wall_flesh", floor_tile=1.5)
    rnd = random.Random(17)
    for i in range(16):
        x, y = rnd.uniform(-7, 7), rnd.uniform(-7, 7)
        if abs(x) < 2.0 and abs(y) < 2.0:
            continue
        r = rnd.uniform(0.3, 0.9)
        C.add_ellipsoid(P.uid("Mass"), (r, r * rnd.uniform(0.7, 1.3), rnd.uniform(1.5, 4.0)), (x, y, 0.0), P.M("flesh" if i % 2 else "wall_flesh"), segs=7, rings=5, collide=(i % 3 == 0))
    for i in range(20):
        C.add_ellipsoid(P.uid("Blob"), (rnd.uniform(0.2, 0.6),) * 2 + (rnd.uniform(0.08, 0.2),), (rnd.uniform(-7, 7), rnd.uniform(-7, 7), 0.05), P.M("flesh"), segs=6, rings=4)
    # girl with a too-big head
    P.person(0.0, 4.0, 180, "cloth_white", "cloth_white", scale=0.55)
    C.add_ellipsoid(P.uid("GirlHead"), (0.26, 0.28, 0.3), (0.0, 4.0, 1.05), P.M("skin"), segs=8, rings=6)
    # Alice with a knife
    P.person(-3.5, -3.0, 45, "cloth_red", "cloth_dark")
    C.add_box(P.uid("Knife"), (0.05, 0.5, 0.04), (-3.2, -2.7, 1.0), P.M("metal"), rot=(0, 0, 0.8))
    P.light((0, 0, 3.2), (1.0, 0.2, 0.2), 1.4, 12.0)
    P.light((-4, -4, 1.5), (1.0, 0.3, 0.3), 0.9, 7.0)
    P.interact("girl", (0.0, 4.0, 0.8), "[E] Cô bé")
    P.interact("alice", (-3.5, -3.0, 1.0), "[E] Alice")
    P.spawn(0.0, -6.0, look=(0, 4))
