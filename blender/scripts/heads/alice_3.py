"""
alice_3. Soft square jaw, broad nose, heavy worried brows, tired eyes, freckles.
Dark brown hair to the shoulders, a ragged fringe, tucked behind her right ear.
Our own design after a picture K sent on 01/01/2027, not a copy.
"""
import numpy as np

import common as C
from head_kit import ear, fringe, hair, over, soft

FACE_ROWS = (
    ((0.0000, -0.0400, 1.5352), (0.0100, -0.0390, 1.5352), (0.0210, -0.0340, 1.5378), (0.0305, -0.0240, 1.5439), (0.0389, -0.0080, 1.5536), (0.0458, 0.0080, 1.5650), (0.0530, 0.0240, 1.5803)),      # under the jaw
    ((0.0000, -0.0840, 1.5290), (0.0132, -0.0830, 1.5299), (0.0314, -0.0700, 1.5343), (0.0476, -0.0480, 1.5431), (0.0601, -0.0230, 1.5554), (0.0659, 0.0000, 1.5694), (0.0653, 0.0240, 1.5864)),      # edge of the jaw
    ((0.0000, -0.0925, 1.5408), (0.0145, -0.0910, 1.5417), (0.0343, -0.0800, 1.5470), (0.0528, -0.0590, 1.5557), (0.0646, -0.0310, 1.5672), (0.0696, -0.0020, 1.5818), (0.0683, 0.0240, 1.5973)),      # chin, broad and soft
    ((0.0000, -0.0880, 1.5529), (0.0120, -0.0880, 1.5529), (0.0335, -0.0840, 1.5564), (0.0555, -0.0645, 1.5634), (0.0671, -0.0350, 1.5748), (0.0707, -0.0040, 1.5890), (0.0697, 0.0240, 1.6019)),      # dip under the lips
    ((0.0000, -0.0985, 1.5619), (0.0120, -0.0965, 1.5619), (0.0308, -0.0865, 1.5637), (0.0557, -0.0680, 1.5702), (0.0690, -0.0370, 1.5824), (0.0714, -0.0050, 1.5954), (0.0705, 0.0240, 1.6070)),      # lower lip
    ((0.0000, -0.0990, 1.5738), (0.0120, -0.0972, 1.5743), (0.0296, -0.0883, 1.5733), (0.0556, -0.0710, 1.5804), (0.0695, -0.0390, 1.5921), (0.0722, -0.0060, 1.6020), (0.0715, 0.0240, 1.6119)),      # upper lip
    ((0.0000, -0.1005, 1.5905), (0.0157, -0.0975, 1.5905), (0.0296, -0.0910, 1.5905), (0.0566, -0.0740, 1.5954), (0.0709, -0.0400, 1.6037), (0.0725, -0.0060, 1.6102), (0.0720, 0.0240, 1.6168)),      # under the nose, broad wings
    ((0.0000, -0.1113, 1.5987), (0.0166, -0.1010, 1.5971), (0.0296, -0.0925, 1.6004), (0.0571, -0.0755, 1.6070), (0.0719, -0.0410, 1.6127), (0.0730, -0.0060, 1.6168), (0.0720, 0.0240, 1.6201)),      # tip of the nose, full cheek
    ((0.0000, -0.1025, 1.6152), (0.0116, -0.0955, 1.6152), (0.0300, -0.0895, 1.6160), (0.0560, -0.0720, 1.6185), (0.0705, -0.0400, 1.6218), (0.0730, -0.0060, 1.6234), (0.0720, 0.0240, 1.6251)),      # lower lid
    ((0.0000, -0.0995, 1.6338), (0.0105, -0.0925, 1.6338), (0.0310, -0.0870, 1.6348), (0.0535, -0.0705, 1.6357), (0.0690, -0.0400, 1.6367), (0.0725, -0.0060, 1.6376), (0.0720, 0.0240, 1.6376)),      # eyes, set back
    ((0.0000, -0.1025, 1.6510), (0.0125, -0.1012, 1.6521), (0.0320, -0.0962, 1.6543), (0.0535, -0.0790, 1.6521), (0.0680, -0.0430, 1.6510), (0.0715, -0.0060, 1.6510), (0.0710, 0.0240, 1.6510)),      # brows
    ((0.0000, -0.0940, 1.6940), (0.0126, -0.0930, 1.6940), (0.0310, -0.0860, 1.6940), (0.0466, -0.0670, 1.6940), (0.0582, -0.0360, 1.6940), (0.0630, -0.0060, 1.6940), (0.0669, 0.0240, 1.6940)),      # forehead, ends under the fringe
)
BASE, SKIN_TONE = (0.83, 0.705, 0.635), (0.79, 0.655, 0.585)
STRANDS = ((50, 32), (70, 50), (94, 66), (122, 80), (152, 88))
LOW = ((1.600, 1.00, 1.00), (1.545, 1.06, 0.99), (1.20, 1.04))
# one lock per line: how wide it still is at brow height, where its tip points (degrees), how low it hangs
FRINGE = ((0.85, -47, 1.627), (0.90, -35, 1.640), (0.80, -24, 1.646), (0.88, -11, 1.637), (0.55, 1, 1.658), (0.62, 20, 1.651), (0.85, 41, 1.634))
# her right side: how far the first strands are pushed back at temple, ear, jaw and ends
TUCK = {"r": ((14, 50, 46, 30), (7, 34, 31, 18), (0, 14, 12, 6))}
SKIP = {(j, k) for j in range(2) for k in (0, -1)} | {(6, -1), (6, -2), (6, -3)}
EAR = ((-0.018, 1.622, 0.002), (-0.004, 1.637, 0.018), (0.013, 1.628, 0.030), (0.006, 1.598, 0.019), (-0.013, 1.582, 0.003))


def build_hair(b):
    hair(b, STRANDS, 8.0, LOW, 1.484, tuck=TUCK, skip=SKIP)
    fringe(b, FRINGE, top=-0.006)
    ear(b, EAR, shade=0.45)


def hair_color(yy, drift, light):
    k = 0.62 + 0.70 * drift + 0.45 * light * (0.35 + drift)
    ends = np.clip((yy - 48) / 44, 0, 1)[:, :, None]                                            # the sun has made the ends lighter
    return (C.col((0.205, 0.158, 0.135)) * (1 - ends) + C.col((0.325, 0.238, 0.175)) * ends) * k[:, :, None]


def paint(img, X, Z, A, blob):
    # pale skin, warm where the blood shows: nose, cheeks, lids
    over(img, 0.45 * np.clip((A - 0.066) / 0.045, 0, 1), (0.52, 0.38, 0.34))
    over(img, 0.40 * np.clip((1.542 - Z) / 0.030, 0, 1), (0.56, 0.42, 0.37))
    over(img, 0.45 * np.clip((Z - 1.664) / 0.020, 0, 1), (0.48, 0.36, 0.32))                    # shadow of the fringe
    over(img, 0.30 * blob(0, 1.546, 0.016, 0.008), (0.90, 0.77, 0.70))                          # chin
    for s in (-1, 1):
        over(img, 0.30 * blob(s * 0.043, 1.594, 0.020, 0.014), (0.88, 0.74, 0.67))              # cheek
        over(img, 0.26 * blob(s * 0.040, 1.607, 0.020, 0.009), (0.76, 0.50, 0.45))              # redness
        over(img, 0.42 * blob(s * 0.0130, 1.640, 0.006, 0.014), (0.50, 0.36, 0.33))             # beside the bridge
        over(img, 0.32 * blob(s * 0.0165, 1.603, 0.005, 0.010), (0.52, 0.36, 0.32))             # beside the wing of the nose
        over(img, 0.55 * blob(s * 0.0320, 1.6400, 0.0190, 0.0060), (0.46, 0.30, 0.29))          # heavy lid
        over(img, 0.58 * blob(s * 0.0300, 1.6195, 0.0155, 0.0050), (0.50, 0.33, 0.34))          # dark, tired skin under the eye
        over(img, 0.20 * blob(s * 0.0230, 1.578, 0.005, 0.012), (0.58, 0.42, 0.38))             # fold from nose to mouth
    over(img, 0.28 * blob(0, 1.618, 0.0060, 0.020), (0.90, 0.77, 0.70))
    over(img, 0.35 * blob(0, 1.6030, 0.0110, 0.0060), (0.84, 0.62, 0.55))                       # broad round tip
    over(img, 0.35 * blob(-0.001, 1.6055, 0.0045, 0.0030), (0.96, 0.84, 0.77))
    over(img, 0.50 * blob(0, 1.5905, 0.0150, 0.0030), (0.46, 0.30, 0.27))                       # under the nose
    for s in (-1, 1):
        over(img, 0.80 * soft(np.hypot((X - s * 0.0068) / 0.0034, (Z - 1.5935) / 0.0018) - 1, 0.5), (0.27, 0.15, 0.14))
    spots = np.random.default_rng(5)
    for _ in range(26):                                                                         # freckles over nose and cheeks
        x, z = spots.normal(0, 0.026), spots.normal(1.606, 0.007)
        over(img, spots.uniform(0.20, 0.42) * soft(np.hypot(X - x, Z - z) - 0.0011, 0.0009), (0.52, 0.34, 0.27))

    # eyes: grey-brown, the lids heavy, the outer corner a little lower than the inner one
    for s in (-1, 1):
        x = (X * s - 0.0312) / 0.0162                                                           # -1 inner corner, 1 outer corner
        fall = -0.0007 * x
        top = 1.6302 + fall + (0.0066 if s < 0 else 0.0062) * np.sqrt(np.clip(1 - np.abs(x + 0.06) ** 2.3, 0, 1))
        low = 1.6296 + fall - 0.0046 * np.clip(1 - np.abs(x - 0.06) ** 2.2, 0, 1)
        inside = (np.abs(x) < 1.0) & (Z < top) & (Z > low)
        over(img, inside * 1.0, (0.74, 0.71, 0.69))
        iris = np.hypot(X * s - 0.0308, Z - 1.6308)
        over(img, inside * soft(iris - 0.0070, 0.0010), (0.12, 0.085, 0.080))
        over(img, inside * soft(iris - 0.0056, 0.0014), (0.30, 0.225, 0.185))
        over(img, inside * soft(iris - 0.0032, 0.0010), (0.045, 0.035, 0.04))
        over(img, inside * 0.65 * np.clip((Z - top + 0.0036) / 0.0036, 0, 1), (0.16, 0.11, 0.11))    # shadow of the lid
        over(img, 0.95 * soft(np.maximum(np.abs(X - s * 0.0308 + 0.0026), np.abs(Z - 1.6330)) - 0.0010, 0.0006), (0.92, 0.91, 0.90))
        over(img, (np.abs(x) < 1.08) * soft(np.abs(Z - top - 0.0006) - 0.0012 - 0.0005 * np.clip(x, 0, 1), 0.0010), (0.11, 0.070, 0.070))
        over(img, 0.55 * (np.abs(x) < 0.98) * soft(np.abs(Z - low + 0.0005) - 0.0008, 0.0012), (0.36, 0.20, 0.20))
        over(img, 0.45 * (np.abs(x) < 0.95) * soft(np.abs(Z - top - 0.0048) - 0.0007, 0.0012), (0.38, 0.24, 0.23))     # fold of the lid
        # brows: thick and dark, the inner end drawn up
        t = (X * s - 0.0125) / 0.0375
        line = 1.6520 + 0.0030 * np.sin(np.clip(t, 0, 1) * 2.6) - 0.0050 * np.clip(t - 0.45, 0, 1)
        thick = 0.0034 * (1 - 0.60 * np.clip(t, 0, 1) ** 1.5)
        over(img, 0.92 * ((t > 0) & (t < 1)) * soft(np.abs(Z - line) - thick, 0.0016) * np.clip(t / 0.18 + 0.30, 0, 1), (0.135, 0.095, 0.080))

    # mouth: mauve, soft edges, the lower lip fuller, lips almost parted
    m = X / 0.0225
    seam = 1.5672 + 0.0006 * np.cos(m * 4.0) - 0.0005 * np.abs(m) ** 2
    bow = 0.0060 * np.clip(1 - np.abs(m) ** 1.7, 0, 1) - 0.0012 * np.exp(-(X / 0.0030) ** 2)
    under = 0.0088 * np.clip(1 - np.abs(m) ** 2.3, 0, 1)
    wide = np.abs(m) < 1
    over(img, 0.85 * wide * soft(seam - Z, 0.0008) * soft(Z - seam - bow, 0.0016), (0.56, 0.355, 0.345))
    over(img, 0.85 * wide * soft(Z - seam, 0.0008) * soft(seam - under - Z, 0.0018), (0.67, 0.445, 0.430))
    over(img, 0.35 * blob(0.001, 1.5620, 0.0080, 0.0017), (0.80, 0.60, 0.57))
    over(img, 0.90 * (np.abs(m) < 1.03) * soft(np.abs(Z - seam) - 0.0009, 0.0008), (0.27, 0.13, 0.135))
    over(img, 0.42 * blob(0, 1.5545, 0.013, 0.0028), (0.52, 0.37, 0.33))                        # shadow under the lip
