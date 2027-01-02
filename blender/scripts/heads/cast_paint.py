"""
Faces of the supporting cast: one painter with numbers for each person, and a way to give a head other proportions.
Our own designs. The reference pictures of these characters were used for clothes and build only.
"""
import numpy as np

from head_kit import brow, eye, mouth, over, soft


def reshape(rows, wide, long=1.0, nose=0.0, mid=1.600):
    """Face grid of another head with other proportions. wide: scale across at chin, mouth, eyes, forehead. nose: how much further it stands out."""
    out = []
    for j, row in enumerate(rows):
        line = []
        for x, y, z in row:
            k = float(np.interp(z, (1.520, 1.575, 1.635, 1.705), wide))
            tip = max(0.0, 1 - abs(x) / 0.016) * max(0.0, 1 - abs(z - 1.602) / 0.020)
            line.append((x * k, y - nose * tip, mid + (z - mid) * (long if z < mid else 1.0)))
        out.append(tuple(line))
    return tuple(out)


def face(img, X, Z, A, blob, dark, light, eyes, brows, lips, age=0.0, stubble=0.0, moustache=0.0, goatee=0.0, flush=0.15, hair=(0.10, 0.09, 0.09)):
    """dark, light: shadow and highlight of this skin. age: 0..1, lines and bags. stubble, moustache, goatee: 0..1."""
    dark, light = np.array(dark), np.array(light)
    over(img, 0.26 * blob(0, 1.685, 0.034, 0.018), light)
    over(img, 0.48 * np.clip((A - 0.064) / 0.045, 0, 1), dark)
    over(img, 0.42 * np.clip((1.540 - Z) / 0.030, 0, 1), dark)
    over(img, 0.34 * np.clip((Z - 1.688) / 0.016, 0, 1), dark * 0.85)                           # shadow of the hair line
    over(img, 0.26 * blob(0, 1.541, 0.014, 0.008), light)
    for s in (-1, 1):
        over(img, 0.30 * blob(s * 0.043, 1.607, 0.017, 0.010), light)
        over(img, flush * blob(s * 0.044, 1.597, 0.017, 0.011), (0.80, 0.46, 0.40))
        over(img, 0.46 * blob(s * 0.0130, 1.640, 0.0055, 0.011), dark)                          # beside the bridge
        over(img, 0.34 * blob(s * 0.0124, 1.604, 0.0042, 0.011), dark)                          # side of the nose
        over(img, 0.42 * blob(s * 0.0322, 1.6400, 0.0185, 0.0046), dark)                        # shadow of the brow
        over(img, (0.28 + 0.34 * age) * blob(s * 0.0305, 1.6185, 0.0145, 0.0044), dark)         # bags
        over(img, (0.10 + 0.62 * age) * soft(np.abs(X * s - 0.0200 - (1.596 - Z) * 0.50) - 0.0008, 0.0022) * (Z < 1.594) * (Z > 1.560), dark * 0.90)       # nostril to mouth
        over(img, 0.40 * age * blob(s * 0.040, 1.572, 0.006, 0.014), dark)                      # hollow cheek
        for k in (-1, 0, 1):                                                                    # crow's feet
            over(img, 0.42 * age * soft(np.abs(Z - 1.630 - k * (0.0015 + (X * s - 0.049) * 0.35)) - 0.0005, 0.0012) * (X * s > 0.050) * (X * s < 0.062), dark)
    for z, w in ((1.672, 0.026), (1.682, 0.030), (1.692, 0.024)):                               # forehead
        over(img, 0.46 * age * soft(np.abs(Z - z - 0.0008 * np.cos(X * 160)) - 0.0006, 0.0014) * np.clip((w - A) / 0.008, 0, 1), dark)
    over(img, 0.36 * blob(0, 1.620, 0.0042, 0.022), light)
    over(img, 0.38 * blob(0, 1.6010, 0.0060, 0.0044), light)
    over(img, 0.46 * blob(0, 1.5890, 0.0112, 0.0030), dark * 0.85)
    if stubble:
        beard = np.clip((1.588 - Z + np.clip(A - 0.030, 0, 1) * 0.9) / 0.016, 0, 1) * np.clip((0.078 - A) / 0.012, 0, 1)
        over(img, stubble * beard * (1 - 0.9 * blob(0, 1.566, 0.024, 0.009)), hair)
    for s in (-1, 1):
        over(img, 0.78 * soft(np.hypot((X - s * 0.0060) / 0.0029, (Z - 1.5922) / 0.0016) - 1, 0.5), dark * 0.5)
        eye(img, X, Z, s, **eyes)
        brow(img, X, Z, s, **brows)
    mouth(img, X, Z, **lips)
    over(img, 0.34 * blob(0, 1.5525, 0.012, 0.0026), dark)
    if moustache:
        line = 1.5815 - 0.0050 * np.clip(A / 0.026, 0, 1) ** 1.6
        over(img, moustache * soft(np.abs(Z - line) - 0.0042 * (1 - 0.60 * np.clip(A / 0.029, 0, 1)), 0.0016) * soft(A - 0.028, 0.003), hair)
    if goatee:
        over(img, goatee * np.clip(1.5 * blob(0, 1.5415, 0.014, 0.0095), 0, 1), hair)
