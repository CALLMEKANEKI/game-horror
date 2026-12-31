"""
Shape generators for props that must not look like stacked boxes.

Every function returns a bmesh in local coordinates (metres, Z up). Use them through the frame in props.py:

    f = P.F((x, y, 0), yaw, "sofa")
    f.add("seat", S.cushion((0.8, 0.7, 0.18)), (0, 0, 0.45), "fabric_blue")

Pick the generator by how the real object is made:
    lathe    turned / round things: cups, lamps, bowls, barrels, bottles
    tube     bent rods, legs, branches, handles, cables
    cushion  anything soft and stuffed: sofa, mattress, pillow, seat pads
    sheet    cloth and thin curved panels: quilts, curtains, chair backs, leaves
    prism    a side silhouette with a width: car cabins, arm rests, dumpsters
    loft     a body whose cross-section changes: people, cars, toilets
"""
import math

import bmesh
import numpy as np
from mathutils import Euler, Matrix, Vector


def _v(p):
    return p if isinstance(p, Vector) else Vector(p)


def move(bm, loc=(0, 0, 0), rot=(0, 0, 0)):
    """Transform a shape in place, so several can be joined into one object."""
    bm.transform(Matrix.Translation(_v(loc)) @ Euler(rot).to_matrix().to_4x4())
    return bm


def join(*parts):
    out = bmesh.new()
    uv_out = out.loops.layers.uv.new("UVMap")
    keep = out.faces.layers.int.new("keep_uv")
    for bm in parts:
        uv_in = bm.loops.layers.uv.active
        k_in = bm.faces.layers.int.get("keep_uv")
        vs = [out.verts.new(v.co) for v in bm.verts]
        bm.verts.index_update()
        for fc in bm.faces:
            try:
                nf = out.faces.new([vs[v.index] for v in fc.verts])
            except ValueError:
                continue
            nf[keep] = fc[k_in] if k_in else 0
            if uv_in:
                for a, b in zip(nf.loops, fc.loops):
                    a[uv_out].uv = b[uv_in].uv
        bm.free()
    out.normal_update()
    return out


def _done(bm, recalc=True):
    if recalc:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    return bm


def _mark_uv(bm):
    """Faces that carry their own UVs (the frame then skips box projection for them)."""
    keep = bm.faces.layers.int.new("keep_uv")
    for fc in bm.faces:
        fc[keep] = 1


# ------------------------------------------------------------------ lofted bodies
def loft(rings, cap=True, uv_len=None):
    """rings: list of closed rings (same point count). uv_len: metres per texture repeat for wrapped UVs."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    vr = [[bm.verts.new(_v(p)) for p in ring] for ring in rings]
    n = len(rings[0])
    dist = [0.0]
    for a, b in zip(rings, rings[1:]):
        dist.append(dist[-1] + (sum((_v(p) for p in b), Vector()) / n - sum((_v(p) for p in a), Vector()) / n).length)
    for i in range(len(vr) - 1):
        for j in range(n):
            k = (j + 1) % n
            quad = (vr[i][j], vr[i][k], vr[i + 1][k], vr[i + 1][j])
            fc = bm.faces.new(quad)
            if uv_len:
                us = (j / n, (j + 1) / n, (j + 1) / n, j / n)
                ws = (dist[i], dist[i], dist[i + 1], dist[i + 1])
                for lp, u, w in zip(fc.loops, us, ws):
                    lp[uv].uv = (u, w / uv_len)
    if uv_len:
        _mark_uv(bm)
    if cap:
        bm.faces.new(list(reversed(vr[0])))
        bm.faces.new(vr[-1])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    return _done(bm)


def ring(cx, cy, z, rx, ry, seg=8, power=2.0, phase=0.5):
    """Horizontal ellipse ring. power > 2 gives a rounded rectangle (superellipse)."""
    pts = []
    for i in range(seg):
        a = 2 * math.pi * (i + phase) / seg
        c, s = math.cos(a), math.sin(a)
        e = 2.0 / power
        pts.append((cx + rx * math.copysign(abs(c) ** e, c), cy + ry * math.copysign(abs(s) ** e, s), z))
    return pts


def lathe(profile, seg=10, cap=True):
    """profile: [(radius, z), ...] from bottom to top, spun around Z."""
    return loft([ring(0, 0, z, max(r, 1e-4), max(r, 1e-4), seg) for r, z in profile], cap, uv_len=0.6)


def tube(path, r, seg=6, r2=None, cap=True):
    """Round rod along a path. r2: radius at the far end (tapers linearly)."""
    pts = [_v(p) for p in path]
    r2 = r if r2 is None else r2
    rings, up = [], None
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        if up is None:
            up = d.orthogonal().normalized()
        up = (up - d * up.dot(d)).normalized()
        side = d.cross(up)
        rad = r + (r2 - r) * i / max(1, len(pts) - 1)
        rings.append([p + (up * math.cos(a) + side * math.sin(a)) * rad
                      for a in (2 * math.pi * (j + 0.5) / seg for j in range(seg))])
    return loft(rings, cap, uv_len=0.6)


def arc(p0, p1, bulge, n=5):
    """Points from p0 to p1 bending by the vector `bulge` at the middle."""
    a, b, c = _v(p0), _v(p1), _v(bulge)
    return [a.lerp(b, t) + c * (4 * t * (1 - t)) for t in (i / (n - 1) for i in range(n))]


# ------------------------------------------------------------------ soft and rounded solids
def cushion(size, r=0.05, crown=(0.0, 0.0, 0.03), mids=(1, 1, 0), taper=(1.0, 1.0), sag=0.0):
    """Rounded box whose faces swell outwards by `crown` (x, y, z metres). mids: extra cuts per axis so the
    swelling can bend. taper: (x, y) scale at the top. sag: dip in the middle of the top (a used seat)."""
    h = [s / 2 for s in size]
    r = min(r, min(h) * 0.98)

    def axis(k):
        inner = h[k] - r
        cuts = [-h[k], -inner]
        for i in range(mids[k]):
            cuts.append(-inner + 2 * inner * (i + 1) / (mids[k] + 1))
        return cuts + [inner, h[k]]

    ax = [axis(k) for k in range(3)]
    bm = bmesh.new()
    cache = {}

    def vert(i, j, k):
        key = (i, j, k)
        if key not in cache:
            p = Vector((ax[0][i], ax[1][j], ax[2][k]))
            c = Vector([max(-(h[q] - r), min(h[q] - r, p[q])) for q in range(3)])
            d = p - c
            if d.length > 1e-9:
                p = c + d.normalized() * r
            q = [p[m] / h[m] for m in range(3)]
            out = Vector(p)
            for m in range(3):
                a, b = (m + 1) % 3, (m + 2) % 3
                out[m] += crown[m] * q[m] * max(0.0, 1 - q[a] ** 2) * max(0.0, 1 - q[b] ** 2)
            if q[2] > 0 and sag:
                out.z -= sag * max(0.0, 1 - q[0] ** 2) * max(0.0, 1 - q[1] ** 2)
            t = (q[2] + 1) / 2
            out.x *= 1 + (taper[0] - 1) * t
            out.y *= 1 + (taper[1] - 1) * t
            cache[key] = bm.verts.new(out)
        return cache[key]

    n = [len(a) - 1 for a in ax]
    for i in range(n[0]):
        for j in range(n[1]):
            for k in (0, n[2]):
                bm.faces.new((vert(i, j, k), vert(i + 1, j, k), vert(i + 1, j + 1, k), vert(i, j + 1, k)))
    for i in range(n[0]):
        for k in range(n[2]):
            for j in (0, n[1]):
                bm.faces.new((vert(i, j, k), vert(i + 1, j, k), vert(i + 1, j, k + 1), vert(i, j, k + 1)))
    for j in range(n[1]):
        for k in range(n[2]):
            for i in (0, n[0]):
                bm.faces.new((vert(i, j, k), vert(i, j + 1, k), vert(i, j + 1, k + 1), vert(i, j, k + 1)))
    return _done(bm)


def pillow(w, d, t, pinch=0.12):
    """Two swollen sheets sewn at the edge, with corners pulled in."""
    n = 5
    bm = bmesh.new()

    def pt(i, j, side):
        u, v = -1 + 2 * i / (n - 1), -1 + 2 * j / (n - 1)
        pull = 1 - pinch * (1 - abs(u) ** 2) * abs(v) ** 3 * 0.8
        pull2 = 1 - pinch * (1 - abs(v) ** 2) * abs(u) ** 3 * 0.8
        z = t / 2 * ((1 - u ** 4) * (1 - v ** 4)) ** 0.5
        return Vector((u * w / 2 * pull2, v * d / 2 * pull, z * side))

    for side in (1, -1):
        g = [[bm.verts.new(pt(i, j, side)) for j in range(n)] for i in range(n)]
        for i in range(n - 1):
            for j in range(n - 1):
                bm.faces.new((g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    return _done(bm)


def sheet(fn, nu, nv, thick=0.02):
    """Thin surface: fn(u, v) -> point, u and v in 0..1. Thickness is added along the surface normal."""
    bm = bmesh.new()
    p = [[_v(fn(i / nu, j / nv)) for j in range(nv + 1)] for i in range(nu + 1)]

    def normal(i, j):
        du = p[min(i + 1, nu)][j] - p[max(i - 1, 0)][j]
        dv = p[i][min(j + 1, nv)] - p[i][max(j - 1, 0)]
        c = du.cross(dv)
        return c.normalized() if c.length > 1e-9 else Vector((0, 0, 1))

    top = [[bm.verts.new(p[i][j]) for j in range(nv + 1)] for i in range(nu + 1)]
    bot = [[bm.verts.new(p[i][j] - normal(i, j) * thick) for j in range(nv + 1)] for i in range(nu + 1)]
    for i in range(nu):
        for j in range(nv):
            bm.faces.new((top[i][j], top[i + 1][j], top[i + 1][j + 1], top[i][j + 1]))
            bm.faces.new((bot[i][j + 1], bot[i + 1][j + 1], bot[i + 1][j], bot[i][j]))
    for i in range(nu):
        bm.faces.new((top[i + 1][0], top[i][0], bot[i][0], bot[i + 1][0]))
        bm.faces.new((top[i][nv], top[i + 1][nv], bot[i + 1][nv], bot[i][nv]))
    for j in range(nv):
        bm.faces.new((top[0][j], top[0][j + 1], bot[0][j + 1], bot[0][j]))
        bm.faces.new((top[nu][j + 1], top[nu][j], bot[nu][j], bot[nu][j + 1]))
    return _done(bm)


def prism(outline, width, bevel=0.0):
    """Side silhouette [(y, z), ...] given a width along X, with optional rounded shoulders."""
    c = Vector((sum(p[0] for p in outline) / len(outline), sum(p[1] for p in outline) / len(outline)))

    def at(x, inset):
        out = []
        for y, z in outline:
            d = Vector((y, z)) - c
            k = max(0.0, 1 - inset / max(d.length, 1e-6))
            out.append((x, c.x + d.x * k, c.y + d.y * k))
        return out

    w = width / 2
    if bevel > 0:
        rings = [at(-w, bevel), at(-w + bevel * 0.3, bevel * 0.3), at(-w + bevel, 0),
                 at(w - bevel, 0), at(w - bevel * 0.3, bevel * 0.3), at(w, bevel)]
    else:
        rings = [at(-w, 0), at(w, 0)]
    return loft(rings)


def box(size, bevel=0.0, taper=(1.0, 1.0)):
    """Plain or chamfered box, for the parts that really are boxes. taper: (x, y) scale at the top."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        t = v.co.z + 0.5
        v.co = Vector((v.co.x * size[0] * (1 + (taper[0] - 1) * t), v.co.y * size[1] * (1 + (taper[1] - 1) * t),
                       v.co.z * size[2]))
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=1, profile=0.5, affect="EDGES",
                        clamp_overlap=True)
    return _done(bm)


def blob(radii, seed=1, rough=0.12, sub=2):
    """Irregular round mass: foliage, bags, heaps of clothes."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    r = np.random.default_rng(seed)
    dirs = r.normal(size=(7, 3))
    phase = r.uniform(0, 6.28, 7)
    for v in bm.verts:
        n = v.co.normalized()
        k = 1 + rough * sum(math.sin(3.1 * n.dot(Vector(d)) + p) for d, p in zip(dirs, phase)) / 2.2
        v.co = Vector((n.x * radii[0] * k, n.y * radii[1] * k, n.z * radii[2] * k))
    return _done(bm)


# ------------------------------------------------------------------ flush panels
def inlay(outline, mat, shapes, place, normal, points=()):
    """A flat face with other materials cut into it: {material: bmesh}. outline and every (polygon, material) in shapes are
    2D point lists, a later shape covers the earlier ones. All parts share their corner points, so vertex snapping cannot
    push one through another. place(u, v) gives the 3D point, points are extra corners inside the outline."""
    from mathutils.geometry import delaunay_2d_cdt
    co, faces, mats = [Vector(p) for p in points], [], []
    for poly, m in [(outline, mat)] + list(shapes):
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, list(poly[1:]) + [poly[0]]))
        faces.append(list(range(len(co), len(co) + len(poly))))
        mats.append(m)
        co += [Vector(p) for p in (poly if area > 0 else reversed(poly))]
    verts, _, tris, _, _, owner = delaunay_2d_cdt(co, [], faces, 0, 1e-5)
    out, made = {}, {}
    for tri, ids in zip(tris, owner):
        if not ids:
            continue
        m = mats[max(ids)]
        bm = out.setdefault(m, bmesh.new()) if m not in out else out[m]
        vs = [made.get((m, i)) or made.setdefault((m, i), bm.verts.new(place(*verts[i]))) for i in tri]
        fc = bm.faces.new(vs)
        fc.normal_update()
        if fc.normal.dot(_v(normal)) < 0:
            fc.normal_flip()
    for bm in out.values():
        bm.normal_update()
    return out


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def split_faces(bm, test):
    """Move the faces where test(face) is true to a second bmesh. Returns (rest, picked)."""
    pick = bm.copy()
    for b, keep in ((bm, False), (pick, True)):
        b.normal_update()
        bmesh.ops.delete(b, geom=[f for f in b.faces if bool(test(f)) != keep], context="FACES")
    return bm, pick
