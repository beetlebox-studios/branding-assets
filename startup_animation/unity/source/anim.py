import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

logo_path, font_path, out_gif = sys.argv[1], sys.argv[2], sys.argv[3]
res = int(sys.argv[4]) if len(sys.argv) > 4 else 480
ROUGH = os.environ.get("ROUGHEN", "1") == "1"

FRAME_MS = 80
FRAMES = 30
STATES = 3
CUBE_COLS = 290
WORD_COLS = 350
CUBE_W = int(res * 0.5)
CUBE_CY = int(res * 0.41)
TEXT_H = int(res * 0.072)
BASE_Y = int(res * 0.86)
WORD_GAP = int(res * 0.022)

src = Image.open(logo_path).convert("RGBA")
cube = src.crop((0, 0, CUBE_COLS, src.height))
cube = cube.crop(cube.getbbox())
cube = cube.resize((CUBE_W, round(CUBE_W * cube.height / cube.width)), Image.LANCZOS)
word = src.crop((WORD_COLS, 0, src.width, src.height))
word = word.crop(word.getbbox())
word_h = round(TEXT_H * 1.05)
u_cols = np.array(word)[:, : int(word.width * 0.25), 3] > 128
u_bottom = int(np.nonzero(u_cols.any(axis=1))[0].max()) + 1
scale = word_h / word.height
word = word.resize((round(word.width * scale), word_h), Image.LANCZOS)
word_drop = round(u_bottom * scale)

font = ImageFont.truetype(font_path, TEXT_H)
probe = ImageDraw.Draw(Image.new("L", (1, 1)))
made_w = probe.textlength("made with", font=font)
total_w = made_w + WORD_GAP + word.width
x0 = (res - total_w) / 2

canvas0 = Image.new("RGBA", (res, res), (0, 0, 0, 255))
canvas0.alpha_composite(cube, ((res - cube.width) // 2, CUBE_CY - cube.height // 2))
ImageDraw.Draw(canvas0).text(
    (x0, BASE_Y), "made with", font=font, fill=(255, 255, 255, 255), anchor="ls"
)
canvas0.alpha_composite(word, (round(x0 + made_w + WORD_GAP), BASE_Y - word_drop))
BASE = np.array(canvas0.convert("RGB"), dtype=float)


def noise_field(rng):
    out = []
    for _ in range(2):
        coarse = ndimage.gaussian_filter(rng.standard_normal((res, res)), 5, mode="wrap")
        fine = ndimage.gaussian_filter(rng.standard_normal((res, res)), 1.6, mode="wrap")
        out.append(coarse / coarse.std() * 0.5 + fine / fine.std() * 0.18)
    return out


rng = np.random.default_rng(11)
WARPS = [noise_field(rng) for _ in range(STATES)]
YS, XS = np.mgrid[0:res, 0:res]


def render(state):
    if not ROUGH:
        return Image.fromarray(BASE.astype(np.uint8))
    dy, dx = WARPS[state]
    chans = [
        ndimage.map_coordinates(BASE[..., c], [YS + dy, XS + dx], order=1, mode="nearest")
        for c in range(3)
    ]
    return Image.fromarray(np.clip(np.stack(chans, axis=-1), 0, 255).astype(np.uint8))


shots = [render(s) for s in range(STATES)]
frames = [shots[(f // 1) % STATES] for f in range(FRAMES)]
durations = [FRAME_MS] * FRAMES
durations[-1] = 1200
frames[0].save(
    out_gif, save_all=True, append_images=frames[1:], duration=durations, loop=0, disposal=2
)
print("wrote", out_gif, len(frames), "frames", sum(durations) / 1000, "s")
