import math
import os
import sys

import bpy
import numpy as np
from PIL import Image
from scipy import ndimage

import lib

blend, out_gif = sys.argv[1], sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__))
WORDMARK = (
    sys.argv[5]
    if len(sys.argv) > 5
    else os.path.join(HERE, "..", "..", "..", "logo", "bbtextpng.png")
)
res = int(sys.argv[3]) if len(sys.argv) > 3 else 480
samples = int(sys.argv[4]) if len(sys.argv) > 4 else 24
FPS = 25
CROP = (130, 90, 830, 790)
SQUASH_AT, POP_AT, LIVE, TITLE, END = 3, 6, 22, 18, 22
GREEN = (0xA2, 0xEB, 0x44)
BEETLE_STROKE = 20.0
DELAY_MS = 300
FRAME_MS = int(1000 / FPS)
IDLE_MS = DELAY_MS - FRAME_MS * (POP_AT - SQUASH_AT)
HEIGHT = int(res * 1.18)
MODEL = int(res * 0.92)

bpy.ops.wm.open_mainfile(filepath=blend)
scene = bpy.context.scene
lib.setup_render(scene, 960, samples)
ob = bpy.data.objects
D = math.radians
tmp = os.path.join(os.path.dirname(os.path.abspath(out_gif)), "_frames")
os.makedirs(tmp, exist_ok=True)


def ease(t):
    return 1 - (1 - t) ** 3


def pose(i):
    flap = yaw = pitch = 0.0
    sxy = sz = 1.0
    if SQUASH_AT <= i < POP_AT:
        k = (i - SQUASH_AT + 1) / (POP_AT - SQUASH_AT)
        sxy, sz = 1 + 0.05 * k, 1 - 0.09 * k
    if i >= POP_AT:
        k = i - POP_AT
        t = k / FPS
        flap = 100.0 * (1 - math.exp(-9 * t) * math.cos(15 * t))
        decay = math.exp(-0.32 * k)
        yaw = 3.5 * math.sin(k * 1.7) * decay
        pitch = 1.4 * math.sin(k * 2.3 + 1.0) * decay
        stretch = 0.07 * math.exp(-0.45 * k) * math.cos(k * 1.1)
        sxy, sz = 1 - stretch * 0.5, 1 + stretch
    return flap, yaw, pitch, sxy, sz


def render(i):
    f, yaw, pitch, sxy, sz = pose(i)
    ob["beetle"].scale = (sxy, sxy, sz)
    ob["flap_left_pivot"].rotation_euler = (0, -D(f), 0)
    ob["flap_right_pivot"].rotation_euler = (0, D(f), 0)
    ob["beetle"].rotation_euler = (D(pitch), 0, D(yaw))
    for n in ("flap_left_lines", "flap_right_lines"):
        ob[n].hide_render = f > 4
    path = os.path.join(tmp, f"{i:03d}.png")
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    shot = Image.open(path).convert("RGB").crop(CROP).resize((MODEL, MODEL), Image.LANCZOS)
    canvas = Image.new("RGB", (res, HEIGHT), (0, 0, 0))
    canvas.paste(shot, ((res - MODEL) // 2, 0))
    return canvas


frames = [render(0)] + [render(i) for i in range(SQUASH_AT, LIVE)]
base = frames[-1]
mask = Image.open(WORDMARK).convert("RGBA").split()[3]
word = Image.new("RGBA", mask.size, GREEN + (255,))
word.putalpha(mask)
solid = np.array(mask) > 127
edge = solid & ~ndimage.binary_erosion(solid)
stroke = 2.0 * solid.sum() / edge.sum()
target = BEETLE_STROKE * MODEL / (CROP[2] - CROP[0])
tw = min(int(res * 0.96), int(mask.width * target / stroke))
word = word.resize((tw, int(tw * word.height / word.width)), Image.LANCZOS)
print("wordmark stroke", round(stroke, 1), "target px", round(target, 1), "width", tw)
slot_y = MODEL + (HEIGHT - MODEL) // 2


def title(k):
    t = k / FPS
    s = 1 - math.exp(-9 * t) * math.cos(15 * t)
    st = 0.12 * math.exp(-0.45 * k) * math.cos(k * 1.1)
    ang = 5.0 * math.sin(k * 1.7) * math.exp(-0.3 * k)
    w = max(1, int(word.width * s * (1 - st * 0.5)))
    h = max(1, int(word.height * s * (1 + st)))
    img = word.resize((w, h), Image.LANCZOS).rotate(ang, resample=Image.BICUBIC, expand=True)
    bg = base.copy()
    bg.paste(img, ((res - img.width) // 2, slot_y - img.height // 2), img)
    return bg


frames += [title(k) for k in range(TITLE)]
frames += [title(TITLE)]
durations = [IDLE_MS] + [FRAME_MS] * (len(frames) - 2) + [FRAME_MS * END]
sheet = Image.new("RGB", (res * 2, HEIGHT))
sheet.paste(base, (0, 0))
sheet.paste(frames[-1], (res, 0))
pal = sheet.quantize(colors=48, method=Image.Quantize.MEDIANCUT)
out = [fr.quantize(palette=pal, dither=Image.Dither.NONE) for fr in frames]
out[0].save(out_gif, save_all=True, append_images=out[1:], duration=durations, loop=0, disposal=1)
for name in os.listdir(tmp):
    os.remove(os.path.join(tmp, name))
os.rmdir(tmp)
print("wrote", out_gif, len(frames), "frames")
