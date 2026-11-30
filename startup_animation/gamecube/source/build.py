import sys
import numpy as np, trimesh, json, re, struct
import xml.etree.ElementTree as ET
from svgpathtools import parse_path, Line, CubicBezier
from shapely.geometry import Polygon, LineString, Point
from scipy.spatial.transform import Rotation as Rot

par=np.load('fit.npy')
R=Rot.from_rotvec(par[:3]).as_matrix();t=par[3:5];W,H,D=par[5:8]
RAD=10.0
def lin(c):
    c=c/255
    return c/12.92 if c<=0.04045 else ((c+0.055)/1.055)**2.4

root=ET.parse(sys.argv[1]).getroot()
ns='{http://www.w3.org/2000/svg}'
P=[e for e in root.iter(ns+'path')]
d=[e.get('d') for e in P]

def samp(seg,n=14):
    if isinstance(seg,Line): return [seg.start,seg.end]
    return [seg.point(i/n) for i in range(n+1)]
def pts_of(path,segs=None):
    out=[]
    ss=list(path) if segs is None else [list(path)[i] for i in segs]
    for s in ss:
        q=[(c.real,c.imag) for c in samp(s)]
        if out and np.allclose(out[-1],q[0]): q=q[1:]
        out+=q
    return np.array(out)

def lift(uv,plane):
    uv=np.asarray(uv,float)-t
    if plane=='front':
        A=R[:2,[0,1]];x,y=np.linalg.solve(A,uv);return np.array([x,y,0.])
    if plane=='top':
        A=R[:2,[0,2]];x,z=np.linalg.solve(A,uv);return np.array([x,0.,z])
    if plane=='right':
        A=R[:2,[1,2]];y,z=np.linalg.solve(A,uv-R[:2,0]*W);return np.array([W,y,z])
def liftall(pts,plane): return np.array([lift(p,plane) for p in pts])

ico=trimesh.creation.icosphere(subdivisions=3,radius=RAD)
def pillow(poly3):
    cloud=np.vstack([ico.vertices+p for p in poly3])
    return trimesh.convex.convex_hull(cloud)
def tube(pts3,n_ref=None):
    parts=[]
    for p in pts3:
        s=trimesh.creation.icosphere(subdivisions=2,radius=RAD);s.apply_translation(p);parts.append(s)
    for a,b in zip(pts3[:-1],pts3[1:]):
        L=np.linalg.norm(b-a)
        if L<1e-6: continue
        c=trimesh.creation.cylinder(radius=RAD,height=L,sections=24)
        T=trimesh.geometry.align_vectors([0,0,1],(b-a)/L);T[:3,3]=(a+b)/2
        c.apply_transform(T);parts.append(c)
    return trimesh.util.concatenate(parts)

face_pts=pts_of(parse_path(d[1]))[:-1] if False else None
def poly_pts(i):
    p=parse_path(d[i]);o=pts_of(p)
    if np.allclose(o[0],o[-1]): o=o[:-1]
    return o
face2=poly_pts(1);flapL2=poly_pts(2);flapR2=poly_pts(3)
face3=liftall(face2,'front');flapL3=liftall(flapL2,'top');flapR3=liftall(flapR2,'top')
face_m=pillow(face3);flapL_m=pillow(flapL3);flapR_m=pillow(flapR3)

p4=parse_path(d[4])
leg_fr2=pts_of(p4,[0,1,2]);bottom_a=np.array([515.178,621.878]);bottom_b=np.array([702.178,534.878]);vert_t=np.array([682.697,314.586])
legFR3=liftall(leg_fr2,'front')
BR3=legFR3[-1];BRb3=lift(bottom_b,'right');TRb3=lift(vert_t,'top')
edges3=np.array([BR3,BRb3,TRb3])

backleg3=liftall(pts_of(parse_path(d[5])),'right')
mid2=pts_of(parse_path(d[6]));mid3=liftall(mid2,'right')
s=(mid2[-1][0]-bottom_a[0])/(bottom_b[0]-bottom_a[0]);mid3[-1]=BR3+(BRb3-BR3)*s
leftleg3=liftall(pts_of(parse_path(d[7])),'front')
trunk3=liftall(pts_of(parse_path(d[8]),None),'front')
eyes2=[(355.178,431.878),(421.178,452.878)]
slotA,slotB=np.array([265.578,522.178]),np.array([353.678,489.878])

tubes={'leg_front_right':legFR3,'edge_bottom_back':edges3,'leg_back_right':backleg3,'leg_middle':mid3,'leg_left':leftleg3,'trunk':trunk3}
tube_m={k:tube(v) for k,v in tubes.items()}

def cutter(poly2):
    c=trimesh.creation.extrude_polygon(poly2,height=1200)
    c.apply_translation([-0,-0,-600])
    c.vertices=(np.c_[c.vertices[:,:2]+t,c.vertices[:,2]]-np.array([t[0],t[1],0]))
    V=c.vertices.copy();V[:,:2]-=0
    c.vertices=V@R
    return c
def cam_poly(poly):
    xy=np.array(poly.exterior.coords)-t
    return Polygon(xy)
cutters=[cutter(cam_poly(Point(e).buffer(12,resolution=48))) for e in eyes2]
slot_poly=LineString([slotA,slotB]).buffer(10,cap_style=1,resolution=48)
cutters.append(cutter(cam_poly(slot_poly)))

for k,v in tubes.items():
    uv=np.array([ (R@p)[:2]+t for p in v])
    dist=slot_poly.distance(LineString(uv)) if len(uv)>1 else 9
    print('slot vs',k,'edge gap (px, stroke r=10 each side -> overlap if <10):',round(dist,1))

face_cut=trimesh.boolean.difference([face_m]+cutters,engine='manifold')
print('face watertight',face_m.is_watertight,'cut',face_cut.is_watertight,len(face_cut.faces))

meshes={'face':face_cut,'flap_left':flapL_m,'flap_right':flapR_m}|tube_m
np.savez('model_box.npz',**{k:np.asarray(v.vertices) for k,v in meshes.items()},**{k+'__f':np.asarray(v.faces) for k,v in meshes.items()})

ctr=np.array([W/2,H/2,D/2])
def to_gltf(V):
    V=V-ctr
    return np.c_[V[:,0],-V[:,1],-V[:,2]]*0.01
scene=trimesh.Scene()
mat=trimesh.visual.material.PBRMaterial(name='beetle_green',baseColorFactor=[lin(0xa2),lin(0xeb),lin(0x44),1.0],metallicFactor=0.0,roughnessFactor=1.0,doubleSided=True)
for k,m in meshes.items():
    g=trimesh.Trimesh(to_gltf(m.vertices),m.faces[:, ::-1],process=False)
    g.visual=trimesh.visual.TextureVisuals(material=mat)
    scene.add_geometry(g,node_name=k,geom_name=k)
scene.export('beetlebox_logo_3d.glb')
json.dump({'R':R.tolist(),'t':t.tolist(),'dims_box':[W,H,D],'centre_box':ctr.tolist()},open('fitinfo.json','w'))
print('exported')
