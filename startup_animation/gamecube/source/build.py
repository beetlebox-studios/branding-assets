import json
import os
import sys
import xml.etree.ElementTree as ET

import bpy
import numpy as np
import trimesh
from mathutils import Matrix, Vector
from scipy.spatial.transform import Rotation as Rot
from shapely.geometry import Point
from svgpathtools import Line, parse_path

import lib

svg_path, out_dir = sys.argv[1], sys.argv[2]
os.makedirs(out_dir, exist_ok=True)
par = np.load("fit.npy")
R = Rot.from_rotvec(par[:3]).as_matrix()
t = par[3:5]
W, H, D = par[5:8]
RAD = 10.0
RR = RAD + 0.15
R_BODY = 1.0
SEAM_END = RAD + 2 * RAD
OUTLINE = 6.0
STEM = 190.0
EYE_R = 12.0
SHADOW_DY = 22.0
VIEW = R[2]
ctr = np.array([W / 2, H / 2, D / 2])
LIGHT_BOX = np.array(lib.LIGHT_TO)

d = [e.get("d") for e in ET.parse(svg_path).getroot().iter("{http://www.w3.org/2000/svg}path")]


def samp(seg, n=14):
    if isinstance(seg, Line):
        return [seg.start, seg.end]
    return [seg.point(i / n) for i in range(n + 1)]


def pts_of(path, segs=None):
    out = []
    ss = list(path) if segs is None else [list(path)[i] for i in segs]
    for s in ss:
        q = [(c.real, c.imag) for c in samp(s)]
        if out and np.allclose(out[-1], q[0]):
            q = q[1:]
        out += q
    return np.array(out)


def poly_pts(i):
    o = pts_of(parse_path(d[i]))
    if np.allclose(o[0], o[-1]):
        o = o[:-1]
    return o


def lift(uv, plane):
    uv = np.asarray(uv, float) - t
    if plane == "front":
        x, y = np.linalg.solve(R[:2, [0, 1]], uv)
        return np.array([x, y, 0.0])
    if plane == "top":
        x, z = np.linalg.solve(R[:2, [0, 2]], uv)
        return np.array([x, 0.0, z])


def mirror(p):
    return np.array([Wc - p[0], p[1], p[2]])


SPH = {}


def sphere(r, sub):
    key = (r, sub)
    if key not in SPH:
        SPH[key] = trimesh.creation.icosphere(subdivisions=sub, radius=r)
    return SPH[key]


def hull_of_spheres(centres, r=RAD, sub=3):
    s = sphere(r, sub)
    return trimesh.convex.convex_hull(np.vstack([s.vertices + c for c in centres]))


def tube(pts3, r=RAD, sub=2, sections=24):
    parts = []
    for p in pts3:
        s = sphere(r, sub).copy()
        s.apply_translation(p)
        parts.append(s)
    for a, b in zip(pts3[:-1], pts3[1:], strict=True):
        L = np.linalg.norm(b - a)
        if L < 1e-6:
            continue
        c = trimesh.creation.cylinder(radius=r, height=L, sections=sections)
        T = trimesh.geometry.align_vectors([0, 0, 1], (b - a) / L)
        T[:3, 3] = (a + b) / 2
        c.apply_transform(T)
        parts.append(c)
    return trimesh.boolean.union(parts, engine="manifold")


def rdp(P, eps):
    P = np.asarray(P, float)
    if len(P) < 3:
        return P
    a, b = P[0], P[-1]
    ab = b - a
    L = np.linalg.norm(ab)
    if L < 1e-9:
        dist = np.linalg.norm(P - a, axis=1)
    else:
        dist = np.linalg.norm(np.cross(P - a, ab / L), axis=1)
    i = int(np.argmax(dist))
    if dist[i] > eps:
        return np.vstack([rdp(P[: i + 1], eps)[:-1], rdp(P[i:], eps)])
    return np.vstack([a, b])


def sweep(P, r, sections=24, cap=6):
    P = np.asarray(P, float)
    n = len(P)
    T = np.zeros_like(P)
    T[1:-1] = P[2:] - P[:-2]
    T[0] = P[1] - P[0]
    T[-1] = P[-1] - P[-2]
    T /= np.linalg.norm(T, axis=1)[:, None]
    h = np.array([1.0, 0, 0]) if abs(T[0][0]) < 0.9 else np.array([0, 1.0, 0])
    N = np.zeros_like(P)
    N[0] = np.cross(T[0], h)
    N[0] /= np.linalg.norm(N[0])
    for i in range(1, n):
        v = N[i - 1] - np.dot(N[i - 1], T[i]) * T[i]
        N[i] = v / np.linalg.norm(v)
    B = np.cross(T, N)
    th = np.linspace(0, 2 * np.pi, sections, endpoint=False)

    def ring(c, Nv, Bv, rad):
        return c + rad * (np.cos(th)[:, None] * Nv + np.sin(th)[:, None] * Bv)

    rings = []
    for k in range(cap, 0, -1):
        ph = k / cap * np.pi / 2
        rings.append(ring(P[0] - T[0] * r * np.sin(ph), N[0], B[0], r * np.cos(ph)))
    for i in range(n):
        rings.append(ring(P[i], N[i], B[i], r))
    for k in range(1, cap + 1):
        ph = k / cap * np.pi / 2
        rings.append(ring(P[-1] + T[-1] * r * np.sin(ph), N[-1], B[-1], r * np.cos(ph)))
    V = np.vstack(rings + [(P[0] - T[0] * r)[None], (P[-1] + T[-1] * r)[None]])
    nr = len(rings)
    F = []
    for i in range(nr - 1):
        for j in range(sections):
            a = i * sections + j
            b = i * sections + (j + 1) % sections
            c = (i + 1) * sections + j
            d = (i + 1) * sections + (j + 1) % sections
            F += [[a, c, b], [b, c, d]]
    t0 = nr * sections
    t1 = t0 + 1
    for j in range(sections):
        F.append([t0, j, (j + 1) % sections])
        a = (nr - 1) * sections + j
        b = (nr - 1) * sections + (j + 1) % sections
        F.append([t1, b, a])
    m = trimesh.Trimesh(V, np.array(F), process=False)
    if m.volume < 0:
        m.invert()
    return m


PT = {
    "TL": (281.178, 374.983),
    "TR": (503.961, 431.911),
    "BR": (515.178, 619.878),
    "BL": (284.178, 580.878),
    "TRb": (682.827, 314.334),
    "BRb": (702.178, 534.878),
}
TL3, TR3, BR3, BL3 = (
    np.array([0, 0, 0.0]),
    np.array([W, 0, 0.0]),
    np.array([W, H, 0.0]),
    np.array([0, H, 0.0]),
)


def lift_plane(uv, p0, n):
    Pf = lift(uv, "front")
    s = np.dot(n, p0 - Pf) / np.dot(n, VIEW)
    return Pf + s * VIEW


nright = np.cross(BR3 - TR3, np.array([0, 0, 1.0]))
nright /= np.linalg.norm(nright)
TRb3 = np.array([W, 0, D])
BRb3 = np.array([W, H, D])
TLb3 = TL3 + (TRb3 - TR3)
BLb3 = BL3 + (BRb3 - BR3)
ntop = np.cross(TR3 - TL3, TRb3 - TR3)
ntop /= np.linalg.norm(ntop)


def lift_top(uv):
    return lift_plane(uv, TL3, ntop)


ex = (TR3 - TL3) / np.linalg.norm(TR3 - TL3)
ey = (BL3 - TL3) / np.linalg.norm(BL3 - TL3)
ez = (TRb3 - TR3) / np.linalg.norm(TRb3 - TR3)
cornerset = [TL3, TR3, BR3, BL3, TRb3, BRb3, TLb3, BLb3]
outer = hull_of_spheres(np.array(cornerset), r=R_BODY)
ctr = np.mean(cornerset, axis=0)
cav = []
for p in cornerset:
    q = p + RAD * (np.sign(ctr - p) @ np.array([ex, ey, ez]) if False else 0)
    loc = np.array([np.dot(p - ctr, ex), np.dot(p - ctr, ey), np.dot(p - ctr, ez)])
    q = p - RAD * (np.sign(loc[0]) * ex + np.sign(loc[1]) * ey + np.sign(loc[2]) * ez)
    if loc[1] < 0:
        q = q - 60 * ey
    cav.append(q)
cavity = trimesh.convex.convex_hull(np.array(cav))
body = trimesh.boolean.difference([outer, cavity], engine="manifold")
cn = cavity.face_normals
cc = cavity.triangles_center
dv = np.abs((((body.vertices[:, None, :] - cc[None]) * cn[None]).sum(-1)).max(axis=1))
onc = dv[body.faces].max(axis=1) < 0.05
upf = (body.face_normals @ (-ey)) > 0.6
body_mat = np.where(onc | upf, 1, 0)
print(
    "body faces",
    len(body.faces),
    "black",
    int((body_mat == 1).sum()),
    "green",
    int((body_mat == 2).sum()),
)

flapL2 = poly_pts(2)
flapR2 = poly_pts(3)
GAP = 2 * RAD
FLAP_Y = -2.0
Z0 = 0.0


def rect(x0, x1):
    return np.array([[x0, FLAP_Y, Z0], [x1, FLAP_Y, Z0], [x1, FLAP_Y, D], [x0, FLAP_Y, D]], float)


flapL2 = rect(0, W / 2 - RAD)
flapR2 = rect(W / 2 + RAD, W)
flapL = hull_of_spheres(flapL2)
flapR = hull_of_spheres(flapR2)
hinge = {
    "flap_left": np.array([0, FLAP_Y, D / 2]),
    "flap_right": np.array([W, FLAP_Y, D / 2]),
}
LINE_Y0, LINE_Y1 = FLAP_Y - RAD - 0.2, FLAP_Y + RAD + 0.2
EDGE = RAD + 0.2


def strip(x0, x1, z0, z1):
    m = trimesh.creation.box(extents=[x1 - x0, LINE_Y1 - LINE_Y0, z1 - z0])
    m.apply_translation([(x0 + x1) / 2, (LINE_Y0 + LINE_Y1) / 2, (z0 + z1) / 2])
    return m


lines = {
    "flap_left": trimesh.util.concatenate(
        [
            strip(W / 2 - RAD, W / 2, RAD, D + EDGE),
            strip(-EDGE, W / 2, RAD, RAD + GAP),
        ]
    ),
    "flap_right": trimesh.util.concatenate(
        [
            strip(W / 2, W / 2 + RAD, RAD, D + EDGE),
            strip(W / 2, W + EDGE, RAD, RAD + GAP),
        ]
    ),
}
rails = {
    "rail_top_right": np.array([TR3 + np.array([0, 0, SEAM_END]), TRb3]),
    "rail_top_back": np.array([TRb3, TLb3]),
    "rail_top_left": np.array([TLb3, TL3 + np.array([0, 0, SEAM_END])]),
    "rail_face": np.array([TL3, TR3, BR3, BL3, TL3]),
    "rail_right": np.array([BR3, BRb3, TRb3]),
    "rail_left": np.array([BL3, BLb3, TLb3]),
    "rail_back": np.array([BLb3, BRb3]),
}


LEG_DROP = 95.0
KNEE_OUT, KNEE_DROP = 36.0, 48.0
ANKLE_OUT = 52.0
STRIDE_KNEE, STRIDE_FOOT = 22.0, 44.0
TOE_OUT, TOE_FWD, TOE_UP = 22.0, 12.0, 34.0


def leg3(hip, side):
    knee = hip + np.array([KNEE_OUT, KNEE_DROP, side * STRIDE_KNEE])
    ankle = hip + np.array([ANKLE_OUT, LEG_DROP, side * STRIDE_FOOT])
    toe = ankle + np.array([TOE_OUT, -TOE_UP, -TOE_FWD])
    return np.array([hip, knee, ankle, toe])


sm = 0.5
legsR = {
    "leg_right_front": leg3(BR3, -1),
    "leg_right_middle": leg3(BR3 + (BRb3 - BR3) * sm, 0),
    "leg_right_back": leg3(BRb3, 1),
}
Wc = BR3[0] + BL3[0]
dl = BL3 - mirror(BR3)
legsL = {
    k.replace("right", "left"): np.array([mirror(p) + dl for p in v]) for k, v in legsR.items()
}
legs = {**legsR, **legsL}

root3 = lift((353.678, 489.878), "front")
E = root3 + np.array([0, 0, -STEM])
CURL_ROLL = np.radians(0.0)
fwd = np.array([0, 0, -1.0])
upv = -R[1] - np.dot(-R[1], fwd) * fwd
upv /= np.linalg.norm(upv)
r0, drt, turns = 56.0, 40.0, 0.95
Cc = E + upv * r0
ths = np.linspace(-np.pi / 2, -np.pi / 2 + turns * 2 * np.pi, 80)
rs = r0 - drt * (ths + np.pi / 2) / (2 * np.pi)
spiral = np.array(
    [Cc + r * (np.cos(th) * fwd + np.sin(th) * upv) for th, r in zip(ths, rs, strict=True)]
)
mand = np.vstack([np.linspace(root3, E, 10), spiral[1:]])


def depth_px(p):
    return (np.asarray(p) @ R.T)[..., 2]


vis = ["leg_right_front", "leg_right_middle", "leg_right_back", "leg_left_front"]
hid = ["leg_left_middle", "leg_left_back"]
hip_depth = {k: float(depth_px(v[0])) for k, v in legs.items()}
vmax = max(hip_depth[k] for k in vis)
hmin = min(hip_depth[k] for k in hid)
print("hip depth (px)", {k: round(v) for k, v in hip_depth.items()})
fade_start_px = (vmax + hmin) / 2 - 3
fade_end_px = fade_start_px + 6
Rc = R @ ctr
cam_off = 2000.0


def view_depth_units(dpx):
    return (dpx + cam_off) / 100.0


fade_start, fade_end = view_depth_units(fade_start_px), view_depth_units(fade_end_px)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def bl(V):
    V = np.asarray(V, float) - ctr
    return np.stack([V[..., 0], V[..., 2], -V[..., 1]], axis=-1) * 0.01


L_bl = (LIGHT_BOX[0], LIGHT_BOX[2], -LIGHT_BOX[1])
M_toon = lib.toon_material("toon_outer", L_bl)
M_inner = lib.flat_material("inner_black", (0, 0, 0))
M_flat = lib.flat_material("flat_green")
M_leg = lib.depth_fade_material("leg_depth_fade", fade_start, fade_end)


beetle = bpy.data.objects.new("beetle", None)
scene.collection.objects.link(beetle)


def add(name, mesh, mats, mat_idx=None, parent=beetle, origin=None):
    V = bl(mesh.vertices)
    loc = np.zeros(3)
    if origin is not None:
        o = bl(origin)
        V = V - o
        if parent is beetle:
            loc = o
    me = bpy.data.meshes.new(name)
    me.from_pydata(V.tolist(), [], mesh.faces.tolist())
    me.update()
    for m in mats:
        me.materials.append(m)
    if mat_idx is not None:
        me.polygons.foreach_set("material_index", np.asarray(mat_idx, dtype=np.int32))
    ob = bpy.data.objects.new(name, me)
    ob.location = Vector(loc.tolist())
    ob.parent = parent
    scene.collection.objects.link(ob)
    return ob


add("body", body, [M_toon, M_inner], body_mat)
for name, m in {"flap_left": flapL, "flap_right": flapR}.items():
    piv = bpy.data.objects.new(name + "_pivot", None)
    piv.location = Vector(bl(hinge[name]).tolist())
    piv.parent = beetle
    scene.collection.objects.link(piv)
    add(name, m, [M_flat], parent=piv, origin=hinge[name])
    add(name + "_lines", lines[name], [M_inner], parent=piv, origin=hinge[name])
    x0, x1 = (0, W / 2 - RAD) if name == "flap_left" else (W / 2 + RAD, W)
    xa, xb = x0 - RAD, x1 + RAD
    za, zb = Z0 - RAD, D + RAD
    rim_parts = []
    for rx0, rx1, rz0, rz1 in (
        (xa, x0 + RAD, za, zb),
        (x1 - RAD, xb, za, zb),
        (xa, xb, za, Z0 + RAD),
        (xa, xb, D - RAD, zb),
    ):
        plate = trimesh.creation.box(extents=[rx1 - rx0, 0.8, rz1 - rz0])
        plate.apply_translation([(rx0 + rx1) / 2, FLAP_Y, (rz0 + rz1) / 2])
        rim_parts.append(plate)
    fill = trimesh.creation.box(extents=[xb - xa, 0.4, zb - za])
    fill.apply_translation([(xa + xb) / 2, FLAP_Y, (za + zb) / 2])
    fo = add(name + "_fill", fill, [M_inner], parent=piv, origin=hinge[name])
    fo.hide_render = True
    fo.hide_viewport = True
    rim = add(
        name + "_rim",
        trimesh.util.concatenate(rim_parts),
        [M_flat],
        parent=piv,
        origin=hinge[name],
    )
    rim.hide_render = True
    rim.hide_viewport = True
crease_top = cav[6] + (TLb3 - cav[6]) * np.array([0, 1, 0])
flat_y = np.array([0, 1, 0.0])
wall_top_l = cav[6] + (TLb3 - cav[6]) * flat_y
wall_top_r = cav[4] + (TRb3 - cav[4]) * flat_y
wall = np.array([wall_top_l, wall_top_r, cav[5], cav[7]])
wall_mesh = trimesh.convex.convex_hull(np.vstack([wall, wall - 0.3 * ez]))
add("interior_back", wall_mesh, [M_flat])
for k, vv in {
    "interior_crease": np.array([crease_top, cav[7]]),
    "interior_floor": np.array([cav[7], cav[5]]),
}.items():
    add(k, tube(vv, RR), [M_flat])
for k, vv in rails.items():
    add(k, tube(rdp(vv, 0.1), RR), [M_flat])
for k, vv in legs.items():
    add(k, tube(rdp(vv, 1.2)), [M_leg], origin=vv[0])
add("mandible", sweep(rdp(mand, 0.25), RAD, 24), [M_flat])
shadow = np.array([p + SHADOW_DY * ey for p in np.linspace(root3, E, 10)])
add("mandible_shadow", tube(shadow, RAD), [M_inner])
zf = -R_BODY - 0.3


def on_face(poly2d, dz=0.3):
    pts = []
    for u, v in poly2d:
        P = lift((u, v), "front")
        pts.append(P + ((zf - P[2]) / VIEW[2]) * VIEW)
    pts = np.array(pts)
    q = pts.copy()
    q[:, 2] -= dz
    return trimesh.convex.convex_hull(np.vstack([pts, q]))


for nm, c in zip(("eye_left", "eye_right"), [(355.178, 431.878), (421.178, 452.878)], strict=True):
    circ = Point(c).buffer(EYE_R, resolution=24)
    add(nm, on_face(list(circ.exterior.coords)[:-1]), [M_inner])

sun = bpy.data.objects.new("light_reference", bpy.data.lights.new("light_reference", "SUN"))
sun.rotation_euler = (-Vector(L_bl)).to_track_quat("-Z", "Y").to_euler()
sun.parent = beetle
scene.collection.objects.link(sun)

Fm = np.diag([1, -1, -1.0])
Qinv = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.0]])
A0 = Fm @ R @ Qinv
c = np.array([Rc[0] + t[0] - 480, -(Rc[1] + t[1] - 480), -Rc[2] - cam_off])
b0 = c / 100.0
Mc = np.eye(4)
Mc[:3, :3] = A0.T
Mc[:3, 3] = -A0.T @ b0
cam = bpy.data.objects.new("matched_camera", bpy.data.cameras.new("matched_camera"))
cam.data.type = "ORTHO"
cam.data.ortho_scale = 9.6
cam.data.clip_start = 0.1
cam.data.clip_end = 200
cam.matrix_world = Matrix(Mc.tolist())
scene.collection.objects.link(cam)
scene.camera = cam

w = bpy.data.worlds.new("black")
w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (0, 0, 0, 1)
scene.world = w
lib.setup_render(scene, 960, 96)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out_dir, "beetlebox.blend"))
json.dump(
    {
        "light_to_box": LIGHT_BOX.tolist(),
        "light_to_blender": list(L_bl),
        "fade_start_view_depth": fade_start,
        "fade_end_view_depth": fade_end,
        "fit": {
            "R": R.tolist(),
            "t": t.tolist(),
            "dims_box_px": [W, H, D],
            "euler_YXZ_deg": Rot.from_matrix(R).as_euler("YXZ", degrees=True).tolist(),
        },
        "camera_matrix_world": Mc.tolist(),
        "ortho_scale": 9.6,
        "outline_px": OUTLINE,
        "legs_visible": vis,
        "legs_faded": hid,
    },
    open(os.path.join(out_dir, "params.json"), "w"),
    indent=1,
)

EXP = {
    "toon_outer": lib.GREEN,
    "flat_green": lib.GREEN,
    "leg_depth_fade": lib.GREEN,
    "inner_black": (0, 0, 0),
}
swap = {}
for name, col in EXP.items():
    m = bpy.data.materials.new("x_" + name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = lib.rgb(col)
    bsdf.inputs["Roughness"].default_value = 1.0
    swap[name] = m
for ob in bpy.data.objects:
    if ob.type == "MESH":
        for slot in ob.material_slots:
            slot.material = swap[slot.material.name]
for ob in list(bpy.data.objects):
    if ob.type in ("LIGHT", "CAMERA"):
        bpy.data.objects.remove(ob)
bpy.ops.export_scene.gltf(
    filepath=os.path.join(out_dir, "beetlebox_logo_3d.glb"),
    export_format="GLB",
    export_yup=True,
    export_apply=False,
    export_materials="EXPORT",
    export_cameras=False,
    export_lights=False,
)
print("done")
