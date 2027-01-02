"""
kai_2. Round, full face with a soft jaw, broad nose, full lips, calm narrow eyes under thick dark brows, warm tan skin, no beard, a mole by the mouth.
Black hair parted right of the middle, swept off the forehead to both sides, a few loose strands, short over the ears.
Painted by hand after a photo K sent on 02/01/2027. The photo itself is not in the project.
"""
import common as C
from head_kit import HAIR, crop, ear_solid, over, scalp, soft, tuft, uv
from heads import cast_paint, kaine_4


def _broad(rows, wide):
    """A higher forehead and a broader nose: the second column of the three rows round its tip moves out."""
    out = [list(row) for row in rows]
    for j, k in ((6, 0.6), (7, 1.0), (8, 0.35)):
        x, y, z = out[j][1]
        out[j][1] = (x * (1 + wide * k), y - 0.0035 * k, z)
    out[-1] = [(x, y + 0.004, 1.716) for x, y, _ in out[-1]]                                    # the forehead goes on under the hair
    return tuple(tuple(row) for row in out)


FACE_ROWS = _broad(cast_paint.reshape(kaine_4.FACE_ROWS, (1.12, 1.19, 1.13, 1.09), long=0.99, nose=-0.003), 0.30)
BASE, SKIN_TONE = (0.790, 0.605, 0.480), (0.735, 0.555, 0.435)
LINE = ((0, 37), (28, 36), (52, 20), (72, 0), (90, -4), (114, -24), (148, -38), (180, -40), (-148, -38), (-114, -24), (-90, -4), (-72, 0), (-52, 20), (-28, 36))
# the front edge of the hair from the parting to the temple: direction, height angle, how far it stands off the head
LEFT = ((-11, 48, 0.010), (4, 40, 0.032), (22, 35, 0.037), (40, 32, 0.033), (56, 25, 0.026), (70, 15, 0.016), (82, 0, 0.010))
RIGHT = ((-12, 48, 0.010), (-24, 42, 0.030), (-38, 35, 0.037), (-52, 29, 0.035), (-65, 21, 0.027), (-76, 11, 0.017), (-86, -2, 0.010))


def _sweep(b, edge):
    """Hair combed from the parting to one temple: a roll that rises off the forehead. The strands run along it."""
    rows = []
    for az, el, out in edge:
        rows.append([b.vert(scalp(az * 0.90 - 1, el + 34 - abs(az) * 0.10, 0.017), {"head": 1.0}, 0.80), b.vert(scalp(az * 0.96, el + 17, out + 0.004), {"head": 1.0}, 1.0),
                     b.vert(scalp(az, el + 3, out), {"head": 1.0}, 0.94), b.vert(scalp(az, el - 1.5, out * 0.45), {"head": 1.0}, 0.66), b.vert(scalp(az, el + 3, -0.006), {"head": 1.0}, 0.50)])
    n = len(rows) - 1
    for i in range(n):
        for k, (u0, u1) in enumerate(((0.02, 0.34), (0.34, 0.66), (0.66, 0.82), (0.82, 0.92))):
            v0, v1 = 0.12 + 0.70 * i / n, 0.12 + 0.70 * (i + 1) / n
            vs, uvs = [rows[i][k], rows[i + 1][k], rows[i + 1][k + 1], rows[i][k + 1]], [uv(HAIR, u0, v0), uv(HAIR, u0, v1), uv(HAIR, u1, v1), uv(HAIR, u1, v0)]
            if edge is LEFT:
                b.quad(vs[::-1], uvs[::-1])
            else:
                b.quad(vs, uvs)


def build_hair(b):
    crop(b, LINE, out=0.014, lock=0.005, whorl=(172, 84), hug=0.008)
    _sweep(b, LEFT)
    _sweep(b, RIGHT)
    for az, el, tip, out in ((-40, 46, (-66, 40), 0.044), (-54, 38, (-82, 24), 0.042), (-68, 26, (-92, 6), 0.034), (-24, 56, (-50, 58), 0.040), (30, 42, (56, 26), 0.032), (56, 32, (80, 8), 0.028),
                             (100, 46, (112, 26), 0.018), (-112, 46, (-122, 26), 0.020), (165, 50, (168, 26), 0.018)):
        tuft(b, az, el, tip, out, wide=10, high=12)
    for s in "lr":
        ear_solid(b, s, at=(0.012, 1.612), size=1.12, stand=0.018)


def hair_color(yy, drift, light):
    return C.col((0.088, 0.080, 0.080))[None, None, :] * (0.62 + 0.62 * drift + 1.1 * light * (0.35 + drift))[:, :, None]


def paint(img, X, Z, A, blob):
    dark = (0.47, 0.310, 0.225)
    cast_paint.face(img, X, Z, A, blob, dark, (0.885, 0.705, 0.575),
                    dict(at=(0.0345, 1.6300), half=0.0166, up=0.0049, down=0.0038, tilt=0.0003, iris=0.0067, color=(0.17, 0.110, 0.080), white=(0.74, 0.69, 0.655), lid=0.0013, fold=0.0024),
                    dict(start=(0.0155, 1.6492), long=0.0420, rise=0.0032, fall=0.0044, thick=0.0044, color=(0.16, 0.125, 0.108), a=0.84),
                    dict(half=0.0288, z=1.5668, up=0.0074, down=0.0116, curl=0.0006, upper=(0.545, 0.335, 0.305), lower=(0.680, 0.440, 0.400), a=0.84),
                    age=0.04, stubble=0.0, moustache=0.10, goatee=0.0, flush=0.14, hair=(0.22, 0.165, 0.14))
    for s in (-1, 1):
        over(img, 0.40 * blob(s * 0.0185, 1.5975, 0.0036, 0.0060), dark)                        # wings of the broad nose
    over(img, 0.30 * blob(0.002, 1.5605, 0.0110, 0.0026), (0.82, 0.55, 0.52))                   # light on the lower lip
    over(img, 0.85 * soft(((X + 0.0325) ** 2 + (Z - 1.5825) ** 2) ** 0.5 - 0.0015, 0.0012), (0.24, 0.145, 0.115))           # the mole by the mouth
    over(img, 0.45 * blob(-0.0560, 1.5860, 0.0030, 0.0030), (0.42, 0.250, 0.175))               # a faint mark on the cheek
