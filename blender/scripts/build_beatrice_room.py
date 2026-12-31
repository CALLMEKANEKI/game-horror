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
import sys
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

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import props as P  # noqa: E402
import shapes as S  # noqa: E402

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
    "wood_dark": P.LIB["wood_dark"](),
    "wood_light": P.LIB["wood_light"](),
    "door": P.LIB["wood_red"](),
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

# Let props.py build into this scene: same materials, textures and object list.
P.reset()
C.ctx.root, C.ctx.name, C.ctx.scene = ROOT, "beatrice_room", scene
C.ctx.tex_dir, C.ctx.glb, C.ctx.blend, C.ctx.preview_dir = TEX_DIR, GLB_PATH, BLEND_PATH, PREVIEW_DIR
C.ctx.materials, C.ctx.images, C.ctx.objects = MATERIALS, IMAGES, OBJECTS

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

# Everything below uses the shared props (furniture.py). Coordinates are real room coordinates.
P.door(3.75, YF + 0.05, 0, 0.9, 2.1, "door", trim="trim")
P.window(XL - 0.03, 0, 0.9, 90, 1.8, 1.2, "window_glow", trim="trim")
P.curtain(XL + 0.13, -1.25, 90, 0.85, 0.15, 2.25, "curtain")
P.curtain(XL + 0.13, 1.25, 90, 0.85, 0.15, 2.25, "curtain")

# ---- sleeping area (back wall)
BX, SFY = -2.0, 1.75
P.bed(-3.0, -2.36, 180, 1.6, 2.0, "sheets", "quilt", "wood_dark", made=True)
P.F((-2.95, -2.78, 0), 0, "deco").add("c", S.pillow(0.40, 0.40, 0.15), (0, 0, 0.66), "quilt", rot=(-0.55, 0, 0.12))
for nx in (-4.2, -1.8):
    P.nightstand(nx, -3.26, 180, 0.48, 0.42, 0.55, "wood_light")
    P.table_lamp(nx, -3.28, 0.55)
P.wardrobe(1.0, -3.18, 180, 1.7, 2.35, "wood_dark")
add_box("Mirror_Floor_Frame", (0.72, 0.05, 1.8), (2.6, -2.66, 1.0), "wood_dark", rot=(-0.07, 0, 0), bevel=0.03, jitter=0.006)
add_box("Mirror_Floor", (0.58, 0.02, 1.66), (2.6, -2.63, 1.0), "mirror", rot=(-0.07, 0, 0))
add_box("Poster_Back_Frame", (0.78, 0.03, 0.98), (BX, OYB + 0.015, 1.85), "wood_dark", bevel=0.01, bsegs=1)
add_box("Poster_Back", (0.7, 0.02, 0.9), (BX, OYB + 0.03, 1.85), "poster_a")
add_box("Rug_Bed", (2.6, 1.5, 0.014), (BX, -0.1, 0.007), "rug", bevel=0.005, bsegs=1)

# ---- vanity (right wall)
P.desk(4.12, -0.9, -90, 1.5, 0.72, "wood_light", pc=False)
add_cyl("Mirror_Oval_Frame", 0.34, 0.34, 0.035, (3.46, -0.9, 1.6), "wood_dark", seg=12,
        rot=(0, math.pi / 2, 0), scale=(1.45, 1.0, 1.0))
add_cyl("Mirror_Oval", 0.3, 0.3, 0.03, (3.44, -0.9, 1.6), "mirror", seg=12,
        rot=(0, math.pi / 2, 0), scale=(1.45, 1.0, 1.0), planar=True)
P.stool(3.42, -0.9, "couch", 0.46, 0.20)
P.F((4.0, -0.5, 0.76), -90, "jewel").add("b", S.cushion((0.14, 0.10, 0.06), 0.012, (0, 0, 0.004), (1, 0, 0)), (0, 0, 0.03), "velvet", ao=False)
for i, (bx, by, bh) in enumerate(((4.2, -1.0, 0.12), (4.05, -1.15, 0.09), (4.25, -0.75, 0.16))):
    P.F((bx, by, 0.76), 0, "bottle").add("b", S.lathe([(0.024, 0), (0.030, bh * 0.25), (0.024, bh * 0.60), (0.009, bh * 0.70), (0.009, bh * 0.85), (0.014, bh * 0.88), (0.012, bh)], 8), (0, 0, 0), "bottle", ao=False)
P.shelf(4.32, 1.05, -90, 1.3, 1.9, 0.34, "wood_dark", True, 9)

# ---- living area (left wall)
P.sofa(-4.04, 2.5, 90, 1.95, "couch")
P.F((-4.05, 1.92, 0), 90, "deco").add("c", S.pillow(0.42, 0.42, 0.16), (0, 0.10, 0.70), "quilt", rot=(1.25, 0, 0.15))
add_box("Poster_Sofa_Frame", (0.03, 0.88, 0.68), (OXL + 0.015, SFY, 1.5), "wood_dark", bevel=0.01, bsegs=1)
add_box("Poster_Sofa", (0.02, 0.8, 0.6), (OXL + 0.03, SFY, 1.5), "poster_b")
add_cyl("Rug_Round", 1.2, 1.2, 0.014, (-1.9, 1.65, 0.007), "rug_round", seg=16, scale=(1.15, 0.95, 1.0), planar=True)
P.table(-2.65, 2.4, 0, 0.9, 0.9, 0.42, "wood_light", "wood_dark", rnd=True)
P.cup(-2.75, 2.5, 0.42)
P.plant(-4.12, -1.95, 1.05, "pot")

# ---- kitchenette (front wall)
P.counter(0.1, 3.18, 0, 2.4, 0.62, 0.9, "wood_light", "counter")
f = P.F((-0.6, 3.18, 0.9), 0, "ksink")
f.add("rim", S.loft([S.ring(0, 0, zz, rx, ry, 14, 5.0) for zz, rx, ry in ((0.0, 0.26, 0.20), (0.008, 0.26, 0.20), (0.008, 0.23, 0.17), (0.002, 0.21, 0.15))]), (0, 0, 0), "metal", ao=False)
f.add("tap", S.tube([(0, 0.23, 0), (0, 0.23, 0.22), (0, 0.20, 0.27), (0, 0.13, 0.275), (0, 0.09, 0.23)], 0.014, 6), (0, 0, 0), "metal", ao=False)
f = P.F((0.7, 3.18, 0.9), 0, "hob")
f.add("plate", S.box((0.56, 0.48, 0.014), 0.005), (0, 0, 0.007), "black", ao=False)
for i, (dx, dy, r) in enumerate(((-0.14, -0.11, 0.09), (0.14, -0.11, 0.075), (-0.14, 0.12, 0.075), (0.14, 0.12, 0.09))):
    f.add("b%d" % i, S.lathe([(r, 0.014), (r, 0.022), (r * 0.8, 0.026), (r * 0.3, 0.020)], 10), (dx, dy, 0), "metal", ao=False)
P.wall_cabinet(-0.3, 3.31, 1.54, 0, 1.6, 0.62, 0.36, "wood_light")
add_box("Backsplash", (2.4, 0.02, 0.62), (0.1, 2.74, 1.2), "tiles")
P.fridge(1.6, 3.16, 0, "fridge", 1.75)
add_box("Hook_Board", (0.38, 0.03, 0.09), (2.1, OYF - 0.015, 1.75), "wood_dark", bevel=0.01, bsegs=1)
for hx in (2.98, 3.10, 3.22):
    P.F((hx, YF, 1.75), 0, "hook").add("h", S.tube([(0, -0.03, 0.02), (0, -0.075, 0.015), (0, -0.085, 0.045)], 0.010, 5), (0, 0, 0), "metal", ao=False)
f = P.F((3.10, YF - 0.09, 1.50), 0, "bag")
f.add("b", S.cushion((0.26, 0.09, 0.24), 0.035, (0, 0.02, 0), (1, 0, 1), (0.82, 0.7)), (0, 0, 0), "quilt", ao=False)
f.add("s", S.tube([(-0.09, 0, 0.11), (-0.06, 0.02, 0.24), (0, 0.03, 0.27), (0.06, 0.02, 0.24), (0.09, 0, 0.11)], 0.009, 5), (0, 0, 0), "velvet", ao=False)
f = P.F((4.32, 3.0, 0), -90, "rack")
for zz in (0.10, 0.30):
    f.add("b%d" % int(zz * 10), S.box((0.72, 0.29, 0.025), 0.006), (0, 0, zz), "wood_dark")
for sx in (-1, 1):
    f.add("s%d" % sx, S.box((0.025, 0.29, 0.34), 0.006), (sx * 0.36, 0, 0.17), "wood_dark")
f.hit("c", (0.75, 0.3, 0.34), (0, 0, 0.17))
for sy, sz in ((2.83, 0.3125), (2.95, 0.3125), (3.14, 0.1125), (3.26, 0.1125)):
    P.shoes(4.32, sy, -90, "shoe" if sz > 0.2 else "velvet", sz)

# ---- dining table and chairs
P.table(0.6, 0.4, 0, 1.1, 1.1, 0.75, "wood_light", "wood_dark", rnd=True)
P.chair(0.6, -0.28, 180, "wood_dark", "quilt")
P.chair(0.6, 1.08, 0, "wood_dark", "quilt")

# Ceiling fixture
P.F((0, 0.2, H), 0, "clamp").add("g", S.lathe([(0.07, -0.115), (0.15, -0.095), (0.20, -0.055), (0.215, -0.02), (0.215, 0)], 12), (0, 0, 0), "lamp_glow", ao=False)
P.F((-2.8, 0.0, H), 0, "clamp").add("g", S.lathe([(0.07, -0.115), (0.15, -0.095), (0.20, -0.055), (0.215, -0.02), (0.215, 0)], 12), (0, 0, 0), "lamp_glow", ao=False)
P.F((2.8, 0.0, H), 0, "clamp").add("g", S.lathe([(0.07, -0.115), (0.15, -0.095), (0.20, -0.055), (0.215, -0.02), (0.215, 0)], 12), (0, 0, 0), "lamp_glow", ao=False)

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

bpy.context.view_layer.update()
C.merge_static()
OBJECTS = C.ctx.objects

tri_count = sum(
    sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == "MESH" and not o.name.endswith("-colonly")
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
    export_vertex_color="ACTIVE",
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
