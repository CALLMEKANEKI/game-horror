"""beatrice_2 at nineteen: the same face, the hair tied high and messy, a straight fringe. For beatrice_young (docs/NHAN-VAT.md)."""
from mathutils import Vector

from head_kit import HAIR, crop, ear_solid, fringe, mouth, over, tuft
from heads.beatrice_2 import BASE, FACE_ROWS, SKIN_TONE, hair_color, paint  # noqa: F401

LINE = ((0, 36), (28, 33), (54, 18), (74, -8), (98, -8), (122, -22), (156, -34), (-156, -34), (-122, -22), (-98, -8), (-74, -8), (-54, 18), (-28, 33))
FRINGE = ((1.05, -62, 1.628, 1.0, 16), (1.05, -44, 1.644, 1.0, 20), (1.05, -26, 1.640, 1.0, 22), (1.05, -8, 1.647, 1.0, 23), (1.05, 10, 1.641, 1.0, 23), (1.05, 28, 1.646, 1.0, 22), (1.05, 45, 1.640, 1.0, 20), (1.05, 62, 1.626, 1.0, 16))
# the tail from the knot on the crown: middle, half width. Two more, thinner, fall beside it
TAILS = ((((0.000, 0.060, 1.744), 0.016), ((0.000, 0.088, 1.786), 0.024), ((0.006, 0.126, 1.786), 0.044), ((0.012, 0.156, 1.736), 0.050), ((0.016, 0.166, 1.660), 0.040), ((0.020, 0.172, 1.574), 0.005)),
         (((0.004, 0.066, 1.748), 0.012), ((0.030, 0.096, 1.782), 0.018), ((0.062, 0.126, 1.752), 0.020), ((0.078, 0.136, 1.672), 0.004)),
         (((-0.004, 0.066, 1.748), 0.012), ((-0.030, 0.092, 1.790), 0.018), ((-0.066, 0.116, 1.776), 0.020), ((-0.090, 0.130, 1.704), 0.004)))



def paint_smirk(img, X, Z, A, blob):
    """Second face sheet, for the end of flashback 2: one corner of the mouth pulled up, a fold beside it, cheeks high."""
    paint(img, X, Z, A, blob)
    for s in (-1, 1):
        over(img, 0.95 * blob(s * 0.014, 1.5645, 0.018, 0.0085), BASE)
    over(img, 0.95 * blob(0, 1.5645, 0.020, 0.0085), BASE)
    mouth(img, X, Z, half=0.0262, z=1.5630, up=0.0046, down=0.0078, curl=0.0056, skew=0.0046, upper=(0.70, 0.345, 0.320), lower=(0.83, 0.505, 0.450), a=0.88)
    for s, high in ((-1, 0.0056), (1, 0.0102)):
        over(img, 0.60 * blob(s * 0.0290, 1.5636 + high, 0.0030, 0.0046), (0.52, 0.33, 0.28))
        over(img, 0.34 * blob(s * 0.0330, 1.6225, 0.0160, 0.0030), (0.58, 0.40, 0.34))          # the eyes narrow


def build_hair(b):
    crop(b, LINE, out=0.003, lock=0.004, whorl=(180, 66), hug=0.012)
    fringe(b, FRINGE, span=(-72, 72), top=0.008, off=0.012)
    for az, el, tip, out, wide in ((68, 4, (70, -44), 0.006, 7), (-68, 4, (-71, -38), 0.006, 7), (150, -20, (160, -50), 0.010, 8), (-140, -18, (-152, -46), 0.012, 8), (20, 74, (30, 62), 0.030, 8), (-40, 70, (-56, 56), 0.026, 8)):
        tuft(b, az, el, tip, out, wide=wide, high=10)
    for tail in TAILS:
        points = [Vector(p) for p, _ in tail]
        rings = []
        for i, (_, wide) in enumerate(tail):
            along = (points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)]).normalized()
            side = Vector((1, 0, 0)) - along * along.x
            side.normalize()
            out = along.cross(side)
            rings.append([b.vert(points[i] + side * (wide * u) + out * (wide * 0.8 * v), {"head": 1.0}, sh) for u, v, sh in ((-1, 0, 0.86), (0, 1, 1.0), (1, 0, 0.86), (0, -0.8, 0.66))])
        b.sheet(rings, HAIR)
    for s in "lr":
        ear_solid(b, s, at=(0.012, 1.610), size=0.95, stand=0.018)
