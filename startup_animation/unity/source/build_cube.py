import itertools
import json
import os
import sys

import bpy
import lib
import numpy as np
from cube_geom import C0, FACES, V, geometry, rot
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
from shapely.geometry import MultiPolygon

fit_json, blend_in, blend_out = sys.argv[1], sys.argv[2], sys.argv[3]
render_png = sys.argv[4] if len(sys.argv) > 4 else None

fit = json.load(open(fit_json))
p = np.array(fit["params"])
yaw, pitch, roll, s, dx, dy, wo, wi, ws = p
R = rot(yaw, pitch, roll)

bpy.ops.wm.open_mainfile(filepath=blend_in)
scene = bpy.context.scene
cam = scene.camera
ob = bpy.data.objects

probe = bpy.data.objects.new("probe", None)
scene.collection.objects.link(probe)
bpy.context.view_layer.update()
from bpy_extras.object_utils import world_to_camera_view as w2c  # noqa: E402

PX = 960
ref_cam = Vector((0, 0, -10))
ref_w = cam.matrix_world @ ref_cam
c0 = w2c(scene, cam, ref_w)
ref_px = np.array([c0.x * PX, (1 - c0.y) * PX])
bpy.data.objects.remove(probe)


def to_cam(px, py, z):
    return Vector(((px - ref_px[0]) / 100.0, -(py - ref_px[1]) / 100.0, z))


def world(v):
    return cam.matrix_world @ v


M_WHITE = lib.flat_material("unity_white", (255, 255, 255))
M_BLACK = lib.flat_material("unity_black", (0, 0, 0))

root = bpy.data.objects.new("unity_cube", None)
scene.collection.objects.link(root)

half = s / 100.0
cen_cam = to_cam(C0[0] + dx, C0[1] + dy, -10.0)
root["center"] = list(world(cen_cam))
Rm = np.array(cam.matrix_world.to_3x3())
Rbox = Rm.T
best_r0, best_a = None, 9.0
for perm in itertools.permutations(range(3)):
    for signs in itertools.product((1, -1), repeat=3):
        P = np.zeros((3, 3))
        for i, j in enumerate(perm):
            P[i, j] = signs[i]
        if np.linalg.det(P) < 0:
            continue
        cand = Rbox @ P
        a = np.arccos(np.clip((np.trace(cand.T @ R) - 1) / 2, -1, 1))
        if a < best_a:
            best_r0, best_a = cand, a
print("start angle", best_a)
root["r0"] = [float(x) for x in best_r0.flatten()]
root["rfit"] = [float(x) for x in np.array(R).flatten()]
corners = [cen_cam + Vector((R @ v) * half) for v in V]


def add_mesh(name, verts, faces, mat):
    me = bpy.data.meshes.new(name)
    me.from_pydata([world(v)[:] for v in verts], [], faces)
    me.update()
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    o.parent = root
    scene.collection.objects.link(o)
    return o


body_faces = []
for idx, _n in FACES:
    body_faces.append(idx)
add_mesh("unity_cube_body", corners, body_faces, M_BLACK)

hexa, cut, slits = geometry(p)
from shapely.ops import unary_union  # noqa: E402

cutters = unary_union(cut + slits)


def plane_z(face_idx, n_cam, x, y):
    p0 = corners[face_idx[0]]
    return (n_cam.dot(p0) - n_cam.x * x - n_cam.y * y) / n_cam.z


verts_all, faces_all = [], []
for idx, n in FACES:
    ncam = Vector(R @ n)
    if ncam.z <= 1e-6:
        continue
    pts2 = [
        (
            ref_px[0] + 100 * corners[i].x,
            ref_px[1] - 100 * corners[i].y,
        )
        for i in idx
    ]
    from shapely.geometry import Polygon  # noqa: E402

    fp = Polygon(pts2)
    white = fp.difference(cutters)
    parts = white.geoms if isinstance(white, MultiPolygon) else [white]
    for part in parts:
        if part.is_empty or part.geom_type != "Polygon":
            continue
        rings = [list(part.exterior.coords)[:-1]] + [list(r.coords)[:-1] for r in part.interiors]
        loops = [
            [Vector(((x - ref_px[0]) / 100.0, -(y - ref_px[1]) / 100.0, 0)) for x, y in r]
            for r in rings
        ]
        tris = tessellate_polygon(loops)
        flat = [v for lp in loops for v in lp]
        base = len(verts_all)
        for v in flat:
            verts_all.append(Vector((v.x, v.y, plane_z(idx, ncam, v.x, v.y) + 0.03)))
        for t in tris:
            faces_all.append([base + t[0], base + t[1], base + t[2]])
add_mesh("unity_cube_white", verts_all, faces_all, M_WHITE)

if render_png:
    for o in list(ob):
        if not o.name.startswith("unity") and o.type == "MESH":
            o.hide_render = True
    lib.setup_render(scene, 960, 32)
    scene.render.filepath = render_png
    bpy.ops.render.render(write_still=True)
    for o in list(ob):
        if not o.name.startswith("unity") and o.type == "MESH":
            o.hide_render = False
for o in ob:
    if o.name.startswith("unity_cube"):
        o.hide_render = True
bpy.ops.wm.save_as_mainfile(filepath=blend_out)
print("saved", blend_out, os.path.exists(blend_out))
