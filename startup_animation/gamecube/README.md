# gamecube

3D startup logo for 3D games. `fade` is the 2D one.

Solid beetlebox: a cube body, 6 legs (3 per flank), a mandible, and two flaps that span the whole top with a black seam between them. Every stroke is 20px wide and every gap is 20px.

- Lighting: green where the face normal points at the light, black where it doesn't.
- Mandible shadow: one black tube under the stem.
- Legs: a leg whose hip is farther than the cutoff in `params.json` turns solid black, so at most 4 legs show.
- The 2D logo is a work in progress. It only guides where the eyes, mandible and legs sit.

Preview gif: three 0.3s beats at 50fps, then a 1.2s hold. The beetle walks in over a sphere from the bottom right, the flaps pop and a few eyeball-sized green dots burst out and land around the box, then they scuttle in stop-go pulses into the traced wordmark. A roughen warp is applied to the gif frames only and skips pixels that don't move, never touching the glb or blend. `TAIL=1` stretches a tail behind the walk, `GROUND=1` shows the ground sphere, `ROUGHEN=0` drops the roughen.

Animation: swing `flap_left_pivot` and `flap_right_pivot` open, shake `beetle` by yaw and pitch, flood the screen green.

Preview gif: `source/run.sh anim.py beetlebox.blend gamecube.gif 480 24` (Blender 5 or newer, or `bpy` on Python 3.11; set `BLENDER` to the binary, the Steam copy is the default) renders flaps open, a small shake, then the wordmark from `logo/bbtextpng.png`, recolored to the model green, popping in under the model, scaled so its stroke matches the beetle stroke, with a 0.3s hold before the flaps open. The gif is generated, not committed.

Rebuild: `pip install bpy trimesh shapely manifold3d svgpathtools scipy numpy`, then `python3 source/fit.py`, `python3 source/build.py logo.svg out`, `python3 source/render.py out/beetlebox.blend out '{"matched":{}}' 960 96`.

Version: 0.6.0
