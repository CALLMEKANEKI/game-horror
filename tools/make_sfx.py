"""
Makes the sounds of the drive (Chapter 1, day 1) and of the bathrooms from scratch: no recordings, no licences.

Run: "C:\\Program Files\\Blender Foundation\\Blender 5.1\\5.1\\python\\bin\\python.exe" tools\\make_sfx.py
Out: assets/audio/sfx/{car_engine_loop,truck_horn,seat_rustle,car_door_open,car_door_close,water_tap,toilet_flush}.wav, 22050 Hz, mono, 16 bit
"""
import os
import wave

import numpy as np

RATE = 22050
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "audio", "sfx")
rng = np.random.default_rng(7)


def t(seconds):
    return np.arange(int(RATE * seconds)) / RATE


def low(x, cut):
    """Low-pass through the spectrum. Also makes noise fit end to start."""
    f = np.fft.rfft(x)
    hz = np.fft.rfftfreq(len(x), 1 / RATE)
    return np.fft.irfft(f / (1 + (hz / cut) ** 4), len(x))


def write(name, x, peak):
    x = np.round(x / np.abs(x).max() * peak * 32767).astype("<i2")
    with wave.open(os.path.join(OUT, name + ".wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(x.tobytes())
    print("SFX: %s %.2f s" % (name, len(x) / RATE))


s = t(2.0)                                      # whole numbers of periods: loops without a click
engine = sum(a * np.sin(2 * np.pi * hz * s + p) for hz, a, p in ((38, 1.0, 0), (57, 0.5, 1), (76, 0.6, 2), (114, 0.25, 0.5), (152, 0.15, 3)))
engine = engine * (1 + 0.12 * np.sin(2 * np.pi * 9.5 * s)) + 2.2 * low(rng.normal(size=len(s)), 260) + 0.5 * low(rng.normal(size=len(s)), 1400)
write("car_engine_loop", engine, 0.45)

s = t(2.2)                                      # two reeds a minor third apart
horn = sum(np.tanh(3 * np.sin(2 * np.pi * hz * s + 0.3 * np.sin(2 * np.pi * 5.5 * s))) for hz in (233.0, 277.0, 311.0))
horn = low(horn, 1800) * np.clip(s / 0.04, 0, 1) * np.clip((2.2 - s) / 0.25, 0, 1)
write("truck_horn", horn, 0.85)

s = t(0.9)                                      # cloth on cloth, then a dull knock against the seat
cloth = low(rng.normal(size=len(s)), 3200) - low(rng.normal(size=len(s)), 500)
cloth *= np.exp(-((s - 0.20) / 0.10) ** 2) + 0.7 * np.exp(-((s - 0.48) / 0.07) ** 2)
knock = np.sin(2 * np.pi * 82 * s) * np.exp(-np.clip(s - 0.62, 0, 9) * 26) * (s > 0.62)
write("seat_rustle", cloth / np.abs(cloth).max() * 0.6 + knock, 0.6)


def latch(at, s):
    k = np.clip(s - at, 0, 9)
    return (s > at) * np.exp(-k * 130) * (np.sin(2 * np.pi * 1900 * k) + 0.6 * np.sin(2 * np.pi * 3100 * k))


s = t(0.7)
creak = np.sin(2 * np.pi * (310 + 90 * s) * s) * (np.sin(2 * np.pi * 31 * s) > 0.4) * np.exp(-((s - 0.38) / 0.13) ** 2)
write("car_door_open", 0.9 * latch(0.02, s) + 0.5 * latch(0.06, s) + 0.18 * low(creak, 2500), 0.5)
s = t(0.6)
slam = low(rng.normal(size=len(s)), 420) * np.exp(-s * 17) * 9 + 1.3 * np.sin(2 * np.pi * 66 * s) * np.exp(-s * 15)
write("car_door_close", slam * np.clip(s / 0.003, 0, 1) + 0.5 * latch(0.035, s), 0.75)

s = t(3.0)                                      # running tap: bright hiss, the basin gurgles below it
hiss = low(rng.normal(size=len(s)), 5200) - low(rng.normal(size=len(s)), 900)
gurgle = low(rng.normal(size=len(s)), 420) * (1 + 0.6 * np.sin(2 * np.pi * 6.3 * s + 2 * np.sin(2 * np.pi * 1.1 * s)))
write("water_tap", (hiss + 3.0 * gurgle) * np.clip(s / 0.12, 0, 1) * np.clip((3.0 - s) / 0.25, 0, 1), 0.4)

s = t(4.5)                                      # lever, rush that sinks in pitch, the tank fills again
rush = low(rng.normal(size=len(s)), 1500) * np.exp(-((s - 0.9) / 0.75) ** 2) + 2.5 * low(rng.normal(size=len(s)), 260) * np.exp(-((s - 1.5) / 0.8) ** 2)
refill = 0.25 * (low(rng.normal(size=len(s)), 3800) - low(rng.normal(size=len(s)), 1200)) * np.clip((s - 1.6) / 0.8, 0, 1) * np.clip((4.5 - s) / 0.6, 0, 1)
write("toilet_flush", rush + refill + 0.5 * latch(0.03, s), 0.6)
