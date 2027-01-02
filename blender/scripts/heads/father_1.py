"""
father_1. Father of Alice and Beatrice, 58: long thin face, hollow cheeks, deep lines, small tired eyes, moustache. Grey hair combed to one side.
AGE and the two hair colours are replaced by father_past.py. Our own design.
"""
import common as C
from head_kit import crop, ear_solid, fringe
from heads import cast_paint, kaine_4

FACE_ROWS = cast_paint.reshape(kaine_4.FACE_ROWS, (0.98, 0.96, 1.00, 1.05), long=1.06, nose=0.005)
BASE, SKIN_TONE = (0.795, 0.640, 0.540), (0.740, 0.585, 0.485)
LINE = ((0, 36), (28, 34), (52, 20), (72, 0), (90, -2), (114, -24), (148, -38), (180, -40), (-148, -38), (-114, -24), (-90, -2), (-72, 0), (-52, 20), (-28, 34))
# flat on the head, from a parting on his left over to the right
FRINGE = ((1.0, -58, 1.690, 1.0, 30), (1.0, -42, 1.698, 1.2, 34), (1.0, -22, 1.702, 1.2, 36), (1.0, 0, 1.704, 1.2, 38), (1.0, 46, 1.698, 1.0, 34))
AGE = 1.0
HAIR, LIP_HAIR = (0.400, 0.392, 0.388), (0.37, 0.35, 0.34)


def build_hair(b):
    crop(b, LINE, out=0.002, lock=0.003, whorl=(40, 74), hug=0.012)
    fringe(b, FRINGE, span=(-62, 62), top=0.007, off=0.003)
    for s in "lr":
        ear_solid(b, s, at=(0.012, 1.612), size=1.18, stand=0.022)


def color_of(hair):
    def hair_color(yy, drift, light):
        return C.col(hair)[None, None, :] * (0.66 + 0.58 * drift + 0.55 * light * (0.35 + drift))[:, :, None]
    return hair_color


def painter(age, lip_hair, brows):
    def paint(img, X, Z, A, blob):
        cast_paint.face(img, X, Z, A, blob, (0.48, 0.345, 0.275), (0.875, 0.725, 0.620),
                        dict(at=(0.0312, 1.6300), half=0.0150, up=0.0050, down=0.0036, tilt=-0.0014, iris=0.0060, color=(0.21, 0.155, 0.12), white=(0.76, 0.72, 0.68), lid=0.0011, fold=0.0030),
                        dict(start=(0.0125, 1.6470), long=0.0340, rise=0.0024, fall=0.0060, thick=0.0034, color=brows, a=0.80),
                        dict(half=0.0215, z=1.5650, up=0.0026, down=0.0052, curl=-0.0022, upper=(0.58, 0.385, 0.34), lower=(0.66, 0.455, 0.40), a=0.66),
                        age=age, moustache=0.95, flush=0.10, hair=lip_hair)
    return paint


hair_color = color_of(HAIR)
paint = painter(AGE, LIP_HAIR, (0.34, 0.32, 0.31))
