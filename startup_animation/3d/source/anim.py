import math
import os
import sys

import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Euler, Matrix, Vector
from PIL import Image, ImageChops, ImageDraw
from scipy import ndimage
from scipy.spatial import ConvexHull
from skimage import measure

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib

HERE = os.path.dirname(os.path.abspath(__file__))
ARGS = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else sys.argv[1:]
blend, out_gif = ARGS[0], ARGS[1]
res = int(ARGS[2]) if len(ARGS) > 2 else 480
samples = int(ARGS[3]) if len(ARGS) > 3 else 24
WORDMARK = (
    ARGS[4] if len(ARGS) > 4 else os.path.join(HERE, "..", "..", "..", "logo", "bbtextpng.png")
)
ROUGH = os.environ.get("ROUGHEN", "1") == "1"
GROUND = os.environ.get("GROUND", "0") == "1"
TAIL = os.environ.get("TAIL", "0") == "1"

FPS = 25
FRAME_MS = int(1000 / FPS)
CROP = (130, 90, 830, 790)
HEIGHT = res
MODEL = int(res * 0.78)
GREEN = (0xA2, 0xEB, 0x44)
BEETLE_STROKE = 20.0
STATES = 3
WALK, GAIT, DECEL = 52, 6.0, 6.0
SPHERE_R, START_DEG = 8.0, 75.0
TRAIL, TAIL_TAPER, TAIL_MIN_AREA, DOT_AREA = 2.0, 22.0, 150, 150
LIFT, BOB, FOOT_R = 0.16, 0.03, 0.10
SQUASH_AT, POP_AT, OPEN = 0, 3, 37
DELAY_MS = 300
IDLE_MS = DELAY_MS - FRAME_MS * (POP_AT - SQUASH_AT)
LETTER_FRAMES, LETTER_STEP, HOLD, FINAL_MS = 3, 2, 3, 1200
GROUND_FILL, GRID_COL, SHADOW_COL = (0x1E, 0x33, 0x12), (0x45, 0x78, 0x22), (0x04, 0x07, 0x02)
LEGS = (
    "leg_right_front",
    "leg_right_middle",
    "leg_right_back",
    "leg_left_front",
    "leg_left_middle",
    "leg_left_back",
)
GROUP = {n: 0 if n in ("leg_right_front", "leg_left_middle", "leg_right_back") else 1 for n in LEGS}
HIDDEN_LEGS = ("leg_left_middle", "leg_left_back")

bpy.ops.wm.open_mainfile(filepath=blend)
scene = bpy.context.scene
lib.setup_render(scene, 960, samples)
ob = bpy.data.objects
D = math.radians
cam = scene.camera
beetle = ob["beetle"]
base_loc = Vector(beetle.location)
tmp = os.path.join(os.path.dirname(os.path.abspath(out_gif)), "_frames")
os.makedirs(tmp, exist_ok=True)
bpy.context.view_layer.update()

hip = {n: Vector(ob[n].matrix_world.translation) for n in LEGS}
foot_local = {}
for n in LEGS:
    vs = [v.co for v in ob[n].data.vertices]
    zmin = min(v.z for v in vs)
    low = [v for v in vs if v.z < zmin + 0.02]
    cx, cy = sum(v.x for v in low) / len(low), sum(v.y for v in low) / len(low)
    foot_local[n] = Vector((cx, cy, zmin + FOOT_R))
f0 = {n: Vector(ob[n].matrix_world @ foot_local[n]) for n in LEGS}
ground_z = min(v.z for v in f0.values()) - FOOT_R

cam_inv = cam.matrix_world.to_3x3().inverted()
C = Vector((base_loc.x, base_loc.y, ground_z - SPHERE_R))
dist = SPHERE_R * D(START_DEG)
t_end = WALK - 1
t_cruise = t_end - DECEL
v0 = dist / (t_cruise + DECEL / 2)


def spin(p, arc):
    return C + Matrix.Rotation(-arc / SPHERE_R, 3, "X") @ (p - C)


def normal(arc):
    return Matrix.Rotation(-arc / SPHERE_R, 3, "X") @ Vector((0, 0, 1))


def remaining(t):
    if t <= t_cruise:
        return dist - v0 * t
    tau = t_end - t
    return max(0.0, v0 * tau * tau / (2 * DECEL))


def speed(t):
    if t <= t_cruise:
        return 1.0
    return max(0.0, (t_end - t) / DECEL)


def smooth(s):
    return s * s * (3 - 2 * s)


events = {}
for n in LEGS:
    off = GROUP[n] * GAIT / 2
    times = []
    m = 0
    while t_end - off - m * GAIT > -2 * GAIT:
        times.append(t_end - off - m * GAIT)
        m += 1
    events[n] = sorted(times)


def arc_at(tl):
    return 0.0 if tl > t_end - GAIT else remaining(tl + GAIT / 4)


def plant(n, tl):
    return spin(f0[n], arc_at(tl))


def foot_target(n, t):
    ev = events[n]
    if t >= ev[-1]:
        return Vector(f0[n])
    if t <= ev[0]:
        return plant(n, ev[0])
    i = max(k for k in range(len(ev) - 1) if ev[k] <= t)
    stance_end = ev[i] + GAIT / 2
    if t <= stance_end:
        return plant(n, ev[i])
    s = (t - stance_end) / (ev[i + 1] - stance_end)
    arc = arc_at(ev[i]) + (arc_at(ev[i + 1]) - arc_at(ev[i])) * smooth(s)
    return spin(f0[n], arc) + normal(arc) * (LIFT * math.sin(math.pi * s))


def beetle_matrix(loc, pitch, yaw, sxy, sz):
    return Matrix.LocRotScale(loc, Euler((D(pitch), 0, D(yaw)), "XYZ"), Vector((sxy, sxy, sz)))


def foot_at(n, mb, ang):
    t = Matrix.Translation(hip[n]) @ Euler((ang[0], ang[1], 0), "XYZ").to_matrix().to_4x4()
    return mb @ t @ foot_local[n]


def solve(n, mb, target, ang):
    ang = list(ang)
    for _ in range(12):
        p = foot_at(n, mb, ang)
        r = np.array([p.y - target.y, p.z - target.z])
        if np.abs(r).max() < 1e-4:
            break
        jac = np.zeros((2, 2))
        for k in range(2):
            a2 = list(ang)
            a2[k] += 1e-3
            q = foot_at(n, mb, a2)
            jac[:, k] = (np.array([q.y, q.z]) - np.array([p.y, p.z])) / 1e-3
        try:
            step = np.linalg.solve(jac, -r)
        except np.linalg.LinAlgError:
            break
        ang[0] = float(np.clip(ang[0] + step[0], -0.9, 0.9))
        ang[1] = float(np.clip(ang[1] + step[1], -0.9, 0.9))
    return ang


def ease(t):
    return 1 - (1 - t) ** 3


def open_pose(j):
    flap = yaw = pitch = 0.0
    sxy = sz = 1.0
    if SQUASH_AT <= j < POP_AT:
        k = (j - SQUASH_AT + 1) / (POP_AT - SQUASH_AT)
        sxy, sz = 1 + 0.05 * k, 1 - 0.09 * k
    if j >= POP_AT:
        k = (j - POP_AT) * 25 / FPS
        t = (j - POP_AT) / FPS
        flap = 100.0 * (1 - math.exp(-9 * t) * math.cos(15 * t))
        decay = math.exp(-0.32 * k)
        yaw = 3.5 * math.sin(k * 1.7) * decay
        pitch = 1.4 * math.sin(k * 2.3 + 1.0) * decay
        stretch = 0.07 * math.exp(-0.45 * k) * math.cos(k * 1.1)
        sxy, sz = 1 - stretch * 0.5, 1 + stretch
    return flap, yaw, pitch, sxy, sz


def make_ground():
    mat_fill = lib.flat_material("ground_fill", GROUND_FILL)
    mat_grid = lib.flat_material("ground_grid", GRID_COL)
    bpy.ops.mesh.primitive_uv_sphere_add(
        radius=SPHERE_R, location=C, segments=96, ring_count=48
    )
    fill = bpy.context.active_object
    fill.data.materials.append(mat_fill)
    bpy.ops.mesh.primitive_uv_sphere_add(
        radius=SPHERE_R + 0.002, location=C, segments=48, ring_count=24
    )
    grid = bpy.context.active_object
    grid.data.materials.append(mat_grid)
    wire = grid.modifiers.new("wire", "WIREFRAME")
    wire.thickness = 0.1


if GROUND:
    make_ground()

leg_mat = bpy.data.materials["leg_depth_fade"]
cull = [n for n in leg_mat.node_tree.nodes if n.bl_idname == "ShaderNodeMath"][0]
cull_base = cull.inputs[1].default_value
CULL_SIGN = -1.0

ang_state = {n: [0.0, 0.0] for n in LEGS}


def eye_mask():
    bpy.context.view_layer.update()
    m = Image.new("L", (960, 960), 0)
    dr = ImageDraw.Draw(m)
    for n in ("eye_left", "eye_right"):
        o = ob[n]
        pts = np.array(
            [
                (p.x * 960, (1 - p.y) * 960)
                for p in (
                    world_to_camera_view(scene, cam, o.matrix_world @ v.co) for v in o.data.vertices
                )
            ]
        )
        hull = pts[ConvexHull(pts).vertices]
        dr.polygon([tuple(p) for p in hull], fill=255)
    return np.array(m.crop(CROP)) > 0


def render_frame(idx, t, loc, pitch, yaw, sxy, sz, flap, solid=False):
    mb = beetle_matrix(loc, pitch, yaw, sxy, sz)
    beetle.location = loc
    beetle.rotation_euler = (D(pitch), 0, D(yaw))
    beetle.scale = (sxy, sxy, sz)
    for n in LEGS:
        ang_state[n] = [0.0, 0.0] if t >= t_end else solve(n, mb, foot_target(n, t), ang_state[n])
        ob[n].rotation_euler = (ang_state[n][0], ang_state[n][1], 0)
        if GROUND and n in HIDDEN_LEGS:
            ob[n].hide_render = True
    cull.inputs[1].default_value = cull_base + CULL_SIGN * (cam_inv @ (loc - base_loc)).z
    ob["flap_left_pivot"].rotation_euler = (0, -D(flap), 0)
    ob["flap_right_pivot"].rotation_euler = (0, D(flap), 0)
    for n in ("flap_left_lines", "flap_right_lines"):
        ob[n].hide_render = flap > 4
    for n in ("flap_left", "flap_right"):
        opened = flap > 4 and not solid
        ob[n].hide_render = opened
        ob[n + "_fill"].hide_render = not opened
        ob[n + "_rim"].hide_render = not opened
    path = os.path.join(tmp, f"{idx:03d}.png")
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    img = Image.open(path).convert("RGB").crop(CROP)
    img.eyes = eye_mask()
    return img


def walk_pose(t):
    arc = remaining(t)
    bob = BOB * speed(t) * math.cos(2 * math.pi * 2 * t / GAIT)
    loc = spin(base_loc, arc) + normal(arc) * bob
    return loc, -math.degrees(arc / SPHERE_R)


def screen_px(loc):
    off = cam_inv @ (loc - base_loc)
    return np.array([off.x * 100, -off.y * 100])


def walk_frame(i):
    t = float(i)
    loc, pitch = walk_pose(t)
    off = cam_inv @ (loc - base_loc)
    shift = (round(-off.y * 100), round(off.x * 100))
    trail = screen_px(walk_pose(t)[0]) - screen_px(walk_pose(t - 1)[0])
    return render_frame(i, t, loc, pitch, 0.0, 1.0, 1.0, 0.0), shift, trail


def open_frame(j):
    flap, yaw, pitch, sxy, sz = open_pose(j)
    return render_frame(WALK + j, t_end + 1 + j, base_loc, pitch, yaw, sxy, sz, flap)


def noise_field(seed, size):
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(2):
        coarse = ndimage.gaussian_filter(rng.standard_normal((size, size)), 7, mode="wrap")
        fine = ndimage.gaussian_filter(rng.standard_normal((size, size)), 2.2, mode="wrap")
        out.append(coarse / coarse.std() * 0.8 + fine / fine.std() * 0.3)
    return out


WARPS = [noise_field(11 + s, CROP[2] - CROP[0]) for s in range(STATES)]
GRID_XY = np.mgrid[0 : CROP[2] - CROP[0], 0 : CROP[3] - CROP[1]]


def warp(raw, state, shift):
    dy, dx = (np.roll(f, shift, axis=(0, 1)) for f in WARPS[state])
    arr = np.array(raw)
    coords = [GRID_XY[0] + dy, GRID_XY[1] + dx]
    chans = [
        ndimage.map_coordinates(arr[..., c], coords, order=1, mode="nearest") for c in range(3)
    ]
    return Image.fromarray(np.stack(chans, axis=-1).astype(np.uint8))


alpha_src = np.array(Image.open(WORDMARK).convert("RGBA").split()[3], dtype=float) / 255.0
SRC_W, SRC_H = alpha_src.shape[1], alpha_src.shape[0]
solid = alpha_src > 0.5
edge = solid & ~ndimage.binary_erosion(solid)
stroke = 2.0 * solid.sum() / edge.sum()
target = BEETLE_STROKE * MODEL / (CROP[2] - CROP[0])
TW = min(int(res * 0.96), int(SRC_W * target / stroke))
TH = int(TW * SRC_H / SRC_W)
SCALE = TW / SRC_W
print("wordmark stroke", round(stroke, 1), "target px", round(target, 1), "width", TW)

lab, nlab = ndimage.label(solid, structure=np.ones((3, 3)))
boxes = ndimage.find_objects(lab)
areas = ndimage.sum(solid, lab, range(1, nlab + 1))
parent = list(range(nlab))
for i in range(nlab):
    for j in range(nlab):
        bi, bj = boxes[i], boxes[j]
        inside = (
            i != j
            and bi[0].start <= bj[0].start
            and bi[0].stop >= bj[0].stop
            and bi[1].start <= bj[1].start
            and bi[1].stop >= bj[1].stop
            and areas[j] < areas[i]
        )
        if inside:
            parent[j] = i
groups = {}
for j in range(nlab):
    groups.setdefault(parent[j], []).append(j + 1)
letters = []
for ids in groups.values():
    m = np.isin(lab, ids)
    ys, xs = np.nonzero(m)
    letters.append({"ids": ids, "bbox": (xs.min(), ys.min(), xs.max(), ys.max())})
letters.sort(key=lambda L: L["bbox"][0])
for idx, L in enumerate(letters):
    L["idx"] = idx
    padded = np.pad(alpha_src * np.isin(lab, L["ids"]), 4)
    L["contours"] = [c[:, ::-1] - 4 for c in measure.find_contours(padded, 0.5)]


def snoise(n, sigma, rng):
    a = ndimage.gaussian_filter1d(rng.standard_normal(n), sigma, mode="wrap")
    return a / (a.std() + 1e-9)


def roughen(pts, rng, amp):
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    cum = np.r_[0, np.cumsum(seg)]
    n = max(12, int(cum[-1] / 5))
    u = np.linspace(0, cum[-1], n, endpoint=False)
    p = np.stack([np.interp(u, cum, pts[:, 0]), np.interp(u, cum, pts[:, 1])], axis=1)
    tang = np.roll(p, -1, axis=0) - np.roll(p, 1, axis=0)
    nrm = np.stack([tang[:, 1], -tang[:, 0]], axis=1)
    nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-9
    off = (snoise(n, 1.5, rng) * 1.2 + snoise(n, 6, rng) * 2.0) * amp
    return p + nrm * off[:, None]


def letter_mask(L, state):
    acc = Image.new("1", (SRC_W, SRC_H), 0)
    for k, c in enumerate(L["contours"]):
        rng = np.random.default_rng(1000 * state + 10 * L["idx"] + k)
        p = roughen(c, rng, 0.6 if ROUGH else 0.0)
        layer = Image.new("1", (SRC_W, SRC_H), 0)
        ImageDraw.Draw(layer).polygon([tuple(q) for q in p], fill=1)
        acc = ImageChops.logical_xor(acc, layer)
    return acc.convert("L").resize((TW, TH), Image.LANCZOS)


for L in letters:
    L["masks"] = [letter_mask(L, s) for s in range(STATES)]
    x0, y0, x1, y1 = (v * SCALE for v in L["bbox"])
    yy, xx = np.mgrid[0:TH, 0:TW]
    sgrid = ((xx - x0) / max(1.0, x1 - x0) + 0.35 * (yy - y0) / max(1.0, y1 - y0)) / 1.35
    L["sgrid"] = sgrid
WX, WY = (res - TW) // 2, MODEL + (HEIGHT - MODEL) // 2 - TH // 2


N_PARTS = 18
K = res / 480
rng_p = np.random.default_rng(7)
spawn_w = (
    ob["flap_left_pivot"].matrix_world.translation + ob["flap_right_pivot"].matrix_world.translation
) / 2
spawn_c = cam.matrix_world.inverted() @ spawn_w
SPAWN = np.array(
    [
        ((480 + spawn_c.x * 100) - CROP[0]) * MODEL / (CROP[2] - CROP[0]) + (res - MODEL) // 2,
        ((480 - spawn_c.y * 100) - CROP[1]) * MODEL / (CROP[3] - CROP[1]),
    ]
)
areas_l = [np.count_nonzero(np.array(L["masks"][0]) > 127) for L in letters]
tx, ty, tl_idx = [], [], []
for li, L in enumerate(letters):
    ys, xs = np.nonzero(np.array(L["masks"][0]) > 127)
    cnt = max(2, int(round(N_PARTS * areas_l[li] / sum(areas_l))))
    pick = rng_p.choice(len(xs), cnt, replace=cnt > len(xs))
    tx += list(WX + xs[pick])
    ty += list(WY + ys[pick])
    tl_idx += [li] * cnt
TARGET = np.stack([tx, ty], axis=1).astype(float)
LETTER_OF = np.array(tl_idx)
NP = len(TARGET)
GRAV = 2.4 * K
EDGE_PX = 12.0 * MODEL / (CROP[2] - CROP[0]) + 2 * K
MASK_RAW = render_frame(999, t_end + OPEN, base_loc, 0.0, 0.0, 1.0, 1.0, 100.0, solid=True)
mask_canvas = np.zeros((HEIGHT, res), bool)
sm = np.array(MASK_RAW.resize((MODEL, MODEL), Image.BILINEAR)).sum(axis=2) > 120
x0 = (res - MODEL) // 2
mask_canvas[:MODEL, x0 : x0 + MODEL] = sm
mask_canvas = ndimage.binary_dilation(mask_canvas, iterations=max(2, int(9 * K)))
LAND_Y = float(np.nonzero(mask_canvas.any(axis=1))[0].max()) - 4 * K
SAMPLE = np.arange(0, 70, 0.5)


def hits_box(path, strict):
    xs = np.clip(np.round(path[:, 0]).astype(int), 0, res - 1)
    ys = np.clip(np.round(path[:, 1]).astype(int), 0, HEIGHT - 1)
    inside = mask_canvas[ys, xs]
    first_out = np.argmax(~inside) if (~inside).any() else len(inside)
    off = ((path[:, 0] < EDGE_PX) | (path[:, 0] > res - EDGE_PX) | (path[:, 1] < -40 * K)).any()
    return off or (strict and inside[first_out:].any())


STEP = 0.5
NSTEP = 90
PATHS = np.zeros((NP, NSTEP, 2))
LAND_T = np.zeros(NP)
LAND = np.zeros((NP, 2))


def simulate(v, gy):
    x, y = SPAWN
    vx = v[0]
    out = [(x, y)]
    t = 0.0
    while t < NSTEP * STEP - STEP:
        t += STEP
        x += vx * STEP
        y = SPAWN[1] + v[1] * t + 0.5 * GRAV * t * t
        if y >= gy:
            out.append((x, gy))
            return np.array(out), t
        out.append((x, y))
    return np.array(out), t


fallbacks = 0
for k in range(NP):
    gy = LAND_Y + rng_p.uniform(0, 24) * K
    for _ in range(6000):
        ang = -math.pi / 2 + rng_p.uniform(-1.0, 1.0)
        spd = rng_p.uniform(15, 27) * K
        v = np.array([spd * math.cos(ang), spd * math.sin(ang)])
        path, t_land = simulate(v, gy)
        if t_land <= 33 and path[-1][1] >= gy and not hits_box(path, True):
            break
    else:
        fallbacks += 1
    PATHS[k, : len(path)] = path
    PATHS[k, len(path) :] = path[-1]
    LAND_T[k], LAND[k] = t_land, path[-1]
print("burst fallbacks", fallbacks)
D0 = rng_p.uniform(0, 1.5, NP)
LAND_T = LAND_T + D0
T1 = LAND_T + 1 + LETTER_OF * 1.0 + rng_p.uniform(0, 2, NP)
DUR = rng_p.uniform(20, 26, NP)
SIDE = np.where(TARGET[:, 0] < LAND[:, 0], -1.0, 1.0)
ORBIT = rng_p.uniform(0.2, 0.6, NP) * 120 * K
C1 = LAND + np.stack([SIDE * ORBIT, rng_p.uniform(10, 40, NP) * K], axis=1)
C2 = np.stack([(LAND[:, 0] + TARGET[:, 0]) / 2 - SIDE * ORBIT * 0.5, TARGET[:, 1] - 40 * K], axis=1)
AMP = rng_p.uniform(2, 5, NP) * K
PHASE = rng_p.uniform(0, 6.28, NP)
PULSES = rng_p.integers(3, 6, NP)
PULSE_DEPTH = rng_p.uniform(0.9, 0.98, NP)
RADIUS = np.full(NP, 12.0 * MODEL / (CROP[2] - CROP[0]))
T_DONE = np.array([(T1 + DUR)[LETTER_OF == li].max() for li in range(len(letters))])
TAU_END = float(T_DONE.max()) + 4
TRAIL = rng_p.random(NP) < 0.45
DOT_TAIL = np.arange(0.5, 45.0, 0.5)
TRAIL_LEN = 2.5


def swarm(tau):
    s = tau - D0
    ball = np.clip(s, 0, LAND_T - D0)
    fi = np.clip(ball / STEP, 0, NSTEP - 1.001)
    lo = fi.astype(int)
    fr = (fi - lo)[:, None]
    ar = np.arange(NP)
    p_ball = PATHS[ar, lo] * (1 - fr) + PATHS[ar, lo + 1] * fr
    u = np.clip((tau - T1) / DUR, 0, 1)
    w = 2 * np.pi * PULSES
    su = u + PULSE_DEPTH * np.sin(w * u) / w
    a, b = ((1 - su) ** 3)[:, None], (3 * (1 - su) ** 2 * su)[:, None]
    c, d = (3 * (1 - su) * su**2)[:, None], (su**3)[:, None]
    bez = a * LAND + b * C1 + c * C2 + d * TARGET
    tang = (
        3 * ((1 - su) ** 2)[:, None] * (C1 - LAND)
        + 6 * ((1 - su) * su)[:, None] * (C2 - C1)
        + 3 * (su**2)[:, None] * (TARGET - C2)
    )
    tang /= np.linalg.norm(tang, axis=1, keepdims=True) + 1e-9
    side = np.stack([-tang[:, 1], tang[:, 0]], axis=1)
    wob = (AMP * np.sin(tau * 1.1 + PHASE) * (1 - su) * (u > 0))[:, None]
    pos = np.where((tau >= T1)[:, None], bez + side * wob, p_ball)
    pos[:, 0] = np.clip(pos[:, 0], EDGE_PX, res - EDGE_PX)
    q = np.array([smooth(min(1.0, max(0.0, (tau - T_DONE[li]) / 4))) for li in range(len(letters))])
    rad = RADIUS * (1 - q[LETTER_OF])
    return pos, rad, s >= 0, q


prev = {"raw": None, "out": None}


def stable_warp(raw, state, shift):
    cur = np.array(raw)
    new = np.array(warp(raw, state, shift))
    if prev["raw"] is None:
        out = new
    else:
        moved = np.abs(cur.astype(int) - prev["raw"].astype(int)).max(axis=2) > 24
        moved = ndimage.binary_dilation(moved, iterations=5)
        out = np.where(moved[..., None], new, prev["out"])
    em = ndimage.binary_dilation(raw.eyes, iterations=3)
    out = np.where(em[..., None], cur, out)
    prev["raw"], prev["out"] = cur, out
    return Image.fromarray(out.astype(np.uint8))


def tail(img, trail):
    arr = np.array(img)
    length = float(np.hypot(*trail)) * TRAIL
    if length < 4:
        return img
    lit = arr[..., 1].astype(int) - arr[..., 0] // 2 > 80
    pad = 40
    solid = np.pad(lit, pad, mode="edge")
    solid = ndimage.binary_fill_holes(ndimage.binary_closing(solid, iterations=4))
    solid = solid[pad:-pad, pad:-pad]
    depth = ndimage.distance_transform_edt(solid)
    steps = max(6, int(length / 3))
    mask = np.zeros(solid.shape, bool)
    for k in range(1, steps + 1):
        f = k / steps
        core = (depth > f * TAIL_TAPER).astype(np.uint8)
        moved = ndimage.shift(core, (-trail[1] * TRAIL * f, -trail[0] * TRAIL * f), order=0)
        mask |= moved > 0
    mask = ndimage.binary_closing(mask | solid, iterations=6)
    mask = ndimage.binary_fill_holes(np.pad(mask, pad, mode="edge"))[pad:-pad, pad:-pad]
    mask = ndimage.gaussian_filter(mask.astype(float), 3.0) > 0.5
    mask &= ~solid
    lab, n = ndimage.label(mask)
    if n:
        sizes = ndimage.sum(mask, lab, range(1, n + 1))
        mask = np.isin(lab, [i + 1 for i, a in enumerate(sizes) if a >= TAIL_MIN_AREA])
    arr[mask] = GREEN
    filled = ndimage.binary_closing(arr[..., 1] > 120, iterations=3)
    near = ndimage.binary_dilation(mask, iterations=6)
    arr[filled & near] = GREEN
    return Image.fromarray(arr)


def clean_dots(img):
    arr = np.array(img)
    dark = arr.max(axis=2) < 90
    lab, n = ndimage.label(dark)
    if n:
        sizes = ndimage.sum(dark, lab, range(1, n + 1))
        small = np.isin(lab, [i + 1 for i, a in enumerate(sizes) if a < DOT_AREA])
        small &= ndimage.binary_dilation(arr[..., 1] > 120, iterations=2)
        arr[small] = GREEN
    return Image.fromarray(arr)


def compose(raw, state, tau, shift, trail=None):
    shot = stable_warp(raw, state, shift) if ROUGH else raw
    if TAIL and trail is not None:
        shot = clean_dots(tail(shot, trail))
    shot = shot.resize((MODEL, MODEL), Image.LANCZOS)
    canvas = Image.new("RGBA", (res, HEIGHT), (0, 0, 0, 255))
    canvas.paste(shot, ((res - MODEL) // 2, 0))
    pos, rad, vis, q = swarm(tau)
    if vis.any():
        layer = Image.new("RGBA", (res * 2, HEIGHT * 2), GREEN + (0,))
        draw = ImageDraw.Draw(layer)
        in_flight = tau <= LAND_T
        in_walk = tau >= T1
        past = []
        for d in DOT_TAIL:
            td = tau - d
            ok = (td >= D0) & ((in_flight) | (in_walk & (td >= T1)))
            past.append((swarm(td)[0], ok))
        green = GREEN + (255,)
        for k in np.nonzero(TRAIL & vis & (rad > 0.3) & (in_flight | in_walk))[0]:
            reach = 2 * (2 * TRAIL_LEN - 2) * rad[k]
            run = [2 * pos[k]]
            length = 0.0
            for p, ok in past:
                if not ok[k]:
                    break
                pt = 2 * p[k]
                seg = float(np.linalg.norm(pt - run[-1]))
                if length + seg >= reach:
                    pt = run[-1] + (pt - run[-1]) * ((reach - length) / max(seg, 1e-9))
                    run.append(pt)
                    break
                length += seg
                run.append(pt)
            if len(run) > 1:
                r2 = 2 * rad[k]
                draw.line([tuple(p) for p in run], fill=green, width=int(2 * r2), joint="curve")
                for x, y in run:
                    draw.ellipse((x - r2, y - r2, x + r2, y + r2), fill=green)
        for (x, y), r, v in zip(pos, rad, vis, strict=True):
            if v and r > 0.3:
                draw.ellipse((2 * (x - r), 2 * (y - r), 2 * (x + r), 2 * (y + r)), fill=green)
        dots = layer.resize((res, HEIGHT), Image.LANCZOS)
        if ROUGH:
            s = MODEL / (CROP[2] - CROP[0])
            dy, dx = (f[:HEIGHT, :res] * s for f in WARPS[state])
            ys, xs = np.mgrid[0:HEIGHT, 0:res]
            al = ndimage.map_coordinates(
                np.array(dots.split()[3]), [ys + dy, xs + dx], order=1, mode="constant"
            )
            dots.putalpha(Image.fromarray(al.astype(np.uint8)))
        canvas.alpha_composite(dots)
    for li, (L, p) in enumerate(zip(letters, q, strict=True)):
        if p <= 0:
            continue
        reveal = np.clip((p * 1.1 - L["sgrid"]) / 0.1, 0, 1)
        ls = li % STATES if p >= 1 else state
        a = (np.array(L["masks"][ls], dtype=float) * reveal).astype(np.uint8)
        layer = Image.new("RGBA", (TW, TH), GREEN + (255,))
        layer.putalpha(Image.fromarray(a))
        canvas.alpha_composite(layer, (WX, WY))
    return canvas.convert("RGB")


frames, durations = [], []
counter = 0


def add(raw, ms, tau=-99.0, shift=(0, 0), trail=None):
    global counter
    frames.append(compose(raw, (counter // 2) % STATES, tau, shift, trail))
    durations.append(ms)
    counter += 1


for i in range(WALK):
    raw, shift, trail = walk_frame(i)
    add(raw, IDLE_MS if i == WALK - 1 else FRAME_MS, shift=shift, trail=trail)
for j in range(OPEN):
    raw = open_frame(j)
    add(raw, FRAME_MS, tau=j - POP_AT)
tau = OPEN - POP_AT
while tau < TAU_END:
    add(raw, FRAME_MS, tau=tau)
    tau += 1
for _ in range(HOLD):
    add(raw, FRAME_MS, tau=TAU_END)
durations[-1] = FINAL_MS

sheet = Image.new("RGB", (res * 2, HEIGHT))
sheet.paste(frames[WALK - 1], (0, 0))
sheet.paste(frames[-1], (res, 0))
pal = sheet.quantize(colors=64, method=Image.Quantize.MEDIANCUT)
out = [fr.quantize(palette=pal, dither=Image.Dither.NONE) for fr in frames]
out[0].save(out_gif, save_all=True, append_images=out[1:], duration=durations, loop=0, disposal=1)
for name in os.listdir(tmp):
    os.remove(os.path.join(tmp, name))
os.rmdir(tmp)
print("wrote", out_gif, len(frames), "frames")
