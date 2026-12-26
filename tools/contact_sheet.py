"""Blender -b -P tools/contact_sheet.py -- <out_prefix> <img1> <img2> ...   (tiles images 2 columns, 480x270 each)"""
import sys

import bpy
import numpy as np

args = sys.argv[sys.argv.index("--") + 1:]
out, files = args[0], args[1:]
W, H, COLS = 480, 270, 2
rows = (len(files) + COLS - 1) // COLS
sheet = np.zeros((rows * H, COLS * W, 4), dtype=np.float32)
sheet[:, :, 3] = 1.0
for i, f in enumerate(files):
    img = bpy.data.images.load(f)
    img.scale(W, H)
    px = np.array(img.pixels[:], dtype=np.float32).reshape(H, W, 4)
    r, c = divmod(i, COLS)
    y0 = (rows - 1 - r) * H
    sheet[y0:y0 + H, c * W:(c + 1) * W] = px
im = bpy.data.images.new("sheet", COLS * W, rows * H, alpha=False)
im.pixels = sheet.flatten().tolist()
im.filepath_raw = out
im.file_format = "PNG"
im.save()
print("SHEET", out)
