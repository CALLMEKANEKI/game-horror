"""
mother_1. Mother of Alice and Beatrice, 55: round face, soft jaw, thin high brows, small mouth with the corners down. Short permed hair, brown with grey.
The black-haired version is mother_past.py. Our own design.
"""
import common as C
from head_kit import crop, fringe, tuft
from heads import beatrice_2, cast_paint

FACE_ROWS = cast_paint.reshape(beatrice_2.FACE_ROWS, (1.10, 1.07, 1.01, 1.02), nose=0.001)
BASE, SKIN_TONE = (0.845, 0.700, 0.605), (0.790, 0.640, 0.545)
LINE = ((0, 36), (26, 31), (50, 12), (70, -18), (90, -34), (112, -40), (146, -46), (180, -48), (-146, -46), (-112, -40), (-90, -34), (-70, -18), (-50, 12), (-26, 31))
FRINGE = ((1.2, -60, 1.648, 1.0, 20), (1.2, -42, 1.668, 1.0, 26), (1.2, -22, 1.678, 1.0, 30), (1.2, 2, 1.676, 1.0, 32), (1.2, 26, 1.680, 1.0, 30), (1.2, 46, 1.664, 1.0, 26), (1.2, 62, 1.646, 1.0, 20))


def build_hair(b):
    crop(b, LINE, out=0.024, lock=0.011, whorl=(180, 84), hug=0.000)
    fringe(b, FRINGE, span=(-74, 74), top=0.022, off=0.016)
    n = 0
    for el, count in ((62, 7), (34, 10), (4, 9), (-22, 8)):                                      # curls: short fat locks that roll to one side
        for k in range(count):
            az = -180 + 360 * (k + 0.5 * (n % 2)) / count
            if el < 40 and abs(az) < (58 if el > 20 else 74):
                continue
            tuft(b, az, el, (az + 20, el - 13), 0.040, wide=15, high=15, shade=0.94 if k % 2 else 1.04)
        n += 1


def color_of(hair):
    def hair_color(yy, drift, light):
        import numpy as np
        curl = 0.16 * np.sin(yy * 0.75 + drift * 5.0)
        return C.col(hair)[None, None, :] * (0.64 + curl + 0.56 * drift + 0.70 * light * (0.35 + drift))[:, :, None]
    return hair_color


def painter(age, brows):
    def paint(img, X, Z, A, blob):
        cast_paint.face(img, X, Z, A, blob, (0.56, 0.405, 0.335), (0.925, 0.785, 0.690),
                        dict(at=(0.0318, 1.6296), half=0.0150, up=0.0058, down=0.0036, tilt=-0.0010, iris=0.0066, color=(0.235, 0.160, 0.12), white=(0.80, 0.765, 0.73), lid=0.0012, fold=0.0030),
                        dict(start=(0.0140, 1.6500), long=0.0340, rise=0.0052, fall=0.0060, thick=0.0016, color=brows, a=0.78),
                        dict(half=0.0200, z=1.5655, up=0.0040, down=0.0062, curl=-0.0024, upper=(0.66, 0.335, 0.315), lower=(0.74, 0.43, 0.39), a=0.82),
                        age=age, flush=0.26)
    return paint


hair_color = color_of((0.325, 0.262, 0.228))
paint = painter(0.80, (0.30, 0.235, 0.205))
