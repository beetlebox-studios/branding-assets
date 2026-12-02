import importlib
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

blend, out_gif, res_arg, samples_arg, wordmark, logo_path, font_path, startup_anim = sys.argv[1:9]
ROUGH = os.environ.get("ROUGHEN", "1") == "1"
src_dir = os.path.dirname(os.path.abspath(startup_anim))
sys.path.insert(0, src_dir)
sys.argv = [
    "anim.py",
    blend,
    os.path.join(os.path.dirname(out_gif) or ".", "_phase_a.gif"),
    res_arg,
    samples_arg,
    wordmark,
]

RENDER_GREEN = (160, 232, 67)

HOOK = """
def _heal(full, base):
    a = np.array(full)
    d = np.abs(a.astype(int) - np.array(base).astype(int)).max(axis=2) > 40
    if not d.any():
        return full
    region = ndimage.binary_dilation(d, iterations=6)
    solid = a[..., 1] > 110
    closed = ndimage.binary_closing(solid, structure=np.ones((3, 3)), iterations=2)
    fill = closed & ~solid & region
    a[fill] = RENDER_GREEN
    return Image.fromarray(a)
"""

code = open(startup_anim).read()
needle = "frames.append(compose(raw, (counter // 2) % STATES, tau, shift, trail))"
assert needle in code
code = code.replace("GREEN = (0xA2, 0xEB, 0x44)", "GREEN = RENDER_GREEN")
code = code.replace(
    needle,
    "_st = (counter // 2) % STATES\n"
    "    _full = compose(raw, _st, tau, shift, trail)\n"
    "    frames.append(_heal(_full, compose(raw, _st, -99.0, shift, trail)) if tau > -50 else _full)",
)
code = code.replace("\nframes, durations = [], []", HOOK + "\nframes, durations = [], []", 1)
g = {
    "__name__": "startup_anim",
    "__file__": os.path.abspath(startup_anim),
    "RENDER_GREEN": RENDER_GREEN,
}
exec(compile(code, startup_anim, "exec"), g)

mathutils = importlib.import_module("mathutils")
Matrix, Quaternion, Vector = mathutils.Matrix, mathutils.Quaternion, mathutils.Vector

bpy = g["bpy"]
ob = g["ob"]
scene = g["scene"]
lib = g["lib"]
res = g["res"]
HEIGHT = g["HEIGHT"]
MODEL = g["MODEL"]
GREEN = RENDER_GREEN
STATES = g["STATES"]
letters = g["letters"]
WX, WY, TW, TH = g["WX"], g["WY"], g["TW"], g["TH"]
WARPS = g["WARPS"]
CROP = g["CROP"]
base_loc = g["base_loc"]
t_end = g["t_end"]
render_frame = g["render_frame"]
tmp = g["tmp"]
frames = list(g["frames"])
durations = list(g["durations"])
counter = g["counter"]
FRAME_MS = g["FRAME_MS"]
beetle = g["beetle"]
open_pose = g["open_pose"]
OPEN = g["OPEN"]
WALK = g["WALK"]

WHITE = (255, 255, 255)
FAR_LEGS = ("leg_left_middle", "leg_left_back")
M_OVERRIDE = lib.flat_material("morph_white", WHITE)
cube_objs = [o for o in ob if o.name.startswith("unity_cube")]
cube_root = ob["unity_cube"]
cube_center = np.array(cube_root["center"])
R0 = np.array(cube_root["r0"]).reshape(3, 3)
RFIT = np.array(cube_root["rfit"]).reshape(3, 3)
CAM_R = np.array(scene.camera.matrix_world.to_3x3())
E0 = Matrix((R0 @ RFIT.T).tolist()).to_quaternion()


def ease_in_quad(u):
    return u * u


def ease_out_quad(u):
    return 1 - (1 - u) ** 2


def ease_in_out_cubic(u):
    return 4 * u**3 if u < 0.5 else 1 - (-2 * u + 2) ** 3 / 2


def ease_out_back(u, c=1.4):
    return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2


def lerp(a, b, u):
    return a + (b - a) * u


PERM_HIDDEN = []


def set_beetle_visible(on):
    for o in ob:
        if o.type == "MESH" and not o.name.startswith("unity_cube") and o not in PERM_HIDDEN:
            o.hide_render = not on


def render_crop(tag):
    path = os.path.join(tmp, f"{tag}.png")
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    return Image.open(path).convert("RGB").crop(CROP)


def silhouette(fn, samples=None):
    vl = scene.view_layers[0]
    vl.material_override = M_OVERRIDE
    old = scene.cycles.samples
    if samples:
        scene.cycles.samples = samples
    img = fn()
    scene.cycles.samples = old
    vl.material_override = None
    return np.array(img.convert("L")) > 90


def beetle_shot(idx, sxy, sz, want_raw=True, flap=0.0):
    for o in cube_objs:
        o.hide_render = True

    def draw():
        return render_frame(idx + 500, t_end + 200, base_loc, 0.0, 0.0, sxy, sz, flap)

    raw = render_frame(idx, t_end + 200, base_loc, 0.0, 0.0, sxy, sz, flap) if want_raw else None
    return raw, silhouette(draw)


def place_cube(k, u_rot, pre=None):
    q = E0.slerp(Quaternion((1, 0, 0, 0)), float(np.clip(u_rot, 0, 1)))
    ew = CAM_R @ np.array(q.to_matrix()) @ CAM_R.T
    c = Vector(cube_center.tolist())
    m = (
        Matrix.Translation(c)
        @ Matrix(ew.tolist()).to_4x4()
        @ Matrix.Scale(k, 4)
        @ Matrix.Translation(-c)
    )
    cube_root.matrix_world = pre @ m if pre is not None else m


def cube_shot(idx, k, u_rot, want_raw=True, pre=None, samples=None):
    set_beetle_visible(False)
    for o in cube_objs:
        o.hide_render = False
    place_cube(k, u_rot, pre)

    def draw():
        return render_crop(f"c{idx:03d}")

    raw = draw() if want_raw else None
    mask = silhouette(draw, samples)
    for o in cube_objs:
        o.hide_render = True
    set_beetle_visible(True)
    if raw is not None:
        raw.eyes = np.zeros(mask.shape, bool)
    return raw, mask


def box_flight_mask(pre, idx, samples=6):
    for o in cube_objs:
        o.hide_render = True
    set_beetle_visible(True)
    beetle.matrix_world = pre @ Matrix.Translation(base_loc)
    return silhouette(lambda: render_crop(f"b{idx:03d}"), samples)


def sdf(mask):
    inside = ndimage.distance_transform_edt(mask)
    outside = ndimage.distance_transform_edt(~mask)
    return outside - inside


BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) + 0.5) / 16
PAL3 = np.array([[0, 0, 0], list(RENDER_GREEN), [255, 255, 255]], dtype=int)


def bayer_field(shape):
    ty = np.roll(BAYER, counter % 4, axis=0)
    return np.tile(ty, (shape[0] // 4 + 1, shape[1] // 4 + 1))[: shape[0], : shape[1]]


def flash_raw(raw, mask, f):
    a = np.array(raw)
    m = ndimage.gaussian_filter(mask.astype(float), 0.7) * f
    a[m > bayer_field(m.shape)] = 255
    img = Image.fromarray(a)
    img.eyes = raw.eyes
    return img


def white_raw(alpha, eyes):
    a = np.where(alpha > bayer_field(alpha.shape), 255, 0).astype(np.uint8)
    img = Image.fromarray(np.stack([a, a, a], axis=2))
    img.eyes = eyes
    return img


def strict(img):
    a = np.array(img).astype(int)
    d = np.stack([((a - p) ** 2).sum(axis=2) for p in PAL3], axis=2)
    out = PAL3[d.argmin(axis=2)]
    neutral = (a.max(axis=2) - a.min(axis=2)) < 45
    bw = np.where((a.mean(axis=2) > 127)[..., None], PAL3[2], PAL3[0])
    out = np.where(neutral[..., None], bw, out)
    return Image.fromarray(out.astype(np.uint8))


def strict_bw(img):
    a = np.array(img.convert("L"))
    v = np.where(a > 127, 255, 0).astype(np.uint8)
    return Image.fromarray(np.stack([v, v, v], axis=2))


M_BLACK_FLAT = lib.flat_material("morph_black", (0, 0, 0))
LINE_NAMES = ("rail_", "flap_left_lines", "flap_right_lines")
SAVED_MATS = {}


def outline_mode(on):
    for o in ob:
        if o.type != "MESH" or o.name.startswith(("unity_cube", "leg_")):
            continue
        if on:
            SAVED_MATS[o.name] = list(o.data.materials)
            m = M_OVERRIDE if o.name.startswith(LINE_NAMES) else M_BLACK_FLAT
            for k in range(len(o.data.materials)):
                o.data.materials[k] = m
        elif o.name in SAVED_MATS:
            for k, m in enumerate(SAVED_MATS[o.name]):
                o.data.materials[k] = m


HALF = tuple(x // 2 for x in CROP)


def half_render(tag):
    scene.render.resolution_percentage = 50
    old = scene.cycles.samples
    scene.cycles.samples = 4
    path = os.path.join(tmp, f"{tag}.png")
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    scene.cycles.samples = old
    scene.render.resolution_percentage = 100
    return np.array(Image.open(path).convert("L").crop(HALF), dtype=float) / 255.0


def box_flight_lines(pre, tag):
    for o in cube_objs:
        o.hide_render = True
    set_beetle_visible(True)
    beetle.matrix_world = pre @ Matrix.Translation(base_loc)
    outline_mode(True)
    out = half_render(tag)
    outline_mode(False)
    return out


def cube_flight_lines(k, u_rot, pre, tag):
    set_beetle_visible(False)
    for o in cube_objs:
        o.hide_render = False
    place_cube(k, u_rot, pre)
    out = half_render(tag)
    for o in cube_objs:
        o.hide_render = True
    set_beetle_visible(True)
    return out


def upsample(a):
    im = Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8)).resize(
        (CROP[2] - CROP[0], CROP[3] - CROP[1]), Image.BICUBIC
    )
    return np.array(im, dtype=float) / 255.0


def morph_mask_pair(m0, m1, t):
    d = lerp(sdf(m0), sdf(m1), t)
    return np.clip(0.5 - d, 0, 1)


def warp_alpha(alpha, state):
    if not ROUGH:
        return alpha
    s = MODEL / (CROP[2] - CROP[0])
    dy, dx = (f[:HEIGHT, :res] * s for f in WARPS[state])
    ys, xs = np.mgrid[0:HEIGHT, 0:res]
    return ndimage.map_coordinates(alpha, [ys + dy, xs + dx], order=1, mode="constant")


def word_mask(state):
    a = np.zeros((HEIGHT, res), float)
    full = np.zeros((TH, TW), float)
    for li, L in enumerate(letters):
        full = np.maximum(full, np.array(L["masks"][li % STATES], dtype=float))
    a[WY : WY + TH, WX : WX + TW] = full
    return a


logo = Image.open(logo_path).convert("RGBA")
word_src = logo.crop((350, 0, logo.width, logo.height))
word_src = word_src.crop(word_src.getbbox())
u_cols = np.array(word_src)[:, : int(word_src.width * 0.25), 3] > 128
u_bottom = int(np.nonzero(u_cols.any(axis=1))[0].max()) + 1
TEXT_H = int(res * 0.072)
font = ImageFont.truetype(font_path, TEXT_H)
word_h = round(TEXT_H * 1.05)
scale_w = word_h / word_src.height
word_img = word_src.resize((round(word_src.width * scale_w), word_h), Image.LANCZOS)
word_drop = round(u_bottom * scale_w)
probe = ImageDraw.Draw(Image.new("L", (1, 1)))
made_w = probe.textlength("made with", font=font)
GAP = int(res * 0.022)
TOTAL_W = made_w + GAP + word_img.width
BASE_Y = WY + TH // 2 + TEXT_H // 2


def unity_text_mask():
    layer = Image.new("L", (res, HEIGHT), 0)
    x0 = (res - TOTAL_W) / 2
    ImageDraw.Draw(layer).text((x0, BASE_Y), "made with", font=font, fill=255, anchor="ls")
    layer.paste(word_img.split()[3], (round(x0 + made_w + GAP), BASE_Y - word_drop))
    return np.array(layer, dtype=float)


UNITY_TEXT = unity_text_mask()
SS = 2


def text_alpha(state, t):
    a = word_mask(state)
    b = warp_alpha(UNITY_TEXT, state)
    if t <= 0:
        return a
    if t >= 1:
        return b
    big = (HEIGHT * SS, res * SS)
    ma = np.array(Image.fromarray(a.astype(np.uint8)).resize(big[::-1], Image.BICUBIC)) > 127
    mb = (
        np.array(
            Image.fromarray(np.clip(b, 0, 255).astype(np.uint8)).resize(big[::-1], Image.BICUBIC)
        )
        > 127
    )
    d = lerp(sdf(ma), sdf(mb), t)
    soft = np.clip(0.5 - d / 1.0, 0, 1)
    out = soft.reshape(HEIGHT, SS, res, SS).mean(axis=(1, 3))
    return out * 255.0


def compose_morph(raw, state, alpha, rgb):
    shot = g["stable_warp"](raw, state, (0, 0)) if ROUGH else raw
    shot = shot.resize((MODEL, MODEL), Image.LANCZOS)
    canvas = Image.new("RGBA", (res, HEIGHT), (0, 0, 0, 255))
    canvas.paste(shot, ((res - MODEL) // 2, 0))
    a = np.clip(alpha, 0, 255).astype(np.uint8)
    layer = Image.new("RGBA", (res, HEIGHT), tuple(int(c) for c in rgb) + (255,))
    layer.putalpha(Image.fromarray(a))
    canvas.alpha_composite(layer)
    return canvas.convert("RGB")


def ease_in_back(u, c=1.6):
    return u * u * ((c + 1) * u - c)


def clip01(x):
    return float(np.clip(x, 0.0, 1.0))


def smooth(x):
    x = clip01(x)
    return x * x * (3 - 2 * x)


def sq(name):
    return np.array([(v.co.x, v.co.y, v.co.z) for v in ob[name].data.vertices])


def pivot_near(name, target):
    pts = sq(name)
    lo, hi = pts.min(axis=0), pts.max(axis=0)
    return Vector(np.clip(target, lo, hi).tolist())


body_pts = sq("body")
body_center = (body_pts.min(axis=0) + body_pts.max(axis=0)) / 2
MANDS = ("mandible", "mandible_shadow")
MAND_PIVOT = {n: pivot_near(n, body_center) for n in MANDS}
EYES = ("eye_left", "eye_right")
EYE_CENTER = {n: Vector(sq(n).mean(axis=0).tolist()) for n in EYES}
ALL_LEGS = tuple(g["LEGS"])


def scale_about(o, p, s):
    o.matrix_basis = Matrix.Translation(p) @ Matrix.Scale(max(s, 1e-3), 4) @ Matrix.Translation(-p)


def set_retract(lu, mu, eu):
    s = max(0.0, 1 - ease_in_back(clip01(lu)))
    for n in ALL_LEGS:
        ob[n].scale = (max(s, 1e-3),) * 3
        if s < 0.03:
            ob[n].hide_render = True
    m = max(0.0, 1 - ease_in_back(clip01(mu)))
    for n in MANDS:
        scale_about(ob[n], MAND_PIVOT[n], m)
        ob[n].hide_render = m < 0.03
    e = max(0.0, 1 - ease_in_back(clip01(eu), 1.2))
    for n in EYES:
        scale_about(ob[n], EYE_CENTER[n], max(e, 0.3))
        ob[n].hide_render = e < 0.3


def finalize_hidden():
    PERM_HIDDEN.extend([ob[n] for n in ALL_LEGS + MANDS + EYES])
    for o in PERM_HIDDEN:
        o.hide_render = True


def eyes_gone(img):
    img.eyes = np.zeros(np.array(img.convert("L")).shape, bool)
    return img


def add(raw, tt, f_text, ms, hard=None):
    global counter
    st = (counter // 2) % STATES
    rgb = tuple(lerp(GREEN[j], 255, f_text) for j in range(3))
    fr = compose_morph(raw, st, text_alpha(st, tt), rgb)
    frames.append(strict_bw(fr) if hard else fr)
    durations.append(ms)
    counter += 1


durations[-1] = 360
idx = 900
f0 = open_pose(OPEN - 1)
NC = 9
for n in range(NC):
    fu = clip01(n / 5)
    e = ease_in_out_cubic(fu)
    flap = f0[0] * (1 - e)
    yaw, pitch = f0[1] * (1 - e), f0[2] * (1 - e)
    sxy, sz = lerp(f0[3], 1.0, e), lerp(f0[4], 1.0, e)
    set_retract((n - 1) / 6, (n - 2) / 6, (n - 3) / 3)
    raw = render_frame(idx, t_end + 200, base_loc, pitch, yaw, sxy, sz, flap)
    idx += 1
    if n >= 6:
        eyes_gone(raw)
    add(raw, 0.0, 0.0, FRAME_MS)
set_retract(1.0, 1.0, 1.0)
finalize_hidden()

c_world = Vector(cube_center.tolist())
box_pivot = Vector(base_loc) + Vector(body_center.tolist())
print("pivots", c_world, box_pivot)
_, rest_mask = beetle_shot(idx, 1.0, 1.0, want_raw=False)
idx += 1
_, rest_cube = cube_shot(idx, 1.0, 1.0, want_raw=False)
idx += 1


def width(m):
    xs = np.nonzero(m.any(axis=0))[0]
    return xs.max() - xs.min() + 1


KB = width(rest_mask) / width(rest_cube)
print("cube scale", KB)

N_ANT = 3
for i in range(N_ANT):
    u = (i + 1) / N_ANT
    sxy, sz = lerp(1.0, 1.1, ease_out_quad(u)), lerp(1.0, 0.8, ease_out_quad(u))
    if i == 0:
        raw, mask = beetle_shot(idx, sxy, sz)
        eyes_gone(raw)
        raw = flash_raw(raw, mask, 1.0)
    else:
        outline_mode(True)
        raw, _ = beetle_shot(idx, sxy, sz, flap=0.0)
        outline_mode(False)
        eyes_gone(raw)
    idx += 1
    add(raw, 0.0, 1.0, FRAME_MS, True)

H, N_FLY, M_SUB, SHUTTER = 0.5, 12, 9, 0.7
AXIS_CAM = np.array([1.0, 0.25, 0.12])
AXIS_W = CAM_R @ (AXIS_CAM / np.linalg.norm(AXIS_CAM))
UP = Vector((0, 0, 1))


def pre_matrix(u, pivot):
    z = H * 4 * u * (1 - u)
    th = 2 * math.pi * (0.7 * ease_in_out_cubic(u) + 0.3 * u)
    rt = Matrix.Rotation(th, 4, Vector(AXIS_W.tolist()))
    return Matrix.Translation(UP * z) @ Matrix.Translation(pivot) @ rt @ Matrix.Translation(-pivot)


for i in range(N_FLY):
    u = (i + 1) / N_FLY
    acc = None
    for s in range(M_SUB):
        us = clip01(u + (s / (M_SUB - 1) - 0.5) * SHUTTER / N_FLY)
        lb = box_flight_lines(pre_matrix(us, box_pivot), f"fb{idx}_{s}")
        lc = cube_flight_lines(
            KB, smooth((us - 0.3) / 0.7), pre_matrix(us, c_world), f"fc{idx}_{s}"
        )
        t = smooth((us - 0.3) / 0.35)
        mix = lerp(lb, lc, t)
        w = 0.55 + 0.45 * s / (M_SUB - 1)
        acc = mix * w if acc is None else np.maximum(acc, mix * w)
    idx += 1
    alpha = upsample(acc)
    tt = smooth((u - 0.1) / 0.8)
    add(white_raw(alpha, np.zeros(alpha.shape, bool)), tt, 1.0, FRAME_MS, True)

N_LAND = 8
for i in range(N_LAND):
    u = i / (N_LAND - 1)
    k = KB * (1 - 0.14 * (1 - ease_out_quad(u)) * abs(math.cos(2 * math.pi * 1.25 * u)))
    raw, mask = cube_shot(idx, k, 1.0)
    idx += 1
    f = 1 - ease_out_quad(clip01(u * 1.4))
    add(flash_raw(raw, mask, f), 1.0, 1.0, FRAME_MS, True)
final_raw, _ = cube_shot(idx, KB, 1.0)
for _ in range(16):
    add(final_raw, 1.0, 1.0, 80, True)
durations[-1] = 900

n_a = len(g["frames"]) + 9
pick = np.linspace(0, n_a - 1, 14).astype(int)
sheet = Image.new("RGB", (res * 14, HEIGHT))
for k, i in enumerate(pick):
    sheet.paste(frames[i], (k * res, 0))
pal_img = sheet.quantize(colors=250, method=Image.Quantize.MEDIANCUT)
base = pal_img.getpalette()[: 250 * 3]
full = [int(x) for p in PAL3 for x in p] + base
pal = Image.new("P", (1, 1))
pal.putpalette(full)
outq = [fr.quantize(palette=pal, dither=Image.Dither.NONE) for fr in frames]
outq[0].save(out_gif, save_all=True, append_images=outq[1:], duration=durations, loop=0, disposal=1)
os.remove(os.path.join(os.path.dirname(out_gif) or ".", "_phase_a.gif"))
print("wrote", out_gif, len(frames), "frames", sum(durations) / 1000, "s")
