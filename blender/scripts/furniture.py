"""
Props with real silhouettes, built from shapes.py. Loaded at the end of props.py, so locations keep calling
P.sofa(...), P.chair(...). Import props, never this file directly.

Conventions (docs/ART-BIBLE.md): front faces local -Y at yaw 0, metres, pivot on the floor.
Collision: soft or thin props use an invisible box (f.hit), not their own mesh.
"""
import math
import random

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.geometry import tessellate_polygon

import common as C
import props as P
import shapes as S
from props import F, M, light

PI = math.pi


# ------------------------------------------------------------------ furniture wood: grain, no plank seams
def _grain(base, seed, depth=0.13):
    r = np.random.default_rng(seed)
    xx, yy = C.grid()
    warp = (C.smooth(r, 32) - 0.5) * 9
    u = xx + warp
    g = 0.5 * np.sin(2 * PI * u / 32) + 0.3 * np.sin(2 * PI * u / 12.8 + 1.3) + 0.2 * np.sin(2 * PI * u / 5.33 + 0.4)
    streak = np.repeat(r.normal(0, 0.03, (1, C.SIZE)), C.SIZE, 0)
    return C.col(base)[None, None, :] * (1 + g * depth * 0.5 + streak)[:, :, None]


P.LIB["wood_dark"] = lambda: _grain((0.31, 0.19, 0.12), 140)
P.LIB["wood_light"] = lambda: _grain((0.70, 0.52, 0.34), 141)
P.LIB["wood_red"] = lambda: _grain((0.48, 0.23, 0.16), 142)
P.LIB["wood_oak"] = lambda: _grain((0.66, 0.49, 0.32), 214)
P.LIB["cardboard"] = lambda: C.tex_flat((0.62, 0.46, 0.30), 230, 0.03)
P.LIB["leaf_dark"] = lambda: C.tex_flat((0.13, 0.33, 0.16), 231, 0.05)
P.LIB["ceramic"] = lambda: C.tex_flat((0.90, 0.90, 0.88), 232, 0.008)


def _legs(f, w, d, h, r, mat, splay=0.03, inset=0.06, seg=6):
    """Four turned legs, thinner at the foot and leaning slightly outwards."""
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * (w / 2 - inset), sy * (d / 2 - inset)
            f.add("leg%d%d" % (sx, sy), S.tube([(x, y, h), (x + sx * splay, y + sy * splay, 0)], r, seg, r * 0.6),
                  (0, 0, 0), mat)


def _handle(f, n, p, length=0.18, r=0.008, vertical=False, mat="metal"):
    """Bar handle standing off a front face (front = -Y)."""
    x, y, z = p
    a = (0, 0, length / 2) if vertical else (length / 2, 0, 0)
    path = [(x - a[0], y, z - a[2]), (x - a[0], y - 0.03, z - a[2]), (x + a[0], y - 0.03, z + a[2]), (x + a[0], y, z + a[2])]
    f.add(n, S.tube(path, r, 5), (0, 0, 0), mat)


def _panel(f, n, w, h, p, mat, inner=None, t=0.022, rail=0.07):
    """Framed door or drawer front: four rails around a recessed panel (front = -Y)."""
    x, y, z = p
    rail = min(rail, w * 0.22, h * 0.3)
    parts = [S.move(S.box((rail, t, h), 0.005), (-w / 2 + rail / 2, 0, 0)), S.move(S.box((rail, t, h), 0.005), (w / 2 - rail / 2, 0, 0)),
             S.move(S.box((w - 2 * rail, t, rail), 0.005), (0, 0, h / 2 - rail / 2)),
             S.move(S.box((w - 2 * rail, t, rail), 0.005), (0, 0, -h / 2 + rail / 2))]
    f.add(n, S.join(*parts), (x, y, z), mat)
    f.add(n + "in", S.box((w - 2 * rail + 0.004, t * 0.4, h - 2 * rail + 0.004)), (x, y + t * 0.3, z), inner or mat)


# ------------------------------------------------------------------ wall fittings
def door(x, y, yaw=0.0, w=0.9, h=2.1, mat="wood_dark", z=0.0, trim="wood_light",
         ident=None, hinge=-1, angle=90.0, locked=False, to_scene="", prompt="[E] Mở cửa", glass=None):
    """Without ident: a closed door that never moves. With ident it opens in the game (scripts/interaction/door.gd): the
    leaf hangs on a marker door_<ident> placed on the hinge, and its settings go to "doors" in the location JSON.
    hinge: -1 = left jamb seen from the front (-Y), 1 = right. angle: degrees when open, counter-clockwise from above.
    glass: material of a pane that fills the leaf; mat is then the slim frame around it, with a bar handle on each side."""
    f = F((x, y, z), yaw, "door")
    leaf = []
    for sx in (-1, 1):
        f.add("j%d" % sx, S.box((0.08, 0.17, h + 0.08), 0.012), (sx * (w / 2 + 0.035), 0, (h + 0.08) / 2), trim)
        f.add("pl%d" % sx, S.box((0.10, 0.19, 0.16), 0.012), (sx * (w / 2 + 0.035), 0, 0.08), trim)
    f.add("hd", S.box((w + 0.20, 0.19, 0.09), 0.018), (0, 0, h + 0.05), trim)
    # the leaf ends 1 cm inside the frame on three sides: no slit to see through
    hw = w - 0.02
    if glass:
        ww, hh, b, foot = w + 0.01, h + 0.015, 0.075, 0.16
        bars = [S.move(S.box((b, 0.044, hh)), (sx * (ww - b) / 2, 0, hh / 2)) for sx in (-1, 1)]
        bars += [S.move(S.box((ww - 2 * b, 0.044, foot)), (0, 0, foot / 2)), S.move(S.box((ww - 2 * b, 0.044, b)), (0, 0, hh - b / 2))]
        leaf.append(f.add("slab", S.join(*bars), (0, 0, 0), mat))
        leaf.append(f.add("pane", S.box((ww - 2 * b + 0.01, 0.012, hh - foot - b + 0.01)), (0, 0, (hh + foot - b) / 2), glass, ao=False))
        for sy in (-1, 1):
            x = -hinge * (hw / 2 - 0.05)
            leaf.append(f.add("knob%d" % sy, S.tube([(x, sy * 0.02, 0.85), (x, sy * 0.065, 0.87), (x, sy * 0.065, 1.23), (x, sy * 0.02, 1.25)], 0.013, 6), (0, 0, 0), "chrome"))
        if ident is None:
            f.hit("c", (ww, 0.05, hh), (0, 0, hh / 2))
    else:
        leaf.append(f.add("slab", S.box((w + 0.01, 0.036, h + 0.015)), (0, 0, (h + 0.015) / 2), mat, collide=ident is None))
    for sy in (-1, 1) if not glass else ():
        for i, (z0, z1) in enumerate(((0.12, 0.88), (1.08, h - 0.14))):
            for sx in (-1, 1):
                pw = hw / 2 - 0.14
                leaf.append(f.add("p%d%d%d" % (sy, i, sx), S.cushion((pw, 0.03, z1 - z0), 0.014, (0, 0, 0), (0, 0, 0)),
                                  (sx * (pw / 2 + 0.035), sy * 0.02, (z0 + z1) / 2), mat))
        knob = S.lathe([(0.032, 0), (0.032, 0.008), (0.012, 0.014), (0.012, 0.035), (0.028, 0.045), (0.030, 0.058), (0.016, 0.070)], 8)
        leaf.append(f.add("knob%d" % sy, knob, (-hinge * (w / 2 - 0.09), sy * 0.018, 1.0), "metal", rot=(-sy * PI / 2, 0, 0)))
    if ident is not None:
        name = "door_" + ident
        _hang(name, leaf, f.w((hinge * hw / 2, 0, 0)), math.radians(yaw))
        P.CFG["doors"][name] = {"locked": locked, "angle": angle, "to_scene": to_scene, "prompt": prompt,
                                "hinge": hinge, "width": round(w - 0.005, 3), "height": round(h + 0.015, 3)}


def _hang(name, parts, loc, yaw):
    """Join the parts of a door leaf per material and parent them to a marker on the hinge."""
    marker = C.add_marker(name, loc)
    marker.rotation_euler = (0, 0, yaw)
    inverse = Matrix.LocRotScale(Vector(loc), marker.rotation_euler, None).inverted()
    groups = {}
    for o in parts:
        groups.setdefault(o.data.materials[0].name, []).append(o)
    for objs in groups.values():
        if len(objs) > 1:
            with bpy.context.temp_override(active_object=objs[0], object=objs[0], selected_objects=objs, selected_editable_objects=objs):
                bpy.ops.object.join()
        objs[0].parent = marker
        objs[0].matrix_parent_inverse = inverse
        objs[0]["keep"] = True


def window(x, y, z, yaw=0.0, w=1.6, h=1.2, glow="sky_glow", trim="wood_light"):
    f = F((x, y, z), yaw, "win")
    if glow is None:            # clear pane: nothing drawn, the view behind it shows, but nobody climbs through
        f.hit("glass", (w, 0.10, h), (0, 0, h / 2))
    else:
        f.add("glass", S.box((w, 0.02, h)), (0, 0, h / 2), glow, ao=False)
    for sx in (-1, 1):
        f.add("fr%d" % sx, S.box((0.08, 0.15, h + 0.1), 0.012), (sx * w / 2, 0, h / 2), trim)
    f.add("top", S.box((w + 0.20, 0.17, 0.09), 0.018), (0, 0, h + 0.03), trim)
    f.add("sill", S.box((w + 0.26, 0.26, 0.045), 0.014), (0, 0, -0.01), trim)
    f.add("apron", S.box((w + 0.10, 0.16, 0.07), 0.012), (0, 0, -0.065), trim)
    n = 2 if w < 2.4 else 3
    for i in range(1, n):
        f.add("mv%d" % i, S.box((0.045, 0.07, h), 0.012), (-w / 2 + w * i / n, 0, h / 2), trim)
    f.add("mh", S.box((w, 0.07, 0.045), 0.012), (0, 0, h * 0.55), trim)


def hang_lamp(x, y, z_top, drop=1.0, color=(1.0, 0.8, 0.5), energy=1.2, rng=6.0):
    f = F((x, y, 0), 0, "hang")
    z = z_top - drop
    f.add("rose", S.lathe([(0.055, -0.03), (0.05, -0.008), (0.03, 0)], 8), (0, 0, z_top), "metal_dark")
    f.add("cord", S.tube([(0, 0, z_top), (0, 0, z + 0.12)], 0.012, 4), (0, 0, 0), "black")
    dome = [(0.235, -0.13), (0.25, -0.125), (0.24, -0.06), (0.19, 0.03), (0.11, 0.085), (0.045, 0.105), (0.035, 0.16), (0.012, 0.175)]
    f.add("shade", S.lathe(dome, 12), (0, 0, z), "metal_dark")
    f.add("bulb", S.lathe([(0.02, -0.19), (0.055, -0.165), (0.06, -0.13), (0.05, -0.115)], 8), (0, 0, z), "lamp_glow", ao=False)
    light((x, y, z - 0.35), color, energy, rng)


def floor_lamp(x, y, h=1.65, mat="metal_dark"):
    f = F((x, y, 0), 0, "flamp")
    f.add("base", S.lathe([(0.15, 0), (0.15, 0.015), (0.12, 0.03), (0.025, 0.05), (0.013, 0.09), (0.013, h - 0.1)], 10), (0, 0, 0), mat)
    f.add("shade", S.lathe([(0.21, -0.14), (0.215, -0.13), (0.15, 0.14), (0.14, 0.15)], 12), (0, 0, h), "lamp_glow", ao=False)


# ------------------------------------------------------------------ tables and seats
def table(x, y, yaw=0.0, w=1.2, d=0.7, h=0.75, mat="wood_light", leg="wood_dark", rnd=False):
    f = F((x, y, 0), yaw, "table")
    if rnd:
        R = w / 2
        f.add("top", S.lathe([(R - 0.03, h - 0.045), (R, h - 0.028), (R, h - 0.012), (R - 0.012, h)], 16), (0, 0, 0), mat)
        b = min(0.36, R * 0.62)
        f.add("stem", S.lathe([(0.05, 0.05), (0.06, 0.12), (0.032, 0.24), (0.03, h * 0.62), (0.055, h * 0.80), (R * 0.34, h - 0.045)], 8), (0, 0, 0), leg)
        for i in range(4):
            a = i * PI / 2 + PI / 4
            c, s = math.cos(a), math.sin(a)
            f.add("ft%d" % i, S.tube([(0, 0, 0.13), (c * b * 0.55, s * b * 0.55, 0.085), (c * b, s * b, 0.022)], 0.030, 5, 0.020), (0, 0, 0), leg)
        f.hit("c", (w * 0.8, w * 0.8, h), (0, 0, h / 2))
        return
    f.add("top", S.cushion((w, d, 0.042), 0.018, (0, 0, 0), (0, 0, 0)), (0, 0, h - 0.021), mat)
    ap = 0.07 if h > 0.55 else 0.05
    for sy in (-1, 1):
        f.add("ax%d" % sy, S.box((w - 0.18, 0.022, ap)), (0, sy * (d / 2 - 0.075), h - 0.042 - ap / 2), leg)
    for sx in (-1, 1):
        f.add("ay%d" % sx, S.box((0.022, d - 0.18, ap)), (sx * (w / 2 - 0.075), 0, h - 0.042 - ap / 2), leg)
    _legs(f, w, d, h - 0.04, 0.034 if w < 2 else 0.045, leg, 0.022, 0.075)
    f.hit("c", (w, d, h), (0, 0, h / 2))


def chair(x, y, yaw=0.0, mat="wood_dark", seat="fabric_red", back_h=0.5):
    f = F((x, y, 0), yaw, "chair")
    f.add("frame", S.box((0.41, 0.40, 0.035), 0.01, (1.0, 1.0)), (0, 0, 0.425), mat)
    f.add("seat", S.cushion((0.42, 0.41, 0.055), 0.024, (0.012, 0.012, 0.018), (1, 1, 0)), (0, -0.005, 0.465), seat)
    top = 0.47 + back_h
    for sx in (-1, 1):
        # back leg and back post are one bent rod
        f.add("post%d" % sx, S.tube([(sx * 0.185, 0.235, 0), (sx * 0.175, 0.185, 0.25), (sx * 0.172, 0.18, 0.46),
                                     (sx * 0.180, 0.215, 0.46 + back_h * 0.55), (sx * 0.185, 0.270, top)], 0.018, 6, 0.014), (0, 0, 0), mat)
        f.add("fl%d" % sx, S.tube([(sx * 0.165, -0.155, 0.43), (sx * 0.185, -0.185, 0)], 0.021, 6, 0.012), (0, 0, 0), mat)
        f.add("st%d" % sx, S.tube([(sx * 0.176, -0.172, 0.17), (sx * 0.180, 0.205, 0.17)], 0.010, 5), (0, 0, 0), mat)
    f.add("sm", S.tube([(-0.178, 0.02, 0.17), (0.178, 0.02, 0.17)], 0.010, 5), (0, 0, 0), mat)

    def rail(z0, z1, y0, y1):
        def fn(u, v):
            s = 2 * u - 1
            return (s * 0.185, y0 + (y1 - y0) * v + 0.035 * (1 - s * s), z0 + (z1 - z0) * v + 0.018 * (1 - s * s) * v)
        return S.sheet(fn, 4, 1, 0.018)

    f.add("r1", rail(top - 0.13, top + 0.005, 0.245, 0.272), (0, 0, 0), mat)
    f.add("r2", rail(0.46 + back_h * 0.36, 0.46 + back_h * 0.50, 0.198, 0.212), (0, 0, 0), mat)
    f.hit("c", (0.40, 0.40, 0.46), (0, 0, 0.23))


def office_chair(x, y, yaw=0.0, mat="fabric_grey"):
    f = F((x, y, 0), yaw, "ochair")
    for i in range(5):
        a = i * 2 * PI / 5 + PI / 2
        c, s = math.cos(a), math.sin(a)
        f.add("sp%d" % i, S.tube([(c * 0.03, s * 0.03, 0.125), (c * 0.17, s * 0.17, 0.10), (c * 0.29, s * 0.29, 0.072)], 0.026, 5, 0.016), (0, 0, 0), "metal_dark")
        f.add("cw%d" % i, S.move(S.lathe([(0.018, -0.022), (0.029, -0.018), (0.029, 0.018), (0.018, 0.022)], 7), rot=(0, PI / 2, a + PI / 2)),
              (c * 0.29, s * 0.29, 0.030), "black")
    f.add("post", S.lathe([(0.042, 0.09), (0.042, 0.24), (0.024, 0.25), (0.024, 0.42), (0.09, 0.44)], 8), (0, 0, 0), "metal_dark")
    f.add("seat", S.cushion((0.50, 0.49, 0.085), 0.038, (0.012, 0.012, 0.012), (1, 2, 0), sag=0.022), (0, -0.01, 0.485), mat)

    def back(u, v):
        s = 2 * u - 1
        width = 0.215 + 0.030 * math.sin(PI * min(1, v * 1.15))
        return (s * width * (1 - 0.16 * v ** 5), 0.250 - 0.065 * s * s - 0.035 * math.sin(PI * v) + 0.10 * v, 0.60 + 0.56 * v - 0.030 * v * s * s)

    f.add("back", S.sheet(back, 4, 5, -0.045), (0, 0, 0), mat)
    f.add("arm", S.tube([(0, 0.12, 0.44), (0, 0.29, 0.46), (0, 0.33, 0.58), (0, 0.325, 0.80)], 0.022, 5), (0, 0, 0), "metal_dark")
    for sx in (-1, 1):
        f.add("as%d" % sx, S.tube([(sx * 0.20, 0.02, 0.45), (sx * 0.285, 0.02, 0.47), (sx * 0.290, 0.02, 0.655)], 0.015, 5), (0, 0, 0), "metal_dark")
        f.add("ap%d" % sx, S.cushion((0.062, 0.25, 0.030), 0.014, (0, 0, 0.004), (0, 1, 0)), (sx * 0.290, -0.01, 0.668), "black")
    f.hit("c", (0.46, 0.46, 0.5), (0, 0, 0.25))


def stool(x, y, mat="plastic_blue", h=0.42, r=0.17):
    f = F((x, y, 0), 0, "stool")
    f.add("seat", S.lathe([(r * 0.90, h - 0.030), (r, h - 0.012), (r, h + 0.008), (r * 0.90, h + 0.022), (r * 0.45, h + 0.014)], 12), (0, 0, 0), mat)
    leg = mat if mat.startswith("plastic") and h < 0.5 else "metal_dark"
    for i in range(4):
        a = i * PI / 2 + PI / 4
        c, s = math.cos(a), math.sin(a)
        f.add("leg%d" % i, S.tube([(c * r * 0.68, s * r * 0.68, h - 0.02), (c * r * 1.06, s * r * 1.06, 0)], 0.017, 5, 0.013), (0, 0, 0), leg)
    hz = h * 0.36
    rr = r * (0.68 + 0.38 * (1 - 0.36))
    pts = [(math.cos(i * PI / 2 + PI / 4) * rr, math.sin(i * PI / 2 + PI / 4) * rr, hz) for i in range(5)]
    for i in range(4):
        f.add("rg%d" % i, S.tube([pts[i], pts[i + 1]], 0.008, 4), (0, 0, 0), leg)
    f.hit("c", (r * 1.7, r * 1.7, h), (0, 0, h / 2))


def bench(x, y, yaw=0.0):
    f = F((x, y, 0), yaw, "bench")
    for i in range(4):
        f.add("s%d" % i, S.box((1.5, 0.088, 0.032), 0.010), (0, -0.165 + i * 0.105, 0.445 - (0.012 if i in (1, 2) else 0)), "wood_light")
    for i, (yy, zz) in enumerate(((0.235, 0.60), (0.262, 0.71), (0.290, 0.82))):
        f.add("b%d" % i, S.box((1.5, 0.028, 0.088), 0.010), (0, yy, zz), "wood_light", rot=(-0.24, 0, 0))
    for sx in (-1, 1):
        x0 = sx * 0.60
        f.add("fr%d" % sx, S.tube([(x0, 0.30, 0), (x0, 0.225, 0.20), (x0, 0.215, 0.42), (x0, 0.262, 0.62), (x0, 0.325, 0.88)], 0.024, 6), (0, 0, 0), "metal_dark")
        f.add("ff%d" % sx, S.tube([(x0, -0.25, 0), (x0, -0.19, 0.20), (x0, -0.18, 0.40), (x0, 0.215, 0.415)], 0.024, 6), (0, 0, 0), "metal_dark")
        f.add("ar%d" % sx, S.tube([(x0, -0.18, 0.40), (x0, -0.235, 0.56), (x0, -0.17, 0.645), (x0, 0.05, 0.655), (x0, 0.27, 0.655)], 0.020, 6), (0, 0, 0), "metal_dark")
    f.hit("c", (1.5, 0.5, 0.46), (0, 0, 0.23))


def sofa(x, y, yaw=0.0, w=1.9, mat="fabric_blue"):
    f = F((x, y, 0), yaw, "sofa")
    aw = 0.19
    inner = w - 2 * aw
    f.add("base", S.cushion((w - 0.06, 0.80, 0.24), 0.045, (0, 0.012, 0), (0, 0, 0)), (0, 0.01, 0.215), mat)
    # back frame leans back and rolls over at the top
    bk = [(0.16, 0.12), (0.41, 0.12), (0.435, 0.40), (0.455, 0.72), (0.435, 0.815), (0.375, 0.850), (0.305, 0.825), (0.270, 0.74), (0.215, 0.42)]
    f.add("back", S.prism(bk, w - 0.10, 0.045), (0, 0, 0), mat)
    # rolled arms
    am = [(-0.385, 0.11), (0.38, 0.11), (0.40, 0.66), (0.30, 0.675), (-0.20, 0.625), (-0.34, 0.600), (-0.415, 0.530), (-0.405, 0.42)]
    for sx in (-1, 1):
        f.add("arm%d" % sx, S.prism(am, aw, 0.060), (sx * (w / 2 - aw / 2), 0, 0), mat)
    n = 3 if inner > 1.75 else 2
    cw = inner / n
    for i in range(n):
        cx = -inner / 2 + cw * (i + 0.5)
        f.add("sc%d" % i, S.cushion((cw - 0.008, 0.62, 0.165), 0.055, (0.004, 0.022, 0.030), (2, 2, 0)), (cx, -0.095, 0.410), mat)
        f.add("bc%d" % i, S.cushion((cw - 0.014, 0.17, 0.42), 0.060, (0.004, 0.040, 0.018), (2, 0, 2)), (cx, 0.215, 0.690), mat, rot=(-0.17, 0, 0))
    for sx in (-1, 1):
        for yy in (-0.33, 0.33):
            f.add("ft%d%d" % (sx, int(yy * 10)), S.lathe([(0.020, 0), (0.032, 0.10)], 6), (sx * (w / 2 - 0.12), yy, 0), "wood_dark")
    f.hit("s", (w, 0.80, 0.46), (0, 0, 0.23))
    f.hit("b", (w, 0.24, 0.85), (0, 0.32, 0.425))


def armchair(x, y, yaw=0.0, mat="fabric_blue"):
    sofa(x, y, yaw, 0.95, mat)


def bed(x, y, yaw=0.0, w=1.6, l=2.0, sheet="fabric_purple", quilt="fabric_red", frame="wood_dark", made=True):
    f = F((x, y, 0), yaw, "bed")
    for sx in (-1, 1):
        f.add("rail%d" % sx, S.box((0.035, l, 0.16), 0.012), (sx * (w / 2 + 0.022), 0, 0.255), frame)
    f.add("foot", S.box((w + 0.10, 0.04, 0.22), 0.014), (0, -l / 2 - 0.02, 0.27), frame)
    f.add("slat", S.box((w, l, 0.05)), (0, 0, 0.22), frame)
    _legs(f, w + 0.08, l + 0.06, 0.20, 0.040, frame, 0.0, 0.06)

    def head(u, v):
        s = 2 * u - 1
        return (s * (w / 2 + 0.06), l / 2 + 0.075 + 0.05 * v, 0.20 + (0.78 + 0.12 * (1 - s * s) - 0.10 * abs(s) ** 6) * v)

    f.add("head", S.sheet(head, 8, 2, 0.05), (0, 0, 0), frame)
    for i in (-1, 1):
        f.add("hp%d" % i, S.cushion((w / 2 - 0.12, 0.03, 0.36), 0.014, (0, 0.012, 0), (1, 0, 1)), (i * w / 4, l / 2 + 0.045, 0.74), frame, rot=(-0.06, 0, 0))
    f.add("mat", S.cushion((w - 0.02, l - 0.02, 0.24), 0.075, (0.012, 0.012, 0.022), (2, 2, 0)), (0, 0, 0.365), sheet)
    top = 0.505
    rr = random.Random(int(abs(x * 31 + y * 17) * 10))
    ph = [rr.uniform(0, 6.28) for _ in range(4)]

    def cover(y0, y1, drop, wave, puff):
        """Quilt that lies on the mattress and hangs over both sides and the foot."""
        half = w / 2 + 0.035

        def fn(u, v):
            span = 2 * (half + drop)
            s = -span / 2 + span * u
            yy = y0 + (y1 - y0) * v
            k = max(0.0, abs(s) - half + 0.05)
            sag = 0.0 if k <= 0 else min(k, 0.05) ** 2 * 8 + max(0.0, k - 0.05)
            xx = math.copysign(min(abs(s), half + 0.012 * math.sin(yy * 11 + ph[0]) * min(1, k * 8)), s)
            fold = wave * (math.sin(s * 6 + yy * 4 + ph[1]) + 0.7 * math.sin(yy * 9 - s * 3 + ph[2])) * (1 - min(1, k * 6))
            over = max(0.0, (-l / 2 - 0.01) - yy)
            if over > 0:
                yy = -l / 2 - 0.045
            return (xx, yy, top + puff - sag - over + fold)
        return fn

    if made:
        f.add("quilt", S.sheet(cover(l * 0.20, -l / 2 - 0.20, 0.20, 0.007, 0.035), 12, 9, 0.030), (0, 0, 0), quilt)
        f.add("fold", S.cushion((w + 0.07, 0.20, 0.05), 0.022, (0, 0, 0.006), (3, 0, 0)), (0, l * 0.20, top + 0.035), sheet)
    else:
        f.add("quilt", S.sheet(cover(l * 0.02, -l / 2 - 0.12, 0.17, 0.016, 0.050), 12, 9, 0.035), (0, 0, 0), quilt)

        def roll(u, v):
            a = PI * 1.25 * v
            return ((u - 0.5) * (w * 0.98) + 0.05 * math.sin(v * 3 + ph[3]), l * 0.05 - 0.13 * math.cos(a) + 0.05 * math.sin(u * 5 + ph[0]),
                    top + 0.045 + 0.085 * math.sin(a) * (0.75 + 0.35 * math.sin(u * 7 + ph[1])))
        f.add("roll", S.sheet(roll, 10, 5, 0.03), (0, 0, 0), quilt)
    for i, sx in enumerate((-1, 1)):
        f.add("pl%d" % i, S.pillow(min(0.66, w * 0.42), 0.42, 0.17), (sx * w * 0.235, l / 2 - 0.27, top + 0.055), "cloth_white",
              rot=(0.16, 0, 0.05 * sx if made else 0.22 * sx))
    f.hit("c", (w, l, 0.5), (0, 0, 0.25))


# ------------------------------------------------------------------ storage
def shelf(x, y, yaw=0.0, w=1.0, h=1.9, d=0.32, mat="wood_dark", books=True, seed=1):
    f = F((x, y, 0), yaw, "shelf")
    for sx in (-1, 1):
        f.add("s%d" % sx, S.box((0.032, d, h - 0.05), 0.006), (sx * w / 2, 0, (h - 0.05) / 2), mat)
    f.add("cor", S.box((w + 0.10, d + 0.05, 0.045), 0.014), (0, -0.01, h - 0.03), mat)
    f.add("kick", S.box((w - 0.03, 0.02, 0.07)), (0, -d / 2 + 0.035, 0.035), mat)
    f.box("back", (w, 0.015, h - 0.06), (0, d / 2 - 0.008, h / 2 - 0.02), mat)
    rnd = random.Random(seed)
    levels = [0.08 + i * (h - 0.13) / 4 for i in range(4)]
    gap = (h - 0.13) / 4
    cols = ("fabric_red", "fabric_blue", "fabric_beige", "fabric_green", "leather_brown", "cloth_dark")
    for i, z in enumerate(levels):
        f.add("b%d" % i, S.box((w - 0.03, d - 0.02, 0.026), 0.005), (0, 0, z), mat)
        if not books:
            continue
        zt, bx, end = z + 0.013, -w / 2 + 0.03, w / 2 - 0.05
        while bx < end - 0.03:
            pick = rnd.random()
            if pick < 0.10 and end - bx > 0.26:           # a flat stack
                zz = zt
                for k in range(rnd.randint(2, 4)):
                    t = rnd.uniform(0.024, 0.045)
                    f.box("f%d_%d_%d" % (i, int(bx * 100), k), (0.21, 0.15, t), (bx + 0.12, -0.02, zz + t / 2), rnd.choice(cols), bevel=0, rot=(0, 0, rnd.uniform(-0.2, 0.2)))
                    zz += t
                bx += 0.26
            elif pick < 0.17 and end - bx > 0.16:         # a small vase
                f.add("v%d_%d" % (i, int(bx * 100)), S.lathe([(0.030, 0), (0.052, 0.05), (0.045, 0.10), (0.018, 0.14), (0.026, 0.17)], 8), (bx + 0.08, -0.02, zt), rnd.choice(("ceramic", "wood_red", "plastic_teal")))
                bx += 0.17
            else:
                bw, bh = rnd.uniform(0.020, 0.052), min(gap - 0.06, rnd.uniform(0.19, 0.30))
                lean = 0.0 if rnd.random() < 0.85 else rnd.uniform(0.12, 0.2)
                f.box("k%d_%d" % (i, int(bx * 1000)), (bw, d * rnd.uniform(0.52, 0.66), bh), (bx + bw / 2 + lean * bh / 2, -0.01, zt + bh / 2 * math.cos(lean)),
                      rnd.choice(cols), bevel=0, rot=(0, lean, 0))
                bx += bw + 0.003 + lean * bh
    f.hit("c", (w, d, h), (0, 0, h / 2))


def wardrobe(x, y, yaw=0.0, w=1.6, h=2.2, mat="wood_dark"):
    f = F((x, y, 0), yaw, "ward")
    f.box("body", (w, 0.56, h - 0.18), (0, 0.01, 0.10 + (h - 0.18) / 2), mat, bevel=0.008, bsegs=1)
    f.add("plinth", S.box((w + 0.02, 0.58, 0.07), 0.012), (0, 0, 0.10), mat)
    f.add("cor1", S.box((w + 0.05, 0.62, 0.04), 0.012), (0, 0, h - 0.075), mat)
    f.add("cor2", S.box((w + 0.11, 0.66, 0.045), 0.018), (0, 0, h - 0.03), mat)
    for sx in (-1, 1):
        for sy in (-1, 1):
            f.add("ft%d%d" % (sx, sy), S.lathe([(0.026, 0), (0.044, 0.035), (0.034, 0.075)], 7), (sx * (w / 2 - 0.08), sy * 0.21, 0), mat)
    face = "wood_light" if mat != "wood_light" else "wood_dark"
    n = 2 if w < 2.0 else 3
    dw = (w - 0.05) / n
    dh = h - 0.28
    for i in range(n):
        cx = -w / 2 + 0.025 + dw * (i + 0.5)
        _panel(f, "d%d" % i, dw - 0.012, dh, (cx, -0.283, 0.15 + dh / 2), face, face, 0.028, 0.085)
        side = 1 if i % 2 == 0 else -1
        _handle(f, "h%d" % i, (cx + side * (dw / 2 - 0.05), -0.297, h * 0.48), 0.20, 0.009, True)
    f.hit("c", (w, 0.62, h), (0, 0, h / 2))


def _worktop(w, d, z, t, holes):
    """Slab with real holes. holes: rings of points (see S.ring); a basin that starts on the same points fits exactly."""
    bm = bmesh.new()
    c = 0.012

    def rect(k, zz):
        return [(sx * (w / 2 - k), sy * (d / 2 - k), zz) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]

    def side(a, b):
        for i in range(len(a)):
            k = (i + 1) % len(a)
            bm.faces.new((a[i], a[k], b[k], b[i]))

    rims = []
    for zz, k in ((z, c), (z - t, 0.0)):
        loops = [[Vector(p) for p in rect(k, zz)]] + [[Vector((p[0], p[1], zz)) for p in hole] for hole in holes]
        vs = [[bm.verts.new(p) for p in lp] for lp in loops]
        flat = [v for lp in vs for v in lp]
        for tri in tessellate_polygon(loops):
            bm.faces.new([flat[i] for i in tri])
        rims.append(vs)
    mid = [bm.verts.new(p) for p in rect(0.0, z - c)]
    side(rims[0][0], mid)
    side(mid, rims[1][0])
    for a, b in zip(rims[0][1:], rims[1][1:]):
        side(a, b)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def _inset(bm, *holes):
    """Cut rectangles (x0, x1, z0, z1, depth) into the flat front (-Y) of a shape. Returns the shape and one panel per
    hole, which sits at the bottom of the hole on the same corner points, so no face lies on top of another."""
    front = max((fc for fc in bm.faces if fc.normal.y < -0.99), key=lambda fc: fc.calc_area())
    y = front.verts[0].co.y
    outer = list(front.verts)
    rects = [[Vector((x, y, z)) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))] for x0, x1, z0, z1, _d in holes]
    vs = [[bm.verts.new(p) for p in r] for r in rects]
    flat = outer + [v for r in vs for v in r]
    tris = tessellate_polygon([[v.co.copy() for v in outer]] + rects)
    bm.faces.remove(front)

    def face(verts, normal):
        fc = bm.faces.new(verts)
        fc.normal_update()
        if fc.normal.dot(normal) < 0:
            fc.normal_flip()

    for tri in tris:
        face([flat[i] for i in tri], Vector((0, -1, 0)))
    panels = []
    for r, hole in zip(vs, holes):
        deep = [v.co + Vector((0, hole[4], 0)) for v in r]
        inner = [bm.verts.new(p) for p in deep]
        mid = sum(deep, Vector()) / 4
        for i in range(4):
            k = (i + 1) % 4
            face((r[i], r[k], inner[k], inner[i]), mid - (deep[i] + deep[k]) / 2)
        panel = bmesh.new()
        panel.faces.new([panel.verts.new(p) for p in deep])      # wound to face -Y
        panels.append(panel)
    return [bm] + panels


def _drained(rings):
    """Bowl through the given rings. The last ring is left open and filled by a drain disc on the same points."""
    bowl, disc = bmesh.new(), bmesh.new()
    vr = [[bowl.verts.new(p) for p in r] for r in rings]
    n = len(rings[0])
    for a, b in zip(vr, vr[1:]):
        for i in range(n):
            bowl.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    disc.faces.new([disc.verts.new(p) for p in rings[-1]])
    return bowl, disc


def counter(x, y, yaw=0.0, length=2.4, d=0.62, h=0.9, mat="wood_light", top="metal", basins=()):
    """basins: local x of the wash basins let into the top."""
    f = F((x, y, 0), yaw, "counter")
    kick = 0.08 if h > 0.6 else 0.05
    base = f.box("base", (length - 0.02, d - 0.05, h - 0.04 - kick), (0, 0.02, kick + (h - 0.04 - kick) / 2), mat, bevel=0)
    f.box("kick", (length - 0.06, d - 0.12, kick), (0, 0.04, kick / 2), "black", bevel=0)
    if basins:
        bm = bmesh.new()                # open the cabinet under the holes
        bm.from_mesh(base.data)
        bmesh.ops.delete(bm, geom=[fc for fc in bm.faces if fc.normal.z > 0.9], context="FACES")
        bm.to_mesh(base.data)
        bm.free()
        holes = [S.ring(cx, -0.03, h, 0.205, 0.145, 12, 3.0) for cx in basins]
        f.add("top", _worktop(length + 0.04, d + 0.03, h, 0.045, holes), (0, 0, 0), top)
        for i, (cx, hole) in enumerate(zip(basins, holes)):
            bowl, disc = _drained([hole, S.ring(cx, -0.03, h - 0.09, 0.180, 0.122, 12, 3.0),
                                   S.ring(cx, -0.03, h - 0.135, 0.120, 0.080, 12), S.ring(cx, -0.03, h - 0.142, 0.024, 0.024, 12)])
            f.add("bowl%d" % i, bowl, (0, 0, 0), "ceramic", ao=False)
            f.add("dr%d" % i, disc, (0, 0, 0), "metal_dark", ao=False)
    else:
        f.add("top", S.cushion((length + 0.04, d + 0.03, 0.045), 0.016, (0, 0, 0), (0, 0, 0)), (0, 0, h - 0.022), top)
    n = max(1, int(round(length / 0.62)))
    pw = (length - 0.03) / n
    face_h = h - 0.05 - kick
    for i in range(n):
        cx = -length / 2 + 0.015 + pw * (i + 0.5)
        yf = -d / 2 + 0.035
        if h > 0.7:
            dr = 0.15
            _panel(f, "w%d" % i, pw - 0.014, dr, (cx, yf, h - 0.055 - dr / 2), mat, mat, 0.020, 0.03)
            _handle(f, "hw%d" % i, (cx, yf - 0.010, h - 0.055 - dr / 2), 0.13)
            _panel(f, "d%d" % i, pw - 0.014, face_h - dr - 0.02, (cx, yf, kick + (face_h - dr - 0.02) / 2), mat, mat, 0.020, 0.06)
            s = 1 if i % 2 == 0 else -1
            _handle(f, "hd%d" % i, (cx + s * (pw / 2 - 0.05), yf - 0.010, h - 0.33), 0.13, 0.008, True)
        else:
            _panel(f, "d%d" % i, pw - 0.014, face_h - 0.02, (cx, yf, kick + face_h / 2), mat, mat, 0.020, 0.045)
            _handle(f, "hd%d" % i, (cx, yf - 0.010, kick + face_h * 0.72), 0.13)
    f.hit("c", (length, d, h), (0, 0, h / 2))


def media_unit(x, y, yaw=0.0, w=2.4, d=0.4, h=0.45, mat="wood_oak"):
    """Low TV bench on legs: doors at both ends, open shelf in the middle."""
    f = F((x, y, 0), yaw, "media")
    lg, t = 0.13, 0.026
    f.add("top", S.cushion((w, d, 0.035), 0.012, (0, 0, 0), (0, 0, 0)), (0, 0, h - 0.018), mat)
    f.box("bot", (w - 0.03, d - 0.02, t), (0, 0, lg + t / 2), mat, bevel=0)
    f.box("back", (w - 0.03, 0.015, h - lg - 0.03), (0, d / 2 - 0.02, (h + lg) / 2 - 0.01), "wood_dark", bevel=0)
    iw = (w - 0.05) / 3
    for i, sx in enumerate((-1.5, -0.5, 0.5, 1.5)):
        f.box("dv%d" % i, (t, d - 0.03, h - lg - 0.03), (sx * iw, 0, (h + lg) / 2 - 0.01), mat, bevel=0)
    for sx in (-1, 1):
        _panel(f, "d%d" % sx, iw - 0.02, h - lg - 0.05, (sx * iw, -d / 2 + 0.012, (h + lg) / 2 - 0.01), mat, mat, 0.02, 0.05)
        _handle(f, "h%d" % sx, (sx * iw - sx * (iw / 2 - 0.05), -d / 2 + 0.002, (h + lg) / 2), 0.11, 0.007, True)
    f.box("mid", (iw - 0.03, d - 0.05, 0.018), (0, 0, (h + lg) / 2), mat, bevel=0)
    f.box("player", (0.40, 0.25, 0.055), (0, -0.02, (h + lg) / 2 + 0.038), "black", bevel=0.008, bsegs=1)
    _legs(f, w, d, lg + 0.01, 0.022, "wood_dark", 0.02, 0.07)
    f.hit("c", (w, d, h), (0, 0, h / 2))


def nightstand(x, y, yaw=0.0, w=0.42, d=0.40, h=0.50, mat="wood_oak"):
    f = F((x, y, 0), yaw, "night")
    f.box("body", (w - 0.03, d - 0.03, h - 0.20), (0, 0.005, 0.165 + (h - 0.20) / 2), mat, bevel=0)
    f.add("top", S.cushion((w, d, 0.030), 0.012, (0, 0, 0), (0, 0, 0)), (0, 0, h - 0.015), mat)
    for i in range(2):
        dh = (h - 0.23) / 2
        _panel(f, "d%d" % i, w - 0.055, dh - 0.01, (0, -d / 2 + 0.018, 0.18 + dh * (i + 0.5)), mat, mat, 0.018, 0.028)
        f.add("k%d" % i, S.lathe([(0.007, 0), (0.007, 0.012), (0.016, 0.020), (0.010, 0.030)], 7), (0, -d / 2 + 0.008, 0.18 + dh * (i + 0.5)), "metal", rot=(PI / 2, 0, 0))
    _legs(f, w, d, 0.18, 0.020, "wood_dark", 0.018, 0.05)
    f.hit("c", (w, d, h), (0, 0, h / 2))


def table_lamp(x, y, z, mat="ceramic"):
    f = F((x, y, z), 0, "tlamp")
    f.add("base", S.lathe([(0.055, 0), (0.058, 0.012), (0.035, 0.03), (0.062, 0.09), (0.055, 0.14), (0.018, 0.18), (0.012, 0.24)], 9), (0, 0, 0), mat)
    f.add("shade", S.lathe([(0.125, 0.20), (0.128, 0.205), (0.080, 0.36), (0.074, 0.365)], 11), (0, 0, 0), "lamp_glow", ao=False)


def desk(x, y, yaw=0.0, w=1.4, d=0.7, mat="wood_light", pc=True, screen_on=True):
    f = F((x, y, 0), yaw, "desk")
    f.add("top", S.cushion((w, d, 0.040), 0.015, (0, 0, 0), (0, 0, 0)), (0, 0, 0.74), mat)
    f.box("ped", (0.40, d - 0.12, 0.66), (w / 2 - 0.24, 0.01, 0.385), "wood_dark", bevel=0.006, bsegs=1)
    for i, (z0, dh) in enumerate(((0.07, 0.29), (0.37, 0.16), (0.54, 0.16))):
        _panel(f, "dr%d" % i, 0.37, dh - 0.012, (w / 2 - 0.24, -d / 2 + 0.062, z0 + dh / 2), "wood_dark", "wood_dark", 0.02, 0.028)
        _handle(f, "dh%d" % i, (w / 2 - 0.24, -d / 2 + 0.052, z0 + dh / 2), 0.12)
    for sy in (-1, 1):
        f.add("lg%d" % sy, S.tube([(-w / 2 + 0.08, sy * (d / 2 - 0.08), 0.72), (-w / 2 + 0.05, sy * (d / 2 - 0.05), 0)], 0.028, 6, 0.018), (0, 0, 0), "wood_dark")
    f.box("mod", (w - 0.52, 0.018, 0.30), (-0.20, d / 2 - 0.09, 0.56), "wood_dark", bevel=0)
    if pc:
        monitor(f, 0, 0.17, 0.76, 0.54, 0.32, screen_on)
        keyboard(f, 0, -0.13, 0.76)
    f.hit("c", (w, d, 0.76), (0, 0, 0.38))


def monitor(f, x, y, z, w=0.55, h=0.33, on=True, tag="mon", face=1):
    """Slim screen on a neck and an oval foot. face = 1 looks toward local -Y, -1 toward +Y."""
    s = face
    zc = z + 0.15 + h / 2
    P.framed(f, tag, w, h, 0.016, -0.032, -0.023, 0.012, "black", "screen_glow" if on else "glass_dark", (x, y, zc),
             (0, 0, 0 if s > 0 else PI))
    # the neck ends inside the bottom bar: nothing behind the screen
    f.add(tag + "n", S.tube([(x, y + s * 0.040, z + 0.005), (x, y + s * 0.030, z + 0.10), (x, y - s * 0.008, z + 0.158)], 0.015, 5), (0, 0, 0), "black")
    f.add(tag + "f", S.loft([S.ring(x, y + s * 0.03, z, 0.13, 0.085, 9), S.ring(x, y + s * 0.03, z + 0.010, 0.12, 0.076, 9)]), (0, 0, 0), "black")


def keyboard(f, x, y, z, tag="kb", face=1):
    f.add(tag, S.box((0.42, 0.145, 0.018), 0.005), (x, y, z + 0.012), "metal_dark", rot=(0.05 * face, 0, 0))
    for r in range(4):
        f.box("%sr%d" % (tag, r), (0.39, 0.024, 0.008), (x, y - 0.048 + r * 0.032, z + 0.024 + face * (r - 1.5) * 0.0016), "black", bevel=0)
    f.add(tag + "m", S.cushion((0.058, 0.098, 0.032), 0.015, (0, 0, 0.004), (0, 1, 0)), (x + 0.29 * face, y, z + 0.016), "black")


# ------------------------------------------------------------------ kitchen and bathroom
def fridge(x, y, yaw=0.0, mat="plastic_white", h=1.8):
    f = F((x, y, 0), yaw, "fridge")
    f.add("body", S.cushion((0.62, 0.58, h - 0.05), 0.030, (0, 0, 0), (0, 0, 0)), (0, 0.035, 0.05 + (h - 0.05) / 2), mat)
    split = h * 0.68
    f.add("dt", S.cushion((0.615, 0.070, h - split - 0.012), 0.030, (0, 0.010, 0), (1, 0, 1)), (0, -0.288, (h + split) / 2), mat)
    f.add("db", S.cushion((0.615, 0.070, split - 0.080), 0.030, (0, 0.010, 0), (1, 0, 1)), (0, -0.288, 0.068 + (split - 0.080) / 2), mat)
    f.box("gap", (0.58, 0.05, 0.08), (0, -0.262, split), "black", bevel=0)      # only where the two doors meet
    _handle(f, "h1", (-0.235, -0.325, split + 0.20), 0.28, 0.012, True)
    _handle(f, "h2", (-0.235, -0.325, split - 0.32), 0.44, 0.012, True)
    f.box("grille", (0.56, 0.02, 0.05), (0, -0.27, 0.03), "black", bevel=0)
    f.hit("c", (0.62, 0.65, h), (0, 0, h / 2))


def stove(x, y, yaw=0.0):
    f = F((x, y, 0), yaw, "stove")
    f.box("body", (0.76, 0.58, 0.82), (0, 0.02, 0.46), "metal", bevel=0.010, bsegs=1)
    f.box("kick", (0.70, 0.50, 0.06), (0, 0.03, 0.03), "black", bevel=0)
    f.add("top", S.box((0.78, 0.63, 0.030), 0.010), (0, 0, 0.885), "black")
    f.add("bs", S.prism([(0.27, 0.90), (0.315, 0.90), (0.315, 1.06), (0.295, 1.06)], 0.78, 0.0), (0, 0, 0), "metal")
    for i, (dx, dy, r) in enumerate(((-0.19, -0.13, 0.10), (0.19, -0.13, 0.085), (-0.19, 0.14, 0.085), (0.19, 0.14, 0.10))):
        f.add("bn%d" % i, S.lathe([(r * 0.5, 0), (r * 0.5, 0.012), (r * 0.25, 0.018)], 9), (dx, dy, 0.90), "metal_dark")
        for k in range(2):
            a = k * PI / 2
            f.add("gr%d%d" % (i, k), S.tube([(dx - math.cos(a) * r, dy - math.sin(a) * r, 0.900), (dx - math.cos(a) * r, dy - math.sin(a) * r, 0.926),
                                             (dx + math.cos(a) * r, dy + math.sin(a) * r, 0.926), (dx + math.cos(a) * r, dy + math.sin(a) * r, 0.900)], 0.007, 4), (0, 0, 0), "metal_dark")
    for i in range(5):
        f.add("kn%d" % i, S.lathe([(0.024, 0), (0.024, 0.012), (0.017, 0.030)], 8), (-0.26 + i * 0.13, -0.270, 0.80), "black", rot=(PI / 2, 0, 0))
    dr, wn = _inset(S.box((0.70, 0.035, 0.48), 0.012), (-0.24, 0.24, -0.155, 0.095, 0.012))
    f.add("dr", dr, (0, -0.282, 0.47), "metal")
    f.add("wn", wn, (0, -0.282, 0.47), "glass_dark", ao=False)
    _handle(f, "dh", (0, -0.298, 0.665), 0.56, 0.012)
    f.add("dw", S.box((0.70, 0.030, 0.13), 0.010), (0, -0.282, 0.145), "metal")
    f.hit("c", (0.78, 0.62, 0.9), (0, 0, 0.45))


def toilet(x, y, yaw=0.0):
    f = F((x, y, 0), yaw, "toilet")
    m = "ceramic"
    foot = [S.ring(0, 0.06, 0.00, 0.125, 0.215, 12, 2.4), S.ring(0, 0.05, 0.05, 0.110, 0.200, 12, 2.4), S.ring(0, 0.03, 0.17, 0.105, 0.180, 12, 2.2),
            S.ring(0, -0.01, 0.28, 0.150, 0.225, 12), S.ring(0, -0.03, 0.365, 0.182, 0.245, 12), S.ring(0, -0.03, 0.385, 0.186, 0.250, 12)]
    f.add("bowl", S.loft(foot, uv_len=0.6), (0, 0, 0), m)
    f.add("seat", S.loft([S.ring(0, -0.03, 0.387, 0.190, 0.252, 12), S.ring(0, -0.03, 0.402, 0.192, 0.254, 12), S.ring(0, -0.03, 0.410, 0.180, 0.242, 12)], uv_len=0.6), (0, 0, 0), "plastic_white")
    f.add("lid", S.loft([S.ring(0, -0.02, 0.411, 0.180, 0.235, 12), S.ring(0, -0.02, 0.424, 0.183, 0.238, 12), S.ring(0, -0.01, 0.434, 0.150, 0.200, 12)], uv_len=0.6), (0, 0, 0), "plastic_white")
    f.add("tank", S.cushion((0.39, 0.175, 0.36), 0.035, (0, 0.010, 0), (1, 0, 0), (1.05, 1.05)), (0, 0.275, 0.575), m)
    f.add("tl", S.cushion((0.43, 0.205, 0.036), 0.016, (0, 0, 0.004), (1, 0, 0)), (0, 0.272, 0.770), m)
    f.add("fl", S.lathe([(0.022, 0), (0.020, 0.008)], 8), (0, 0.272, 0.788), "metal")
    f.hit("c", (0.40, 0.66, 0.42), (0, 0.05, 0.21))


def stalls(x0, x1, front, back, n=4, pitch=1.1, w=0.9, mat="plastic_teal", ident="stall"):
    """Row of toilet cubicles between two walls, doors to -Y: partitions 15 cm off the floor, steel feet and a head rail.
    The doors door_<ident>1..n open outwards, hinge on the left. What is left over up to x1 becomes a closed panel."""
    f = F((0, 0, 0), 0, "stall")
    z0, z1, t = 0.15, 2.0, 0.036
    zc, hz = (z0 + z1) / 2, z1 - z0
    edges = [x0 - 0.01]
    for i in range(n):
        c = x0 + pitch * (i + 0.5)
        edges += [c - w / 2, c + w / 2]
    edges.append(x1 + 0.01)
    for i, (a, b) in enumerate(zip(edges[::2], edges[1::2])):          # front: the pieces between the doors
        f.add("f%d" % i, S.box((b - a, t, hz), 0.006), ((a + b) / 2, front, zc), mat, tile=0.9)
        f.hit("f%d" % i, (b - a, t, z1), ((a + b) / 2, front, z1 / 2))
        f.add("ft%d" % i, S.lathe([(0.034, 0), (0.034, 0.012), (0.016, 0.022), (0.016, z0 + 0.01)], 7), (min(max((a + b) / 2, a + 0.05), a + 0.12), front, 0), "metal")
    for i in range(1, n + 1):
        x, d = x0 + pitch * i, back - front
        f.add("s%d" % i, S.box((t, d, hz), 0.006), (x, front + d / 2 + 0.005, zc), mat, tile=0.9)
        f.hit("s%d" % i, (t, d, z1), (x, front + d / 2, z1 / 2))
    f.add("rail", S.box((x1 - x0 + 0.02, 0.05, 0.045), 0.006), ((x0 + x1) / 2, front, z1 + 0.018), "metal")
    lw = w + 0.01                       # the leaf ends 5 mm inside the steel posts and the head rail: no slit to see through
    for i in range(n):
        c = x0 + pitch * (i + 0.5)
        for sx in (-1, 1):
            f.add("p%d%d" % (i, sx), S.box((0.04, 0.056, hz + 0.01), 0.006), (c + sx * (w / 2 + 0.02), front, zc), "metal")
        d = F((c, front, 0), 0, "door")
        leaf = [d.add("slab", S.box((lw, 0.030, hz)), (0, 0, zc), mat, tile=0.9)]
        for sy in (-1, 1):
            leaf.append(d.add("knob%d" % sy, S.lathe([(0.030, 0), (0.030, 0.008), (0.012, 0.012), (0.012, 0.028), (0.024, 0.036), (0.020, 0.050)], 8),
                              (lw / 2 - 0.07, sy * 0.014, 1.0), "metal", rot=(-sy * PI / 2, 0, 0)))
        name = "door_%s%d" % (ident, i + 1)
        _hang(name, leaf, (c - lw / 2, front, 0), 0.0)
        P.CFG["doors"][name] = {"locked": False, "angle": -90.0, "to_scene": "", "prompt": "[E] Mở cửa", "hinge": -1, "width": round(lw, 3), "height": z1}


def hand_dryer(x, y, z, yaw=0.0):
    """(x, y) on the wall, z = middle of the body, front = -Y."""
    f = F((x, y, z), yaw, "dryer")
    f.add("b", S.prism([(0.01, -0.13), (0.01, 0.15), (-0.12, 0.15), (-0.165, 0.10), (-0.165, -0.06), (-0.13, -0.13)], 0.27, 0.018), (0, 0, 0), "metal", ao=False)
    f.add("n", S.lathe([(0.045, -0.05), (0.038, 0.02)], 9), (0, -0.085, -0.135), "metal_dark", ao=False)
    f.box("p", (0.09, 0.016, 0.035), (0, -0.166, 0.04), "black", bevel=0, ao=False)


def sink(x, y, yaw=0.0, mirror=True):
    f = F((x, y, 0), yaw, "sink")
    f.box("cab", (0.58, 0.42, 0.68), (0, 0.015, 0.41), "plastic_white", bevel=0.008, bsegs=1)
    f.box("kick", (0.52, 0.36, 0.08), (0, 0.03, 0.04), "black", bevel=0)
    for sx in (-1, 1):
        _panel(f, "d%d" % sx, 0.275, 0.60, (sx * 0.143, -0.202, 0.42), "plastic_white", "plastic_white", 0.02, 0.045)
        _handle(f, "h%d" % sx, (sx * 0.035, -0.212, 0.58), 0.10, 0.007, True)
    rim = S.ring(0, -0.03, 0.7975, 0.176, 0.130, 12)      # the bowl grows out of the hole in the top
    f.add("top", _worktop(0.64, 0.48, 0.7975, 0.045, [rim]), (0, 0, 0), "ceramic")
    bowl, disc = _drained([rim, S.ring(0, -0.03, 0.860, 0.225, 0.165, 12), S.ring(0, -0.03, 0.872, 0.225, 0.165, 12),
                           S.ring(0, -0.03, 0.868, 0.200, 0.142, 12), S.ring(0, -0.03, 0.815, 0.135, 0.095, 12), S.ring(0, -0.03, 0.812, 0.018, 0.018, 12)])
    f.add("bowl", bowl, (0, 0, 0), "ceramic")
    f.add("dr", disc, (0, 0, 0), "metal_dark")
    f.add("tap", S.tube([(0, 0.17, 0.79), (0, 0.17, 0.98), (0, 0.145, 1.02), (0, 0.09, 1.025), (0, 0.055, 0.99)], 0.013, 6), (0, 0, 0), "metal")
    f.add("lv", S.tube([(0.02, 0.17, 0.90), (0.07, 0.165, 0.925)], 0.008, 5), (0, 0, 0), "metal")
    if mirror:
        P.framed(f, "mir", 0.60, 0.76, 0.03, -0.020, -0.006, 0.030, "metal_dark", "mirror", (0, 0.20, 1.52))
    f.hit("c", (0.62, 0.46, 0.8), (0, 0, 0.4))


# ------------------------------------------------------------------ small things
def cup(x, y, z, mat="plastic_white"):
    f = F((x, y, z), (x * 97 + y * 53) % 360, "cup")
    f.add("c", S.lathe([(0.028, 0), (0.036, 0.008), (0.040, 0.05), (0.041, 0.092), (0.036, 0.092), (0.034, 0.075)], 9), (0, 0, 0), mat, ao=False)
    f.add("h", S.tube([(0.037, 0, 0.074), (0.062, 0, 0.070), (0.064, 0, 0.040), (0.038, 0, 0.026)], 0.0055, 4), (0, 0, 0), mat, ao=False)


def bottle(x, y, z, mat="leather_brown", h=0.29, r=0.038):
    """Liquor bottle with a paper label and a cap."""
    f = F((x, y, z), (x * 97 + y * 53) % 360, "bottle")
    f.add("b", S.lathe([(r * 0.92, 0), (r, 0.01), (r, h * 0.20)], 9), (0, 0, 0), mat, ao=False)
    f.add("lb", S.lathe([(r, h * 0.20), (r, h * 0.48)], 9, cap=False), (0, 0, 0), "paper", ao=False)
    f.add("n", S.lathe([(r, h * 0.48), (r, h * 0.58), (r * 0.42, h * 0.74), (r * 0.36, h * 0.92)], 9), (0, 0, 0), mat, ao=False)
    f.add("cap", S.lathe([(r * 0.44, h * 0.90), (r * 0.44, h)], 9), (0, 0, 0), "black", ao=False)


def can(x, y, z, mat="plastic_red", lying=False, yaw=0.0):
    """Beer can, 0.33 l."""
    f = F((x, y, z + (0.033 if lying else 0)), yaw, "can")
    rot = (PI / 2, 0, 0) if lying else (0, 0, 0)
    f.add("b", S.lathe([(0.033, 0.010), (0.033, 0.108)], 9, cap=False), (0, 0, 0), mat, rot=rot, ao=False)
    f.add("t", S.lathe([(0.033, 0.108), (0.027, 0.120), (0.025, 0.117)], 9), (0, 0, 0), "metal", rot=rot, ao=False)
    f.add("u", S.lathe([(0.025, 0.0), (0.033, 0.010)], 9), (0, 0, 0), "metal", rot=rot, ao=False)


def tumbler(x, y, z):
    """Small drinking glass, half full."""
    f = F((x, y, z), 0, "glass")
    f.add("g", S.lathe([(0.027, 0), (0.034, 0.078), (0.031, 0.078), (0.028, 0.035)], 9, cap=False), (0, 0, 0), "glass_light", ao=False)
    f.add("w", S.lathe([(0.001, 0.034), (0.028, 0.035)], 9), (0, 0, 0), "leather_brown", ao=False)


def wall_shelf(x, y, z, yaw=0.0, w=1.6, d=0.24, mat="wood_oak", seed=1):
    """Hanging book shelf: board, two end boards, two brackets, uneven books. (x, y) lies on the wall face."""
    f = F((x, y, z), yaw, "wshelf")
    yc = -d / 2 - 0.002
    f.add("b", S.box((w, d, 0.035), 0.007), (0, yc, 0), mat, ao=False)
    for sx in (-1, 1):
        f.add("e%d" % sx, S.box((0.028, d - 0.02, 0.22), 0.006), (sx * (w / 2 - 0.03), yc, 0.125), mat, ao=False)
        f.add("br%d" % sx, S.prism([(-0.004, -0.018), (-d * 0.75, -0.018), (-d * 0.75, -0.040), (-0.030, -0.17), (-0.004, -0.17)], 0.03),
              (sx * (w / 2 - 0.22), 0, 0), "metal_dark", smooth=0, ao=False)
    rnd = random.Random(seed)
    cols = ("fabric_red", "fabric_blue", "fabric_beige", "fabric_green", "leather_brown", "cloth_dark")
    bx, end, i = -w / 2 + 0.05, w / 2 - 0.36, 0
    while bx < end:
        bw, bh = rnd.uniform(0.022, 0.055), rnd.uniform(0.19, 0.29)
        dp = d * rnd.uniform(0.60, 0.80)
        lean = -0.16 if bx + bw + 0.07 >= end else 0.0                 # the last one leans on the row
        f.add("k%d" % i, S.box((bw, dp, bh)), (bx + bw / 2 + (0.024 if lean else 0), -0.02 - dp / 2, 0.018 + bh / 2), rnd.choice(cols), rot=(0, lean, 0), ao=False)
        bx, i = bx + bw + 0.003 + (0.05 if lean else 0), i + 1
    zz = 0.018
    for k in range(3):                                                  # and a flat pile at the end
        t = rnd.uniform(0.028, 0.045)
        f.add("f%d" % k, S.box((0.20, 0.15, t)), (w / 2 - 0.18, yc, zz + t / 2), rnd.choice(cols), rot=(0, 0, rnd.uniform(-0.2, 0.2)), ao=False)
        zz += t


def _art(k):
    """Three wall prints for an office: hills at dusk, a shore, coloured blocks."""
    r = np.random.default_rng(500 + k)
    xx, yy = C.grid()
    u, v = xx / C.SIZE, yy / C.SIZE
    if k == 0:
        img = C.col((0.93, 0.62, 0.42))[None, None, :] * (1.05 - 0.35 * v)[:, :, None]
        img[np.hypot(u - 0.68, v - 0.30) < 0.10] = (0.98, 0.88, 0.62)
        for i, c in enumerate(((0.62, 0.42, 0.46), (0.38, 0.32, 0.44), (0.18, 0.20, 0.32))):
            img[v > 0.46 + 0.15 * i + 0.07 * np.sin(u * (7 + 3 * i) + 1.7 * i)] = c
    elif k == 1:
        img = C.col((0.66, 0.80, 0.86))[None, None, :] * (0.85 + 0.25 * v)[:, :, None]
        sea = v > 0.42
        img[sea] = (np.array((0.16, 0.40, 0.50)) * (0.8 + 0.5 * v + 0.06 * np.sin(v * 130 + 3 * np.sin(u * 9)))[:, :, None])[sea]
        img[v > 0.76 + 0.05 * np.sin(u * 5 + 1)] = (0.85, 0.76, 0.58)
    else:
        img = np.ones((C.SIZE, C.SIZE, 3)) * (0.90, 0.88, 0.82)
        for a, b, c, d, col in ((.10, .48, .12, .55, (.72, .26, .20)), (.52, .90, .12, .34, (.20, .34, .50)), (.52, .72, .40, .88, (.88, .68, .28)), (.10, .48, .62, .88, (.24, .28, .30)), (.77, .90, .40, .88, (.44, .56, .48))):
            img[(u > a) & (u < b) & (v > c) & (v < d)] = col
    return img * (1 + (C.smooth(r, 8) - 0.5) * 0.12 + r.normal(0, 0.015, (C.SIZE, C.SIZE)))[:, :, None]


for _k in range(3):
    P.LIB["art_%d" % _k] = lambda k=_k: _art(k)


def picture(x, y, z, yaw=0.0, w=0.8, h=0.6, mat="art_0", frame="wood_dark"):
    """Framed print, drawn once over the whole opening. (x, y) on the wall, front = -Y."""
    f = F((x, y, z), yaw, "poster")
    P.framed(f, "art", w + 0.08, h + 0.08, 0.04, -0.034, -0.018, 0.010, frame, None)
    bm = bmesh.new()
    layer = bm.loops.layers.uv.new("UVMap")
    fc = bm.faces.new([bm.verts.new((sx * w / 2, -0.018, sz * h / 2)) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    for lp, uv in zip(fc.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        lp[layer].uv = uv
    S._mark_uv(bm)
    f.add("artin", bm, (0, 0, 0), mat, smooth=0, ao=False)


def shoe_rack(x, y, yaw=0.0, w=1.0, d=0.34, h=0.50, mat="wood_oak"):
    f = F((x, y, 0), yaw, "srack")
    for i, zz in enumerate((0.12, 0.31)):
        f.add("b%d" % i, S.box((w - 0.04, d - 0.02, 0.025), 0.006), (0, 0, zz), mat)
    f.add("top", S.box((w + 0.02, d + 0.01, 0.032), 0.010), (0, 0, h - 0.016), mat)
    for sx in (-1, 1):
        f.add("s%d" % sx, S.box((0.028, d, h - 0.03), 0.006), (sx * (w / 2 - 0.014), 0, (h - 0.03) / 2), mat)
    f.hit("c", (w, d, h), (0, 0, h / 2))


def trash_bin(x, y, h=0.5, r=0.17, mat="metal_dark", z=0.0):
    f = F((x, y, z), 0, "bin")
    f.add("b", S.lathe([(r * 0.78, 0), (r * 0.80, 0.015), (r * 0.98, h - 0.03), (r * 1.05, h - 0.025), (r * 1.05, h), (r * 0.95, h), (r * 0.90, h - 0.10)], 12), (0, 0, 0), mat)
    f.add("junk", S.blob((r * 0.72, r * 0.72, 0.07), int(x * 13 + y * 7) % 97 + 1, 0.35, 1), (0, 0, h - 0.06), "paper")
    f.hit("c", (r * 1.7, r * 1.7, h), (0, 0, h / 2))


def trash_bag(x, y, s=0.32, z=0.0):
    f = F((x, y, z), (x * 71 + y * 37) % 360, "bag")
    f.add("b", S.blob((s, s * 0.88, s * 0.72), int(abs(x * 19 + y * 11)) + 3, 0.16, 2), (0, 0, s * 0.60), "black")
    f.add("k", S.lathe([(0.07, 0), (0.030, 0.05), (0.026, 0.07), (0.075, 0.14), (0.045, 0.15)], 6), (0.02, 0, s * 1.22), "black", rot=(0.2, 0.15, 0))


def crate(x, y, yaw=0.0, s=0.7, mat="wood_light", z=0.0):
    f = F((x, y, z), yaw, "crate")
    if mat.startswith("plastic"):          # open bottle crate
        t = 0.022
        f.box("b", (s * 0.94, s * 0.94, t), (0, 0, t), mat, bevel=0)
        for k in (-1, 1):
            for n, (w, d, px, py) in enumerate(((s, t, 0, k * (s - t) / 2), (t, s, k * (s - t) / 2, 0))):
                tag = "w%d%d" % (k, n)
                f.box(tag + "l", (w, d, s * 0.34), (px, py, s * 0.17), mat, bevel=0)
                f.box(tag + "u", (w * (1.03 if n == 0 else 1), d * (1.03 if n else 1), s * 0.13), (px, py, s * 0.655), mat, bevel=0)
                for c in (-1, 0, 1):
                    q = c * (s - 0.06) / 2
                    f.box(tag + "p%d" % c, (0.06 if n == 0 else d, 0.06 if n else d, s * 0.26), (px + (q if n == 0 else 0), py + (q if n else 0), s * 0.46), mat, bevel=0)
        m = 4 if s > 0.35 else 3
        for i in range(m * m):
            if (i * 7 + int(abs(x * 10))) % 9 == 0:
                continue
            bx, by = (-0.5 + (i % m + 0.5) / m) * (s - 0.07), (-0.5 + (i // m + 0.5) / m) * (s - 0.07)
            f.add("bt%d" % i, S.lathe([(0.030, 0.0), (0.030, 0.15), (0.012, 0.20), (0.012, 0.255), (0.015, 0.265)], 6), (bx, by, 0.035), "leaf_dark" if i % 3 else "wood_red", ao=False)
    else:
        f.box("c", (s * 0.93, s * 0.93, s * 0.97), (0, 0, s / 2), "wood_dark", bevel=0)
        n = 4
        ph = s / n
        for sy in (-1, 1):
            for i in range(n):
                f.add("pf%d%d" % (sy, i), S.box((s, 0.022, ph - 0.012), 0.005), (0, sy * (s / 2 - 0.018), ph * (i + 0.5)), mat)
                f.add("ps%d%d" % (sy, i), S.box((0.022, s - 0.05, ph - 0.012), 0.005), (sy * (s / 2 - 0.018), 0, ph * (i + 0.5)), mat)
            for sx in (-1, 1):
                f.add("ct%d%d" % (sy, sx), S.box((0.075, 0.022, s + 0.004), 0.005), (sx * (s / 2 - 0.045), sy * (s / 2 + 0.002), s / 2), "wood_dark")
        for i in range(n):
            f.add("pt%d" % i, S.box((s, ph - 0.012, 0.022), 0.005), (0, -s / 2 + ph * (i + 0.5), s - 0.010), mat)
    f.hit("c", (s, s, s), (0, 0, s / 2))


def barrel(x, y, h=0.9, r=0.3, mat="metal_rust", fire=False):
    f = F((x, y, 0), 0, "barrel")
    prof = [(r * 0.94, 0), (r, 0.012), (r, 0.03), (r * 0.955, 0.045)]
    for k in (0.34, 0.66):
        prof += [(r * 0.955, h * k - 0.03), (r, h * k - 0.012), (r, h * k + 0.012), (r * 0.955, h * k + 0.03)]
    prof += [(r * 0.955, h - 0.045), (r, h - 0.03), (r, h), (r * 0.93, h), (r * 0.92, h - 0.04)]
    f.add("b", S.lathe(prof, 14), (0, 0, 0), mat)
    f.hit("c", (r * 1.75, r * 1.75, h), (0, 0, h / 2))
    if fire:
        for i, (a, t, w) in enumerate(((0.3, 0.52, 0.13), (2.3, 0.40, 0.11), (4.3, 0.46, 0.12), (5.6, 0.30, 0.09))):
            c, s = math.cos(a) * r * 0.42, math.sin(a) * r * 0.42
            f.add("fl%d" % i, S.tube([(c, s, h - 0.05), (c * 1.3, s * 1.2, h + t * 0.35), (c * 0.7, s * 0.9, h + t * 0.7), (c * 0.9, s * 0.5, h + t)], w, 6, 0.004), (0, 0, 0), "fire_glow", ao=False)
        light((x, y, h + 0.6), (1.0, 0.55, 0.2), 1.3, 6.0)


def dumpster(x, y, yaw=0.0):
    f = F((x, y, 0), yaw, "dump")
    side = [(-0.36, 0.20), (0.40, 0.20), (0.45, 1.22), (-0.50, 1.06), (-0.50, 0.92)]
    f.add("b", S.prism(side, 1.75, 0.0), (0, 0, 0), "plastic_green")
    for sx in (-0.6, -0.2, 0.2, 0.6):
        f.add("rb%d" % int(sx * 10), S.tube([(sx, -0.375, 0.24), (sx, -0.500, 0.90)], 0.028, 4), (0, 0, 0), "plastic_green")
    f.add("rim", S.box((1.84, 0.07, 0.06), 0.012), (0, -0.50, 1.05), "metal_dark")
    for sx in (-1, 1):
        f.add("lid%d" % sx, S.cushion((0.90, 1.00, 0.05), 0.020, (0, 0, 0.025), (1, 1, 0)), (sx * 0.455, -0.02, 1.185), "black", rot=(0.17, 0, 0))
        f.add("pk%d" % sx, S.box((0.07, 0.34, 0.16), 0.015), (sx * 0.915, 0, 0.72), "metal_dark")
        for yy in (-0.26, 0.30):
            f.add("w%d%d" % (sx, int(yy * 10)), S.lathe([(0.055, -0.03), (0.085, -0.022), (0.085, 0.022), (0.055, 0.03)], 9), (sx * 0.72, yy, 0.085), "rubber", rot=(0, PI / 2, 0))
            f.add("wb%d%d" % (sx, int(yy * 10)), S.box((0.09, 0.09, 0.10)), (sx * 0.72, yy, 0.165), "metal_dark")
    f.hit("c", (1.8, 0.95, 1.2), (0, 0, 0.6))


def plant(x, y, h=0.9, pot="wood_red", spread=None):
    """spread: radius of the crown in metres (default about h / 2). Keep walls and tables at least that far away."""
    f = F((x, y, 0), (x * 83 + y * 41) % 360, "plant")
    f.add("pot", S.lathe([(0.115, 0), (0.125, 0.01), (0.170, 0.25), (0.190, 0.255), (0.190, 0.300), (0.165, 0.300), (0.155, 0.265)], 12), (0, 0, 0), pot)
    f.add("soil", S.lathe([(0.155, 0.262), (0.06, 0.280)], 9), (0, 0, 0), "dirt")
    rnd = random.Random(int(abs(x * 100 + y * 10)))
    n = 11
    slim = 1.0 if spread is None else max(0.55, min(1.0, spread / (h * 0.5)))    # narrow crown, narrow leaves
    for i in range(n):
        a = i * 2.399 + rnd.uniform(-0.2, 0.2)
        k = i / (n - 1)
        rise = h * (0.52 + 0.48 * (1 - k)) * rnd.uniform(0.9, 1.08)
        reach = (h * 0.5 if spread is None else spread - 0.05) * (0.32 + 0.68 * k)
        wd = (h * rnd.uniform(0.055, 0.075) + 0.022) * slim
        c, s = math.cos(a), math.sin(a)

        def leaf(u, v, c=c, s=s, rise=rise, reach=reach, wd=wd):
            t = v
            half = wd * math.sin(PI * min(1.0, 0.10 + t * 0.90)) ** 0.8 * (1.0 if t < 0.98 else 0.1)
            side = (2 * u - 1) * half
            out = 0.03 + reach * t ** 1.7
            z = 0.28 + rise * (t - 0.36 * t ** 3.2) - abs(2 * u - 1) * -0.018
            return (c * out - s * side, s * out + c * side, z)

        f.add("l%d" % i, S.sheet(leaf, 2, 5, 0.006), (0, 0, 0), "leaf_green" if i % 3 else "leaf_dark")


# ------------------------------------------------------------------ people
def person(x, y, yaw=0.0, shirt="cloth_blue", pants="cloth_dark", lying=False, blood=False, scale=1.0, z=0.0):
    f = F((x, y, z), yaw, "person")
    seg = 10

    def put(n, bm, mat, smooth=60):
        for v in bm.verts:
            c = v.co * scale
            v.co = (-c.x, c.z, c.y + 0.13) if lying else (c.x, c.y, c.z)
        f.add(n, bm, (0, 0, 0), mat, smooth=smooth, ao=not lying)

    put("torso", S.loft([S.ring(0, 0.005, 0.86, 0.155, 0.105, seg, 2.3), S.ring(0, 0.005, 0.95, 0.160, 0.110, seg, 2.3), S.ring(0, 0, 1.07, 0.138, 0.095, seg, 2.2),
                         S.ring(0, -0.005, 1.22, 0.165, 0.112, seg, 2.3), S.ring(0, 0, 1.36, 0.190, 0.105, seg, 2.4), S.ring(0, 0.005, 1.425, 0.165, 0.085, seg, 2.2),
                         S.ring(0, 0.010, 1.465, 0.070, 0.062, seg)], uv_len=0.5), shirt)
    put("hips", S.loft([S.ring(0, 0.008, 0.76, 0.150, 0.108, seg, 2.3), S.ring(0, 0.008, 0.87, 0.162, 0.112, seg, 2.3), S.ring(0, 0.006, 0.93, 0.150, 0.102, seg, 2.3)], uv_len=0.5), pants)
    put("neck", S.tube([(0, 0.012, 1.44), (0, 0.0, 1.54)], 0.052, 8, 0.048), "skin")
    put("head", S.loft([S.ring(0, -0.018, 1.505, 0.040, 0.048, seg), S.ring(0, -0.014, 1.535, 0.066, 0.080, seg), S.ring(0, -0.004, 1.595, 0.080, 0.098, seg),
                        S.ring(0, 0, 1.660, 0.083, 0.104, seg), S.ring(0, 0.004, 1.715, 0.070, 0.090, seg), S.ring(0, 0.006, 1.745, 0.035, 0.048, seg)], uv_len=0.5), "skin")
    put("nose", S.loft([[(-0.013, -0.096, 1.595), (0.013, -0.096, 1.595), (0, -0.124, 1.600)], [(-0.006, -0.100, 1.645), (0.006, -0.100, 1.645), (0, -0.105, 1.645)]]), "skin")
    put("hair", S.loft([S.ring(0, 0.040, 1.555, 0.080, 0.076, seg), S.ring(0, 0.032, 1.640, 0.094, 0.092, seg), S.ring(0, 0.010, 1.700, 0.094, 0.112, seg),
                        S.ring(0, 0.008, 1.745, 0.074, 0.092, seg), S.ring(0, 0.010, 1.772, 0.034, 0.046, seg)], uv_len=0.5), "hair")
    for sx in (-1, 1):
        put("eye%d" % sx, S.move(S.box((0.018, 0.006, 0.009)), (sx * 0.031, -0.099, 1.640)), "black")
        put("leg%d" % sx, S.loft([S.ring(sx * 0.092, 0.015, 0.07, 0.052, 0.058, 8), S.ring(sx * 0.090, 0.018, 0.27, 0.056, 0.064, 8), S.ring(sx * 0.086, 0.004, 0.45, 0.060, 0.066, 8),
                                  S.ring(sx * 0.082, 0.004, 0.65, 0.076, 0.086, 8), S.ring(sx * 0.076, 0.008, 0.84, 0.084, 0.102, 8)], uv_len=0.5), pants)
        put("shoe%d" % sx, S.move(S.cushion((0.092, 0.265, 0.085), 0.034, (0, 0, 0), (0, 1, 0), (0.86, 0.80)), (sx * 0.094, -0.035, 0.0425)), "black")
        put("arm%d" % sx, S.loft([S.ring(sx * 0.232, -0.030, 0.86, 0.032, 0.035, 8), S.ring(sx * 0.224, -0.008, 1.02, 0.038, 0.042, 8), S.ring(sx * 0.214, 0.008, 1.14, 0.040, 0.045, 8),
                                  S.ring(sx * 0.192, 0.005, 1.32, 0.046, 0.054, 8), S.ring(sx * 0.160, 0.005, 1.425, 0.036, 0.046, 8)], uv_len=0.5), shirt)
        put("hand%d" % sx, S.move(S.cushion((0.040, 0.075, 0.125), 0.018, (0, 0, 0), (0, 0, 1), (1.0, 1.1)), (sx * 0.235, -0.040, 0.800)), "skin")
    if blood:
        f.add("pool", S.loft([[(math.cos(a) * r * (0.62 + 0.13 * math.sin(3 * a + 1) + 0.07 * math.sin(5 * a)), 1.05 + math.sin(a) * r * (0.48 + 0.10 * math.sin(2 * a)), zz)
                               for a in (2 * PI * i / 18 for i in range(18))] for r, zz in ((1.0, 0.001), (0.96, 0.010))]), (0, 0, 0), "blood", ao=False)


# ------------------------------------------------------------------ outdoor
def building(x, y, w, d, h, yaw=0.0, mat="wall_brick", lit=0.4, seed=1, shop=False, sign=None):
    """Front faces local -Y. Windows are recessed in frames with sills, a cornice closes the roof line."""
    f = F((x, y, 0), yaw, "bld")
    fy = -d / 2
    shell = S.box((w, d, h))                    # the front is a flush panel, see the end of this function
    bmesh.ops.delete(shell, geom=[q for q in shell.faces if q.normal.y < -0.9], context="FACES")
    f.add("body", shell, (0, 0, h / 2), mat, tile=3.0, smooth=0, ao=False)
    f.hit("body", (w, d, h), (0, 0, h / 2))
    front = []
    far = h > 25
    trim = "wall_concrete"
    if not far:
        f.add("cor", S.prism([(fy - 0.26, h - 0.02), (fy + 0.06, h - 0.02), (fy + 0.06, h - 0.55), (fy - 0.06, h - 0.55), (fy - 0.10, h - 0.32), (fy - 0.24, h - 0.20)], w + 0.30), (0, 0, 0), trim, ao=False)
        f.box("para", (w + 0.1, 0.22, 0.45), (0, fy + 0.08, h + 0.20), mat, tile=3.0, bevel=0, ao=False)
        f.box("plin", (w + 0.08, 0.10, 0.45), (0, fy - 0.03, 0.225), trim, bevel=0)
        f.add("belt", S.box((w + 0.10, 0.14, 0.14), 0.03), (0, fy - 0.03, 3.45), trim, ao=False)
    rnd = random.Random(seed)
    cols = max(1, int(w // 2.4))
    rows = max(1, int((h - 1.0) // 3.0))
    dx = rnd.uniform(-w / 4, w / 4)
    for r in range(rows):
        for c in range(cols):
            wx = -w / 2 + (c + 0.5) * w / cols
            wz = 4.75 + (r - 1) * 3.0 if r else 1.95
            on = rnd.random() < lit
            if wz + 0.85 > h or (r == 0 and (shop or abs(wx - dx) < 1.1)):
                continue
            tag = "w%d_%d" % (r, c)
            glass = "window_warm" if on else "glass_dark"
            front.append((S.rect(wx - 0.5, wz - 0.7, wx + 0.5, wz + 0.7), glass))
            if far:
                continue
            for sx in (-1, 1):
                f.box(tag + "s%d" % sx, (0.09, 0.13, 1.5), (wx + sx * 0.53, fy - 0.045, wz), trim, bevel=0, ao=False)
            f.box(tag + "t", (1.26, 0.16, 0.13), (wx, fy - 0.06, wz + 0.77), trim, bevel=0, ao=False)
            f.add(tag + "b", S.box((1.30, 0.26, 0.09), 0.02), (wx, fy - 0.10, wz - 0.75), trim, ao=False)
            if on and rnd.random() < 0.6:
                side = rnd.choice((-1, 1))
                front.append((S.rect(wx + side * 0.15, wz - 0.7, wx + side * 0.5, wz + 0.7),
                              rnd.choice(("fabric_beige", "fabric_red", "cloth_white"))))
            front.append((S.rect(wx - 0.03, wz - 0.7, wx + 0.03, wz + 0.7), "metal_dark"))
            front.append((S.rect(wx - 0.5, wz + 0.15, wx + 0.5, wz + 0.21), "metal_dark"))
    if shop:
        glass = "window_warm" if random.Random(seed * 31 + 7).random() < 0.8 or sign else "glass_dark"   # a shop with a sign is open
        sw = w - 0.9
        front.append((S.rect(-sw / 2, 0.45, sw / 2, 2.60), glass))
        f.box("st", (sw + 0.1, 0.16, 0.50), (0, fy - 0.07, 0.25), "wood_dark", bevel=0.02, bsegs=1)
        n = max(3, int(sw / 1.4))
        for i in range(n + 1):
            f.box("mu%d" % i, (0.09, 0.13, 2.35), (-sw / 2 + sw * i / n, fy - 0.07, 1.42), "wood_dark", bevel=0)
        f.box("sh", (sw + 0.3, 0.20, 0.28), (0, fy - 0.08, 2.68), "wood_dark", bevel=0.02, bsegs=1)
        dc = -sw / 2 + sw / n * (n - 0.5)
        dw = sw / n / 2 - 0.02
        front.append((S.rect(dc - dw, 0.45, dc + dw, 2.60), "wood_dark"))
        front.append((S.rect(dc - dw + 0.16, 0.85, dc + dw - 0.16, 2.0), glass))
        am = rnd.choice(("fabric_red", "fabric_green", "fabric_blue"))
        aw, na = w - 0.5, 8

        def awn(u, v):
            return ((u - 0.5) * aw, fy - 0.08 - 1.0 * v ** 0.9, 2.80 - 0.42 * v ** 1.3 - (0.16 + 0.05 * math.sin(u * na * 2 * PI) if v > 0.99 else 0))
        f.add("awn", S.sheet(awn, 24, 4, 0.02), (0, 0, 0), am, ao=False)
    else:
        front.append((S.rect(dx - 0.52, 0.10, dx + 0.52, 2.50), "wood_dark"))
        for i, zz in enumerate((0.72, 1.62)):
            for sx in (-1, 1):
                f.add("dp%d%d" % (i, sx), S.cushion((0.34, 0.03, 0.70), 0.014, (0, 0, 0), (0, 0, 0)), (dx + sx * 0.21, fy - 0.010, zz), "wood_dark")
        for sx in (-1, 1):
            f.box("dj%d" % sx, (0.12, 0.18, 2.3), (dx + sx * 0.55, fy - 0.06, 1.25), trim, bevel=0)
        f.add("dc", S.prism([(fy - 0.62, 2.50), (fy + 0.02, 2.62), (fy + 0.02, 2.44), (fy - 0.62, 2.42)], 1.6), (dx, 0, 0), trim, ao=False)
        f.box("sp", (1.3, 0.50, 0.18), (dx, fy - 0.25, 0.09), trim, bevel=0.02, bsegs=1)
        f.add("kn", S.lathe([(0.010, 0), (0.010, 0.03), (0.028, 0.045), (0.018, 0.065)], 7), (dx + 0.38, fy, 1.15), "metal", rot=(PI / 2, 0, 0))
    if sign:
        sw = min(w - 0.5, 4.0)
        sz = 3.85
        f.box("sgb", (sw + 0.24, 0.12, 0.80), (0, fy - 0.12, sz), "black", bevel=0.02, bsegs=1, ao=False)
        for zz in (-0.31, 0.31):
            f.add("sgt%d" % int(zz * 10), S.tube([(-sw / 2, fy - 0.21, sz + zz), (sw / 2, fy - 0.21, sz + zz)], 0.022, 5), (0, 0, 0), sign, ao=False)
        n = 6
        for i in range(n):          # abstract neon strokes instead of one flat glowing slab
            cx = -sw / 2 + sw * (i + 0.5) / n
            b = 0.10 if i % 2 else -0.10
            f.add("sgl%d" % i, S.tube(S.arc((cx - 0.12, fy - 0.21, sz - 0.16), (cx + 0.12, fy - 0.21, sz + 0.16), (b, 0, 0.05 if i % 3 else -0.08), 5), 0.022, 5), (0, 0, 0), sign, ao=False)
    # glass, curtains, bars and doors are cut into the wall: as thin boxes on it they flickered under vertex snapping
    for m, bm in S.inlay(S.rect(-w / 2, 0.0, w / 2, h), mat, front, lambda u, v: (u, fy, v), (0, -1, 0)).items():
        f.add("fr_" + m, bm, (0, 0, 0), m, tile=3.0 if m == mat else 1.0, smooth=0, ao=False)


def car_ext(x, y, yaw=0.0, body="car_red", lights=True):
    """Boxy eighties sedan. Front is local +Y."""
    f = F((x, y, 0), yaw, "car")

    def ring(yy, hw, z0, zs, zt, crown):
        """Cross-section: sill, widest point at the shoulder line, slightly crowned top."""
        lo = zs - 0.14
        r = [(-hw * 0.90, z0), (-hw * 0.985, z0 + min(0.10, (lo - z0) / 2)), (-hw, lo), (-hw, zs - 0.085), (-hw * 0.985, zs), (-hw * 0.90, zt), (-hw * 0.45, zt + crown)]
        r += [(-a, b) for a, b in reversed(r)]
        return [(a, yy, b) for a, b in r]

    st = [(-2.13, 0.76, 0.40, 0.76, 0.80, 0.005), (-2.08, 0.83, 0.32, 0.82, 0.88, 0.012), (-1.75, 0.875, 0.25, 0.86, 0.925, 0.02), (-1.05, 0.89, 0.22, 0.88, 0.945, 0.02),
          (0.0, 0.895, 0.22, 0.87, 0.93, 0.015), (0.90, 0.89, 0.22, 0.85, 0.915, 0.025), (1.70, 0.87, 0.25, 0.80, 0.855, 0.03), (2.06, 0.83, 0.32, 0.74, 0.790, 0.02), (2.13, 0.77, 0.40, 0.68, 0.725, 0.005)]
    wheels, gaps = (-1.28, 1.32), (-0.22, 0.86)          # axles and door gaps along the car

    def at(yy):
        """Section at yy. The sill rises over the wheels, so the arches are real openings and not black discs on the paint."""
        i = min(max(k for k in range(len(st)) if st[k][0] <= yy + 1e-6), len(st) - 2)
        k = (yy - st[i][0]) / (st[i + 1][0] - st[i][0])
        s = [p + (q - p) * k for p, q in zip(st[i], st[i + 1])]
        for wy in wheels:
            if abs(yy - wy) < 0.36:
                s[2] = max(s[2], 0.325 + math.sqrt(0.36 ** 2 - (yy - wy) ** 2))
        return s

    ys = {round(s[0], 3) for s in st} | {round(g + e, 3) for g in gaps for e in (-0.0125, 0.0125)}
    ys |= {round(wy + 0.36 * math.cos(PI * i / 8), 3) for wy in wheels for i in range(9)} | {round(wy + e, 3) for wy in wheels for e in (-0.37, 0.37)}
    shell = S.loft([ring(*at(yy)) for yy in sorted(ys)], uv_len=1.0)

    def black(q):
        m = q.calc_center_median()
        s = at(m.y)
        side = abs(m.x) > s[1] * 0.93 and m.z < s[3]
        return side and abs(m.y) < 2.08 and (abs(m.z - (s[3] - 0.1125)) < 0.02 or any(abs(m.y - g) < 0.01 for g in gaps))
    shell, _ends = S.split_faces(shell, lambda q: len(q.verts) > 4)
    _ends.free()
    shell, trim = S.split_faces(shell, black)
    f.add("body", shell, (0, 0, 0), body, smooth=32)
    f.add("tr", trim, (0, 0, 0), "black", smooth=0)
    # nose and tail: lamps, grille and rear plate are cut into the end faces
    lamp, tail = ("lamp_glow", "neon_red") if lights else ("glass_light", "plastic_red")
    nose = [(S.rect(sx * 0.42, 0.555, sx * 0.71, 0.680), lamp) for sx in (-1, 1)] + [(S.rect(-0.38, 0.55, 0.38, 0.685), "black")]
    nose += [(S.rect(-0.38, z, 0.38, z + 0.027), "metal") for z in (0.577, 0.631)]
    rear = [(S.rect(sx * 0.31, 0.60, sx * 0.72, 0.72), tail) for sx in (-1, 1)] + [(S.rect(-0.21, 0.60, 0.21, 0.72), "plastic_white")]
    for n, yy, shapes in (("no", 2.13, nose), ("ta", -2.13, rear)):
        for m, bm in S.inlay([(p[0], p[2]) for p in ring(*at(yy))], body, shapes, lambda u, v, yy=yy: (u, yy, v), (0, yy, 0)).items():
            f.add(n + "_" + m, bm, (0, 0, 0), m, smooth=0, ao=False)

    def cab(yy, hb, ht, zb, zt):
        r = [(-hb, zb), (-(hb + ht) / 2 - 0.012, (zb + zt) / 2), (-ht, zt)]
        r += [(-a, b) for a, b in reversed(r)]
        return [(a, yy, b) for a, b in r]

    # greenhouse: slanted windscreen and rear window
    f.add("glass", S.loft([[(a, yb + (yt - yb) * (b - 0.90) / 0.44, b) for a, _, b in cab(0, hb, ht, 0.90, 1.34)]
                           for yb, yt, hb, ht in ((-1.42, -0.98, 0.76, 0.60), (-0.95, -0.85, 0.79, 0.645), (0.35, 0.02, 0.79, 0.645), (0.98, 0.30, 0.76, 0.60))]), (0, 0, 0), "glass_dark", smooth=30)
    f.add("roof", S.cushion((1.32, 1.42, 0.060), 0.028, (0.006, 0.02, 0.022), (1, 2, 0), (0.95, 0.94)), (0, -0.34, 1.360), body)
    for sx in (-1, 1):
        for i, (a, b) in enumerate((((0.775, 1.00, 0.90), (0.615, 0.32, 1.345)), ((0.795, -0.20, 0.90), (0.650, -0.24, 1.345)), ((0.775, -1.44, 0.90), (0.615, -0.99, 1.345)))):
            f.add("pi%d%d" % (sx, i), S.tube([(sx * a[0], a[1], a[2]), (sx * (a[0] + b[0]) / 2 + sx * 0.010, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2), (sx * b[0], b[1], b[2])], 0.030, 5), (0, 0, 0), body)
        f.add("mr%d" % sx, S.cushion((0.15, 0.085, 0.105), 0.030, (0, 0, 0), (0, 0, 0)), (sx * 0.93, 0.80, 0.985), body)
        for yy in (-0.28, 0.72):
            f.add("dh%d%d" % (sx, int(yy * 10)), S.box((0.060, 0.15, 0.035), 0.008), (sx * 0.895, yy - 0.30, 0.815), "metal")
        for sy, wy in ((-1, -1.28), (1, 1.32)):
            # tyre and hub cap share the ring at radius 0.20
            tyre = S.lathe([(0.20, -0.095), (0.30, -0.098), (0.325, -0.070), (0.325, 0.070), (0.30, 0.098), (0.20, 0.095)], 14)
            tyre, _cap = S.split_faces(tyre, lambda q: len(q.verts) > 4 and q.calc_center_median().z > 0)
            _cap.free()
            f.add("wh%d%d" % (sx, sy), tyre, (sx * 0.790, wy, 0.325), "rubber", rot=(0, sx * PI / 2, 0))
            hub = S.lathe([(0.20, 0.0), (0.20, 0.095), (0.165, 0.055), (0.105, 0.055), (0.07, 0.090), (0.02, 0.096)], 14)
            hub, slot = S.split_faces(hub, lambda q: 0.115 < q.calc_center_median().to_2d().length < 0.15)
            f.add("hs%d%d" % (sx, sy), slot, (sx * 0.790, wy, 0.325), "black", rot=(0, sx * PI / 2, 0))
            f.add("hb%d%d" % (sx, sy), hub, (sx * 0.790, wy, 0.325), "metal", rot=(0, sx * PI / 2, 0))
    for sy, wy in enumerate(wheels):
        f.box("well%d" % sy, (1.36, 0.80, 0.42), (0, wy, 0.47), "black", bevel=0, ao=False)
    f.add("bp-1", S.cushion((1.74, 0.16, 0.16), 0.05, (0, 0.03, 0), (2, 0, 0)), (0, -2.12, 0.44), "metal_dark")
    for sx in (-1, 1):          # the front bumper is in two halves with the plate between them
        f.add("bp%d1" % sx, S.cushion((0.71, 0.16, 0.16), 0.05, (0, 0.03, 0), (2, 0, 0)), (sx * 0.515, 2.12, 0.44), "metal_dark")
    f.box("pl1", (0.42, 0.20, 0.16), (0, 2.12, 0.44), "plastic_white", bevel=0, ao=False)
    f.hit("c", (1.8, 4.25, 0.95), (0, 0, 0.475))
    f.hit("r", (1.4, 1.9, 1.4), (0, -0.3, 0.7))


def building_far(x, y, w, d, h, yaw=0.0, mat="wall_brick", lit=0.35, seed=1):
    """House for the part of a street nobody can reach: a body and window panes, no frames, no collision."""
    f = F((x, y, 0), yaw, "far")
    f.box("body", (w, d, h), (0, 0, h / 2), mat, tile=3.0, bevel=0, ao=False)
    rnd = random.Random(seed)
    cols = max(1, int(w // 2.4))
    for r in range(max(1, int((h - 1.0) // 3.0))):
        for c in range(cols):
            f.box("w%d_%d" % (r, c), (1.0, 0.16, 1.4), (-w / 2 + (c + 0.5) * w / cols, -d / 2, 1.95 + r * 3.0),
                  "window_warm" if rnd.random() < lit else "glass_dark", bevel=0, ao=False)


def streetlamp(x, y, yaw=0.0, h=5.0, color=(1.0, 0.85, 0.55), energy=1.5, rng=9.0, lit=True, cast=True):
    """cast=False: the lens glows but no light is created (lamps outside the walkable area)."""
    f = F((x, y, 0), yaw, "slamp")
    f.add("pole", S.lathe([(0.15, 0), (0.15, 0.10), (0.11, 0.16), (0.10, 0.55), (0.075, 0.62), (0.050, h - 0.55)], 9), (0, 0, 0), "metal_dark", ao=False)
    f.add("arm", S.tube([(0, 0, h - 0.60), (0.03, 0, h - 0.25), (0.20, 0, h - 0.03), (0.50, 0, h + 0.05), (0.82, 0, h + 0.03)], 0.045, 7, 0.030), (0, 0, 0), "metal_dark", ao=False)
    head = [S.ring(0, 0, -0.055, 0.25, 0.115, 10, 2.6), S.ring(0, 0, -0.005, 0.27, 0.130, 10, 2.6), S.ring(-0.02, 0, 0.060, 0.18, 0.080, 10, 2.4)]
    f.add("head", S.loft(head, uv_len=0.6), (1.0, 0, h - 0.005), "metal_dark", ao=False)
    f.add("lens", S.loft([S.ring(0, 0, -0.095, 0.13, 0.055, 10), S.ring(0, 0, -0.050, 0.20, 0.090, 10)]), (1.0, 0, h - 0.005), "lamp_glow" if lit else "glass_dark", ao=False)
    f.hit("c", (0.24, 0.24, 2.5), (0, 0, 1.25))
    if lit and cast:
        light(f.w((1.0, 0, h - 0.4)), color, energy, rng)


def _trunk(f, h, r, top, seed, mat="bark"):
    rr = random.Random(seed)
    pts = [(0, 0, -0.05)]
    for i in range(1, 5):
        pts.append((rr.uniform(-1, 1) * 0.035 * h / 4 * i, rr.uniform(-1, 1) * 0.035 * h / 4 * i, h * i / 4))
    f.add("trunk", S.tube(pts, r, 7, top), (0, 0, 0), mat, ao=False)
    f.add("flare", S.lathe([(r * 1.65, -0.02), (r * 1.15, 0.12), (r * 0.98, 0.34)], 7), (0, 0, 0), mat, ao=False)
    f.hit("c", (r * 2, r * 2, 2.2), (0, 0, 1.1))
    return pts


def tree_pine(x, y, h=6.0, snow=False):
    seed = int(abs(x * 37 + y * 91)) + 1
    rr = random.Random(seed)
    f = F((x, y, 0), rr.uniform(0, 360), "pine")
    _trunk(f, h * 0.90, 0.028 * h + 0.02, 0.02, seed)
    leaf = "leaf_snow" if snow else "leaf_pine"
    tiers, n = 5, 6
    for i in range(tiers):
        k = i / (tiers - 1)
        R = h * (0.245 - 0.185 * k) * rr.uniform(0.92, 1.08)
        z = h * (0.20 + 0.66 * k)
        H = h * (0.215 - 0.05 * k)
        off = rr.uniform(0, 1)
        lo, mid = [], []
        for j in range(n * 2):          # drooping branch tips alternate with gaps
            a = PI * (j + off) / n
            tip = 1.0 if j % 2 == 0 else 0.62
            r1 = R * tip * rr.uniform(0.90, 1.10)
            lo.append((math.cos(a) * r1, math.sin(a) * r1, z - (0.10 * R if j % 2 == 0 else -0.06 * R)))
            mid.append((math.cos(a) * R * 0.42, math.sin(a) * R * 0.42, z + H * 0.48))
        inner = [(p[0] * 0.25, p[1] * 0.25, z + H * 0.12) for p in lo]
        tipr = [(p[0] * 0.10, p[1] * 0.10, z + H) for p in mid]
        f.add("c%d" % i, S.loft([inner, lo, mid, tipr]), (0, 0, 0), leaf, smooth=25, ao=False)


def tree_round(x, y, h=4.5, mat="leaf_green"):
    seed = int(abs(x * 37 + y * 91)) + 1
    rr = random.Random(seed)
    f = F((x, y, 0), rr.uniform(0, 360), "tree")
    pts = _trunk(f, h * 0.58, 0.030 * h + 0.02, 0.055, seed)
    top = pts[-1]
    for i in range(4):
        a = i * PI / 2 + rr.uniform(-0.4, 0.4)
        b = (math.cos(a) * h * 0.20, math.sin(a) * h * 0.20, h * rr.uniform(0.66, 0.76))
        f.add("br%d" % i, S.tube(S.arc((top[0], top[1], h * 0.45), b, (0, 0, -0.05 * h), 4), 0.045, 5, 0.018), (0, 0, 0), "bark", ao=False)
        s = h * rr.uniform(0.175, 0.215)
        f.add("cl%d" % i, S.blob((s, s, s * 0.78), seed + i, 0.24, 2), b, mat, smooth=20, ao=False)
    s = h * 0.23
    f.add("cl9", S.blob((s, s, s * 0.80), seed + 9, 0.24, 2), (top[0], top[1], h * 0.84), mat, smooth=20, ao=False)


def tree_dead(x, y, h=4.0):
    seed = int(abs(x * 37 + y * 91)) + 1
    rr = random.Random(seed)
    f = F((x, y, 0), rr.uniform(0, 360), "dead")
    pts = _trunk(f, h, 0.030 * h + 0.03, 0.018, seed)
    for i in range(7):
        k = 0.34 + 0.09 * i
        a = i * 2.4 + rr.uniform(-0.3, 0.3)
        ln = h * (0.36 - 0.035 * i) * rr.uniform(0.85, 1.15)
        idx = min(3, int(k * 4))
        t = k * 4 - idx
        p0 = [pts[idx][q] * (1 - t) + pts[idx + 1][q] * t for q in range(3)]
        c, s = math.cos(a), math.sin(a)
        p1 = (p0[0] + c * ln * 0.45, p0[1] + s * ln * 0.45, p0[2] + ln * 0.30)
        p2 = (p1[0] + c * ln * 0.30 - s * ln * 0.15, p1[1] + s * ln * 0.30 + c * ln * 0.15, p1[2] + ln * 0.40)
        f.add("br%d" % i, S.tube([p0, p1, p2], 0.045 - 0.004 * i, 5, 0.007), (0, 0, 0), "bark", ao=False)
        p3 = (p1[0] - s * ln * 0.30, p1[1] + c * ln * 0.30, p1[2] + ln * 0.22)
        f.add("tw%d" % i, S.tube([p1, p3], 0.018, 4, 0.005), (0, 0, 0), "bark", ao=False)


def pillar(x, y, h=3.0, s=0.5, mat="wall_concrete", z=0.0):
    f = F((x, y, z), 0, "pillar")
    f.add("p", S.loft([S.ring(0, 0, zz, s / 2 * 1.10, s / 2 * 1.10, 12, 7.0, 0.5) for zz in (0, h)]), (0, 0, 0), mat, tile=1.5, collide=True)
    f.add("b", S.box((s * 1.18, s * 1.18, 0.12), 0.02), (0, 0, 0.06), mat, tile=1.5)
    f.add("t", S.box((s * 1.18, s * 1.18, 0.10), 0.02), (0, 0, h - 0.05), mat, tile=1.5)


# ------------------------------------------------------------------ diner set
def booth(x, y, yaw=0.0, seat="vinyl_red"):
    """Two high-backed vinyl benches (at local +X and -X) facing a formica table."""
    f = F((x, y, 0), yaw, "booth")
    L = 1.3
    for sx in (-1, 1):
        g = F(f.w((sx * 0.92, 0, 0)), yaw + 90 * sx * -1, "bseat")      # front of the bench looks at the table
        g.box("bx", (L - 0.02, 0.50, 0.30), (0, 0.03, 0.17), "metal_dark", bevel=0)
        g.add("pad", S.cushion((L, 0.58, 0.17), 0.060, (0, 0.02, 0.026), (3, 1, 0)), (0, -0.01, 0.390), seat)
        n = 6
        for i in range(n):          # vertical channels, the classic diner back
            g.add("ch%d" % i, S.cushion((L / n + 0.004, 0.15, 0.70), 0.050, (0.0, 0.030, 0), (1, 0, 1)), (-L / 2 + L / n * (i + 0.5), 0.235, 0.800), seat, rot=(-0.10, 0, 0))
        g.add("bk", S.box((L + 0.03, 0.05, 1.12), 0.015), (0, 0.335, 0.60), "chrome")
        g.add("rl", S.tube([(-L / 2 - 0.02, 0.300, 1.165), (L / 2 + 0.02, 0.300, 1.165)], 0.040, 7), (0, 0, 0), seat)
        g.hit("c", (L, 0.62, 1.15), (0, 0.05, 0.575))
    f.add("top", S.loft([S.ring(0, 0, zz, rx, ry, 16, 6.0) for zz, rx, ry in ((0.720, 0.47, 0.43), (0.726, 0.50, 0.46), (0.758, 0.50, 0.46))]), (0, 0, 0), "chrome")
    f.add("fm", S.loft([S.ring(0, 0, zz, 0.485, 0.445, 16, 6.0) for zz in (0.750, 0.763)]), (0, 0, 0), "plastic_white")
    f.add("post", S.lathe([(0.24, 0), (0.24, 0.012), (0.10, 0.045), (0.045, 0.07), (0.042, 0.66), (0.14, 0.72)], 10), (0, 0, 0), "chrome")
    f.hit("t", (0.95, 0.88, 0.75), (0, 0, 0.375))
    for i, m in enumerate(("plastic_red", "wall_yellow")):
        f.add("sq%d" % i, S.lathe([(0.026, 0), (0.028, 0.01), (0.028, 0.11), (0.014, 0.135), (0.010, 0.150), (0.003, 0.185)], 8), (0.10 + i * 0.075, 0.34, 0.763), m, ao=False)
    f.add("nap", S.box((0.10, 0.09, 0.13), 0.012), (-0.06, 0.34, 0.828), "chrome", ao=False)


def diner_stool(x, y):
    f = F((x, y, 0), 0, "dstool")
    f.add("foot", S.lathe([(0.21, 0), (0.21, 0.012), (0.12, 0.035), (0.045, 0.06), (0.036, 0.10), (0.036, 0.60), (0.09, 0.655)], 12), (0, 0, 0), "chrome")
    f.add("band", S.lathe([(0.195, 0.650), (0.205, 0.655), (0.205, 0.705), (0.195, 0.710)], 14), (0, 0, 0), "chrome")
    f.add("seat", S.lathe([(0.200, 0.700), (0.213, 0.725), (0.205, 0.760), (0.150, 0.782), (0.060, 0.788)], 14), (0, 0, 0), "vinyl_red")
    pts = [(math.cos(a) * 0.155, math.sin(a) * 0.155, 0.27) for a in (2 * PI * i / 10 for i in range(11))]
    f.add("ring", S.tube(pts, 0.011, 5, cap=False), (0, 0, 0), "chrome")
    for i in range(2):
        a = i * PI
        f.add("sp%d" % i, S.tube([(0, 0, 0.27), (math.cos(a) * 0.155, math.sin(a) * 0.155, 0.27)], 0.008, 4), (0, 0, 0), "chrome")
    f.hit("c", (0.36, 0.36, 0.76), (0, 0, 0.38))


def jukebox(x, y, yaw):
    f = F((x, y, 0), yaw, "juke")

    def arch(hw, z0, zs, yy, n=10):
        pts = [(-hw, yy, z0)] + [(-hw * math.cos(PI * i / n), yy, zs + hw * math.sin(PI * i / n)) for i in range(n + 1)] + [(hw, yy, z0)]
        return pts

    f.add("body", S.loft([arch(0.43, 0.06, 1.08, 0.27), arch(0.45, 0.06, 1.08, 0.23), arch(0.45, 0.06, 1.08, -0.20), arch(0.42, 0.06, 1.08, -0.26)]), (0, 0, 0), "wood_red", smooth=35)
    f.box("kick", (0.80, 0.48, 0.06), (0, 0, 0.03), "black", bevel=0)
    for i, (r, m) in enumerate(((0.385, "neon_pink"), (0.325, "neon_blue"))):
        path = [(-r, -0.275, 0.32), (-r, -0.275, 1.08)] + [(-r * math.cos(PI * k / 10), -0.275, 1.08 + r * math.sin(PI * k / 10)) for k in range(1, 10)] + [(r, -0.275, 1.08), (r, -0.275, 0.32)]
        f.add("nt%d" % i, S.tube(path, 0.026, 6), (0, 0, 0), m, ao=False)
    f.add("win", S.loft([arch(0.275, 0.78, 1.08, -0.262), arch(0.265, 0.79, 1.08, -0.276)]), (0, 0, 0), "glass_dark", ao=False)
    f.add("rec", S.lathe([(0.145, 0), (0.145, 0.006)], 14), (0, -0.282, 1.10), "black", rot=(PI / 2, 0, 0), ao=False)
    f.add("lab", S.lathe([(0.05, 0), (0.05, 0.004)], 10), (0, -0.290, 1.10), "vinyl_red", rot=(PI / 2, 0, 0), ao=False)
    f.add("pan", S.prism([(-0.26, 0.60), (-0.37, 0.62), (-0.36, 0.66), (-0.26, 0.755)], 0.54, 0.01), (0, 0, 0), "chrome")
    for i in range(7):
        f.box("kb%d" % i, (0.05, 0.03, 0.022), (-0.21 + i * 0.07, -0.330, 0.690), "plastic_white" if i % 2 else "plastic_red", bevel=0, rot=(0.7, 0, 0))
    for i in range(5):
        f.box("sl%d" % i, (0.52 - abs(i - 2) * 0.05, 0.02, 0.028), (0, -0.268, 0.20 + i * 0.075), "chrome", bevel=0)
    f.hit("c", (0.9, 0.56, 1.5), (0, 0, 0.75))
    light(f.w((0, -0.8, 1.0)), (0.5, 0.6, 1.0), 0.8, 4.5)


def shoes(x, y, yaw=0.0, mat="leather_black", z=0.0):
    f = F((x, y, z), yaw, "shoe")
    prof = [(-0.145, 0.0), (0.135, 0.0), (0.140, 0.055), (0.125, 0.095), (0.040, 0.098), (-0.010, 0.066), (-0.095, 0.052), (-0.140, 0.032)]
    f.add("s", S.prism(prof, 0.095, 0.022), (0, 0, 0), mat, ao=False)
    f.add("in", S.loft([S.ring(0, 0.080, zz, 0.028, 0.044, 8) for zz in (0.094, 0.0995)]), (0, 0, 0), "black", ao=False)


def clothes(x, y, mat="fabric_blue", s=0.32, z=0.0):
    f = F((x, y, z), (x * 91 + y * 47) % 360, "cloth")
    f.add("a", S.blob((s, s * 0.75, s * 0.30), int(abs(x * 17 + y * 29)) + 2, 0.34, 2), (0, 0, s * 0.18), mat, ao=False)
    f.add("b", S.blob((s * 0.55, s * 0.32, s * 0.16), int(abs(x * 7 + y * 13)) + 5, 0.38, 2), (s * 0.8, s * 0.2, s * 0.10), mat, ao=False)


def tv(x, y, z, yaw=0.0, w=1.2, h=0.7, on=True):
    """Wall-mounted flat TV; (x, y, z) is the centre of the panel."""
    f = F((x, y, z), yaw, "tv")
    P.framed(f, "s", w, h, 0.040, -0.070, -0.055, 0.010, "black", "screen_glow" if on else "glass_dark")


def wall_cabinet(x, y, z, yaw=0.0, w=1.2, h=0.7, d=0.35, mat="wood_light"):
    f = F((x, y, z), yaw, "wcab")
    f.box("b", (w, d - 0.02, h), (0, 0.01, h / 2), mat, bevel=0, ao=False)
    f.add("c", S.box((w + 0.05, d + 0.03, 0.04), 0.012), (0, 0, h + 0.015), mat, ao=False)
    n = max(1, int(round(w / 0.48)))
    for i in range(n):
        cx = -w / 2 + w / n * (i + 0.5)
        _panel(f, "d%d" % i, w / n - 0.012, h - 0.02, (cx, -d / 2 + 0.008, h / 2), mat, mat, 0.020, 0.06)
        s = 1 if i % 2 == 0 else -1
        _handle(f, "h%d" % i, (cx + s * (w / n / 2 - 0.045), -d / 2, 0.14), 0.12, 0.007, True)


def hood(x, y, z, yaw=0.0, w=2.0, d=0.9, mat="chrome"):
    """Kitchen extractor: sloped canopy, rim and duct."""
    f = F((x, y, z), yaw, "hood")
    f.add("c", S.box((w, d, 0.50), 0.0, (0.80, 0.55)), (0, 0, 0.33), mat, ao=False)
    f.add("r", S.box((w + 0.04, d + 0.04, 0.10), 0.015), (0, 0, 0.05), mat, ao=False)
    f.box("g", (w - 0.12, d - 0.12, 0.02), (0, 0, -0.005), "black", bevel=0, ao=False)


def coffee_machine(x, y, z, yaw=0.0):
    f = F((x, y, z), yaw, "coffee")
    f.add("b", S.prism([(-0.17, 0), (0.17, 0), (0.17, 0.42), (-0.15, 0.42), (-0.16, 0.27), (0.02, 0.24), (0.02, 0.06), (-0.17, 0.05)], 0.36, 0.018), (0, 0, 0), "black", ao=False)
    f.add("t", S.box((0.35, 0.33, 0.025), 0.008), (0, 0, 0.432), "chrome", ao=False)
    f.box("g", (0.28, 0.13, 0.012), (0, -0.095, 0.056), "chrome", bevel=0, ao=False)
    for sx in (-1, 1):
        f.add("n%d" % sx, S.lathe([(0.012, 0), (0.024, 0.02), (0.024, 0.05)], 7), (sx * 0.07, -0.08, 0.205), "chrome", ao=False)
        f.add("k%d" % sx, S.lathe([(0.018, 0), (0.014, 0.022)], 7), (sx * 0.12, -0.155, 0.345), "chrome", rot=(PI / 2, 0, 0), ao=False)
    f.add("j", S.lathe([(0.040, 0), (0.046, 0.05), (0.034, 0.09)], 8), (-0.07, -0.08, 0.063), "ceramic", ao=False)


def vending(x, y, yaw=0.0, mat="plastic_blue"):
    f = F((x, y, 0), yaw, "vend")
    b, gl, pn = _inset(S.cushion((0.90, 0.78, 1.80), 0.035, (0, 0, 0), (0, 0, 0)), (-0.40, 0.16, -0.31, 0.81, 0.09),
                       (0.22, 0.40, 0.17, 0.69, 0.012))
    f.add("b", b, (0, 0.01, 0.93), mat)
    f.add("gl", gl, (0, 0.01, 0.93), "glass_dark", ao=False)
    f.add("pn", pn, (0, 0.01, 0.93), "metal_dark", ao=False)
    f.box("ft", (0.80, 0.68, 0.05), (0, 0.02, 0.025), "black", bevel=0)
    for r in range(4):
        f.box("s%d" % r, (0.55, 0.07, 0.018), (-0.12, -0.330, 0.70 + r * 0.27), "metal", bevel=0, ao=False)
        for c in range(6):
            m = ("plastic_red", "plastic_green", "flower_a", "plastic_teal", "wood_red")[(r * 2 + c) % 5]
            f.add("c%d%d" % (r, c), S.lathe([(0.026, 0), (0.032, 0.012), (0.032, 0.115), (0.024, 0.128)], 6), (-0.345 + c * 0.09, -0.330, 0.710 + r * 0.27), m, ao=False)
    f.box("ds", (0.12, 0.012, 0.05), (0.31, -0.398, 1.54), "neon_green", bevel=0, ao=False)
    for i in range(9):
        f.box("k%d" % i, (0.028, 0.012, 0.028), (0.27 + (i % 3) * 0.040, -0.400, 1.44 - (i // 3) * 0.042), "plastic_white", bevel=0, ao=False)
    f.add("fl", S.prism([(-0.40, 0.28), (-0.37, 0.28), (-0.37, 0.48), (-0.385, 0.48)], 0.54), (-0.12, 0, 0), "black")
    f.hit("c", (0.9, 0.8, 1.85), (0, 0, 0.925))


def copier(x, y, yaw=0.0):
    f = F((x, y, 0), yaw, "copier")
    b, slot = _inset(S.cushion((0.66, 0.62, 0.86), 0.025, (0, 0, 0), (0, 0, 0)), (-0.28, 0.28, 0.20, 0.29, 0.06))
    f.add("b", b, (0, 0, 0.49), "plastic_white")
    f.add("sl", slot, (0, 0, 0.49), "black", ao=False)
    f.box("ft", (0.58, 0.54, 0.06), (0, 0, 0.03), "black", bevel=0)
    for i in range(3):
        f.add("d%d" % i, S.box((0.60, 0.02, 0.165), 0.008), (0, -0.312, 0.17 + i * 0.185), "plastic_white")
        f.box("g%d" % i, (0.20, 0.012, 0.025), (0, -0.324, 0.215 + i * 0.185), "metal_dark", bevel=0)
    f.add("lid", S.cushion((0.68, 0.60, 0.09), 0.025, (0, 0, 0.010), (1, 1, 0)), (0, 0.02, 0.985), "metal_dark")
    f.add("pn", S.prism([(-0.40, 0.90), (-0.29, 0.93), (-0.29, 0.97), (-0.40, 0.935)], 0.44, 0.01), (0.05, 0, 0), "metal_dark")
    f.box("ds", (0.13, 0.06, 0.008), (0.02, -0.345, 0.963), "screen_glow", bevel=0, rot=(0.30, 0, 0), ao=False)
    f.add("tr", S.box((0.26, 0.36, 0.014), 0.004), (0.46, 0, 0.62), "plastic_white", rot=(0, -0.22, 0))
    f.hit("c", (0.7, 0.66, 1.05), (0, 0, 0.525))


def register(x, y, z, yaw=0.0):
    f = F((x, y, z), yaw, "reg")
    f.add("dr", S.box((0.38, 0.38, 0.10), 0.010), (0, 0, 0.05), "metal_dark", ao=False)
    f.add("b", S.prism([(-0.17, 0.10), (0.17, 0.10), (0.17, 0.25), (0.06, 0.26), (-0.17, 0.145)], 0.35, 0.012), (0, 0, 0), "black", ao=False)
    for r in range(3):
        for c in range(5):
            f.box("k%d%d" % (r, c), (0.030, 0.028, 0.016), (-0.10 + c * 0.044, -0.125 + r * 0.050, 0.172 + r * 0.025), "plastic_white" if c < 4 else "plastic_red", bevel=0, rot=(0.46, 0, 0), ao=False)
    f.add("sc", S.box((0.20, 0.035, 0.10), 0.010), (0, 0.09, 0.32), "black", rot=(-0.15, 0, 0), ao=False)
    f.box("sg", (0.17, 0.006, 0.07), (0, 0.071, 0.321), "neon_green", bevel=0, rot=(-0.15, 0, 0), ao=False)


def curtain(x, y, yaw=0.0, w=2.0, z0=0.1, z1=2.2, mat="fabric_green"):
    """Pleated cloth on a rail, spans w along local X."""
    f = F((x, y, 0), yaw, "curtain")
    n = max(3, int(w / 0.28))

    def fn(u, v):
        a = u * n * 2 * PI
        amp = 0.050 * (0.45 + 0.55 * (1 - v))
        return ((u - 0.5) * w + 0.018 * math.cos(a) * (1 - v), amp * math.sin(a) + 0.012 * math.sin(u * 9), z0 + (z1 - z0) * v)
    f.add("c", S.sheet(fn, n * 6, 3, 0.012), (0, 0, 0), mat, smooth=70)
    f.add("r", S.tube([(-w / 2 - 0.05, 0, z1 + 0.03), (w / 2 + 0.05, 0, z1 + 0.03)], 0.016, 6), (0, 0, 0), "metal", ao=False)


def pipe(p0, p1, r=0.06, mat="metal_rust", every=3.0):
    f = F(p0, 0, "pipe")
    d = [b - a for a, b in zip(p0, p1)]
    ln = math.sqrt(sum(c * c for c in d))
    f.add("p", S.tube([(0, 0, 0), d], r, 7), (0, 0, 0), mat, ao=False)
    for i in range(int(ln / every) + 1):
        a, b = (i * every - 0.05) / ln, (i * every + 0.05) / ln
        f.add("f%d" % i, S.tube([[c * a for c in d], [c * b for c in d]], r * 1.35, 7), (0, 0, 0), mat, ao=False)


def shopfront(x, y, z, yaw=0.0, w=3.6, h=2.6, glow="window_warm", seed=1):
    """Mall unit: lit interior seen through a framed window, goods as silhouettes, fascia sign. Front = -Y."""
    f = F((x, y, z), yaw, "shop")
    rnd = random.Random(seed)
    f.box("bk", (w, 0.04, h), (0, 0.10, h / 2), glow, bevel=0, ao=False)
    for sx in (-1, 1):
        f.box("sd%d" % sx, (0.16, 0.26, h + 0.1), (sx * (w / 2 + 0.02), 0, h / 2), "metal_dark", bevel=0.02, bsegs=1, ao=False)
    f.box("st", (w, 0.24, 0.34), (0, 0, 0.17), "wood_dark", bevel=0.02, bsegs=1, ao=False)
    f.box("fa", (w + 0.24, 0.30, 0.52), (0, 0, h + 0.24), "black", bevel=0.03, bsegs=1, ao=False)
    n = rnd.randint(4, 6)
    for i in range(n):              # sign strokes
        cx = (i - (n - 1) / 2) * 0.36
        f.add("sg%d" % i, S.tube(S.arc((cx - 0.10, -0.17, h + 0.12), (cx + 0.10, -0.17, h + 0.36), (0.09 if i % 2 else -0.09, 0, 0.04), 5), 0.022, 5), (0, 0, 0), glow, ao=False)
    door_x = rnd.choice((-1, 1)) * w * 0.33
    for i, px in enumerate((door_x - 0.48, door_x + 0.48)):
        f.box("dm%d" % i, (0.06, 0.12, h - 0.1), (px, -0.05, h / 2), "metal_dark", bevel=0, ao=False)
    f.box("dt", (0.96, 0.10, 0.07), (door_x, -0.05, 2.08), "metal_dark", bevel=0, ao=False)
    f.add("dh", S.tube([(door_x + 0.36, -0.12, 0.85), (door_x + 0.36, -0.12, 1.25)], 0.016, 5), (0, 0, 0), "metal", ao=False)
    side = -1 if door_x > 0 else 1
    f.box("tr", (w, 0.08, 0.05), (0, -0.05, h - 0.42), "metal_dark", bevel=0, ao=False)
    kind = rnd.choice(("clothes", "shelves"))
    span = w * 0.55
    c0 = side * w * 0.20
    if kind == "clothes":
        for i in range(2):
            px = c0 + (i - 0.5) * span * 0.55
            m = rnd.choice(("cloth_dark", "cloth_red", "cloth_blue", "cloth_white"))
            f.add("mq%d" % i, S.loft([S.ring(0, 0, zz, rx, 0.05, 8) for zz, rx in ((0.72, 0.20), (1.02, 0.12), (1.32, 0.17), (1.50, 0.18), (1.56, 0.06))], uv_len=0.5), (px, 0.01, 0.0), m, ao=False)
            f.add("mh%d" % i, S.lathe([(0.03, 1.56), (0.055, 1.64), (0.06, 1.72), (0.03, 1.79)], 7), (px, 0.01, 0), "plastic_white", ao=False)
            f.add("mp%d" % i, S.lathe([(0.10, 0.34), (0.10, 0.355), (0.015, 0.37), (0.015, 0.74)], 7), (px, 0.01, 0), "metal", ao=False)
    else:
        for r in range(3):
            zz = 0.72 + r * 0.48
            f.box("sh%d" % r, (span, 0.12, 0.03), (c0, 0.02, zz), "wood_dark", bevel=0, ao=False)
            for i in range(6):
                hh = rnd.uniform(0.12, 0.30)
                px = c0 - span / 2 + span * (i + 0.5) / 6
                f.add("g%d_%d" % (r, i), S.lathe([(0.05, 0), (0.07, hh * 0.3), (0.05, hh * 0.8), (0.025, hh)], 7), (px, 0.02, zz + 0.015), rnd.choice(("plastic_red", "plastic_teal", "ceramic", "wood_red", "fabric_purple")), ao=False)


EXPORTS = [n for n, v in list(globals().items()) if callable(v) and getattr(v, "__module__", "") == __name__ and not n.startswith("_")]
for _name in EXPORTS:
    setattr(P, _name, globals()[_name])
