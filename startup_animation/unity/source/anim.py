import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

logo_path, font_path, out_gif = sys.argv[1], sys.argv[2], sys.argv[3]
res = int(sys.argv[4]) if len(sys.argv) > 4 else 480
ROUGH = os.environ.get("ROUGHEN", "1") == "1"

GREEN = (0xA2, 0xEB, 0x44)
FRAME_MS = 40
BEAT = 37
DELAY_FRAMES = 7
LETTER_STEP = 2.2
FINAL_MS = 1200
STATES = 3
TEXT = "made with"
LOGO_W = int(res * 0.64)
TEXT_H = int(res * 0.085)
GAP = int(res * 0.10)

logo = Image.open(logo_path).convert("RGBA")
logo = logo.resize((LOGO_W, round(LOGO_W * logo.height / logo.width)), Image.LANCZOS)
font = ImageFont.truetype(font_path, TEXT_H)
block_h = TEXT_H + GAP + logo.height
top = (res - block_h) // 2
logo_xy = ((res - LOGO_W) // 2, top + TEXT_H + GAP)

probe = ImageDraw.Draw(Image.new("L", (1, 1)))
glyphs = []
x = 0.0
for ch in TEXT:
    w = probe.textlength(ch, font=font)
    if ch != " ":
        glyphs.append((ch, x))
    x += w
text_w = x
tx0 = (res - text_w) / 2


def glyph_mask(ch, gx):
    m = Image.new("L", (res, res), 0)
    ImageDraw.Draw(m).text((tx0 + gx, top), ch, font=font, fill=255)
    return np.array(m, dtype=float) / 255


GLYPHS = [glyph_mask(ch, gx) for ch, gx in glyphs]


def noise_field(rng):
    out = []
    for _ in range(2):
        coarse = ndimage.gaussian_filter(rng.standard_normal((res, res)), 5, mode="wrap")
        fine = ndimage.gaussian_filter(rng.standard_normal((res, res)), 1.6, mode="wrap")
        out.append(coarse / coarse.std() * 0.55 + fine / fine.std() * 0.2)
    return out


rng = np.random.default_rng(11)
WARPS = [noise_field(rng) for _ in range(STATES)]
YS, XS = np.mgrid[0:res, 0:res]


def smooth(u):
    return u * u * (3 - 2 * u)


def text_alpha(frame, state):
    acc = np.zeros((res, res))
    start = DELAY_FRAMES + BEAT * 0.0
    for i, g in enumerate(GLYPHS):
        p = np.clip((frame - start - i * LETTER_STEP) / 3.0, 0, 1)
        if p <= 0:
            continue
        acc = np.maximum(acc, g * smooth(p))
    if ROUGH:
        dy, dx = WARPS[state]
        acc = ndimage.map_coordinates(acc, [YS + dy, XS + dx], order=1, mode="constant")
    return np.clip(acc, 0, 1)


def render(frame, show_logo):
    canvas = Image.new("RGBA", (res, res), (0, 0, 0, 255))
    a = (text_alpha(frame, (frame // 2) % STATES) * 255).astype(np.uint8)
    layer = Image.new("RGBA", (res, res), GREEN + (255,))
    layer.putalpha(Image.fromarray(a))
    canvas.alpha_composite(layer)
    if show_logo:
        canvas.alpha_composite(logo, logo_xy)
    return canvas.convert("RGB")


text_done = DELAY_FRAMES + (len(GLYPHS) - 1) * LETTER_STEP + 3
logo_at = max(BEAT, math.ceil(text_done) + 3)
total = logo_at + 12
frames = [render(f, f >= logo_at) for f in range(total)]
durations = [FRAME_MS] * len(frames)
durations[-1] = FINAL_MS

keep, kd = [frames[0]], [durations[0]]
for f, d in zip(frames[1:], durations[1:], strict=True):
    if np.array_equal(np.array(f), np.array(keep[-1])):
        kd[-1] += d
    else:
        keep.append(f)
        kd.append(d)
keep[0].save(
    out_gif, save_all=True, append_images=keep[1:], duration=kd, loop=0, optimize=False, disposal=2
)
print("wrote", out_gif, len(keep), "frames", sum(kd) / 1000, "s")
