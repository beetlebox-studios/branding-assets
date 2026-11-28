import numpy as np, json
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
TL=(281.178,374.983);TR=(503.961,431.911);BR=(515.178,619.878);BL=(284.178,580.878)
TRb=(682.827,314.334);BRb=(702.178,534.878)
obs=np.array([TL,TR,BR,BL,TRb,BRb],float)
def proj(par):
    R=Rot.from_rotvec(par[:3]).as_matrix();t=par[3:5];w,h,d=par[5:8]
    P=np.array([[0,0,0],[w,0,0],[w,h,0],[0,h,0],[w,0,d],[w,h,d]],float)
    C=P@R.T
    return C,R,t
def res(par):
    C,R,t=proj(par)
    r=(C[:,:2]+t-obs).ravel()
    nf=R@np.array([0,0,-1.]);nr=R@np.array([1.,0,0]);nt=R@np.array([0,-1.,0])
    pen=[max(0,nf[2]+0.05)*500,max(0,nr[2]+0.05)*500,max(0,nt[2]+0.05)*500]
    return np.concatenate([r,pen,[0.0]])
best=None
rng=np.random.default_rng(1)
for i in range(300):
    p0=np.concatenate([Rot.random(random_state=int(rng.integers(1e9))).as_rotvec(),[300,300],[220,190,200]])
    s=least_squares(res,p0,bounds=([-np.inf]*5+[50]*3,[np.inf]*5+[600]*3))
    if best is None or s.cost<best.cost: best=s
par=best.x;C,R,t=proj(par)
print('rms px',np.sqrt(2*best.cost/12),'dims',par[5:8])
print('resid',(C[:,:2]+t-obs).round(2).tolist())
print('R',R.round(4).tolist(),'t',t)
print('normals cam z front/right/top',(R@[0,0,-1])[2],(R@[1,0,0])[2],(R@[0,-1,0])[2])
np.save('fit.npy',par)
