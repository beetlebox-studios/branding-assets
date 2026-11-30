import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot

TL = (281.178, 374.983)
TR = (503.961, 431.911)
BR = (515.178, 619.878)
BL = (284.178, 580.878)
TRb = (682.827, 314.334)
BRb = (702.178, 534.878)
obs = np.array([TL, TR, BR, BL, TRb, BRb], float)


def dims(p):
    return p[5], p[6], p[5]


def proj(p):
    R = Rot.from_rotvec(p[:3]).as_matrix()
    t = p[3:5]
    w, h, d = dims(p)
    P = np.array([[0, 0, 0], [w, 0, 0], [w, h, 0], [0, h, 0], [w, 0, d], [w, h, d]], float)
    return P @ R.T, R, t


def res(p):
    C, R, t = proj(p)
    r = (C[:, :2] + t - obs).ravel()
    nf = R @ np.array([0, 0, -1.0])
    nr = R @ np.array([1.0, 0, 0])
    nt = R @ np.array([0, -1.0, 0])
    pen = [max(0, nf[2] + 0.05) * 500, max(0, nr[2] + 0.05) * 500, max(0, nt[2] + 0.05) * 500]
    return np.concatenate([r, pen])


best = None
rng = np.random.default_rng(3)
for _ in range(300):
    p0 = np.r_[Rot.random(random_state=int(rng.integers(1e9))).as_rotvec(), [300, 300], [250, 200]]
    s = least_squares(res, p0, bounds=([-np.inf] * 5 + [50] * 2, [np.inf] * 5 + [600] * 2))
    if best is None or s.cost < best.cost:
        best = s
p = best.x
C, R, t = proj(p)
out = np.r_[p[:5], p[5], p[6], p[5]]
np.save("fit.npy", out)
print("rms px", np.sqrt(2 * best.cost / 12), "W,H,D", out[5:])
print("euler YXZ deg", Rot.from_matrix(R).as_euler("YXZ", degrees=True).round(1))
