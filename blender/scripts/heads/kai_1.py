"""
kai_1. Broad square face with a heavy jaw and full cheeks, narrow calm eyes under thick brows, wide nose, stubble and a short chin beard.
Short thick black hair, pushed up in front. Our own design.
"""
import common as C
from head_kit import crop, ear_solid, fringe, tuft
from heads import cast_paint, kaine_4

FACE_ROWS = cast_paint.reshape(kaine_4.FACE_ROWS, (1.24, 1.20, 1.11, 1.08), nose=0.002)
BASE, SKIN_TONE = (0.790, 0.625, 0.520), (0.735, 0.570, 0.465)
LINE = ((0, 36), (28, 33), (52, 16), (72, -3), (90, -4), (114, -24), (148, -38), (180, -40), (-148, -38), (-114, -24), (-90, -4), (-72, -3), (-52, 16), (-28, 33))
FRINGE = ((1.15, -56, 1.686, 1.0, 26), (1.15, -36, 1.704, 1.1, 34), (1.15, -16, 1.694, 1.1, 38), (1.15, 6, 1.708, 1.1, 40), (1.15, 30, 1.698, 1.1, 34), (1.15, 54, 1.684, 1.0, 26))


def build_hair(b):
    crop(b, LINE, out=0.010, lock=0.006, whorl=(170, 82), hug=0.008)
    fringe(b, FRINGE, span=(-64, 64), top=0.016, off=0.008)
    for az, el, tip, out in ((-20, 62, (-34, 50), 0.030), (14, 64, (6, 52), 0.034), (44, 58, (52, 44), 0.026), (-60, 52, (-74, 38), 0.022), (100, 50, (108, 30), 0.018), (-130, 48, (-140, 26), 0.018)):
        tuft(b, az, el, tip, out, wide=13, high=14)
    for s in "lr":
        ear_solid(b, s, at=(0.012, 1.612), size=1.15, stand=0.020)


def hair_color(yy, drift, light):
    return C.col((0.092, 0.084, 0.082))[None, None, :] * (0.62 + 0.62 * drift + 1.1 * light * (0.35 + drift))[:, :, None]


def paint(img, X, Z, A, blob):
    cast_paint.face(img, X, Z, A, blob, (0.47, 0.325, 0.255), (0.875, 0.710, 0.600),
                    dict(at=(0.0325, 1.6300), half=0.0158, up=0.0046, down=0.0034, tilt=0.0004, iris=0.0062, color=(0.20, 0.135, 0.10), white=(0.77, 0.72, 0.68), lid=0.0014, fold=0.0024),
                    dict(start=(0.0120, 1.6455), long=0.0400, rise=0.0030, fall=0.0030, thick=0.0052, color=(0.115, 0.090, 0.080), a=0.92),
                    dict(half=0.0250, z=1.5652, up=0.0042, down=0.0074, curl=0.0006, upper=(0.56, 0.345, 0.30), lower=(0.66, 0.43, 0.375), a=0.72),
                    age=0.30, stubble=0.34, moustache=0.34, goatee=0.55, flush=0.20, hair=(0.17, 0.135, 0.12))
