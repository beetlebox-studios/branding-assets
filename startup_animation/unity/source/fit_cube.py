import json
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy.optimize import minimize
from shapely.geometry import MultiPolygon

from cube_geom import C0, N, geometry

logo_path, out_json = sys.argv[1], sys.argv[2]
TARGET_H = 356.0

src = Image.open(logo_path).convert("RGBA")
mark = src.crop((0, 0, 290, src.height))
mark = mark.crop(mark.getbbox())
sc = TARGET_H / mark.height
mark = mark.resize((round(mark.width * sc), round(TARGET_H)), Image.LANCZOS)
tgt_img = Image.new("L", (N, N), 0)
tgt_img.paste(mark.split()[3], (round(C0[0] - mark.width / 2), round(C0[1] - mark.height / 2)))
TGT = np.array(tgt_img) > 128


def raster(poly_list, fill):
    im = Image.new("L", (N, N), 0)
    d = ImageDraw.Draw(im)
    for g in poly_list:
        parts = g.geoms if isinstance(g, MultiPolygon) else [g]
        for q in parts:
            d.polygon(list(q.exterior.coords), fill=fill)
    return np.array(im) > 0


def render(p):
    hexa, cut, slits = geometry(p)
    white = raster([hexa], 1)
    black = raster(cut + slits, 1)
    return white & ~black


def loss(p):
    m = render(p)
    inter = (m & TGT).sum()
    union = (m | TGT).sum()
    return 1 - inter / max(union, 1)


best = None
for yaw0 in (0.775, 0.7, -0.71):
    x0 = np.array([yaw0, 0.615, 0.0, 109.0, 0.0, 0.0, 26.0, 36.0, 22.0])
    r = minimize(
        loss,
        x0,
        method="Nelder-Mead",
        options={"maxiter": 1500, "xatol": 1e-3, "fatol": 1e-5, "initial_simplex": None},
    )
    print(yaw0, round(r.fun, 4), np.round(r.x, 3))
    if best is None or r.fun < best.fun:
        best = r
print("best IoU", round(1 - best.fun, 4))
json.dump(
    {"params": best.x.tolist(), "iou": 1 - best.fun, "center": C0.tolist()}, open(out_json, "w")
)
m = render(best.x)
rgb = np.zeros((N, N, 3), np.uint8)
rgb[TGT & m] = (255, 255, 255)
rgb[TGT & ~m] = (255, 0, 0)
rgb[~TGT & m] = (0, 120, 255)
Image.fromarray(rgb).save("/tmp/unity_fit.png")
