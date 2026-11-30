# gamecube

3D version of the mascot for the GameCube-style startup.

| file | notes |
| --- | --- |
| `beetlebox_logo_3d.glb` | the model. Unlit material (`KHR_materials_unlit`), `#a2eb44`, 1 unit = 100 svg px, centred on the box, rest pose faces +z with y up. Nodes: `face`, `flap_left`, `flap_right`, `edge_bottom_back`, `leg_front_right`, `leg_middle`, `leg_back_right`, `leg_left`, `trunk`. |
| `preview_matched.png` | flat render at the camera angle that reproduces `logo/current/bbox.svg`. Differs from the 2D render by at most 3 pixels over 64/255. |
| `preview_turntable.png` | the same model rotated in 30 degree steps about its vertical axis. |
| `camera.json` | the matched camera: rotation from rest pose, translation, box dimensions, and the 4x4 preview matrix. |
| `source/` | scripts that rebuild the model from `logo/current/bbox.svg`. |

## How it is built

- `source/fit.py` fits an orthographic camera and a 279 x 220 x 315 box to the drawn box corners (5 px rms, the drawing is not a perfect box).
- `source/build.py logo/current/bbox.svg` lifts each shape into its box plane so it projects exactly onto the drawing.
  - Face and flaps are rounded slabs: the drawn polygon grown by a sphere of radius 10, the same as the 20px round stroke.
  - Legs, trunk and box edges are round tubes of radius 10.
  - Eyes and the mandible slot are real cuts through the face.
- `source/patch_glb.py` marks the material unlit.
- `source/preview.html` and `source/turntable.html` render with three.js, flat, orthographic, black background.

Rebuild: `python3 fit.py && python3 build.py ../../../logo/current/bbox.svg && python3 patch_glb.py beetlebox_logo_3d.glb`. Needs `numpy scipy trimesh shapely manifold3d svgpathtools`. `fit.py` has the box corners hard-coded, so rerun and edit it if the box in the svg moves.
