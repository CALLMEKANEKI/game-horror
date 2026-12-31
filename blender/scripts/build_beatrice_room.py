"""
L02 - Beatrice's apartment (studio), PS1 low-poly style, v2 (bigger, softer shapes).

Run (from the project root):
    "C:\\Program Files\\Blender Foundation\\Blender 5.1\\blender.exe" -b -P blender\\scripts\\build_beatrice_room.py

Outputs:
    assets/models/beatrice_room.glb          (import into Godot)
    assets/textures/beatrice_room/*.png      (128x128 textures, generated here)
    blender/src/beatrice_room.blend
    blender/previews/*.png                   (Workbench renders, not part of the game)

Conventions:
    - Blender Z-up, metres. glTF export converts to Y-up for Godot.
    - Object names ending in "-col" get a trimesh StaticBody3D when Godot imports the GLB.
    - Empties named spawn_*, light_*, interact_* are markers. Godot code replaces them.
    - Room interior: x in [-3.5, 3.5], y in [-2.75, 2.75], z in [0, 2.8].
      Back wall (-Y): bed + wardrobe. Left wall (-X): window + sofa. Right wall (+X): desk + bookshelf.
      Front wall (+Y): kitchenette, fridge, door (right).
"""
import math
import os
import zlib

import bmesh
import bpy
import numpy as np
from mathutils import Euler, Quaternion, Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
TEX_DIR = os.path.join(ROOT, "assets", "textures", "beatrice_room")
GLB_PATH = os.path.join(ROOT, "assets", "models", "beatrice_room.glb")
BLEND_PATH = os.path.join(ROOT, "blender", "src", "beatrice_room.blend")
PREVIEW_DIR = os.path.join(ROOT, "blender", "previews")
for d in (TEX_DIR, os.path.dirname(GLB_PATH), os.path.dirname(BLEND_PATH), PREVIEW_DIR):
    os.makedirs(d, exist_ok=True)

SIZE = 128  # texture resolution

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


# ----------------------------------------------------------------------------
# Textures: soft painted look (smooth low-frequency variation, little pixel noise)
# ----------------------------------------------------------------------------
def rng(seed):
    return np.random.default_rng(seed)


def col(rgb):
    return np.array(rgb, dtype=float)


def grid():
    yy, xx = np.mgrid[0:SIZE, 0:SIZE]
    return xx.astype(float), yy.astype(float)


def smooth(r, scale, passes=8):
    """Tileable value noise, smoothstep-interpolated (no visible blocks). `passes` is kept for compatibility."""
    cells = SIZE // scale
    g = r.random((cells, cells))
    xs = (np.arange(SIZE) + 0.5) / scale - 0.5
    i0 = np.floor(xs).astype(int)
    f = xs - i0
    f = f * f * (3 - 2 * f)
    i1 = (i0 + 1) % cells
    i0 = i0 % cells
    a = g[i0, :] * (1 - f)[:, None] + g[i1, :] * f[:, None]
    return a[:, i0] * (1 - f)[None, :] + a[:, i1] * f[None, :]

def tex_paint(base, seed, stain=0.05, fine=0.01):
    r = rng(seed)
    n = (smooth(r, 32) - 0.5) * 2 * stain + (smooth(r, 8, 1) - 0.5) * stain * 0.6 + r.normal(0, fine, (SIZE, SIZE))
    _, yy = grid()
    g = (yy / SIZE - 0.5) * 0.04
    return col(base)[None, None, :] + (n + g)[:, :, None]


def tex_planks(base, seed, ph=16, grain=0.05):
    r = rng(seed)
    img = np.zeros((SIZE, SIZE, 3))
    streak = np.kron(r.random((SIZE, 4)), np.ones((1, SIZE // 4)))
    for _ in range(2):
        streak = (streak + np.roll(streak, 1, 0) * 0.5 + np.roll(streak, -1, 0) * 0.5) / 2
    for i in range(SIZE // ph):
        sl = slice(i * ph, (i + 1) * ph)
        img[sl] = col(base) * (1.0 + r.normal(0, 0.07))
        img[i * ph:i * ph + 1] *= 0.55
        x = int(r.integers(10, SIZE - 10))
        img[sl, x:x + 1] *= 0.6
    img *= (1.0 + (streak - 0.5) * grain * 2)[:, :, None]
    return img + r.normal(0, 0.008, (SIZE, SIZE, 1))


def tex_fabric(base, seed, weave=0.025):
    r = rng(seed)
    xx, yy = grid()
    w = (((xx // 2) + (yy // 2)) % 2) * weave
    low = (smooth(r, 16) - 0.5) * 0.08
    return col(base)[None, None, :] * (1 + (w + low)[:, :, None]) + r.normal(0, 0.006, (SIZE, SIZE, 1))


def tex_flat(base, seed, amp=0.02):
    r = rng(seed)
    return col(base)[None, None, :] + ((smooth(r, 16) - 0.5) * amp * 3)[:, :, None] + r.normal(0, amp * 0.3, (SIZE, SIZE, 1))


def tex_dado(base, seed):
    img = tex_paint(base, seed, 0.03)
    xx, yy = grid()
    img = np.where(((xx % 64) < 2)[:, :, None], img * 0.72, img)
    img = np.where(((xx % 64) >= 62)[:, :, None], img * 1.12, img)
    img = np.where((yy < 6)[:, :, None], img * 1.1, img)
    return img


def tex_tiles(c1, c2, seed):
    r = rng(seed)
    xx, yy = grid()
    tx = (xx // 32).astype(int)
    ty = (yy // 32).astype(int)
    tone = 1 + (r.random((SIZE // 32 + 1, SIZE // 32 + 1)) - 0.5) * 0.08
    img = np.where(((tx + ty) % 2 == 0)[:, :, None], col(c1), col(c2)) * tone[ty, tx][:, :, None]
    grout = ((xx % 32) == 0) | ((yy % 32) == 0)
    return np.where(grout[:, :, None], img * 0.65, img)


def tex_mirror():
    xx, yy = grid()
    g = (xx + yy) / (2.0 * SIZE)
    img = col((0.6, 0.7, 0.78))[None, None, :] * (0.75 + 0.4 * g)[:, :, None]
    streak = np.exp(-((((xx - yy) % 48) - 6) ** 2) / 20.0)
    return img * (1 + 0.35 * streak)[:, :, None]


def tex_window():
    r = rng(7)
    _, yy = grid()
    g = (yy / SIZE)[:, :, None]
    sky = col((0.45, 0.68, 1.0)) * (1 - g) + col((0.95, 0.97, 1.0)) * g
    cloud = np.clip((smooth(r, 32, 2) - 0.55) * 3, 0, 1)[:, :, None]
    return sky * (1 - cloud * 0.6) + col((1, 1, 1)) * cloud * 0.6


def tex_rug(kind, seed, palette):
    r = rng(seed)
    xx, yy = grid()
    u = xx / SIZE - 0.5
    v = yy / SIZE - 0.5
    d = np.maximum(np.abs(u), np.abs(v)) if kind == "rect" else np.sqrt(u * u + v * v)
    idx = np.floor(d * 2 * 6).astype(int) % len(palette)
    img = np.zeros((SIZE, SIZE, 3))
    for i, c in enumerate(palette):
        img[idx == i] = col(c)
    return img + ((smooth(r, 8, 1) - 0.5) * 0.06)[:, :, None]


def tex_poster(seed, bg, border=(0.92, 0.9, 0.86)):
    r = rng(seed)
    xx, yy = grid()
    img = np.zeros((SIZE, SIZE, 3)) + col(bg)
    for _ in range(5):
        cx, cy = r.integers(24, 104, 2)
        rad = int(r.integers(14, 34))
        img[((xx - cx) ** 2 + (yy - cy) ** 2) < rad ** 2] = r.random(3) * 0.65 + 0.3
    img[:5] = img[-5:] = col(border)
    img[:, :5] = img[:, -5:] = col(border)
    return img


def save_tex(name, arr):
    arr = np.clip(arr, 0.0, 1.0)
    rgba = np.ones((SIZE, SIZE, 4))
    rgba[:, :, :3] = arr
    img = bpy.data.images.new(name, SIZE, SIZE, alpha=False)
    img.pixels = rgba[::-1].flatten().tolist()
    img.filepath_raw = os.path.join(TEX_DIR, name + ".png")
    img.file_format = "PNG"
    img.save()
    return img


TEXTURES = {
    "wall_plaster": tex_paint((0.88, 0.76, 0.70), 1),
    "ceiling": tex_paint((0.90, 0.88, 0.84), 2, 0.03),
    "floor_wood": tex_planks((0.55, 0.38, 0.25), 3),
    "wood_dark": tex_planks((0.34, 0.22, 0.15), 4, ph=32),
    "wood_light": tex_planks((0.74, 0.58, 0.40), 5, ph=32),
    "door": tex_planks((0.50, 0.34, 0.24), 23, ph=64),
    "dado": tex_dado((0.46, 0.56, 0.50), 6),
    "trim": tex_paint((0.93, 0.91, 0.87), 25, 0.015),
    "sheets": tex_fabric((0.66, 0.52, 0.70), 7),
    "quilt": tex_fabric((0.82, 0.45, 0.50), 8, 0.04),
    "pillow": tex_fabric((0.94, 0.90, 0.86), 9),
    "curtain": tex_fabric((0.50, 0.34, 0.58), 10),
    "couch": tex_fabric((0.28, 0.50, 0.54), 11, 0.03),
    "tiles": tex_tiles((0.88, 0.88, 0.84), (0.72, 0.80, 0.82), 12),
    "counter": tex_flat((0.32, 0.32, 0.34), 13),
    "metal": tex_flat((0.70, 0.72, 0.74), 14, 0.03),
    "fridge": tex_flat((0.90, 0.90, 0.88), 15, 0.012),
    "black": tex_flat((0.07, 0.07, 0.08), 16, 0.008),
    "mirror": tex_mirror(),
    "window_glow": tex_window(),
    "rug": tex_rug("rect", 17, [(0.72, 0.40, 0.30), (0.92, 0.82, 0.62), (0.50, 0.32, 0.32)]),
    "rug_round": tex_rug("round", 18, [(0.30, 0.52, 0.52), (0.92, 0.85, 0.70), (0.80, 0.52, 0.34)]),
    "poster_a": tex_poster(19, (0.14, 0.12, 0.24)),
    "poster_b": tex_poster(20, (0.84, 0.70, 0.55)),
    "poster_c": tex_poster(21, (0.20, 0.34, 0.40)),
    "pot": tex_flat((0.68, 0.38, 0.26), 22, 0.03),
    "soil": tex_flat((0.22, 0.14, 0.10), 26, 0.02),
    "leaf": tex_flat((0.26, 0.58, 0.30), 27, 0.04),
    "velvet": tex_flat((0.40, 0.12, 0.24), 28, 0.02),
    "lamp_glow": tex_flat((1.0, 0.86, 0.58), 29, 0.01),
    "bottle": tex_flat((0.88, 0.58, 0.68), 30, 0.03),
    "book_a": tex_flat((0.58, 0.22, 0.22), 31, 0.05),
    "book_b": tex_flat((0.22, 0.32, 0.52), 32, 0.05),
    "book_c": tex_flat((0.82, 0.72, 0.46), 33, 0.05),
    "shoe": tex_flat((0.20, 0.16, 0.16), 34, 0.03),
}
IMAGES = {name: save_tex(name, arr) for name, arr in TEXTURES.items()}


# ----------------------------------------------------------------------------
# Materials
# ----------------------------------------------------------------------------
MATERIALS = {}


def make_material(name, emissive=0.0):
    mat = bpy.data.materials.new(name)
    try:
        mat.use_nodes = True
    except Exception:
        pass
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF") or nt.nodes.new("ShaderNodeBsdfPrincipled")
    out = nt.nodes.get("Material Output") or nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = IMAGES[name]
    tex.interpolation = "Closest"
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 1.0
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.0
    if emissive > 0.0:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emissive
    return mat


for _name in IMAGES:
    MATERIALS[_name] = make_material(_name, emissive=2.0 if _name in ("window_glow", "lamp_glow") else 0.0)


# ----------------------------------------------------------------------------
# Geometry helpers
# ----------------------------------------------------------------------------
OBJECTS = {}

# Furniture is authored in the old 7 x 5.5 frame. Each group moves with its wall: (sx, sy) in {-1, 0, 1}.
GROUPS = [
    (("Bed", "Pillow", "Cushion", "Rug_Bed", "Poster_Back", "Nightstand", "Lamp_"), (-1, -1)),
    (("Wardrobe",), (0, -1)),
    (("Mirror_Floor",), (1, -1)),
    (("Desk", "Mirror_Oval", "Stool", "Necklace", "Makeup", "Shelf", "Books"), (1, 0)),
    (("Sofa", "Coffee", "Rug_Round", "Poster_Sofa"), (-1, 1)),
    (("Plant",), (-1, 0)),
    (("Kitchen", "Burner", "Backsplash", "Fridge"), (0, 1)),
    (("Door", "Hook", "Hanging_Bag", "Shoe"), (1, 1)),
]
MARKER_GROUPS = {
    "light_kitchen": (0, 1), "light_lamp_l": (-1, -1), "light_lamp_r": (-1, -1), "light_window": (-1, 0),
    "interact_wardrobe": (0, -1), "interact_mirror": (1, -1), "interact_necklace_box": (1, 0),
    "interact_door": (1, 1), "interact_window": (-1, 0), "interact_bed": (-1, -1),
    "interact_sofa": (-1, 1), "interact_fridge": (0, 1), "interact_bookshelf": (1, 0),
}


def _offset(name):
    for prefixes, (sx, sy) in GROUPS:
        if name.startswith(prefixes):
            return sx * DX, sy * DY
    return 0.0, 0.0


def _shifted(name, loc):
    ox, oy = _offset(name)
    return (loc[0] + ox, loc[1] + oy, loc[2])


def _euler(rot):
    return rot if isinstance(rot, Euler) else Euler(rot)


def _finish(name, bm, mat_name, loc, rot, scale, collide, shift=True):
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(MATERIALS[mat_name])
    obj = bpy.data.objects.new(name + ("-col" if collide else ""), mesh)
    obj.location = _shifted(name, loc) if shift else loc
    obj.rotation_euler = _euler(rot)
    obj.scale = scale
    scene.collection.objects.link(obj)
    OBJECTS[name] = obj
    return obj


def _jitter(bm, amount, name):
    if amount <= 0:
        return
    r = np.random.default_rng(zlib.crc32(name.encode()))
    for v in bm.verts:
        v.co += Vector(r.uniform(-amount, amount, 3))


def _uv_box(bm, loc, tile):
    uv = bm.loops.layers.uv.verify()
    bm.normal_update()
    for f in bm.faces:
        n = f.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        for lp in f.loops:
            c = lp.vert.co + Vector(loc)
            if ax == 0:
                u, v = c.y, c.z
            elif ax == 1:
                u, v = c.x, c.z
            else:
                u, v = c.x, c.y
            lp[uv].uv = (u / tile, v / tile)


def _uv_round(bm, height):
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        for lp in f.loops:
            c = lp.vert.co
            lp[uv].uv = (math.atan2(c.y, c.x) / (2 * math.pi) + 0.5, c.z / max(height, 1e-3) * 0.5 + 0.5)


def _uv_planar(bm, radius):
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        for lp in f.loops:
            c = lp.vert.co
            lp[uv].uv = (c.x / (2 * radius) + 0.5, c.y / (2 * radius) + 0.5)


def add_box(name, size, loc, mat, tile=1.0, rot=(0, 0, 0), collide=False, bevel=0.0, bsegs=2, jitter=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size[0]
        v.co.y *= size[1]
        v.co.z *= size[2]
    _jitter(bm, jitter, name)
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=bsegs, profile=0.5,
                        affect="EDGES", clamp_overlap=True)
    _uv_box(bm, loc, tile)
    return _finish(name, bm, mat, loc, rot, (1, 1, 1), collide)


def add_cyl(name, r1, r2, depth, loc, mat, seg=8, rot=(0, 0, 0), scale=(1, 1, 1), collide=False,
            planar=False, jitter=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r1, radius2=r2, depth=depth)
    _jitter(bm, jitter, name)
    bm.normal_update()
    if planar:
        _uv_planar(bm, max(r1, r2))
    else:
        _uv_round(bm, depth)
    return _finish(name, bm, mat, loc, rot, scale, collide)


def add_ellipsoid(name, radii, loc, mat, segs=8, rings=6, rot=(0, 0, 0), smooth_shading=True, collide=False):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=1.0)
    for v in bm.verts:
        v.co.x *= radii[0]
        v.co.y *= radii[1]
        v.co.z *= radii[2]
    for f in bm.faces:
        f.smooth = smooth_shading
    bm.normal_update()
    _uv_round(bm, radii[2])
    return _finish(name, bm, mat, loc, rot, (1, 1, 1), collide)


def add_curtain(name, x, yc, width, z0, z1, mat, folds=4):
    """Wavy double-layer curtain hanging in a plane parallel to the left wall (faces +X)."""
    bm = bmesh.new()
    nu, nv = folds * 4, 2
    layers = []
    for off in (0.0, 0.015):
        grid_v = []
        for i in range(nu + 1):
            t = i / nu
            y = yc - width / 2 + t * width
            dx = 0.05 * math.sin(t * folds * 2 * math.pi)
            row = []
            for j in range(nv + 1):
                z = z0 + (z1 - z0) * j / nv
                row.append(bm.verts.new((x + dx + off, y, z)))
            grid_v.append(row)
        layers.append(grid_v)
    uv = bm.loops.layers.uv.verify()
    for li, gv in enumerate(layers):
        for i in range(nu):
            for j in range(nv):
                quad = [gv[i][j], gv[i + 1][j], gv[i + 1][j + 1], gv[i][j + 1]]
                if li == 1:
                    quad.reverse()
                f = bm.faces.new(quad)
                for lp in f.loops:
                    lp[uv].uv = (lp.vert.co.y * 2.0, lp.vert.co.z)
    bm.normal_update()
    return _finish(name, bm, mat, (0, 0, 0), (0, 0, 0), (1, 1, 1), False)


class Merged:
    """Collect many small boxes into one mesh (books)."""

    def __init__(self, name, mat):
        self.name, self.mat = name, mat
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.verify()

    def box(self, size, loc):
        r = bmesh.ops.create_cube(self.bm, size=1.0)
        verts = r["verts"]
        for v in verts:
            ox, oy = _offset(self.name)
            v.co.x = v.co.x * size[0] + loc[0] + ox
            v.co.y = v.co.y * size[1] + loc[1] + oy
            v.co.z = v.co.z * size[2] + loc[2]

    def finish(self):
        for f in self.bm.faces:
            for lp in f.loops:
                lp[self.uv].uv = (0.5, 0.5)
        self.bm.normal_update()
        return _finish(self.name, self.bm, self.mat, (0, 0, 0), (0, 0, 0), (1, 1, 1), False, shift=False)


def add_marker(name, loc):
    obj = bpy.data.objects.new(name, None)
    obj.empty_display_type = "PLAIN_AXES"
    obj.empty_display_size = 0.15
    sx, sy = MARKER_GROUPS.get(name, (0, 0))
    obj.location = (loc[0] + sx * DX, loc[1] + sy * DY, loc[2])
    scene.collection.objects.link(obj)
    return obj


# ----------------------------------------------------------------------------
# Room shell: interior x[-3.5,3.5] y[-2.75,2.75] z[0,2.8]
# ----------------------------------------------------------------------------
DX, DY = 1.0, 0.75            # extra half-width / half-depth versus the original 7 x 5.5 room
OXL, OYB, OYF = -3.5, -2.75, 2.75   # old wall positions (furniture is authored in the old frame)
W, D, H = 7.0 + 2 * DX, 5.5 + 2 * DY, 3.6
XL, XR, YB, YF = -W / 2, W / 2, -D / 2, D / 2

add_box("Floor", (W + 0.2, D + 0.2, 0.1), (0, 0, -0.05), "floor_wood", tile=2.0, collide=True)
add_box("Ceiling", (W + 0.2, D + 0.2, 0.1), (0, 0, H + 0.05), "ceiling", tile=2.0, collide=True)
add_box("Wall_Back", (W + 0.2, 0.1, H), (0, YB - 0.05, H / 2), "wall_plaster", tile=2.0, collide=True)

# Left wall (-X) with window opening y[-0.9,0.9], z[0.9,2.1]
add_box("Wall_Left_Low", (0.1, D, 0.9), (XL - 0.05, 0, 0.45), "wall_plaster", tile=2.0, collide=True)
add_box("Wall_Left_High", (0.1, D, H - 2.1), (XL - 0.05, 0, 2.1 + (H - 2.1) / 2), "wall_plaster", tile=2.0, collide=True)
add_box("Wall_Left_A", (0.1, D / 2 - 0.9, 1.2), (XL - 0.05, -(0.9 + (D / 2 - 0.9) / 2), 1.5), "wall_plaster", tile=2.0, collide=True)
add_box("Wall_Left_B", (0.1, D / 2 - 0.9, 1.2), (XL - 0.05, 0.9 + (D / 2 - 0.9) / 2, 1.5), "wall_plaster", tile=2.0, collide=True)
add_box("Wall_Right", (0.1, D, H), (XR + 0.05, 0, H / 2), "wall_plaster", tile=2.0, collide=True)

# Front wall (+Y) with door opening x[2.3,3.2], z[0,2.15]
add_box("Wall_Front_Main", (7.8, 0.1, H), (-0.6, YF + 0.05, H / 2), "wall_plaster", tile=2.0, collide=True)
add_box("Wall_Front_End", (0.3, 0.1, H), (4.35, YF + 0.05, H / 2), "wall_plaster", tile=2.0, collide=True)
add_box("Wall_Front_Lintel", (0.9, 0.1, H - 2.15), (3.75, YF + 0.05, 2.15 + (H - 2.15) / 2), "wall_plaster", tile=2.0, collide=True)

# Wainscot (dado), chair rail, baseboard, crown molding: these make the walls look built, not boxed
add_box("Dado_Back", (W, 0.025, 0.9), (0, YB + 0.0125, 0.45), "dado")
add_box("Dado_Left", (0.025, D, 0.9), (XL + 0.0125, 0, 0.45), "dado")
add_box("Dado_Right", (0.025, D, 0.9), (XR - 0.0125, 0, 0.45), "dado")
add_box("Dado_Front_Main", (7.8, 0.025, 0.9), (-0.6, YF - 0.0125, 0.45), "dado")
add_box("Dado_Front_End", (0.3, 0.025, 0.9), (4.35, YF - 0.0125, 0.45), "dado")
add_box("Rail_Back", (W, 0.045, 0.04), (0, YB + 0.0225, 0.92), "trim")
add_box("Rail_Right", (0.045, D, 0.04), (XR - 0.0225, 0, 0.92), "trim")
add_box("Rail_Front_Main", (7.8, 0.045, 0.04), (-0.6, YF - 0.0225, 0.92), "trim")
add_box("Base_Back", (W, 0.035, 0.12), (0, YB + 0.0175, 0.06), "trim")
add_box("Base_Left", (0.035, D, 0.12), (XL + 0.0175, 0, 0.06), "trim")
add_box("Base_Right", (0.035, D, 0.12), (XR - 0.0175, 0, 0.06), "trim")
add_box("Base_Front_Main", (7.8, 0.035, 0.12), (-0.6, YF - 0.0175, 0.06), "trim")
add_box("Crown_Back", (W, 0.07, 0.07), (0, YB + 0.035, H - 0.035), "trim")
add_box("Crown_Left", (0.07, D, 0.07), (XL + 0.035, 0, H - 0.035), "trim")
add_box("Crown_Right", (0.07, D, 0.07), (XR - 0.035, 0, H - 0.035), "trim")
add_box("Crown_Front", (W, 0.07, 0.07), (0, YF - 0.035, H - 0.035), "trim")

# Door: frame + slab with raised panels + knob
add_box("Door_Jamb_L", (0.06, 0.16, 2.17), (2.27, OYF - 0.02, 1.085), "trim", bevel=0.01, bsegs=1)
add_box("Door_Jamb_R", (0.06, 0.16, 2.17), (3.23, OYF - 0.02, 1.085), "trim", bevel=0.01, bsegs=1)
add_box("Door_Head", (1.02, 0.16, 0.07), (2.75, OYF - 0.02, 2.185), "trim", bevel=0.01, bsegs=1)
add_box("Door", (0.9, 0.05, 2.1), (2.75, OYF + 0.05, 1.05), "door")
add_box("Door_Panel_Top", (0.6, 0.02, 0.8), (2.75, OYF - 0.0, 1.55), "wood_light", bevel=0.015, bsegs=1)
add_box("Door_Panel_Bot", (0.6, 0.02, 0.7), (2.75, OYF - 0.0, 0.6), "wood_light", bevel=0.015, bsegs=1)
add_ellipsoid("Door_Knob", (0.04, 0.04, 0.04), (2.4, OYF - 0.06, 1.0), "metal", segs=6, rings=4)

# Window: deeper frame, sill, mullions, glow, wavy curtains
add_box("Window_Glow", (0.02, 1.8, 1.2), (XL - 0.08, 0, 1.5), "window_glow")
add_box("Window_Frame_Top", (0.09, 1.96, 0.08), (XL + 0.03, 0, 2.12), "trim", bevel=0.01, bsegs=1)
add_box("Window_Frame_Bottom", (0.09, 1.96, 0.06), (XL + 0.03, 0, 0.92), "trim", bevel=0.01, bsegs=1)
add_box("Window_Frame_L", (0.09, 0.08, 1.2), (XL + 0.03, -0.94, 1.5), "trim", bevel=0.01, bsegs=1)
add_box("Window_Frame_R", (0.09, 0.08, 1.2), (XL + 0.03, 0.94, 1.5), "trim", bevel=0.01, bsegs=1)
add_box("Window_Mullion_V", (0.05, 0.04, 1.2), (XL + 0.03, 0, 1.5), "trim")
add_box("Window_Mullion_H", (0.05, 1.8, 0.04), (XL + 0.03, 0, 1.5), "trim")
add_box("Window_Sill", (0.2, 2.1, 0.04), (XL + 0.1, 0, 0.88), "trim", bevel=0.012, bsegs=1)
add_box("Curtain_Rod", (0.04, 2.7, 0.04), (XL + 0.12, 0, 2.28), "wood_dark", bevel=0.01, bsegs=1)
add_curtain("Curtain_L", XL + 0.1, -1.2, 0.8, 0.15, 2.22, "curtain")
add_curtain("Curtain_R", XL + 0.1, 1.2, 0.8, 0.15, 2.22, "curtain")

# ----------------------------------------------------------------------------
# Sleeping area (back wall)
# ----------------------------------------------------------------------------
BX = -2.0
add_box("Bed_Frame", (1.7, 2.2, 0.32), (BX, -1.65, 0.16), "wood_dark", collide=True, bevel=0.03, jitter=0.008)
add_box("Bed_Headboard", (1.8, 0.1, 0.95), (BX, -2.68, 0.7), "wood_dark", bevel=0.05, bsegs=3, jitter=0.01)
add_box("Bed_Mattress", (1.6, 2.05, 0.2), (BX, -1.6, 0.42), "sheets", bevel=0.06, bsegs=3, jitter=0.01)
add_box("Bed_Quilt", (1.64, 1.3, 0.09), (BX, -1.0, 0.54), "quilt", bevel=0.04, bsegs=3, jitter=0.012)
add_ellipsoid("Pillow_L", (0.3, 0.19, 0.1), (BX - 0.4, -2.35, 0.6), "pillow", segs=8, rings=5)
add_ellipsoid("Pillow_R", (0.3, 0.19, 0.1), (BX + 0.4, -2.35, 0.6), "pillow", segs=8, rings=5)
add_ellipsoid("Cushion", (0.2, 0.2, 0.07), (BX + 0.05, -2.1, 0.66), "quilt", segs=8, rings=5, rot=(0.5, 0, 0.3))

for tag, nx in (("L", -3.2), ("R", -0.8)):
    add_box("Nightstand_%s" % tag, (0.5, 0.45, 0.55), (nx, -2.5, 0.275), "wood_light", collide=True, bevel=0.025, jitter=0.006)
    add_box("Nightstand_%s_Drawer" % tag, (0.4, 0.02, 0.18), (nx, -2.265, 0.38), "wood_dark", bevel=0.01, bsegs=1)
    add_ellipsoid("Nightstand_%s_Knob" % tag, (0.02, 0.02, 0.02), (nx, -2.25, 0.38), "metal", segs=5, rings=3)
    add_cyl("Lamp_%s_Base" % tag, 0.07, 0.04, 0.2, (nx, -2.5, 0.65), "metal", seg=6)
    add_cyl("Lamp_%s_Shade" % tag, 0.16, 0.1, 0.2, (nx, -2.5, 0.85), "lamp_glow", seg=8)

# Wardrobe with cornice, feet, panelled doors, round handles
add_box("Wardrobe", (1.7, 0.7, 2.3), (1.0, -2.4, 1.15), "wood_dark", tile=2.0, collide=True, bevel=0.03, jitter=0.008)
add_box("Wardrobe_Cornice", (1.8, 0.78, 0.1), (1.0, -2.36, 2.33), "wood_dark", bevel=0.025, bsegs=1)
add_box("Wardrobe_Door_L", (0.8, 0.04, 2.1), (0.57, -2.03, 1.1), "wood_light", tile=2.5, bevel=0.02, jitter=0.006)
add_box("Wardrobe_Door_R", (0.8, 0.04, 2.1), (1.43, -2.03, 1.1), "wood_light", tile=2.5, bevel=0.02, jitter=0.006)
add_cyl("Wardrobe_Handle_L", 0.015, 0.015, 0.22, (0.92, -2.0, 1.1), "metal", seg=6)
add_cyl("Wardrobe_Handle_R", 0.015, 0.015, 0.22, (1.08, -2.0, 1.1), "metal", seg=6)

# Full-length leaning mirror (right of wardrobe)
add_box("Mirror_Floor_Frame", (0.72, 0.05, 1.8), (2.6, -2.66, 1.0), "wood_dark", rot=(-0.07, 0, 0), bevel=0.03, jitter=0.006)
add_box("Mirror_Floor", (0.58, 0.02, 1.66), (2.6, -2.63, 1.0), "mirror", rot=(-0.07, 0, 0))

add_box("Poster_Back_Frame", (0.78, 0.03, 0.98), (BX, OYB + 0.015, 1.85), "wood_dark", bevel=0.01, bsegs=1)
add_box("Poster_Back", (0.7, 0.02, 0.9), (BX, OYB + 0.03, 1.85), "poster_a")
add_box("Rug_Bed", (2.6, 1.5, 0.014), (BX, -0.1, 0.007), "rug", bevel=0.005, bsegs=1)

# ----------------------------------------------------------------------------
# Vanity / desk (right wall, back half)
# ----------------------------------------------------------------------------
add_box("Desk_Top", (0.75, 1.5, 0.045), (3.1, -0.9, 0.75), "wood_light", collide=True, bevel=0.015, jitter=0.004)
add_box("Desk_Drawers", (0.7, 0.45, 0.72), (3.12, -1.42, 0.36), "wood_light", collide=True, bevel=0.015, jitter=0.004)
add_box("Desk_Drawer_Front_A", (0.02, 0.38, 0.14), (2.77, -1.42, 0.58), "wood_dark", bevel=0.008, bsegs=1)
add_box("Desk_Drawer_Front_B", (0.02, 0.38, 0.14), (2.77, -1.42, 0.38), "wood_dark", bevel=0.008, bsegs=1)
for i, (lx, ly) in enumerate(((2.78, -0.2), (3.42, -0.2))):
    add_cyl("Desk_Leg_%d" % i, 0.035, 0.025, 0.73, (lx, ly, 0.365), "wood_light", seg=6)
add_cyl("Mirror_Oval_Frame", 0.34, 0.34, 0.035, (3.46, -0.9, 1.6), "wood_dark", seg=12,
        rot=(0, math.pi / 2, 0), scale=(1.45, 1.0, 1.0))
add_cyl("Mirror_Oval", 0.3, 0.3, 0.03, (3.44, -0.9, 1.6), "mirror", seg=12,
        rot=(0, math.pi / 2, 0), scale=(1.45, 1.0, 1.0), planar=True)
add_cyl("Stool_Seat", 0.2, 0.2, 0.08, (2.4, -0.9, 0.46), "couch", seg=10)
for i, (dx, dy) in enumerate(((0.12, 0.12), (-0.12, 0.12), (0.12, -0.12), (-0.12, -0.12))):
    add_cyl("Stool_Leg_%d" % i, 0.025, 0.018, 0.42, (2.4 + dx, -0.9 + dy, 0.21), "wood_dark", seg=5)
add_box("Necklace_Box", (0.13, 0.1, 0.055), (3.0, -0.5, 0.8), "velvet", bevel=0.01, bsegs=1)
add_cyl("Makeup_Bottle_A", 0.025, 0.02, 0.12, (3.2, -1.0, 0.83), "bottle", seg=6)
add_cyl("Makeup_Bottle_B", 0.03, 0.03, 0.08, (3.05, -1.15, 0.81), "bottle", seg=6)
add_cyl("Makeup_Bottle_C", 0.02, 0.02, 0.16, (3.25, -0.75, 0.85), "bottle", seg=6)

# ----------------------------------------------------------------------------
# Bookshelf (right wall, front half) with merged book meshes
# ----------------------------------------------------------------------------
SX, SY0, SY1 = 3.32, 0.4, 1.7
add_box("Shelf_Side_A", (0.34, 0.03, 1.9), (SX, SY0 - 0.015, 0.95), "wood_dark", collide=True)
add_box("Shelf_Side_B", (0.34, 0.03, 1.9), (SX, SY1 + 0.015, 0.95), "wood_dark", collide=True)
add_box("Shelf_Back", (0.02, 1.3, 1.9), (3.49, 1.05, 0.95), "wood_dark")
add_box("Shelf_Top", (0.36, 1.36, 0.03), (SX, 1.05, 1.915), "wood_dark", bevel=0.008, bsegs=1)
shelf_zs = (0.05, 0.5, 0.95, 1.4)
for i, z in enumerate(shelf_zs):
    add_box("Shelf_Board_%d" % i, (0.33, 1.3, 0.03), (SX, 1.05, z + 0.015), "wood_dark", collide=True)
books = {"book_a": Merged("Books_A", "book_a"), "book_b": Merged("Books_B", "book_b"), "book_c": Merged("Books_C", "book_c")}
br = np.random.default_rng(99)
for z in shelf_zs:
    y = SY0 + 0.04
    while y < SY1 - 0.1:
        bw = float(br.uniform(0.03, 0.06))
        bh = float(br.uniform(0.22, 0.36))
        mat = ("book_a", "book_b", "book_c")[int(br.integers(0, 3))]
        if br.random() < 0.12:
            y += 0.15  # gap
            continue
        books[mat].box((0.22, bw, bh), (3.36, y + bw / 2, z + 0.03 + bh / 2))
        y += bw + 0.004
for m in books.values():
    m.finish()

# ----------------------------------------------------------------------------
# Living area: sofa, coffee table, rug (left wall, front half)
# ----------------------------------------------------------------------------
SFX, SFY = -3.0, 1.75
add_box("Sofa_Base", (0.9, 1.8, 0.4), (SFX, SFY, 0.2), "couch", collide=True, bevel=0.05, bsegs=3, jitter=0.01)
add_box("Sofa_Back", (0.22, 1.8, 0.55), (SFX - 0.34, SFY, 0.67), "couch", bevel=0.07, bsegs=3, jitter=0.012)
add_box("Sofa_Arm_N", (0.9, 0.2, 0.34), (SFX, SFY - 0.9, 0.57), "couch", bevel=0.07, bsegs=3, jitter=0.01)
add_box("Sofa_Arm_S", (0.9, 0.2, 0.34), (SFX, SFY + 0.9, 0.57), "couch", bevel=0.07, bsegs=3, jitter=0.01)
add_box("Sofa_Seat_A", (0.65, 0.7, 0.14), (SFX + 0.05, SFY - 0.38, 0.47), "couch", bevel=0.05, bsegs=3, jitter=0.01)
add_box("Sofa_Seat_B", (0.65, 0.7, 0.14), (SFX + 0.05, SFY + 0.38, 0.47), "couch", bevel=0.05, bsegs=3, jitter=0.01)
add_ellipsoid("Sofa_Pillow", (0.2, 0.2, 0.08), (SFX - 0.1, SFY - 0.55, 0.7), "quilt", segs=8, rings=5, rot=(0.2, 0.6, 0.4))
add_box("Poster_Sofa_Frame", (0.03, 0.88, 0.68), (OXL + 0.015, SFY, 1.5), "wood_dark", bevel=0.01, bsegs=1)
add_box("Poster_Sofa", (0.02, 0.8, 0.6), (OXL + 0.03, SFY, 1.5), "poster_b")

add_cyl("Coffee_Table_Top", 0.45, 0.45, 0.045, (-1.65, 1.65, 0.4), "wood_light", seg=12, collide=True)
add_cyl("Coffee_Table_Stem", 0.06, 0.06, 0.38, (-1.65, 1.65, 0.19), "wood_dark", seg=6)
add_cyl("Coffee_Table_Base", 0.22, 0.22, 0.03, (-1.65, 1.65, 0.015), "wood_dark", seg=10)
add_cyl("Rug_Round", 1.2, 1.2, 0.014, (-1.9, 1.65, 0.007), "rug_round", seg=16, scale=(1.15, 0.95, 1.0), planar=True)

# Plant by the window
add_cyl("Plant_Pot", 0.17, 0.12, 0.3, (-3.15, -1.45, 0.15), "pot", seg=8)
add_cyl("Plant_Soil", 0.15, 0.15, 0.02, (-3.15, -1.45, 0.3), "soil", seg=8)
for i in range(7):
    a = i * (2 * math.pi / 7) + 0.3
    tilt = 0.45 + 0.12 * (i % 3)
    depth = 0.55 + 0.1 * (i % 2)
    q = Quaternion(Vector((-math.sin(a), math.cos(a), 0)), tilt)
    base = Vector((-3.15, -1.45, 0.3))
    center = base + q @ Vector((0, 0, depth / 2))
    add_cyl("Plant_Leaf_%d" % i, 0.09, 0.0, depth, tuple(center), "leaf", seg=5, rot=q.to_euler())

# ----------------------------------------------------------------------------
# Kitchenette (front wall) and fridge
# ----------------------------------------------------------------------------
add_box("Kitchen_Base", (2.4, 0.62, 0.86), (0.1, 2.44, 0.43), "wood_light", collide=True, bevel=0.012, bsegs=1, jitter=0.004)
add_box("Kitchen_Counter", (2.46, 0.66, 0.04), (0.1, 2.43, 0.88), "counter", bevel=0.012, bsegs=1)
add_box("Kitchen_Doors", (2.3, 0.02, 0.6), (0.1, 2.12, 0.45), "wood_dark", bevel=0.01, bsegs=1)
add_cyl("Kitchen_Sink", 0.22, 0.2, 0.025, (-0.6, 2.43, 0.9), "metal", seg=10)
add_cyl("Kitchen_Tap_V", 0.015, 0.015, 0.22, (-0.6, 2.65, 1.0), "metal", seg=6)
add_box("Kitchen_Tap_H", (0.03, 0.16, 0.03), (-0.6, 2.58, 1.11), "metal")
add_cyl("Burner_A", 0.09, 0.09, 0.02, (0.55, 2.35, 0.91), "black", seg=10)
add_cyl("Burner_B", 0.09, 0.09, 0.02, (0.85, 2.35, 0.91), "black", seg=10)
add_cyl("Burner_C", 0.07, 0.07, 0.02, (0.55, 2.6, 0.91), "black", seg=10)
add_cyl("Burner_D", 0.07, 0.07, 0.02, (0.85, 2.6, 0.91), "black", seg=10)
add_box("Kitchen_Upper", (1.6, 0.36, 0.62), (-0.3, 2.57, 1.85), "wood_light", bevel=0.012, bsegs=1, jitter=0.004)
add_box("Backsplash", (2.4, 0.02, 0.62), (0.1, 2.74, 1.2), "tiles")
add_box("Fridge", (0.6, 0.65, 1.75), (1.6, 2.425, 0.875), "fridge", collide=True, bevel=0.04, bsegs=2, jitter=0.006)
add_box("Fridge_Seam", (0.5, 0.02, 0.02), (1.6, 2.09, 1.25), "black")
add_cyl("Fridge_Handle_Top", 0.012, 0.012, 0.4, (1.78, 2.07, 1.5), "metal", seg=5)
add_cyl("Fridge_Handle_Bot", 0.012, 0.012, 0.25, (1.78, 2.07, 0.9), "metal", seg=5)

# Coat hooks between fridge and door
add_box("Hook_Board", (0.38, 0.03, 0.09), (2.1, OYF - 0.015, 1.75), "wood_dark", bevel=0.01, bsegs=1)
for i, hx in enumerate((1.98, 2.1, 2.22)):
    add_cyl("Hook_%d" % i, 0.012, 0.012, 0.07, (hx, OYF - 0.065, 1.75), "metal", seg=5, rot=(math.pi / 2, 0, 0))
add_ellipsoid("Hanging_Bag", (0.12, 0.05, 0.16), (2.1, OYF - 0.08, 1.52), "quilt", segs=7, rings=5)

# Shoe rack by the door (right wall)
add_box("Shoe_Rack", (0.3, 0.7, 0.3), (3.3, 2.25, 0.15), "wood_dark", collide=True, bevel=0.015, bsegs=1)
add_ellipsoid("Shoe_A", (0.2, 0.07, 0.06), (3.3, 2.1, 0.33), "shoe", segs=7, rings=4, rot=(0, 0, 0.3))
add_ellipsoid("Shoe_B", (0.2, 0.07, 0.06), (3.3, 2.35, 0.33), "shoe", segs=7, rings=4, rot=(0, 0, -0.2))

# Dining table and chairs
TX, TY = 0.6, 0.4
add_cyl("Table_Top", 0.55, 0.55, 0.045, (TX, TY, 0.75), "wood_light", seg=12, collide=True)
add_cyl("Table_Stem", 0.07, 0.09, 0.73, (TX, TY, 0.365), "wood_dark", seg=6)
add_cyl("Table_Base", 0.3, 0.3, 0.035, (TX, TY, 0.0175), "wood_dark", seg=10)


def chair(tag, cx, cy, facing):
    add_cyl("Chair_%s_Seat" % tag, 0.22, 0.22, 0.055, (cx, cy, 0.45), "wood_dark", seg=8, collide=True)
    add_box("Chair_%s_Back" % tag, (0.4, 0.045, 0.45), (cx, cy - facing * 0.2, 0.74), "wood_dark", bevel=0.02, bsegs=2, jitter=0.005)
    for j, (dx, dy) in enumerate(((-0.15, -0.15), (0.15, -0.15), (-0.15, 0.15), (0.15, 0.15))):
        add_cyl("Chair_%s_Leg_%d" % (tag, j), 0.022, 0.016, 0.43, (cx + dx, cy + dy, 0.215), "wood_dark", seg=5)


chair("A", TX, -0.25, 1)
chair("B", TX, 1.05, -1)

# Ceiling fixture
add_cyl("Ceiling_Lamp", 0.2, 0.2, 0.06, (0, 0.2, H - 0.03), "lamp_glow", seg=10)
add_cyl("Ceiling_Lamp_L", 0.2, 0.2, 0.06, (-2.8, 0.0, H - 0.03), "lamp_glow", seg=10)
add_cyl("Ceiling_Lamp_R", 0.2, 0.2, 0.06, (2.8, 0.0, H - 0.03), "lamp_glow", seg=10)

# ----------------------------------------------------------------------------
# Markers (Godot replaces these)
# ----------------------------------------------------------------------------
add_marker("spawn_player", (1.7, -0.5, 0.0))
add_marker("light_ceiling", (0, 0.2, H - 0.25))
add_marker("light_ceiling_l", (-2.8, 0.0, H - 0.25))
add_marker("light_ceiling_r", (2.8, 0.0, H - 0.25))
add_marker("light_kitchen", (0.1, 1.9, 2.4))
add_marker("light_lamp_l", (-3.2, -2.5, 1.0))
add_marker("light_lamp_r", (-0.8, -2.5, 1.0))
add_marker("light_window", (-3.2, 0.0, 1.6))
add_marker("interact_wardrobe", (1.0, -1.75, 1.2))
add_marker("interact_mirror", (2.6, -2.25, 1.2))
add_marker("interact_necklace_box", (3.0, -0.5, 0.9))
add_marker("interact_door", (2.75, 2.3, 1.1))
add_marker("interact_window", (-3.1, 0.0, 1.5))
add_marker("interact_bed", (BX, -0.8, 0.6))
add_marker("interact_sofa", (-2.7, SFY, 0.6))
add_marker("interact_fridge", (1.6, 1.85, 1.1))
add_marker("interact_bookshelf", (3.0, 1.05, 1.0))

tri_count = sum(
    sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == "MESH"
)
print("BUILD: meshes=%d markers=%d triangles=%d" % (
    sum(1 for o in bpy.data.objects if o.type == "MESH"),
    sum(1 for o in bpy.data.objects if o.type == "EMPTY"),
    tri_count,
))

# ----------------------------------------------------------------------------
# Export + save
# ----------------------------------------------------------------------------
bpy.ops.export_scene.gltf(
    filepath=GLB_PATH,
    export_format="GLB",
    export_yup=True,
    export_apply=True,
    export_cameras=False,
    export_lights=False,
    export_materials="EXPORT",
    export_image_format="AUTO",
)
print("EXPORT:", GLB_PATH, os.path.getsize(GLB_PATH), "bytes")
bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)

# ----------------------------------------------------------------------------
# Preview renders (Workbench, only for checking layout)
# ----------------------------------------------------------------------------
world = bpy.data.worlds.new("PreviewWorld")
world.color = (0.04, 0.04, 0.06)
scene.world = world
scene.render.engine = "BLENDER_WORKBENCH"
shading = scene.display.shading
shading.light = "STUDIO"
shading.color_type = "TEXTURE"
shading.show_object_outline = False
scene.render.resolution_x = 960
scene.render.resolution_y = 540
scene.render.image_settings.file_format = "PNG"


def render_view(name, cam_loc, target, lens=18.0, hide_prefix=()):
    cam_data = bpy.data.cameras.new(name)
    cam_data.lens = lens
    cam = bpy.data.objects.new(name, cam_data)
    scene.collection.objects.link(cam)
    cam.location = cam_loc
    direction = Vector(target) - Vector(cam_loc)
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam
    hidden = [o for key, o in OBJECTS.items() if any(key.startswith(p) for p in hide_prefix)]
    for o in hidden:
        o.hide_render = True
    scene.render.filepath = os.path.join(PREVIEW_DIR, name + ".png")
    bpy.ops.render.render(write_still=True)
    for o in hidden:
        o.hide_render = False
    print("RENDER:", scene.render.filepath)


FRONT_RIGHT = ("Ceiling", "Wall_Right", "Wall_Front", "Dado_Right", "Dado_Front", "Rail_Right", "Rail_Front",
               "Base_Right", "Base_Front", "Crown_Right", "Crown_Front", "Door", "Hook", "Hanging_Bag",
               "Shelf_Back")
render_view("beatrice_room_layout_top", (0.0, 0.0, 13.0), (0.0, 0.0, 0.0), lens=24.0, hide_prefix=("Ceiling", "Crown"))
render_view("beatrice_room_cutaway", (10.0, 10.0, 8.0), (0.0, 0.0, 0.6), lens=24.0, hide_prefix=FRONT_RIGHT)
render_view("beatrice_room_door_corner", (4.2, 3.1, 2.3), (-2.8, -1.0, 0.8))
render_view("beatrice_room_window_corner", (-4.0, -1.5, 2.2), (3.0, 2.0, 0.9))
render_view("beatrice_room_to_door", (-1.5, -1.5, 1.7), (3.7, 3.4, 1.0))
