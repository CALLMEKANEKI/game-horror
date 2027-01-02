"""
Characters: skinned body, shared skeleton, idle and walk, GLB export.

Run (from the project root), builds the sample body of prompt 04 (a):
    "C:\\Program Files\\Blender Foundation\\Blender 5.1\\blender.exe" -b --python-exit-code 1 -P blender\\scripts\\characters.py

Outputs: assets/models/body_sample.glb, assets/textures/body_sample/*.png, blender/src/body_sample.blend

Conventions:
    - Blender Z-up, metres. The character looks along -Y, its left side is +X. Names end in _l / _r.
    - Every vertex gets its bone weights by hand, ring by ring: a joint is three rings (12 / 50 / 88 %).
    - Poses are rotations in armature axes, applied on top of the parent: see Pose.
    - Animations named "<name>-loop" loop in Godot.
    - common.export_glb() and merge_static() are for static scenes only. Use export_character() here.
"""
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
FPS = 30
HEIGHT = 1.75

# ------------------------------------------------------------------ skeleton
ARM_TILT = math.radians(35)                     # bind pose: arms 35 degrees away from the body
ARM_DIR = Vector((math.sin(ARM_TILT), 0, -math.cos(ARM_TILT)))
ARM_OUT = Vector((math.cos(ARM_TILT), 0, math.sin(ARM_TILT)))       # across the arm, away from the body
SHOULDER = Vector((0.170, 0.003, 1.390))
HIP, KNEE, ANKLE = Vector((0.090, 0.005, 0.920)), Vector((0.088, -0.002, 0.490)), Vector((0.088, 0.016, 0.085))
BALL, TOE_TIP, HEEL = Vector((0.090, -0.100, 0.020)), Vector((0.090, -0.180, 0.0)), Vector((0.090, 0.070, 0.0))


ARM_LONG = 1.0                                  # arm length of a character, times this. Set it before building


def arm(d, out=0.0, y=0.0):
    return SHOULDER + ARM_DIR * (d * ARM_LONG) + ARM_OUT * out + Vector((0, y, 0))


def bones():
    """name -> (parent, head, tail)"""
    out = {
        "root": (None, Vector((0, 0, 0)), Vector((0, 0.15, 0))),
        "hips": ("root", Vector((0, 0.008, 0.930)), Vector((0, 0.006, 1.020))),
        "spine": ("hips", Vector((0, 0.006, 1.020)), Vector((0, 0.004, 1.200))),
        "chest": ("spine", Vector((0, 0.004, 1.200)), Vector((0, 0.006, 1.485))),
        "neck": ("chest", Vector((0, 0.006, 1.485)), Vector((0, 0.000, 1.555))),
        "head": ("neck", Vector((0, 0.000, 1.555)), Vector((0, 0.000, 1.750))),
    }
    for s, sx in (("l", 1), ("r", -1)):
        def m(v):
            return Vector((v.x * sx, v.y, v.z))
        for name, parent, head, tail in (
                ("shoulder", "chest", Vector((0.030, 0.003, 1.445)), SHOULDER), ("upper_arm", "shoulder_", SHOULDER, arm(0.285)),
                ("forearm", "upper_arm_", arm(0.285), arm(0.535)), ("hand", "forearm_", arm(0.535), arm(0.635)),
                ("fingers", "hand_", arm(0.635), arm(0.715)), ("thumb", "hand_", arm(0.560, 0, -0.028), arm(0.630, 0, -0.066)),
                ("thigh", "hips", HIP, KNEE), ("shin", "thigh_", KNEE, ANKLE),
                ("foot", "shin_", ANKLE, BALL), ("toe", "foot_", BALL, TOE_TIP + Vector((0, 0, 0.015)))):
            out["%s_%s" % (name, s)] = (parent + s if parent.endswith("_") else parent, m(head), m(tail))
    return out


def build_armature(name, scale=1.0):
    """scale: body height / HEIGHT. Everything is modelled and posed at HEIGHT and scaled on the way out."""
    data = bpy.data.armatures.new(name)
    rig = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    for bone, (parent, head, tail) in bones().items():
        e = data.edit_bones.new(bone)
        e.head, e.tail = head * scale, tail * scale
        e.align_roll(Vector((0, 0, 1)) if abs((tail - head).normalized().z) < 0.7 else Vector((0, -1, 0)))
        if parent:
            e.parent = data.edit_bones[parent]
    bpy.ops.object.mode_set(mode="OBJECT")
    return rig


# ------------------------------------------------------------------ body mesh
def smoothstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


SPINE_JOINTS = (("spine", 1.020, 0.060), ("chest", 1.200, 0.080), ("neck", 1.485, 0.030), ("head", 1.550, 0.025))


def spine_weights(z):
    w, rest = {}, 1.0
    for bone, joint, half in reversed(SPINE_JOINTS):
        share = smoothstep((z - joint) / (2 * half) + 0.5)
        w[bone] = rest * share
        rest -= w[bone]
    w["hips"] = rest
    return w


class Body:
    """One closed skin: torso and head, legs that share the torso's lower edge, arms that share the edge of an arm hole."""

    def __init__(self):
        self.bm = bmesh.new()
        self.uv = C.uv_layer(self.bm)
        self.weights, self.shade = [], []
        self.mat = 0                            # material slot of the faces added next

    def vert(self, co, weights, shade=1.0):
        total = sum(weights.values())
        self.weights.append({b: w / total for b, w in weights.items() if w / total > 0.01})
        self.shade.append(shade)
        return self.bm.verts.new(co)

    def face(self, vs, uvs):
        if len({v for v in vs}) < 3:
            return
        f = self.bm.faces.new(vs)
        f.material_index = self.mat
        for lp, uv in zip(f.loops, uvs):
            lp[self.uv].uv = uv

    def tube(self, rings, flip=False, u0=0.0, v0=0.0, reps=1.0, skip=()):
        """Joins rings of the same size. The texture runs round the body `reps` times and along it at 1 m = 1.5 tiles."""
        v = v0
        n = len(rings[0])
        for j, (a, b) in enumerate(zip(rings, rings[1:])):
            step = sum((p.co - q.co).length for p, q in zip(a, b)) / n * 1.5
            for k in range(n):
                if (j, k) in skip:
                    continue
                m = (k + 1) % n
                quad = [(a[k], (u0 + k / n * reps, v)), (a[m], (u0 + (k + 1) / n * reps, v)), (b[m], (u0 + (k + 1) / n * reps, v + step)), (b[k], (u0 + k / n * reps, v + step))]
                if flip:
                    quad.reverse()
                self.face([q[0] for q in quad], [q[1] for q in quad])
            v += step

    def cap(self, ring, weights, lift, flip=False, shade=1.0):
        c = sum((v.co for v in ring), Vector()) / len(ring) + Vector(lift)
        top = self.vert(c, weights, shade)
        n = len(ring)
        for k in range(n):
            tri = [(ring[k], (k / n, 0.0)), (ring[(k + 1) % n], ((k + 1) / n, 0.0)), (top, ((k + 0.5) / n, 0.08))]
            if flip:
                tri.reverse()
            self.face([t[0] for t in tri], [t[1] for t in tri])


def oval(cx, cy, z, rx, ry, angles, power=2.0):
    """Points round (cx, cy); angle 0 = front (-Y), 90 = the character's left (+X)."""
    out = []
    for a in angles:
        s, c = math.sin(math.radians(a)), math.cos(math.radians(a))
        r = (abs(s) ** power + abs(c) ** power) ** (-1 / power)
        out.append(Vector((cx + rx * r * s, cy - ry * r * c, z)))
    return out


# z, half width, half depth, centre y, squareness, shade
TORSO = ((0.900, 0.168, 0.116, 0.010, 2.3, 0.92), (0.970, 0.166, 0.112, 0.010, 2.3, 1.0), (1.050, 0.147, 0.099, 0.006, 2.2, 1.0), (1.130, 0.145, 0.098, 0.003, 2.2, 1.0),
         (1.215, 0.160, 0.107, 0.001, 2.3, 1.0), (1.290, 0.174, 0.113, 0.000, 2.4, 0.94), (1.365, 0.178, 0.108, 0.003, 2.4, 1.0), (1.432, 0.150, 0.088, 0.006, 2.2, 1.0),
         (1.472, 0.092, 0.070, 0.008, 2.0, 1.0), (1.500, 0.060, 0.060, 0.007, 2.0, 0.90), (1.535, 0.054, 0.058, 0.004, 2.0, 0.78),
         (1.553, 0.060, 0.078, -0.010, 2.0, 0.86), (1.580, 0.068, 0.092, -0.011, 2.1, 1.0), (1.630, 0.075, 0.098, -0.004, 2.1, 1.0), (1.680, 0.076, 0.098, 0.002, 2.1, 1.0),
         (1.720, 0.062, 0.082, 0.004, 2.0, 1.0), (1.742, 0.035, 0.048, 0.004, 2.0, 1.0))
HOLE_ROW = 5                                    # the arm hole spans the torso rings 5, 6, 7
# distance below the shoulder joint, half thickness, half depth, share of the next bone
ARM = ((0.115, 0.051, 0.056, "upper_arm", "shoulder", 0.06), (0.200, 0.045, 0.049, "upper_arm", "forearm", 0.0), (0.250, 0.042, 0.045, "upper_arm", "forearm", 0.12),
       (0.285, 0.041, 0.044, "upper_arm", "forearm", 0.50), (0.320, 0.041, 0.044, "upper_arm", "forearm", 0.88), (0.400, 0.037, 0.041, "forearm", "hand", 0.0),
       (0.490, 0.029, 0.033, "forearm", "hand", 0.06), (0.535, 0.025, 0.030, "forearm", "hand", 0.50), (0.572, 0.020, 0.040, "forearm", "hand", 0.94),
       (0.605, 0.018, 0.045, "hand", "fingers", 0.10), (0.635, 0.017, 0.044, "hand", "fingers", 0.50), (0.680, 0.014, 0.039, "hand", "fingers", 1.0),
       (0.708, 0.009, 0.029, "hand", "fingers", 1.0))
# z, centre x, centre y, half width, half depth, share of the shin
LEG = ((0.800, 0.089, 0.010, 0.082, 0.098, 0.0), (0.700, 0.090, 0.006, 0.075, 0.088, 0.0), (0.600, 0.089, 0.002, 0.066, 0.076, 0.0), (0.540, 0.088, 0.000, 0.060, 0.069, 0.12),
       (0.490, 0.088, -0.003, 0.057, 0.066, 0.50), (0.440, 0.088, 0.002, 0.054, 0.063, 0.88), (0.340, 0.088, 0.015, 0.054, 0.065, 1.0), (0.220, 0.088, 0.019, 0.043, 0.050, 1.0),
       (0.120, 0.088, 0.018, 0.036, 0.042, 1.0), (0.055, 0.088, 0.016, 0.033, 0.040, 1.0))
LEG_ANGLES = (-32, 4, 45, 90, 135, 176, 212, 242, 270, 298)
# y, half width, height, share of the toe bone
SHOE = ((0.074, 0.024, 0.058, 0.0), (0.055, 0.037, 0.088, 0.0), (0.000, 0.041, 0.102, 0.0), (-0.050, 0.043, 0.080, 0.0), (-0.100, 0.047, 0.056, 0.5), (-0.150, 0.043, 0.042, 1.0), (-0.180, 0.025, 0.028, 1.0))


def build_body():
    b = Body()
    torso = []
    for i, (z, rx, ry, cy, p, sh) in enumerate(TORSO):
        ring = []
        for k, co in enumerate(oval(0, cy, z, rx, ry, [30 * k for k in range(12)], p)):
            w = spine_weights(z)
            s = "l" if 0 < k < 6 else "r"
            side = abs(co.x) / rx
            if i == 0 and k % 6:
                w = {"hips": 1 - 0.45 * side, "thigh_" + s: 0.45 * side}
            elif i == 1 and k % 6:
                w = {"hips": 1 - 0.10 * side, "thigh_" + s: 0.10 * side}
            elif k in (2, 3, 4, 8, 9, 10):
                grip = {5: (0.10, 0.18), 6: (0.35, 0.25), 7: (0.50, 0.12), 8: (0.30, 0.0)}.get(i, (0.0, 0.0))      # shoulder, upper arm
                w = {q: v * (1 - sum(grip)) for q, v in w.items()}
                w["shoulder_" + s], w["upper_arm_" + s] = grip
            ring.append(None if i == HOLE_ROW + 1 and k in (3, 9) else b.vert(co, w, sh))
        torso.append(ring)
    hole = {(j, k) for j in (HOLE_ROW, HOLE_ROW + 1) for k in (2, 3, 8, 9)}
    holes = {"l": [torso[r][k] for r, k in ((6, 2), (7, 2), (7, 3), (7, 4), (6, 4), (5, 4), (5, 3), (5, 2))],
             "r": [torso[r][k] for r, k in ((6, 10), (7, 10), (7, 9), (7, 8), (6, 8), (5, 8), (5, 9), (5, 10))]}
    # tube() measures ring distances, so the two missing corners get a stand-in
    for k in (3, 9):
        torso[HOLE_ROW + 1][k] = torso[HOLE_ROW][k]
    b.tube(torso, reps=2.0, skip=hole)
    b.cap(torso[-1], {"head": 1.0}, (0, 0, HEIGHT - 1.742))

    crotch = [b.vert((0, y, z), {"hips": 1.0}, 0.70) for y, z in ((-0.066, 0.846), (0.012, 0.826), (0.084, 0.846))]
    for s, sx in (("l", 1), ("r", -1)):
        mirror = sx < 0
        # ---- leg
        side = [torso[0][k if sx > 0 else -k % 12] for k in range(7)]
        rings = [side + crotch[::-1]]
        for i, (z, cx, cy, rx, ry, shin) in enumerate(LEG):
            ring = []
            for k, co in enumerate(oval(cx, cy, z, rx, ry, LEG_ANGLES, 2.1)):
                w = {"thigh_" + s: 1 - shin, "shin_" + s: shin}
                inner = k in (0, 6, 7, 8, 9)
                if i == 0:
                    w = {"thigh_" + s: 0.78 if inner else 0.90, "hips": 0.22 if inner else 0.10}
                ring.append(b.vert((co.x * sx, co.y, co.z), w, 0.78 if inner and i == 0 else (0.90 if inner and i == 1 else 1.0)))
            rings.append(ring)
        b.tube(rings, flip=not mirror, reps=1.0, u0=0.25)
        b.cap(rings[-1], {"shin_" + s: 1.0}, (0, 0, -0.01), flip=not mirror)
        # ---- shoe: its own closed piece, the leg ends inside it
        shoe = []
        for y, hw, h, toe in SHOE:
            section = [(-0.80, 0.0), (0.80, 0.0), (1.0, 0.28), (0.92, 0.62), (0.45, 1.0), (-0.45, 1.0), (-0.92, 0.62), (-1.0, 0.28)]
            lean = -0.008 if y < -0.12 else 0.0             # the tip points slightly inwards
            shoe.append([b.vert((sx * (0.090 + lean + x * hw), y, zz * h), {"foot_" + s: 1 - toe, "toe_" + s: toe}, 0.62 + 0.38 * zz) for x, zz in section])
        b.tube(shoe, flip=mirror, reps=0.5, u0=0.1)
        b.cap(shoe[0], {"foot_" + s: 1.0}, (0, 0.003, 0), flip=not mirror, shade=0.8)
        b.cap(shoe[-1], {"toe_" + s: 1.0}, (0, -0.004, 0), flip=mirror, shade=0.8)
        # ---- arm
        rings = [holes[s]]
        angles = [45 * k for k in range(8)]                 # 0 front, 90 outer side, 180 back, 270 inner side

        def arm_ring(centre, across, rt, ry, w, sh=1.0):
            ring = []
            for a in angles:
                co = centre + across * (rt * math.sin(math.radians(a))) + Vector((0, -ry * math.cos(math.radians(a)), 0))
                ring.append(b.vert((co.x * sx, co.y, co.z), {"%s_%s" % (q, s): v for q, v in w.items()}, sh if a > 200 else 1.0))
            return ring
        # two rings that turn from the upright arm hole into the arm: a round shoulder
        rings.append(arm_ring(Vector((0.188, 0.003, 1.361)), Vector((0.20, 0, 0.98)), 0.064, 0.064, {"upper_arm": 0.48, "shoulder": 0.52}, 0.72))
        rings.append(arm_ring(Vector((0.208, 0.003, 1.339)), Vector((0.52, 0, 0.854)), 0.058, 0.060, {"upper_arm": 0.80, "shoulder": 0.20}, 0.76))
        for d, rt, ry, bone, nxt, share in ARM:
            rings.append(arm_ring(arm(d), ARM_OUT, rt, ry, {bone: 1 - share, nxt: share}, 0.80 if d < 0.15 else 1.0))
        b.tube(rings, flip=not mirror, reps=1.0, u0=0.5)
        b.cap(rings[-1], {"fingers_" + s: 1.0}, ARM_DIR * 0.008 if sx > 0 else Vector((-ARM_DIR.x, 0, ARM_DIR.z)) * 0.008, flip=not mirror)
        # ---- thumb: its own closed piece, starts inside the palm
        base, tip = arm(0.553, 0, -0.020), arm(0.632, -0.004, -0.066)
        along = (tip - base).normalized()
        across = along.cross(ARM_OUT).normalized()
        rings = []
        for t, r, thumb in ((0.0, 0.014, 0.3), (0.5, 0.014, 0.9), (0.9, 0.011, 1.0)):
            rings.append([])
            for k in range(5):
                a = 2 * math.pi * k / 5
                co = base.lerp(tip, t) + ARM_OUT * (r * math.cos(a)) + across * (r * math.sin(a))
                rings[-1].append(b.vert((co.x * sx, co.y, co.z), {"hand_" + s: 1 - thumb, "thumb_" + s: thumb}))
        b.tube(rings, flip=not mirror, reps=0.3)
        end = along * 0.008
        b.cap(rings[-1], {"thumb_" + s: 1.0}, (end.x * sx, end.y, end.z), flip=not mirror)
        b.cap(rings[0], {"hand_" + s: 1.0}, (0, 0, 0), flip=mirror)
    return b


def face_outwards(bm):
    """Normals per piece. Open pieces (a face, a fringe of hair) have no inside, so they are turned away from their own middle."""
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    left = set(bm.faces)
    while left:
        piece, todo = [], [left.pop()]
        while todo:
            f = todo.pop()
            piece.append(f)
            for g in {g for e in f.edges for g in e.link_faces} & left:
                left.discard(g)
                todo.append(g)
        mid = sum((f.calc_center_median() for f in piece), Vector()) / len(piece)
        if sum((f.calc_center_median() - mid).dot(f.normal) * f.calc_area() for f in piece) < 0:
            bmesh.ops.reverse_faces(bm, faces=piece)


def skin(body, rig, name, mats, scale=1.0, sharp=None, soft=0):
    """Turns a Body into a mesh object that follows the skeleton.
    sharp: edges bent by more degrees than this stay hard. Between the first `soft` vertices (face, hair) only very sharp ones do."""
    body.bm.verts.ensure_lookup_table()
    face_outwards(body.bm)
    bmesh.ops.scale(body.bm, vec=(scale,) * 3, verts=body.bm.verts)
    mesh = bpy.data.meshes.new(name)
    body.bm.to_mesh(mesh)
    body.bm.free()
    for mat in mats:
        mesh.materials.append(mat)
    for p in mesh.polygons:
        p.use_smooth = True
    if sharp:
        mesh.set_sharp_from_angle(angle=math.radians(80))
        hard = [e.use_edge_sharp for e in mesh.edges]
        mesh.set_sharp_from_angle(angle=math.radians(sharp))
        for e in mesh.edges:
            if max(e.vertices) < soft:
                e.use_edge_sharp = hard[e.index]
    layer = mesh.color_attributes.new("Shade", "BYTE_COLOR", "CORNER")
    for lp in mesh.loops:
        k = body.shade[lp.vertex_index]
        layer.data[lp.index].color = (k, k, k, 1.0)
    mesh.color_attributes.active_color = layer
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    for bone in bones():
        obj.vertex_groups.new(name=bone)
    for i, w in enumerate(body.weights):
        for bone, v in w.items():
            obj.vertex_groups[bone].add([i], v, "REPLACE")
    obj.parent = rig
    obj.modifiers.new("Armature", "ARMATURE").object = rig
    return obj


# ------------------------------------------------------------------ poses
def turn(axis, degrees):
    return Quaternion({"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}[axis], math.radians(degrees))


class Pose:
    """Bone turns in armature axes. bend(): on top of the parent. aim(): as seen from outside, whatever the parent does.
    Set the parents first. Turning about +X by a positive angle moves something that hangs down backwards."""

    def __init__(self):
        self.bones = bones()
        self.world = {"root": Quaternion()}
        self.at = {"root": Vector()}
        self.shift = Vector()

    def parent(self, bone):
        parent = self.bones[bone][0]
        if parent not in self.world:
            self.bend(parent)
        return parent

    def place(self, bone):
        parent = self.parent(bone)
        self.at[bone] = self.at[parent] + self.world[parent] @ (self.bones[bone][1] - self.bones[parent][1]) + (self.shift if bone == "hips" else Vector())
        return self.at[bone]

    def bend(self, bone, q=Quaternion()):
        self.place(bone)
        self.world[bone] = self.world[self.bones[bone][0]] @ q

    def aim(self, bone, q):
        self.place(bone)
        self.world[bone] = q

    def leg(self, s, ankle, foot):
        """Two-bone IK: thigh and shin reach the ankle, the knee points forward. Returns how far the ankle was out of reach."""
        thigh, shin = "thigh_" + s, "shin_" + s
        hip = self.place(thigh)
        rest = [self.bones[thigh][1], self.bones[shin][1], self.bones["foot_" + s][1]]
        l1, l2 = (rest[1] - rest[0]).length, (rest[2] - rest[1]).length
        to = ankle - hip
        reach = min(to.length, (l1 + l2) * 0.9995)
        miss = to.length - reach
        d = to.normalized()
        bend = math.acos(max(-1, min(1, (l1 * l1 + reach * reach - l2 * l2) / (2 * l1 * reach))))
        side = Vector((1, 0, 0)) - d * d.x
        side.normalize()
        knee = hip + (Quaternion(side, -bend) @ d) * l1

        def frame(v):
            z = v.normalized()
            x = (Vector((1, 0, 0)) - z * z.x).normalized()
            return Matrix((x, z.cross(x), z)).transposed().to_quaternion()
        self.aim(thigh, frame(knee - hip) @ frame(rest[1] - rest[0]).inverted())
        self.aim(shin, frame(hip + d * reach - knee) @ frame(rest[2] - rest[1]).inverted())
        self.aim("foot_" + s, foot)
        return miss

    def key(self, rig, frame, scale=1.0):
        for name in self.bones:
            if name not in self.world:
                self.bend(name)
            pb = rig.pose.bones[name]
            rest = pb.bone.matrix_local.to_quaternion()
            parent = self.bones[name][0]
            rel = self.world[parent].inverted() @ self.world[name] if parent else self.world[name]
            q = rest.inverted() @ rel @ rest
            pb.rotation_mode = "QUATERNION"
            if frame > 0 and pb.rotation_quaternion.dot(q) < 0:
                q.negate()
            pb.rotation_quaternion = q
            pb.keyframe_insert("rotation_quaternion", frame=frame)
            if name == "hips":
                pb.location = rest.inverted() @ self.shift * scale
                pb.keyframe_insert("location", frame=frame)


def hang_arms(pose, s, sx, swing=0.0, elbow=12.0, out=8.0):
    """Arms down from the bind pose, `swing` degrees forward, palms towards the body."""
    down = Vector((sx * math.sin(math.radians(out)), 0, -math.cos(math.radians(out))))
    rest = Vector((sx * ARM_DIR.x, 0, ARM_DIR.z))
    pose.bend("upper_arm_" + s, turn("x", -swing) @ rest.rotation_difference(down))
    # bones are turned in rest axes, so the elbow axis is X seen from the hanging arm
    pose.bend("forearm_" + s, rest.rotation_difference(down).inverted() @ turn("x", -elbow) @ rest.rotation_difference(down))
    pose.bend("fingers_" + s, Quaternion(Vector((0, 1, 0)), math.radians(sx * 14)))


WALK_FRAMES = 32
WALK_SPEED = 1.15                       # m/s the ground moves under the feet. Same number as WALK_SPEED in character_viewer.gd
LIFT = 0.38                             # phase at which the heel leaves the ground
STANCE = 0.60                           # part of the cycle a foot is on the ground
FOOT_BACK = 0.065                       # the steps lie this far behind the middle of the body
SWING_LIFT = 0.030                      # extra height of the swinging foot
HEEL_PITCH, TOE_OFF_PITCH = 18.0, 50.0  # degrees: toes up when the heel lands, heel up when the toes leave


def walk_foot(t):
    """Foot at phase t (0 = heel lands): (ankle y and z, pitch, toe bend). Pitch > 0 = toes down. The point that touches the
    ground (heel, then the joint of the toes, which stay flat) moves back at exactly WALK_SPEED, so it cannot slide."""
    period = WALK_FRAMES / FPS
    rest = ANKLE.copy()
    rest.x = 0
    land, lift = 0.10, LIFT
    start = -0.5 * STANCE * WALK_SPEED * period + FOOT_BACK        # where the foot would stand flat when the heel lands (y, forward is -)

    def planted(p):
        ground = start + WALK_SPEED * period * p
        if p < land:
            pitch, pivot = -HEEL_PITCH * (1 - smoothstep(p / land)), HEEL
        else:
            pitch, pivot = TOE_OFF_PITCH * max(0.0, (p - lift) / (STANCE - lift)) ** 1.6, BALL
        at = Vector((0, pivot.y + ground, pivot.z)) + turn("x", pitch) @ Vector((0, rest.y - pivot.y, rest.z - pivot.z))
        return at, pitch

    if t <= STANCE:
        at, pitch = planted(t)
        return at, pitch, max(0.0, pitch)
    u = (t - STANCE) / (1 - STANCE)
    a, pa = planted(STANCE)
    b, pb = planted(0.0)
    e = 1e-3
    span = 1 - STANCE
    va, vb = (a - planted(STANCE - e)[0]) / e * span, (planted(e)[0] - b) / e * span
    h = (2 * u ** 3 - 3 * u ** 2 + 1, u ** 3 - 2 * u ** 2 + u, -2 * u ** 3 + 3 * u ** 2, u ** 3 - u ** 2)
    at = a * h[0] + va * h[1] + b * h[2] + vb * h[3]
    at.z += SWING_LIFT * math.sin(math.pi * u ** 0.75) ** 2
    pitch = pa + (pb - pa) * smoothstep(u / 0.85)
    return at, pitch, max(0.0, pa * (1 - smoothstep(u / 0.55)))


# The hips ride as high as the legs allow: lowest when both feet are down, highest over the standing leg.
HIP_DROP, HIP_BOB, HIP_LAG = -0.026, 0.018, -0.02


def pose_walk(t, arms_out=9.0):
    """t: 0..1 through the cycle. The left heel lands at 0, the right one at 0.5."""
    p = Pose()
    c, s2 = math.cos(2 * math.pi * t), math.sin(2 * math.pi * t)
    sway = math.sin(2 * math.pi * (t - 0.02))
    p.shift = Vector((0.018 * sway, -0.005, HIP_DROP - HIP_BOB * math.cos(4 * math.pi * (t - HIP_LAG))))
    yaw = -5.0 * c                                              # the hip of the leading leg goes forward
    p.bend("hips", turn("z", yaw) @ turn("y", 2.5 * s2) @ turn("x", 2.0))
    p.bend("spine", turn("z", -yaw * 0.7) @ turn("y", -2.0 * s2) @ turn("x", 1.0))
    p.bend("chest", turn("z", -yaw * 1.2) @ turn("y", -0.5 * s2))
    p.bend("neck", turn("z", yaw * 0.5) @ turn("x", -1.0))
    p.bend("head", turn("z", yaw * 0.4) @ turn("x", -2.0))
    miss = 0.0
    for s, sx, phase in (("l", 1, t), ("r", -1, t + 0.5)):
        at, pitch, toe = walk_foot(phase % 1.0)
        miss = max(miss, p.leg(s, Vector((sx * 0.075, at.y, at.z)), turn("x", pitch)))
        p.bend("toe_" + s, turn("x", -toe))
        swing = -math.cos(2 * math.pi * (phase - 0.03))         # the arm swings against the leg of its side
        hang_arms(p, s, sx, 2.0 + 20.0 * swing, 16.0 + 10.0 * swing, arms_out)
    return p, miss


RUN_FRAMES = 18
RUN_SPEED = 4.4                         # m/s. Same number as RUN_SPEED in scripts/core/actor.gd
RUN_STANCE = 0.30
# (phase, ankle y, ankle z, pitch) of a foot in the air, between leaving the ground and landing again. Forward is -y
RUN_SWING = ((0.0, None), (0.30, (0.34, 0.50, 85.0)), (0.62, (-0.16, 0.42, 30.0)), (0.86, (-0.44, 0.20, -12.0)), (1.0, None))


def run_foot(t):
    """Foot at phase t (0 = lands), like walk_foot(): on the ground it moves back at RUN_SPEED."""
    far = RUN_STANCE * RUN_SPEED * RUN_FRAMES / FPS
    front, back = (-0.5 * far - 0.02, ANKLE.z, -6.0), (0.5 * far - 0.02, ANKLE.z + 0.10, 42.0)
    if t <= RUN_STANCE:
        u = t / RUN_STANCE
        lift = max(0.0, (u - 0.45) / 0.55) ** 1.5
        return Vector((0, front[0] + far * u, ANKLE.z + 0.10 * lift)), front[2] * max(0.0, 1 - 4 * u) + 42.0 * lift
    u = (t - RUN_STANCE) / (1 - RUN_STANCE)
    keys = [(p, v or (back if p == 0.0 else front)) for p, v in RUN_SWING]
    i = max(k for k in range(len(keys) - 1) if keys[k][0] <= u)
    (pa, a), (pb, b) = keys[i], keys[i + 1]

    def slope(k, c):
        k0, k1 = max(k - 1, 0), min(k + 1, len(keys) - 1)
        return (keys[k1][1][c] - keys[k0][1][c]) / (keys[k1][0] - keys[k0][0])

    s, h = (u - pa) / (pb - pa), pb - pa
    y, z, pitch = ((2 * s ** 3 - 3 * s ** 2 + 1) * a[c] + (s ** 3 - 2 * s ** 2 + s) * h * slope(i, c) + (3 * s ** 2 - 2 * s ** 3) * b[c] + (s ** 3 - s ** 2) * h * slope(i + 1, c) for c in range(3))
    return Vector((0, y, max(z, ANKLE.z))), pitch


def pose_run(t, arms_out=9.0):
    """Sprint of somebody who chases: bent forward, left arm pumping, right arm up with a knife in the fist."""
    p = Pose()
    c = math.cos(2 * math.pi * t)
    p.shift = Vector((0, 0.0, -0.075 - 0.030 * math.cos(4 * math.pi * (t - 0.13))))
    yaw = -9.0 * c
    p.bend("hips", turn("z", yaw) @ turn("x", 9.0))
    p.bend("spine", turn("z", -yaw * 0.8) @ turn("x", 7.0))
    p.bend("chest", turn("z", -yaw * 1.3) @ turn("x", 4.0))
    p.bend("neck", turn("x", -7.0))
    p.bend("head", turn("z", yaw * 0.5) @ turn("x", -9.0))
    miss = 0.0
    for s, sx, phase in (("l", 1, t), ("r", -1, t + 0.5)):
        at, pitch = run_foot(phase % 1.0)
        miss = max(miss, p.leg(s, Vector((sx * 0.065, at.y, at.z)), turn("x", pitch)))
        p.bend("toe_" + s, turn("x", -max(0.0, pitch) * (0.9 if phase % 1.0 < RUN_STANCE else 0.3)))
    swing = -math.cos(2 * math.pi * (t - 0.03))
    hang_arms(p, "l", 1, 8.0 + 46.0 * swing, 82.0, arms_out + 4.0)
    hang_arms(p, "r", -1, 62.0 - 10.0 * swing, 96.0, arms_out + 14.0)
    for s, sx, curl in (("l", 1, 50), ("r", -1, 78)):
        p.bend("fingers_" + s, Quaternion(Vector((0, 1, 0)), math.radians(sx * curl)))
    return p, miss


IDLE_FRAMES = 120


def pose_idle(t, arms_out=8.5):
    """Breathing (one breath per loop) and a slow shift of weight. The feet stay where they are."""
    p = Pose()
    breath = 0.5 - 0.5 * math.cos(2 * math.pi * t)
    sway = math.sin(2 * math.pi * t)
    p.shift = Vector((0.006 * sway, 0, -0.001 - 0.001 * breath))
    p.bend("hips", turn("y", 0.5 * sway))
    p.bend("spine", turn("x", 1.2 - 0.8 * breath) @ turn("y", -0.4 * sway))
    p.bend("chest", turn("x", 1.0 - 1.8 * breath))
    p.bend("neck", turn("x", 0.8 * breath))
    p.bend("head", turn("x", 1.2 * breath - 0.5) @ turn("z", 1.0 * sway))
    miss = 0.0
    for s, sx in (("l", 1), ("r", -1)):
        p.bend("shoulder_" + s, turn("y", -sx * 2.2 * breath))
        miss = max(miss, p.leg(s, Vector((sx * ANKLE.x, ANKLE.y, ANKLE.z)), Quaternion()))
        hang_arms(p, s, sx, 1.0 + 1.0 * breath, 13.0 + 1.5 * breath, arms_out + 1.0 * breath)
    return p, miss


def add_action(rig, name, frames, pose, scale=1.0):
    """Keys every frame; the last frame repeats the first one exactly. Stored as an NLA strip, which the exporter reads."""
    data = rig.animation_data_create()
    data.action = bpy.data.actions.new(name)
    misses = []
    for i in range(frames + 1):
        p, miss = pose((i % frames) / frames)
        p.key(rig, i, scale)
        misses.append(miss)
    action = data.action
    track = data.nla_tracks.new()
    track.name = name
    track.strips.new(name, 0, action)
    track.mute = True
    data.action = None
    print("ACTION: %s frames=%d seconds=%.4f worst_ik_miss=%.1f mm" % (name, frames, frames / FPS, max(misses) * 1000))


# ------------------------------------------------------------------ export
def export_character(name):
    """Skin, skeleton and NLA tracks. No export_apply: applying modifiers would throw the skin away."""
    path = os.path.join(ROOT, "assets", "models", name + ".glb")
    for pb in (pb for o in bpy.data.objects if o.type == "ARMATURE" for pb in o.pose.bones):
        pb.matrix_basis = Matrix()
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_yup=True, export_apply=False, export_skins=True, export_def_bones=False,
                              export_animations=True, export_animation_mode="NLA_TRACKS", export_force_sampling=True, export_optimize_animation_size=False,
                              export_cameras=False, export_lights=False, export_materials="EXPORT", export_image_format="AUTO", export_vertex_color="ACTIVE")
    print("EXPORT:", path, os.path.getsize(path), "bytes")


def tex_sample(seed=4):
    """Plain heather cloth for the sample body: no face and no clothes yet, but enough grain to show sliding or flicker."""
    r = np.random.default_rng(seed)
    grain = (C.smooth(r, 8, 1) - 0.5) * 0.30 + (C.smooth(r, 32) - 0.5) * 0.16 + r.normal(0, 0.035, (C.SIZE, C.SIZE))
    return C.col((0.50, 0.47, 0.44))[None, None, :] * (1 + grain)[:, :, None]


def build_sample():
    name = "body_sample"
    C.init(ROOT, name)
    bpy.context.scene.render.fps = FPS
    C.make_textures({"body_sample": tex_sample()})
    rig = build_armature("Skeleton")
    obj = skin(build_body(), rig, "Body", [C.ctx.materials["body_sample"]])
    top = max(v.co.z for v in obj.data.vertices)
    tris = sum(len(p.vertices) - 2 for p in obj.data.polygons)
    print("BUILD: triangles=%d vertices=%d bones=%d height=%.3f" % (tris, len(obj.data.vertices), len(rig.data.bones), top))
    assert abs(top - HEIGHT) < 0.002 and 1200 <= tris <= 2000
    add_action(rig, "idle-loop", IDLE_FRAMES, pose_idle)
    add_action(rig, "walk-loop", WALK_FRAMES, pose_walk)
    export_character(name)
    C.save_blend()


if __name__ == "__main__":
    build_sample()
