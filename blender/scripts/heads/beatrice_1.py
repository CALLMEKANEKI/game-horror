"""
beatrice_1. Heart-shaped face: high wide cheekbones, pointed chin, slender nose, large hazel eyes that rise outwards, arched brows,
full lips with corners that turn up, a mole under her left eye. Long chestnut hair parted in the middle, curtain fringe, one wave over her right shoulder.
Our own design. The pictures in docs/ref/nhan-vat/ were used for clothes, build and the length of the hair only.

What keeps her the same person in every outfit: FACE_ROWS, eye shape and colour, nose, mouth, mole. beatrice_young (19) may change only
fullness of the cheeks, brow thickness, make-up, and the hair, which is tied up there.
"""
import numpy as np
from mathutils import Vector

import common as C
from head_kit import HAIR, brow, eye, fringe, hair, mouth, over, soft, uv

FACE_ROWS = (
    ((0.0000, -0.0400, 1.5352), (0.0096, -0.0390, 1.5356), (0.0191, -0.0340, 1.5386), (0.0276, -0.0240, 1.5441), (0.0351, -0.0080, 1.5542), (0.0413, 0.0080, 1.5660), (0.0503, 0.0240, 1.5813)),      # under the jaw
    ((0.0000, -0.0850, 1.5270), (0.0112, -0.0840, 1.5283), (0.0246, -0.0703, 1.5331), (0.0385, -0.0480, 1.5443), (0.0495, -0.0230, 1.5570), (0.0553, 0.0000, 1.5714), (0.0607, 0.0240, 1.5884)),      # edge of the jaw, narrow
    ((0.0000, -0.0960, 1.5388), (0.0125, -0.0940, 1.5400), (0.0276, -0.0806, 1.5456), (0.0431, -0.0590, 1.5566), (0.0538, -0.0310, 1.5684), (0.0591, -0.0020, 1.5833), (0.0642, 0.0240, 1.5988)),      # chin, pointed
    ((0.0000, -0.0880, 1.5534), (0.0120, -0.0880, 1.5534), (0.0303, -0.0840, 1.5569), (0.0480, -0.0645, 1.5639), (0.0590, -0.0350, 1.5753), (0.0635, -0.0040, 1.5895), (0.0666, 0.0240, 1.6024)),      # dip under the lips
    ((0.0000, -0.0997, 1.5619), (0.0120, -0.0977, 1.5619), (0.0290, -0.0869, 1.5637), (0.0512, -0.0680, 1.5702), (0.0640, -0.0370, 1.5824), (0.0676, -0.0050, 1.5954), (0.0687, 0.0240, 1.6070)),      # lower lip
    ((0.0000, -0.1000, 1.5738), (0.0120, -0.0982, 1.5743), (0.0290, -0.0886, 1.5733), (0.0540, -0.0710, 1.5804), (0.0674, -0.0390, 1.5921), (0.0701, -0.0060, 1.6020), (0.0708, 0.0240, 1.6119)),      # upper lip
    ((0.0000, -0.1005, 1.5905), (0.0123, -0.0960, 1.5905), (0.0292, -0.0910, 1.5905), (0.0564, -0.0740, 1.5954), (0.0705, -0.0400, 1.6037), (0.0721, -0.0060, 1.6102), (0.0727, 0.0240, 1.6168)),      # under the nose
    ((0.0000, -0.1138, 1.5995), (0.0111, -0.1035, 1.5977), (0.0280, -0.0939, 1.6009), (0.0576, -0.0755, 1.6073), (0.0726, -0.0410, 1.6129), (0.0737, -0.0060, 1.6168), (0.0738, 0.0240, 1.6201)),      # tip of the nose, slender
    ((0.0000, -0.1065, 1.6152), (0.0084, -0.1005, 1.6152), (0.0285, -0.0910, 1.6160), (0.0571, -0.0720, 1.6185), (0.0719, -0.0400, 1.6218), (0.0745, -0.0060, 1.6234), (0.0742, 0.0240, 1.6251)),      # lower lid, high cheekbone
    ((0.0000, -0.1030, 1.6338), (0.0095, -0.0960, 1.6338), (0.0310, -0.0880, 1.6348), (0.0546, -0.0705, 1.6357), (0.0704, -0.0400, 1.6367), (0.0740, -0.0060, 1.6376), (0.0734, 0.0240, 1.6376)),      # eyes, set back
    ((0.0000, -0.1030, 1.6510), (0.0125, -0.1017, 1.6521), (0.0320, -0.0963, 1.6543), (0.0538, -0.0790, 1.6521), (0.0683, -0.0430, 1.6510), (0.0719, -0.0060, 1.6510), (0.0714, 0.0240, 1.6510)),      # brows
    ((0.0000, -0.0900, 1.7100), (0.0123, -0.0890, 1.7100), (0.0280, -0.0800, 1.7089), (0.0422, -0.0620, 1.7067), (0.0514, -0.0360, 1.7045), (0.0549, -0.0080, 1.7045), (0.0549, 0.0200, 1.7045)),      # forehead, up into the parting
)
BASE, SKIN_TONE = (0.885, 0.752, 0.665), (0.84, 0.70, 0.615)
STRANDS = ((52, 34), (72, 50), (96, 66), (124, 80), (153, 88))
LOW = ((1.600, 1.03, 1.03), (1.535, 1.10, 1.12), (1.12, 1.20))
# how far the strands are pushed back at temple, ear, jaw and ends: behind the shoulders
PUSH = ((0, 4, 26, 62), (0, 2, 18, 50), (0, 0, 12, 36), (0, 0, 6, 18))
TUCK = {"l": PUSH, "r": PUSH}
# curtain: short beside the parting, longer and further out towards the temples
FRINGE = ((1.00, -66, 1.580, 1.1, 16), (1.00, -56, 1.606, 1.1, 18), (0.90, -45, 1.637, 1.1, 27), (0.90, 45, 1.637, 1.1, 40), (1.00, 56, 1.606, 1.1, 27), (1.00, 66, 1.580, 1.1, 18))
# waves that fall in front of the shoulder: x, y, z, half width. her right one reaches the chest, the left one ends at the collar bone
WAVES = (((-0.083, -0.043, 1.640, 0.016), (-0.068, -0.062, 1.480, 0.026), (-0.086, -0.094, 1.400, 0.030), (-0.074, -0.124, 1.310, 0.026), (-0.088, -0.122, 1.240, 0.006)),
         ((0.083, -0.043, 1.640, 0.014), (0.067, -0.060, 1.495, 0.016), (0.080, -0.084, 1.425, 0.004)))


def build_hair(b):
    hair(b, STRANDS, 0.0, LOW, 1.335, lock=0.005, ragged=(0.014, -0.006, 0.008), front_drop=-0.030, tip_head=0.55, tuck=TUCK)
    for path in WAVES:
        rings = []
        for i, (x, y, z, w) in enumerate(path):
            head = min(1.0, max(0.25, (z - 1.40) / 0.16))
            out = Vector((x, y, 0)).normalized()
            side = Vector((-out.y, out.x, 0))
            mid = Vector((x, y, z))
            rings.append([b.vert(mid + side * (w * u) + out * (w * 0.55 * v), {"head": head, "chest": 1 - head}, sh) for u, v, sh in ((-1, 0, 0.84), (0, 1, 1.0), (1, 0, 0.88), (0, -0.7, 0.60))])
        b.sheet(rings, (HAIR[0], HAIR[1] + 26, HAIR[2], HAIR[3]))
    fringe(b, FRINGE, span=(-62, 62), top=0.001, off=0.003)


def hair_color(yy, drift, light):
    k = 0.58 + 0.66 * drift + 1.05 * light * (0.35 + drift)
    ends = np.clip((yy - 40) / 50, 0, 1)[:, :, None]
    return (C.col((0.195, 0.140, 0.120)) * (1 - ends) + C.col((0.262, 0.182, 0.142)) * ends) * k[:, :, None]


def paint(img, X, Z, A, blob):
    over(img, 0.28 * blob(0, 1.682, 0.030, 0.020), (0.95, 0.84, 0.75))
    over(img, 0.50 * np.clip((A - 0.062) / 0.045, 0, 1), (0.58, 0.42, 0.35))
    over(img, 0.42 * np.clip((1.538 - Z) / 0.030, 0, 1), (0.60, 0.44, 0.37))
    over(img, 0.34 * np.clip((Z - 1.668) / 0.020, 0, 1) * np.clip((A - 0.012) / 0.018, 0, 1), (0.50, 0.37, 0.31))      # shadow of the curtain
    over(img, 0.34 * blob(0, 1.538, 0.009, 0.008), (0.96, 0.84, 0.75))                          # chin
    for s in (-1, 1):
        over(img, 0.44 * blob(s * 0.045, 1.612, 0.017, 0.008), (0.97, 0.85, 0.76))              # cheekbone, high
        over(img, 0.30 * blob(s * 0.050, 1.601, 0.015, 0.009), (0.86, 0.54, 0.48))              # colour on it
        over(img, 0.16 * blob(s * 0.047, 1.578, 0.011, 0.014), (0.66, 0.48, 0.41))              # hollow below
        over(img, 0.38 * blob(s * 0.0120, 1.641, 0.0045, 0.013), (0.58, 0.42, 0.36))            # beside the bridge
        over(img, 0.38 * blob(s * 0.0098, 1.606, 0.0036, 0.011), (0.60, 0.43, 0.37))            # side of the nose
        over(img, 0.42 * blob(s * 0.0350, 1.6415, 0.0165, 0.0050), (0.56, 0.36, 0.31))          # lid, warm brown
        over(img, 0.22 * blob(s * 0.0305, 1.6195, 0.0140, 0.0036), (0.68, 0.47, 0.42))          # under the eye
    over(img, 0.40 * blob(0, 1.622, 0.0036, 0.022), (0.98, 0.88, 0.79))                         # ridge of the nose
    over(img, 0.44 * blob(0, 1.6030, 0.0038, 0.0036), (0.99, 0.88, 0.80))
    over(img, 0.48 * blob(0, 1.5910, 0.0085, 0.0026), (0.56, 0.38, 0.33))                       # under the nose
    for s in (-1, 1):
        over(img, 0.85 * soft(np.hypot((X - s * 0.0046) / 0.0024, (Z - 1.5942) / 0.0014) - 1, 0.5), (0.36, 0.21, 0.18))
        eye(img, X, Z, s, at=(0.0330, 1.6300), half=0.0165, up=0.0078, down=0.0048, tilt=0.0019, iris=0.0076, color=(0.43, 0.27, 0.145), white=(0.84, 0.81, 0.78),
            lash=(0.085, 0.050, 0.045), lid=0.0014, fold=0.0038)
        wing = X * s - 0.0487                                                                   # the liner runs on past the corner
        over(img, 0.95 * ((wing > -0.004) & (wing < 0.0046)) * soft(np.abs(Z - 1.6330 - 0.55 * wing) - 0.0011, 0.0009), (0.085, 0.050, 0.045))
        brow(img, X, Z, s, start=(0.0140, 1.6498), long=0.0360, rise=0.0058, fall=0.0062, thick=0.0028, color=(0.235, 0.150, 0.115), a=0.86)
    over(img, 0.95 * soft(np.hypot(X - 0.0405, Z - 1.6120) - 0.0016, 0.0008), (0.24, 0.135, 0.11))      # the mole
    mouth(img, X, Z, half=0.0222, z=1.5660, up=0.0056, down=0.0096, curl=0.0016, upper=(0.64, 0.300, 0.295), lower=(0.83, 0.470, 0.445), a=0.88)
    over(img, 0.42 * blob(0.001, 1.5602, 0.0070, 0.0016), (0.94, 0.66, 0.62))
    over(img, 0.34 * blob(0, 1.5525, 0.011, 0.0025), (0.62, 0.44, 0.37))                        # shadow under the lip
