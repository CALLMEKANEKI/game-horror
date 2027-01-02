"""
Makes all sound effects of Chapter 1, day 1 from scratch: no recordings, no licences.

Run: "C:\\Program Files\\Blender Foundation\\Blender 5.1\\5.1\\python\\bin\\python.exe" tools\\make_sfx.py
Out: assets/audio/sfx/<name>.wav, 22050 Hz, mono, 16 bit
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

# a truck that comes closer: a far rumble, then the horn, then everything at once. The crash cuts it off at the end.
# Length = TRUCK_HEARD + TRUCK_SECONDS in scripts/ch1_b/evening_drive.gd
LONG = 4.6
s = t(LONG)
near = 1 / (1 + 11 * np.clip((LONG - s) / LONG, 0, 1) ** 1.15)      # 0.08 far away, 1 at the crash
pitch = np.cumsum(1 + 0.10 * near) / RATE
motor = sum(a * np.sin(2 * np.pi * hz * pitch + p) for hz, a, p in ((31, 1.0, 0), (46.5, 0.8, 1), (62, 0.9, 2), (93, 0.5, 0.4), (124, 0.35, 1.7), (186, 0.2, 2.5)))
motor = motor * (1 + 0.3 * np.sin(2 * np.pi * 15.5 * pitch)) + 5 * low(rng.normal(size=len(s)), 300)
wind = 3.0 * low(rng.normal(size=len(s)), 2600) * near ** 1.5
horn = low(sum(np.tanh(3 * np.sin(2 * np.pi * hz * pitch)) for hz in (233.0, 277.0, 311.0)), 2200)
horn *= np.clip((s - 1.7) / 0.08, 0, 1) * (1 - 0.95 * ((s > 2.25) & (s < 2.45)))        # one short blast, then it stays on
mix = (motor * 0.55 + wind + horn * 1.1) * near ** 1.25
mix = np.tanh(mix * 1.5) * (0.35 + 0.65 * near)                     # the last half second is driven into distortion
write("truck_approach", mix * np.clip(s / 0.3, 0, 1) * np.clip((LONG - s) / 0.02, 0, 1), 0.98)

s = t(1.1)                                      # lips: two soft contacts, a small wet release after each, a breath below


def lips(at, size):
    k = np.clip(s - at, 0, 9)
    suck = (low(rng.normal(size=len(s)), 2600) - low(rng.normal(size=len(s)), 700)) * np.exp(-((s - at + 0.05) / 0.035) ** 2) * 0.8
    pop = (s > at) * np.exp(-k * 75) * np.sin(2 * np.pi * (620 * k + 2600 * k * k)) * 0.9
    return size * (suck + pop)


breath = 0.10 * (low(rng.normal(size=len(s)), 1500) - low(rng.normal(size=len(s)), 350)) * np.exp(-((s - 0.55) / 0.28) ** 2)
write("kiss", lips(0.22, 0.7) + lips(0.62, 1.0) + breath, 0.45)


# ------------------------------------------------------------------ added later: keep the order, the noise above must not change
def noise(s, lo, hi):
    return low(rng.normal(size=len(s)), hi) - low(rng.normal(size=len(s)), lo)


def hit(s, at, decay):
    """An envelope that starts at once and dies away."""
    return (s >= at) * np.exp(-np.clip(s - at, 0, 99) * decay)


def tone(s, at, hz, decay, bright=0.3):
    k = np.clip(s - at, 0, 99)
    return hit(s, at, decay) * np.clip(k / 0.002, 0, 1) * (np.sin(2 * np.pi * hz * k) + bright * np.sin(4 * np.pi * hz * k) + bright / 2 * np.sin(6 * np.pi * hz * k))


def key(s, at, size=1.0):
    """One key of a keyboard: down, up."""
    hz = rng.uniform(1500, 2300)
    up = at + rng.uniform(0.05, 0.08)
    return size * (tone(s, at, hz, 170) + 2.5 * hit(s, at, 120) * noise(s, 500, 4500) + 0.5 * tone(s, at, 190, 90) + 0.35 * tone(s, up, hz * 1.25, 220))


# messages
s = t(0.55)
write("msg_in", tone(s, 0.0, 1046.5, 13) + 0.9 * tone(s, 0.11, 1568.0, 10), 0.5)
s = t(0.3)
glide = np.sin(2 * np.pi * (520 * s + 1100 * s * s)) * np.exp(-((s - 0.09) / 0.05) ** 2)
write("msg_out", glide + 0.5 * tone(s, 0.13, 1318.5, 24), 0.4)
s = t(1.1)
at, keys = 0.02, 0
while at < 0.98:
    keys = keys + key(s, at, rng.uniform(0.6, 1.0))
    at += rng.uniform(0.07, 0.15)
write("typing", keys, 0.4)

# the data entry and the menus
s = t(0.12)
write("ui_select", tone(s, 0.0, 1750, 140) + 2 * hit(s, 0, 150) * noise(s, 600, 5000) + 0.5 * tone(s, 0.05, 2200, 200), 0.35)
s = t(0.35)
write("task_ok", key(s, 0.0) * 0.5 + 0.8 * tone(s, 0.05, 880, 18, 0.15), 0.4)
s = t(0.45)
buzz = np.tanh(4 * np.sin(2 * np.pi * 138 * s)) * ((s < 0.14) | ((s > 0.20) & (s < 0.38)))
write("task_wrong", low(buzz, 1500), 0.4)
s = t(1.0)
write("task_done", tone(s, 0.0, 659.3, 7) + tone(s, 0.13, 830.6, 6) + tone(s, 0.26, 987.8, 5), 0.4)
s = t(0.5)
write("paper", noise(s, 900, 7000) * (np.exp(-((s - 0.10) / 0.05) ** 2) + 0.8 * np.exp(-((s - 0.27) / 0.07) ** 2)) * (1 + 6 * low(rng.normal(size=len(s)), 60)), 0.35)

# people and doors
s = t(0.28)                                     # heel, then sole
write("footstep", 5 * hit(s, 0.005, 60) * low(rng.normal(size=len(s)), 500) + 0.8 * tone(s, 0.005, 88, 45) + 1.2 * hit(s, 0.075, 55) * noise(s, 300, 2200), 0.5)
s = t(0.7)
wheels = noise(s, 200, 1300) * np.exp(-((s - 0.35) / 0.16) ** 2) * (1 + 0.5 * np.sin(2 * np.pi * 27 * s))
write("chair", wheels + 0.25 * np.sin(2 * np.pi * (240 + 160 * s) * s) * np.exp(-((s - 0.18) / 0.07) ** 2) * (np.sin(2 * np.pi * 43 * s) > 0), 0.4)
s = t(0.75)
squeak = low(np.sin(2 * np.pi * (420 * s + 130 * s * s)) * (np.sin(2 * np.pi * 37 * s) > 0.3), 2400) * np.exp(-((s - 0.42) / 0.14) ** 2)
write("door_open", 0.8 * latch(0.02, s) + 0.6 * latch(0.09, s) + 0.5 * tone(s, 0.09, 140, 40) + 0.16 * squeak, 0.45)
s = t(0.9)                                      # the leaf needs 0.5 s (Door.SWING_TIME), then it hits the frame
write("door_close", 7 * hit(s, 0.48, 24) * low(rng.normal(size=len(s)), 380) + 1.2 * tone(s, 0.48, 74, 18) + 0.5 * latch(0.52, s), 0.6)
s = t(0.5)
write("door_locked", sum(latch(a, s) + 0.7 * tone(s, a, 210, 60) for a in (0.02, 0.10, 0.24, 0.31)), 0.45)
s = t(1.3)
write("clothes", noise(s, 500, 3600) * sum(z * np.exp(-((s - a) / w) ** 2) for a, w, z in ((0.20, 0.09, 1), (0.55, 0.13, 0.8), (0.98, 0.10, 0.9))), 0.4)

# the nightmare. The crash is meant to hurt: clipped flat, as loud as a file can be.
# Length = CRASH_SECONDS in scripts/ch1_b/evening_drive.gd
s = t(0.9)
crash = 6 * low(rng.normal(size=len(s)), 5500) + sum(np.sign(np.sin(2 * np.pi * hz * s)) for hz in (233.0, 277.0, 311.0, 466.0)) + 3 * np.sin(2 * np.pi * (1900 * s - 420 * s * s) + 9 * np.sin(2 * np.pi * 47 * s)) + 5 * np.sin(2 * np.pi * 44 * s)
write("truck_crash", np.tanh(crash * 4) * np.clip((0.9 - s) / 0.004, 0, 1), 1.0)
s = t(3.6)                                      # ringing ears, heartbeats below
ring = (np.sin(2 * np.pi * 3520 * s) + 0.6 * np.sin(2 * np.pi * 3533 * s)) * np.exp(-s * 1.1) * np.clip(s / 0.03, 0, 1)
beats = sum(z * tone(s, a, 52, 15) for a, z in ((0.35, 1), (0.60, 0.7), (1.25, 1), (1.50, 0.7), (2.25, 0.8), (2.50, 0.5)))
write("ear_ring", 0.35 * ring + 1.6 * beats, 0.6)
s = t(1.1)                                      # breath sucked in, then let go
write("gasp", noise(s, 700, 3400) * np.clip(s / 0.28, 0, 1) ** 2 * np.clip((0.34 - s) / 0.05, 0, 1) + 0.45 * noise(s, 300, 1700) * np.exp(-((s - 0.68) / 0.16) ** 2), 0.5)

# loops: noise fits end to start by itself (see low), everything else has whole periods or stays clear of the end
s = t(8.0)
drone = sum(a * np.sin(2 * np.pi * hz * s + p) for hz, a, p in ((41, 1, 0), (43.5, 0.9, 1), (58, 0.5, 2), (82, 0.3, 0.3), (87.5, 0.3, 1.1))) * (1 + 0.3 * np.sin(2 * np.pi * 0.25 * s))
write("dream_loop", drone + 0.16 * np.sin(2 * np.pi * 622.25 * s) * (0.5 - 0.5 * np.cos(2 * np.pi * 0.125 * s)) ** 3 + 2.5 * low(rng.normal(size=len(s)), 170), 0.5)
write("night_loop", noise(s, 120, 650) * (1 + 0.5 * np.sin(2 * np.pi * 0.125 * s)) + 0.15 * noise(s, 1500, 3500), 0.35)
write("room_loop", sum(a * np.sin(2 * np.pi * hz * s) for hz, a in ((50, 1.0), (100, 0.7), (150, 0.25), (200, 0.15))) * 0.5 + 1.2 * low(rng.normal(size=len(s)), 350), 0.3)


def scattered(seconds, make, first, every):
    """Single sounds over a loop, never across its end. make(s, at) gives one."""
    s = t(seconds)
    x, at = np.zeros(len(s)), first
    while at < seconds - 0.6:
        x += make(s, at)
        at += rng.uniform(*every)
    return x


s = t(12.0)                                     # air conditioning, neon tubes, somebody types further away
hum = 2.2 * noise(s, 90, 420) + 0.10 * np.sin(2 * np.pi * 100 * s) + 0.05 * np.sin(2 * np.pi * 200 * s)
far_keys = low(scattered(12.0, lambda s, at: key(s, at, rng.uniform(0.2, 1.0)) * (np.sin(2 * np.pi * at / 4.0) > -0.3), 0.2, (0.09, 0.22)), 2200)
write("office_loop", hum + 0.35 * far_keys, 0.3)


def clink(s, at):
    hz = rng.uniform(2100, 3900)
    size = rng.uniform(0.3, 1.0)
    x = tone(s, at, hz, 22, 0) + 0.6 * tone(s, at, hz * 1.51, 30, 0) + 0.4 * tone(s, at, hz * 2.27, 45, 0)
    return size * (x + 0.5 * tone(s, at, 320, 70)) + (0.5 * size * tone(s, at + 0.11, hz * 1.03, 30, 0) if rng.random() < 0.5 else 0)


s = t(14.0)                                     # knives and forks on plates, the clock on the wall
clock = sum(tone(s, k + 0.05, 1500 if k % 2 else 1250, 130) for k in range(14))
write("dinner_loop", scattered(14.0, clink, 0.3, (0.35, 1.7)) + 0.16 * clock + 0.5 * low(rng.normal(size=len(s)), 300), 0.3)

s = t(0.45)                                     # a slap: sharp, hardly any bass
write("slap", 1.6 * low(rng.normal(size=len(s)), 5200) * hit(s, 0.012, 75) + 0.5 * noise(s, 700, 2400) * hit(s, 0.012, 28) + 0.5 * tone(s, 0.012, 210, 60), 0.75)

s = t(0.6)                                      # a kick into the stomach: dull, through cloth
write("kick", 1.8 * low(rng.normal(size=len(s)), 420) * hit(s, 0.015, 26) + 1.2 * tone(s, 0.015, 74, 24) + 0.25 * noise(s, 900, 2600) * hit(s, 0.02, 45), 0.8)

s = t(1.1)                                      # somebody falls on a wooden floor: hips first, then the arm
fall = sum(size * (1.4 * low(rng.normal(size=len(s)), 300) * hit(s, at, 20) + tone(s, at, hz, 17) + 0.22 * noise(s, 500, 1900) * hit(s, at, 30))
           for at, size, hz in ((0.02, 1.0, 62), (0.21, 0.55, 88), (0.33, 0.3, 105)))
write("body_fall", fall, 0.8)

s = t(0.9)                                      # the slap of the father: the same skin, far more weight, and the room answers
crack = 1.8 * low(rng.normal(size=len(s)), 6500) * hit(s, 0.008, 42) + 1.3 * noise(s, 600, 2600) * hit(s, 0.008, 20) + 1.1 * tone(s, 0.008, 165, 30)
room = sum(a * np.roll(low(crack, 2600), int(RATE * d)) for d, a in ((0.031, 0.35), (0.058, 0.26), (0.097, 0.18), (0.151, 0.11)))
write("slap_hard", np.tanh(2.2 * (crack + room) / np.abs(crack).max()), 0.97)

s = t(0.5)                                      # a knife through cloth into a body: a short rip, then a wet thud
write("stab", 1.2 * noise(s, 1500, 5200) * hit(s, 0.008, 60) + 1.6 * low(rng.normal(size=len(s)), 380) * hit(s, 0.025, 24) + 0.7 * noise(s, 300, 1100) * hit(s, 0.04, 30) + 0.7 * tone(s, 0.02, 82, 26), 0.8)

s = t(0.8)                                      # the heart of Beatrice: two dull beats, 75 a minute before the pitch is raised
write("heartbeat_loop", sum(k * (tone(s, at, 52, 20) + 0.5 * tone(s, at, 78, 32)) for at, k in ((0.03, 1.0), (0.25, 0.65))), 0.8)

s = t(12.0)                                     # the nightmare: two low notes that beat against each other, air in a long corridor. Whole periods, so it loops
beats = np.sin(2 * np.pi * 41 * s) + 0.9 * np.sin(2 * np.pi * 41.5 * s) + 0.35 * np.sin(2 * np.pi * 58 * s) * (1 + np.sin(2 * np.pi * s / 6))
air = low(rng.normal(size=len(s)), 420)
fade = np.clip(np.minimum(s, 12.0 - s) / 0.8, 0, 1)
write("nightmare_loop", beats + 1.6 * air / np.abs(air).max() * (0.5 + 0.5 * np.sin(2 * np.pi * s / 4)) * fade, 0.35)

s = t(0.45)                                     # a needle and the thread behind it: a tick, then a dry pull
write("stitch", 0.8 * noise(s, 2400, 6000) * hit(s, 0.01, 90) + 0.5 * noise(s, 1200, 4200) * np.exp(-((s - 0.20) / 0.07) ** 2) * (0.6 + 0.4 * np.sin(2 * np.pi * 46 * s)), 0.5)

s = t(1.5)                                      # the figure jumps at her: a torn scream of several voices, all of it at once
bend = 1 + 0.16 * np.clip(s / 0.12, 0, 1) - 0.22 * np.clip((s - 0.5) / 1.0, 0, 1)
voices = sum(a * np.sign(np.sin(2 * np.pi * np.cumsum(hz * bend * (1 + 0.025 * np.sin(2 * np.pi * v * s))) / RATE)) for hz, a, v in ((620, 1.0, 27), (655, 0.8, 31), (934, 0.7, 23), (310, 0.6, 19)))
voice = noise(s, 700, 4800) * 1.6 + low(voices, 5200)
write("scream", np.tanh(2.0 * voice / np.abs(voice).max()) * np.clip(s / 0.012, 0, 1) * np.exp(-np.clip(s - 0.55, 0, None) * 4.5) + 0.8 * tone(s, 0.0, 48, 6), 0.95)

s = t(2.4)                                      # the news begin: four urgent notes and a long one, out of a small loudspeaker
notes = sum(tone(s, at, hz, k, 0.5) + 0.6 * tone(s, at, hz * 1.5, k, 0.3) for at, hz, k in ((0.00, 392, 11), (0.16, 392, 11), (0.32, 392, 11), (0.48, 523, 9), (0.80, 466, 2.2)))
write("tv_news", low(notes, 3000) - low(notes, 260), 0.5)
