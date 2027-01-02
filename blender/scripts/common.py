"""
Shared helpers for the Blender location scripts (PS1 low-poly look).

Usage in a build script:
    import os, sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import common as C
    C.init(root, "car_interior")
    C.make_textures({"name": ndarray(128,128,3), ...}, emissive={"glow": 2.0})
    C.add_box(...); C.add_cyl(...); C.add_marker(...)
    C.export_glb(); C.save_blend(); C.render_view(...)

Conventions (same as CLAUDE.md): Blender Z-up metres, "-col" suffix = trimesh collision,
empties spawn_* / cam_* / light_* / interact_* are markers replaced in Godot.
"""
import math
import os
import zlib

import bmesh
import bpy
import numpy as np
from mathutils import Euler, Vector

SIZE = 128


class _Ctx:
    pass


ctx = _Ctx()


def init(root, name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ctx.root, ctx.name = root, name
    ctx.tex_dir = os.path.join(root, "assets", "textures", name)
    ctx.glb = os.path.join(root, "assets", "models", name + ".glb")
    ctx.blend = os.path.join(root, "blender", "src", name + ".blend")
    ctx.preview_dir = os.path.join(root, "blender", "previews")
    for d in (ctx.tex_dir, os.path.dirname(ctx.glb), os.path.dirname(ctx.blend), ctx.preview_dir):
        os.makedirs(d, exist_ok=True)
    ctx.scene = bpy.context.scene
    ctx.materials, ctx.images, ctx.objects = {}, {}, {}


# ---------------------------------------------------------------- textures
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
    r = np.random.default_rng(seed)
    n = (smooth(r, 32) - 0.5) * 2 * stain + (smooth(r, 8, 1) - 0.5) * stain * 0.6 + r.normal(0, fine, (SIZE, SIZE))
    _, yy = grid()
    return col(base)[None, None, :] + (n + (yy / SIZE - 0.5) * 0.04)[:, :, None]


def tex_flat(base, seed, amp=0.02):
    r = np.random.default_rng(seed)
    return col(base)[None, None, :] + ((smooth(r, 16) - 0.5) * amp * 3)[:, :, None] + r.normal(0, amp * 0.3, (SIZE, SIZE, 1))


def tex_fabric(base, seed, weave=0.025):
    r = np.random.default_rng(seed)
    xx, yy = grid()
    w = (((xx // 2) + (yy // 2)) % 2) * weave
    low = (smooth(r, 16) - 0.5) * 0.08
    return col(base)[None, None, :] * (1 + (w + low)[:, :, None]) + r.normal(0, 0.006, (SIZE, SIZE, 1))


def tex_mirror():
    xx, yy = grid()
    g = (xx + yy) / (2.0 * SIZE)
    img = col((0.6, 0.7, 0.78))[None, None, :] * (0.75 + 0.4 * g)[:, :, None]
    streak = np.exp(-((((xx - yy) % 48) - 6) ** 2) / 20.0)
    return img * (1 + 0.35 * streak)[:, :, None]


def make_textures(textures, emissive=None):
    """textures: {name: ndarray}. emissive: {name: strength}. Saves PNGs and builds one material per name."""
    emissive = emissive or {}
    for name, arr in textures.items():
        arr = np.clip(arr, 0.0, 1.0)
        rgba = np.ones((SIZE, SIZE, 4))
        rgba[:, :, :3] = arr
        img = bpy.data.images.new(name, SIZE, SIZE, alpha=False)
        img.pixels = rgba[::-1].flatten().tolist()
        img.filepath_raw = os.path.join(ctx.tex_dir, name + ".png")
        img.file_format = "PNG"
        img.save()
        ctx.images[name] = img
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        nt = mat.node_tree
        bsdf = nt.nodes.get("Principled BSDF") or nt.nodes.new("ShaderNodeBsdfPrincipled")
        out = nt.nodes.get("Material Output") or nt.nodes.new("ShaderNodeOutputMaterial")
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = img
        tex.interpolation = "Closest"
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = 1.0
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = 0.0
        if emissive.get(name, 0.0) > 0.0:
            nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = emissive[name]
        ctx.materials[name] = mat


# ---------------------------------------------------------------- geometry
def _finish(name, bm, mat_name, loc, rot, collide):
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(ctx.materials[mat_name])
    obj = bpy.data.objects.new(name + ("-col" if collide else ""), mesh)
    obj.location = loc
    obj.rotation_euler = rot if isinstance(rot, Euler) else Euler(rot)
    ctx.scene.collection.objects.link(obj)
    ctx.objects[name] = obj
    return obj


def _jitter(bm, amount, name):
    if amount <= 0:
        return
    r = np.random.default_rng(zlib.crc32(name.encode()))
    for v in bm.verts:
        v.co += Vector(r.uniform(-amount, amount, 3))


def uv_layer(bm):
    """The UV layer, named UVMap like the ones in shapes.py. verify() would call a new one "Float2", and join() in
    merge_static matches layers by name: mixed names leave part of the merged mesh without UVs."""
    layers = bm.loops.layers.uv
    return layers.get("UVMap") or layers.active or layers.new("UVMap")


def _uv_box(bm, loc, tile):
    uv = uv_layer(bm)
    bm.normal_update()
    for f in bm.faces:
        n = f.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        for lp in f.loops:
            c = lp.vert.co + Vector(loc)
            u, v = ((c.y, c.z), (c.x, c.z), (c.x, c.y))[ax]
            lp[uv].uv = (u / tile, v / tile)


def _uv_round(bm, height):
    uv = uv_layer(bm)
    for f in bm.faces:
        for lp in f.loops:
            c = lp.vert.co
            lp[uv].uv = (math.atan2(c.y, c.x) / (2 * math.pi) + 0.5, c.z / max(height, 1e-3) * 0.5 + 0.5)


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
    return _finish(name, bm, mat, loc, rot, collide)


def add_cyl(name, r1, r2, depth, loc, mat, seg=8, rot=(0, 0, 0), collide=False):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r1, radius2=r2, depth=depth)
    bm.normal_update()
    _uv_round(bm, depth)
    return _finish(name, bm, mat, loc, rot, collide)


def add_ellipsoid(name, radii, loc, mat, segs=8, rings=6, rot=(0, 0, 0), collide=False):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=1.0)
    for v in bm.verts:
        v.co.x *= radii[0]
        v.co.y *= radii[1]
        v.co.z *= radii[2]
    for f in bm.faces:
        f.smooth = True
    bm.normal_update()
    _uv_round(bm, radii[2])
    return _finish(name, bm, mat, loc, rot, collide)


def add_bmesh(name, bm, loc, mat, tile=1.0, rot=(0, 0, 0), collide=False, smooth=42.0):
    """Finish a bmesh from shapes.py: box-projected UVs where the shape has none, smooth shading by angle."""
    uv = uv_layer(bm)
    keep = bm.faces.layers.int.get("keep_uv")
    bm.normal_update()
    for f in bm.faces:
        f.smooth = smooth > 0
        if keep and f[keep]:
            continue
        ax = max(range(3), key=lambda i: abs(f.normal[i]))
        for lp in f.loops:
            co = lp.vert.co
            u, v = ((co.y, co.z), (co.x, co.z), (co.x, co.y))[ax]
            lp[uv].uv = (u / tile, v / tile)
    if smooth > 0:
        limit = math.radians(smooth)
        for e in bm.edges:
            e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(3.2) < limit
    return _finish(name, bm, mat, loc, rot, collide)


def shade(obj, floor_z=0.0, on=True):
    """Fake contact shadow in vertex colours: darker near the floor and on faces that look down.
    Read by ps1_spatial.gdshader through COLOR."""
    mesh = obj.data
    layer = mesh.color_attributes.new("Shade", "BYTE_COLOR", "CORNER")
    mesh.color_attributes.active_color = layer
    if not on:
        layer.data.foreach_set("color", [1.0] * (4 * len(mesh.loops)))
        return obj
    rot = obj.rotation_euler.to_matrix()
    for poly in mesh.polygons:
        nz = (rot @ poly.normal).z
        face = 1.0 if nz > -0.3 else 0.70
        for li in poly.loop_indices:
            z = (rot @ mesh.vertices[mesh.loops[li].vertex_index].co).z + obj.location.z - floor_z
            t = max(0.0, min(1.0, z / 0.45))
            k = face * (0.66 + 0.34 * t * t * (3 - 2 * t))
            layer.data[li].color = (k, k, k, 1.0)
    return obj


def add_collider(name, size, loc, rot=(0, 0, 0)):
    """Box that only exists as collision in Godot. Not counted, not rendered."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name + "-colonly", mesh)
    obj.location = loc
    obj.rotation_euler = rot if isinstance(rot, Euler) else Euler(rot)
    obj.hide_render = True
    ctx.scene.collection.objects.link(obj)
    return obj


def add_marker(name, loc):
    obj = bpy.data.objects.new(name, None)
    obj.empty_display_type = "PLAIN_AXES"
    obj.empty_display_size = 0.15
    obj.location = loc
    ctx.scene.collection.objects.link(obj)
    return obj


def merge_static(cell=6.0):
    """Join meshes that share a material inside each cell, so one prop is a few draw calls instead of dozens.
    Cells stay small because Godot's Compatibility renderer limits the lights per object. Collision meshes are kept,
    and so is every object with o["keep"] set. ctx.storey: floor to floor height; storeys are not joined with each other."""
    groups = {}
    for o in [o for o in bpy.data.objects if o.type == "MESH"]:
        if o.name.split(".")[0].endswith(("-col", "-colonly")) or o.get("keep"):
            continue
        if not o.data.color_attributes:
            shade(o, 0.0, False)
        c = sum((o.matrix_world @ Vector(b) for b in o.bound_box), Vector()) / 8
        key = (o.data.materials[0].name, int(c.x // cell), int(c.y // cell), c.z > getattr(ctx, "storey", 1e9) - 0.1)
        groups.setdefault(key, []).append(o)
    for (mat, cx, cy, up), objs in groups.items():
        if len(objs) > 1:
            with bpy.context.temp_override(active_object=objs[0], object=objs[0], selected_objects=objs, selected_editable_objects=objs):
                bpy.ops.object.join()
        objs[0].name = "Props_%s_%d_%d%s" % (mat, cx, cy, "_up" if up else "")
    ctx.objects = {o.name: o for o in bpy.data.objects if o.type == "MESH"}


def stats():
    meshes = [o for o in bpy.data.objects if o.type == "MESH" and not o.name.endswith("-colonly")]
    tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in meshes)
    markers = sum(1 for o in bpy.data.objects if o.type == "EMPTY")
    print("BUILD: meshes=%d markers=%d triangles=%d" % (len(meshes), markers, tris))


# ---------------------------------------------------------------- export / preview
def export_glb():
    bpy.ops.export_scene.gltf(filepath=ctx.glb, export_format="GLB", export_yup=True, export_apply=True,
                              export_cameras=False, export_lights=False, export_materials="EXPORT",
                              export_image_format="AUTO", export_vertex_color="ACTIVE")
    print("EXPORT:", ctx.glb, os.path.getsize(ctx.glb), "bytes")


def save_blend():
    bpy.ops.wm.save_as_mainfile(filepath=ctx.blend)


def setup_preview():
    world = bpy.data.worlds.new("PreviewWorld")
    world.color = (0.04, 0.04, 0.06)
    ctx.scene.world = world
    ctx.scene.render.engine = "BLENDER_WORKBENCH"
    sh = ctx.scene.display.shading
    sh.light = "STUDIO"
    sh.color_type = "TEXTURE"
    sh.show_object_outline = False
    ctx.scene.render.resolution_x = 960
    ctx.scene.render.resolution_y = 540
    ctx.scene.render.image_settings.file_format = "PNG"


def render_view(name, cam_loc, target, lens=18.0, hide_prefix=(), ortho=None):
    cam_data = bpy.data.cameras.new(name)
    cam_data.lens = lens
    if ortho:
        cam_data.type = 'ORTHO'
        cam_data.ortho_scale = ortho
    cam = bpy.data.objects.new(name, cam_data)
    ctx.scene.collection.objects.link(cam)
    cam.location = cam_loc
    cam.rotation_euler = (Vector(target) - Vector(cam_loc)).to_track_quat("-Z", "Y").to_euler()
    ctx.scene.camera = cam
    hidden = [o for key, o in ctx.objects.items() if any(key.startswith(p) for p in hide_prefix)]
    for o in hidden:
        o.hide_render = True
    ctx.scene.render.filepath = os.path.join(ctx.preview_dir, ctx.name + "_" + name + ".png")
    bpy.ops.render.render(write_still=True)
    for o in hidden:
        o.hide_render = False
    print("RENDER:", ctx.scene.render.filepath)
