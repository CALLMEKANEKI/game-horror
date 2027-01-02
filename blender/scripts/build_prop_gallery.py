"""
Sample room for the props of props_v2. One row per group (phase); the old props they replace stand behind the wall of the
same row, same parameters, same x. Each item has a 1.75 m person as a ruler.

    blender -b -P blender\\scripts\\build_prop_gallery.py [-- 1 3]      only these groups; without numbers: all

Writes assets/models/prop_gallery.glb, data/test/prop_gallery*.json and scenes/test/prop_gallery*.tscn (neutral light, and
the warm light of L03). Not listed in the location menu. Prints old and new triangle counts and outer sizes, and puts the
outer boxes into blender/previews/gallery/items.json for the screenshot tools.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import common as C
import props as P
import props_v2 as V
import shapes as S
from mathutils import Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
ONLY = [int(a) for a in sys.argv[sys.argv.index("--") + 1:]] if "--" in sys.argv else []


def on_wall(build, half=1.3, gap=0.0):
    """Hang an item on a piece of wall (face at y = gap towards the viewer)."""
    def run(m, x, y):
        P.wall("x", y + gap + 0.06, x - half, x + half, 2.8, "wall_white")
        build(m, x, y + gap)
    return run


def _door(m, x, y):
    P.wall("x", y, x - 1.3, x + 1.3, 2.8, "wall_white", [(x, 0.99, 0, 2.13, "gap")])
    m.door(x, y, 0, 0.95, 2.1, ident="new" if m is V else "old")


def _window(m, x, y):
    P.wall("x", y, x - 1.3, x + 1.3, 2.8, "wall_white", [(x, 1.6, 0.9, 2.1, "gap")])
    m.window(x, y, 0.9, 0, 1.6, 1.2)


def _picture(m, x, y):
    if m is V:
        V.picture(x, y, 1.65, 0, 1.06, 0.81)
    else:
        P.picture(x, y, 1.65, 0, 1.0, 0.75, "art_0")


def _stand(build, h=0.75):
    """Small things on a plain block, at the height where the player sees them."""
    def run(m, x, y):
        P.slab(x - 0.45, y - 0.25, x + 0.45, y + 0.25, 0.0, h, "wall_grey", collide=True, name="Wall")
        build(m, x, y, h)
    return run


def _cans(m, x, y, h):
    m.can(x - 0.10, y, h, "plastic_green")
    m.can(x + 0.02, y + 0.03, h, "plastic_red")
    m.can(x + 0.12, y - 0.06, h, "plastic_green", lying=True, yaw=35)


def _screens(m, x, y, h):
    f = P.F((x, y, h), 0, "scr")
    m.monitor(f, 0, 0.10, 0, 0.54, 0.32, True)
    m.keyboard(f, 0, -0.14, 0)


def _stalls(m, x, y):
    P.wall("x", y + 0.85, x - 2.2, x + 2.2, 2.8, "wall_white")
    m.stalls(x - 1.1, x + 1.1, y - 0.85, y + 0.80, 2, 1.1, ident="stnew" if m is V else "stold")


def _tap(m, x, y, h):
    if m is V:
        m.tap(x, y, h)
    else:
        P.F((x, y - 0.2, h), 0, "tap").add("t", S.tube([(0, 0.2, -0.01), (0, 0.2, 0.18), (0, 0.17, 0.21), (0, 0.10, 0.20), (0, 0.08, 0.17)], 0.014, 5), (0, 0, 0), "metal")


def _soap(m, x, y, h):
    if m is V:
        m.soap(x, y, h)
    else:
        P.F((x, y, h), 0, "soap").box("b", (0.06, 0.06, 0.12), (0, 0, 0.06), "plastic_teal")


def _office_bench(m, x, y):
    if m is V:
        return m.office_bench(x, y)
    f = P.F((x, y, 0), 0, "bench")
    f.add("top", S.cushion((3.2, 1.5, 0.04), 0.018, (0, 0, 0), (0, 0, 0)), (0, 0, 0.74), "wall_white")
    for sx in (-1.5, 1.5):
        f.add("leg%d" % int(sx * 10), S.tube([(sx, -0.62, 0), (sx, -0.52, 0.70), (sx, 0.52, 0.70), (sx, 0.62, 0)], 0.028, 6), (0, 0, 0), "metal_dark")
    f.box("div", (3.1, 0.02, 0.35), (0, 0, 0.94), "glass_light")


def _ashtray(m, x, y, h):
    if m is V:
        m.ashtray(x, y, h)
    else:
        P.F((x, y, h), 0, "ash").add("tray", S.lathe([(0.055, 0), (0.075, 0.035), (0.066, 0.035), (0.050, 0.012)], 9), (0, 0, 0), "metal", ao=False)


def _photo(m, x, y, h):
    if m is V:
        m.photo(x, y, h, 15)
    else:
        P.framed(P.F((x, y, h + 0.10), 15, "photo"), "p", 0.17, 0.22, 0.018, -0.012, -0.006, 0.010, "wood_dark", "poster_b", rot=(-0.12, 0, 0))


def _new(build, size, mat, dy=0.0, z=0.0):
    """Item that used to be one plain box of this size (x, y, z), bottom at z above the given height."""
    def run(m, x, y, h=0.0):
        if m is V:
            return build(x, y, h) if build.__code__.co_argcount == 3 else build(x, y)
        C.add_box(P.uid("Old"), size, (x, y + dy, h + z + size[2] / 2), P.M(mat))
    return run


# group: title, room in front of and behind a row, wall height, [(name, builder(module, x, y), half width)]
GROUPS = [
    ("1. Nội thất nhà ở", 4.0, 3.5, 3.0, [
        ("sofa", lambda m, x, y: m.sofa(x, y, 0, 2.0, "fabric_charcoal"), 1.0),
        ("ghebanh", lambda m, x, y: m.armchair(x, y, 0, "fabric_green"), 0.5),
        ("giuong", lambda m, x, y: m.bed(x, y, 0, 1.5, 2.0, "fabric_grey", "fabric_charcoal", "wood_oak", made=False), 0.8),
        ("tudau", lambda m, x, y: m.nightstand(x, y, 0, 0.42, 0.42, 0.5, "wood_oak"), 0.2),
        ("tuao", lambda m, x, y: m.wardrobe(x, y, 0, 1.6, 2.4, "wood_oak"), 0.85),
        ("banthap", lambda m, x, y: m.table(x, y, 0, 1.0, 0.6, 0.4, "wood_oak", "metal_dark"), 0.5),
        ("bantron", lambda m, x, y: m.table(x, y, 0, 1.2, 1.2, 0.75, "wood_light", "wood_dark", rnd=True), 0.6),
        ("ghe", lambda m, x, y: m.chair(x, y, 0, "wood_dark", "fabric_beige"), 0.22),
        ("ghedau", lambda m, x, y: m.stool(x, y, "plastic_red"), 0.18),
        ("ghequay", lambda m, x, y: m.stool(x, y, "plastic_teal", 0.68, 0.18), 0.18),
        ("bang", lambda m, x, y: m.bench(x, y, 0), 0.75),
        ("booth", lambda m, x, y: m.booth(x, y, 0), 1.3),
        ("kesach", lambda m, x, y: m.shelf(x, y, 0, 1.2, 1.9, 0.32, "wood_oak", True, 4), 0.6),
        ("ketreo", on_wall(lambda m, x, y: m.wall_shelf(x, y, 1.55, 0, 1.6, 0.24, "wood_oak", 7)), 0.8),
        ("ketv", lambda m, x, y: m.media_unit(x, y, 0, 2.4, 0.42, 0.48, "wood_oak"), 1.2),
        ("kegiay", lambda m, x, y: m.shoe_rack(x, y, 0, 1.0, 0.34, 0.5, "wood_oak"), 0.5),
        ("denung", lambda m, x, y: m.floor_lamp(x, y), 0.2),
        ("denban", _stand(lambda m, x, y, h: m.table_lamp(x, y, h)), 0.45),
        ("dentreo", lambda m, x, y: m.hang_lamp(x, y, 3.0, 1.1, (1.0, 0.8, 0.55), 0.9, 6.0), 0.3),
        ("cay", lambda m, x, y: m.plant(x, y, 1.3, "wood_red", spread=0.36), 0.4),
        ("rem", lambda m, x, y: m.curtain(x, y, 0, 2.2, 0.1, 2.3), 1.1),
        ("cua", _door, 1.3),
        ("cuaso", _window, 1.3),
        ("guong", on_wall(lambda m, x, y: m.mirror(x, y, 1.35, 0, 0.5, 1.3)), 0.4),
        ("tham", lambda m, x, y: m.rug(x, y, 3.0, 2.2, "fabric_red"), 1.5),
        ("tranh", on_wall(_picture), 0.55),
        ("goi", _new(lambda x, y: V.pillow(x, y, 0.20, 0, "fabric_red"), (0.4, 0.15, 0.4), "fabric_red"), 0.2),
        ("guongoval", on_wall(_new(lambda x, y: V.oval_mirror(x, y, 1.6), (0.64, 0.035, 0.92), "wood_dark", -0.02, 1.14)), 0.35),
        ("mocao", on_wall(_new(lambda x, y: V.coat_hooks(x, y, 1.75), (0.38, 0.03, 0.09), "wood_dark", -0.015, 1.7)), 0.2),
        ("dentronnho", _new(lambda x, y: V.dome_light(x, y, 2.9), (0.43, 0.43, 0.115), "lamp_glow", 0, 2.785), 0.22),
        ("thamtron", _new(lambda x, y: V.round_rug(x, y, 1.38, 1.14, "fabric_red"), (2.76, 2.28, 0.014), "fabric_red"), 1.4),
        ("losuoi", on_wall(_new(lambda x, y: V.fireplace(x, y), (1.4, 0.42, 1.2), "wall_charcoal", -0.21)), 0.8),
        ("thungcarton", _new(lambda x, y: V.carton(x, y, 10, open_=True), (0.44, 0.36, 0.34), "wood_light"), 0.35),
    ]),
    ("2. Bếp và vệ sinh", 4.0, 3.5, 3.0, [
        ("quaybep", lambda m, x, y: m.counter(x, y, 0, 2.6, 0.62, 0.92, "wall_charcoal", "chrome", basins=(0.5,)), 1.3),
        ("quaygo", lambda m, x, y: m.counter(x, y, 0, 2.0, 0.62, 0.9, "wood_light", "metal"), 1.0),
        ("tulanh", lambda m, x, y: m.fridge(x, y, 0, "plastic_white", 1.85), 0.35),
        ("tulanhthep", lambda m, x, y: m.fridge(x, y, 0, "metal", 1.9), 0.35),
        ("bep", lambda m, x, y: m.stove(x, y, 0), 0.4),
        ("tutreo", on_wall(lambda m, x, y: m.wall_cabinet(x, y - 0.18, 1.55, 0, 1.2, 0.7, 0.35, "wall_white")), 0.6),
        ("hutmui", on_wall(lambda m, x, y: m.hood(x, y - 0.27, 1.65, 0, 0.80, 0.50, "metal")), 0.45),
        ("maycafe", _stand(lambda m, x, y, h: m.coffee_machine(x, y, h), 0.92), 0.45),
        ("bonrua", on_wall(lambda m, x, y: m.sink(x, y - 0.24, 0), 1.3), 0.35),
        ("boncau", lambda m, x, y: m.toilet(x, y, 0), 0.22),
        ("buongvs", _stalls, 2.2),
        ("saytay", on_wall(lambda m, x, y: m.hand_dryer(x, y, 1.3, 0)), 0.2),
        ("bepam", _stand(_new(lambda x, y, h: V.hob(x, y, h), (0.56, 0.48, 0.014), "black"), 0.9), 0.45),
        ("vinuong", _new(lambda x, y: V.griddle(x, y), (1.5, 0.75, 0.9), "metal"), 0.75),
        ("onghut", on_wall(_new(lambda x, y: V.duct(x, y - 0.25, 1.6, 2.3), (0.4, 0.4, 0.7), "chrome", -0.25, 1.6)), 0.25),
        ("maylac", _stand(_new(lambda x, y, h: V.shake_mixer(x, y, h), (0.24, 0.24, 0.57), "chrome"), 0.95), 0.45),
        ("tubanh", _stand(_new(lambda x, y, h: V.pie_case(x, y, h, w=0.9), (1.1, 0.5, 0.5), "glass_light"), 0.95), 0.55),
        ("bancua", on_wall(_new(lambda x, y: V.ledge(x, y - 0.18, 1.0), (2.0, 0.35, 0.05), "chrome", -0.18, 0.975)), 1.0),
    ]),
    ("3. Văn phòng và cơ quan", 4.0, 3.5, 3.0, [
        ("ghexoay", lambda m, x, y: m.office_chair(x, y, 0, "fabric_charcoal"), 0.35),
        ("banlam", lambda m, x, y: m.desk(x, y, 0, 1.6, 0.7, "wood_oak", pc=True), 0.8),
        ("bandai", _office_bench, 1.6),
        ("manhinh", _stand(_screens), 0.45),
        ("vachngan", lambda m, x, y: m.cubicle(x, y, 0), 0.9),
        ("photo", lambda m, x, y: m.copier(x, y, 0), 0.5),
        ("maynuoc", lambda m, x, y: m.vending(x, y, 0), 0.45),
        ("maytinhtien", _stand(lambda m, x, y, h: m.register(x, y, h), 1.0), 0.45),
        ("dentran", lambda m, x, y: m.ceil_light(x, y, 2.9, 1.4, 0.3, "fluor", energy=0.8, rng=6.0), 0.7),
        ("tivi", on_wall(lambda m, x, y: m.tv(x, y, 1.35, 0, 1.5, 0.85, True)), 0.75),
        ("ghequan", lambda m, x, y: m.diner_stool(x, y), 0.2),
        ("mayhat", lambda m, x, y: m.jukebox(x, y, 0), 0.45),
        ("bangmon", on_wall(_new(lambda x, y: V.menu_board(x, y, 2.0), (4.0, 0.04, 0.8), "black", -0.02, 1.6), 2.2), 2.0),
        ("dongho", on_wall(_new(lambda x, y: V.wall_clock(x, y, 2.0), (0.56, 0.05, 0.56), "plastic_white", -0.025, 1.72)), 0.3),
        ("neon", on_wall(_new(lambda x, y: V.neon_sign(x, y - 0.05, 2.0), (0.9, 0.04, 0.28), "neon_red", -0.05, 1.86)), 0.45),
        ("ongneon", on_wall(_new(lambda x, y: V.neon_strip(x, y, 2.2, 0, 2.4, "neon_blue"), (2.4, 0.04, 0.06), "neon_blue", -0.02, 2.17)), 1.2),
        ("truyendich", _new(lambda x, y: V.iv_stand(x, y), (0.12, 0.05, 1.9), "metal"), 0.25),
        ("maytim", _new(lambda x, y: V.patient_monitor(x, y), (0.5, 0.1, 1.475), "black"), 0.25),
        ("khay", _stand(_new(lambda x, y, h: V.tray(x, y, h), (0.35, 0.25, 0.03), "metal")), 0.45),
    ]),
    ("4. Ngoài trời và phố", 15.0, 8.0, 9.0, [
        ("nha", lambda m, x, y: m.building(x, y, 8.0, 7.0, 8.0, 0, "wall_brick", 0.4, 5), 4.0),
        ("nhahang", lambda m, x, y: m.building(x, y, 12.0, 7.0, 6.0, 0, "wall_cream", 0.5, 4, shop=True, sign="neon_red"), 6.0),
        ("nhaxa", lambda m, x, y: m.building_far(x, y, 8.0, 6.0, 10.0, 0, "wall_dirty", 0.35, 3), 4.0),
        ("denduong", lambda m, x, y: m.streetlamp(x, y, 0), 0.6),
        ("thong", lambda m, x, y: m.tree_pine(x, y, 6.0, True), 1.5),
        ("caytan", lambda m, x, y: m.tree_round(x, y, 4.5), 1.6),
        ("caykho", lambda m, x, y: m.tree_dead(x, y, 4.0), 1.4),
        ("thungracto", lambda m, x, y: m.dumpster(x, y, 0), 0.95),
        ("thunggo", lambda m, x, y: m.crate(x, y, 0, 0.7), 0.35),
        ("ketchai", lambda m, x, y: m.crate(x, y, 0, 0.42, "plastic_red"), 0.21),
        ("thungphuy", lambda m, x, y: m.barrel(x, y, 0.9, 0.3), 0.3),
        ("thunglua", lambda m, x, y: m.barrel(x, y, 0.9, 0.3, "metal_rust", fire=True), 0.3),
        ("cot", lambda m, x, y: m.pillar(x, y, 3.0, 0.6), 0.35),
        ("ong", lambda m, x, y: m.pipe((x - 2.0, y, 1.6), (x + 2.0, y, 1.6)), 2.0),
        ("matshop", lambda m, x, y: m.shopfront(x, y, 0, 0, 3.6, 2.6, "window_warm", 11), 1.9),
        ("bienbao", lambda m, x, y: m.sign_post(x, y, 0), 0.25),
        ("hangrao", lambda m, x, y: m.fence_bars(x - 1.5, y, x + 1.5, y, 2.6, "metal_dark", 0.16), 1.5),
        ("lancan", lambda m, x, y: m.bar_rail(((x - 1.5, y), (x + 1.5, y))), 1.5),
        ("maihien", on_wall(_new(lambda x, y: V.awning(x, y, 3.0, 0, 4.0), (4.0, 1.8, 0.1), "fabric_red", -0.9, 2.9), 2.2), 2.0),
        ("dentuong", on_wall(_new(lambda x, y: V.wall_lamp(x, y, 2.3), (0.3, 0.2, 0.2), "lamp_glow", -0.1, 2.2)), 0.2),
        ("dambien", _new(lambda x, y: V.gate_beam(x, y, 3.3), (3.2, 0.1, 0.6), "wood_dark", 0, 3.0), 2.45),
        ("thangcuon", _new(lambda x, y: V.escalator(x - 2.5, x + 2.5, y, 0, 2.0, steps=10), (5.4, 1.8, 0.25), "metal_dark", 0, 0.9), 2.7),
        ("hoa", _new(lambda x, y: [V.flower(x + (i % 3 - 1) * 0.3, y + (i // 3) * 0.3, i % 3) for i in range(6)], (0.14, 0.14, 0.14), "flower_a"), 0.5),
        ("thit", _new(lambda x, y: V.flesh(x, y, 0.6, 0.5, 2.2, seed=3), (1.2, 1.0, 2.2), "flesh"), 0.6),
    ]),
    ("5. Xe cộ", 7.0, 5.0, 4.0, [
        ("xedo", lambda m, x, y: m.car_ext(x, y, 120, "car_red"), 2.2),
        ("xexanh", lambda m, x, y: m.car_ext(x, y, -60, "car_blue"), 2.2),
        ("xetrang", lambda m, x, y: m.car_ext(x, y, 90, "car_white", lights=False), 2.2),
        ("ghexe", _new(lambda x, y: V.car_seat(x, y), (0.5, 0.52, 1.2), "fabric_blue"), 0.35),
        ("bangxe", _new(lambda x, y: V.car_bench(x, y), (1.7, 0.56, 1.1), "fabric_blue"), 0.9),
        ("taplo", _new(lambda x, y: [V.car_dash(x, y - 1.1), V.car_wheel(x + 0.45, y - 0.52, 0.95), V.car_console(x, y - 1.1)], (1.8, 0.6, 0.8), "black"), 1.0),
    ]),
    ("6. Đồ trang trí và đồ nhỏ", 4.0, 3.5, 3.0, [
        ("coc", _stand(lambda m, x, y, h: (m.cup(x - 0.12, y, h), m.cup(x + 0.10, y + 0.04, h, "plastic_blue"))), 0.45),
        ("chai", _stand(lambda m, x, y, h: m.bottle(x, y, h)), 0.45),
        ("lon", _stand(_cans), 0.45),
        ("ly", _stand(lambda m, x, y, h: m.tumbler(x, y, h)), 0.45),
        ("giay", _stand(lambda m, x, y, h: (m.shoes(x - 0.08, y, 4, "leather_black", h), m.shoes(x + 0.08, y + 0.03, -10, "leather_black", h)), 0.3), 0.45),
        ("aoquan", lambda m, x, y: m.clothes(x, y, "fabric_blue"), 0.45),
        ("soracnho", lambda m, x, y: m.trash_bin(x, y), 0.18),
        ("tuirac", lambda m, x, y: m.trash_bag(x, y), 0.32),
        ("giayto", _stand(lambda m, x, y, h: m.paper(x, y, h, 20, 3, 5)), 0.45),
        ("giayvo", lambda m, x, y: [m.crumpled(x + dx, y + dy, 0, k) for k, (dx, dy) in enumerate(((-0.2, 0), (0.05, 0.1), (0.2, -0.1)))], 0.3),
        ("apphich_a", on_wall(lambda m, x, y: m.poster(x, y, 1.65, 0, 0.9, 1.2, "poster_a")), 0.5),
        ("apphich_b", on_wall(lambda m, x, y: m.poster(x, y, 1.65, 0, 1.4, 1.0, "poster_b")), 0.7),
        ("apphich_c", on_wall(lambda m, x, y: m.poster(x, y, 1.65, 0, 0.9, 0.6, "poster_c")), 0.5),
        ("day", lambda m, x, y: m.cable(x - 0.8, y, x + 0.8, y), 0.8),
        ("voi", _stand(_tap, 0.92), 0.45),
        ("xaphong", _stand(_soap, 0.92), 0.45),
        ("gattan", _stand(_ashtray, 0.5), 0.45),
        ("khunganh", _stand(_photo, 0.5), 0.45),
        ("dienthoai", _stand(_new(lambda x, y, h: V.phone(x, y, h, 20), (0.08, 0.16, 0.015), "screen_glow")), 0.45),
        ("maybandt", _stand(_new(lambda x, y, h: V.desk_phone(x, y, h), (0.12, 0.2, 0.1), "black")), 0.45),
        ("dtcongcong", on_wall(_new(lambda x, y: V.pay_phone(x, y, 1.4), (0.1, 0.35, 0.55), "screen_glow", -0.175, 1.125)), 0.2),
        ("dao", _stand(_new(lambda x, y, h: V.knife(x, y + 0.1, h + 0.03), (0.05, 0.5, 0.04), "metal")), 0.45),
        ("hoptrangsuc", _stand(_new(lambda x, y, h: V.jewel_box(x, y, h), (0.14, 0.10, 0.06), "fabric_red")), 0.45),
        ("nuochoa", _stand(_new(lambda x, y, h: [V.perfume(x + dx, y, h, hh, m) for dx, hh, m in ((-0.12, 0.12, "plastic_red"), (0, 0.16, "plastic_blue"), (0.12, 0.10, "plastic_teal"))], (0.06, 0.06, 0.16), "plastic_red")), 0.45),
        ("vetmau", on_wall(_new(lambda x, y: V.splat(x, y, 1.4, 0, 0.9, 0.5, 2), (0.8, 0.02, 0.5), "blood", -0.01, 1.15)), 0.5),
    ]),
]


def measure(before):
    """Triangles and outer box of the meshes made since `before`, without walls and colliders."""
    bpy.context.view_layer.update()
    lo, hi, tris = Vector((1e9,) * 3), Vector((-1e9,) * 3), 0
    for o in bpy.data.objects:
        if o.type != "MESH" or o.name in before or o.name.startswith("Wall") or "-colonly" in o.name:
            continue
        tris += sum(len(p.vertices) - 2 for p in o.data.polygons)
        for v in o.data.vertices:
            p = o.matrix_world @ v.co
            lo, hi = Vector(map(min, lo, p)), Vector(map(max, hi, p))
    return tris, hi - lo, lo, hi


def label(text, x, y, z, size):
    P.CFG["labels"].append({"text": text, "pos": [x, z, -y], "size": size})


C.init(ROOT, "prop_gallery")
P.reset()
P.CFG["labels"] = []
boxes, cursor, missing, tall = {}, 0.0, [], 0.0
for g, (title, front, back, wall_h, items) in enumerate(GROUPS, 1):
    y_new = cursor + front
    y_old = y_new + back + front
    cursor = y_old + back
    if ONLY and g not in ONLY:
        continue
    big, x, totals = g in (4, 5), 0.0, [0, 0]
    for name, build, half in items:
        bay = max(2 * half + 2.6, 3.4) + (1.4 if big else 0)
        x += bay / 2
        row = {}
        for y, module in ((y_new, V), (y_old, P)):
            P.slab(x - bay / 2, y - front, x + bay / 2, y + back, -0.2, 0.0, "floor_concrete", tile=2.0)
            P.slab(x - bay / 2, y + back - 0.1, x + bay / 2, y + back, 0.0, wall_h, "wall_white", tile=2.0, name="Wall")
            before = {o.name for o in bpy.data.objects}
            try:
                build(module, x, y)
            except AttributeError as err:
                if module is not V:
                    raise
                missing.append("%s (%s)" % (name, err))
                continue
            row[module] = measure(before)
            P.person(x - half - 0.75, y + 0.35, 0, "cloth_dark", "cloth_dark", scale=0.9876)
            bpy.context.view_layer.update()
            tall = max([tall] + [(o.matrix_world @ v.co).z for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("person") for v in o.data.vertices])
            if big:
                P.light((x - 3.0, y - 7.0, 6.5), (1.0, 0.97, 0.92), 3.4, 17.0)
                P.light((x + 3.0, y + 5.5, 5.5), (0.92, 0.95, 1.0), 1.5, 12.0)
            else:
                P.light((x - 1.2, y - 2.2, 2.7), (1.0, 0.97, 0.92), 1.9, 6.0)
                P.light((x + 1.3, y + 2.2, 2.5), (0.92, 0.95, 1.0), 1.0, 5.0)
            label(("" if module is V else "cũ: ") + name, x, y + back - 0.14, 0.30, 0.16 if not big else 0.3)
        bpy.context.view_layer.update()
        C.merge_static()                     # bay by bay: joining thousands of loose parts at the end takes minutes
        x += bay / 2
        if V not in row:
            continue
        (a, sa, la, ha), (b, sb, lb, hb) = row[P], row[V]
        shift = Vector((0, y_old - y_new, 0))
        totals = [totals[0] + a, totals[1] + b]
        d = [tuple(round(c * 100, 1) for c in q) for q in (lb - la + shift, hb - ha + shift)]
        print("ITEM %d %-11s cu %5d moi %5d | moi %.2f x %.2f x %.2f | lech cm thap %s cao %s" % (g, name, a, b, *sb, *d))
        boxes[name] = {"g": g, "moi": [list(lb), list(hb)], "cu": [list(la), list(ha)], "half": half}
    print("TONG %d cu %d moi %d" % (g, *totals))
    for y, tag in ((y_new, title), (y_old, title + " (bản cũ)")):
        for k in range(0, int(x), 24):
            label(tag, k + 3.0, y + back - 0.14, wall_h - 0.45, 0.4)
if missing:
    print("THIEU", missing)
print("NGUOI cao %.3f m" % tall)
P.env(bg=(0.16, 0.16, 0.17), ambient=(0.75, 0.75, 0.78))
P.spawn(1.0, 1.5, look=(4, 5))
P.CFG.update({"title": "Phòng mẫu đồ vật", "glb": "res://assets/models/prop_gallery.glb"})
bpy.context.view_layer.update()
C.merge_static()
C.stats()
C.export_glb()
C.save_blend()
os.makedirs(os.path.join(ROOT, "blender", "previews", "gallery"), exist_ok=True)
with open(os.path.join(ROOT, "blender", "previews", "gallery", "items.json"), "w", encoding="utf-8") as fh:
    json.dump(boxes, fh)
SCENE = '''[gd_scene load_steps=2 format=3]

[ext_resource type="Script" path="res://scripts/test/prop_gallery.gd" id="1"]

[node name="PropGallery" type="Node3D"]
script = ExtResource("1")
config_path = "res://data/test/%s.json"
'''
WARM = {k: {"color": [1.0, 0.86, 0.66], "energy": v["energy"] * 0.3, "range": v["range"]} for k, v in P.CFG["lights"].items()}
for name, change in (("prop_gallery", {}), ("prop_gallery_l03", {"bg": [0.03, 0.04, 0.08], "ambient": [0.34, 0.35, 0.40], "lights": WARM})):
    for folder, text, ext in (("data", json.dumps({**P.CFG, **change}, ensure_ascii=False, indent=1), "json"), ("scenes", SCENE % name, "tscn")):
        path = os.path.join(ROOT, folder, "test", name + "." + ext)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
