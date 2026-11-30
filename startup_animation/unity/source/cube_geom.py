import numpy as np
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union

N = 960
C0 = np.array([487.0, 451.0])

V = np.array([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], float)
FACES = [
    ([0, 1, 3, 2], np.array([-1, 0, 0])),
    ([4, 5, 7, 6], np.array([1, 0, 0])),
    ([0, 1, 5, 4], np.array([0, -1, 0])),
    ([2, 3, 7, 6], np.array([0, 1, 0])),
    ([0, 2, 6, 4], np.array([0, 0, -1])),
    ([1, 3, 7, 5], np.array([0, 0, 1])),
]


def rot(yaw, pitch, roll):
    cy, sy = np.cos(yaw), np.sin(yaw)
    cp, sp = np.cos(pitch), np.sin(pitch)
    cr, sr = np.cos(roll), np.sin(roll)
    ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    rx = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]])
    rz = np.array([[cr, -sr, 0], [sr, cr, 0], [0, 0, 1]])
    return rz @ rx @ ry


def inset(face, outer_w, inner_w, front_pt):
    pts = np.array(face.exterior.coords)[:-1]
    cen = pts.mean(axis=0)
    res = face
    for k in range(len(pts)):
        a, b = pts[k], pts[(k + 1) % len(pts)]
        e = b - a
        n = np.array([-e[1], e[0]]) / np.linalg.norm(e)
        if np.dot(n, cen - a) < 0:
            n = -n
        touches = np.linalg.norm(a - front_pt) < 1e-6 or np.linalg.norm(b - front_pt) < 1e-6
        w = inner_w if touches else outer_w
        a2, b2 = a + n * w, b + n * w
        far = n * 8000
        half = Polygon([a2 - e * 50, b2 + e * 50, b2 + e * 50 + far, a2 - e * 50 + far])
        res = res.intersection(half)
        if res.is_empty:
            return res
    return res


def geometry(p):
    yaw, pitch, roll, s, dx, dy, wo, wi, ws = p
    R = rot(yaw, pitch, roll)
    P = V @ R.T
    xy = np.stack([C0[0] + dx + s * P[:, 0], C0[1] + dy - s * P[:, 1]], axis=1)
    front = xy[int(np.argmax(P[:, 2]))]
    faces = []
    for idx, n in FACES:
        if (R @ n)[2] > 1e-6:
            faces.append(Polygon(xy[idx]))
    hexa = unary_union(faces)
    cut = [inset(f, wo, wi, front) for f in faces]
    cut = [g for g in cut if not g.is_empty and g.geom_type == "Polygon"]
    hv = np.array(hexa.convex_hull.exterior.coords)[:-1]
    order = np.argsort(hv[:, 1])
    notch_pts = [hv[order[0]]]
    lower = [hv[k] for k in order[3:5]]
    notch_pts += lower
    slits = []
    for v in notch_pts:
        best, bd = None, 1e18
        for g in cut:
            for q in np.array(g.exterior.coords)[:-1]:
                d = np.linalg.norm(q - v)
                if d < bd:
                    best, bd = q, d
        if best is not None:
            d = (v - best) / (np.linalg.norm(v - best) + 1e-9)
            ext = v + d * ws
            slits.append(LineString([best - d * ws, ext]).buffer(ws / 2, cap_style=2))
    return hexa, cut, slits
