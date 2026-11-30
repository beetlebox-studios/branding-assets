# gamecube

3D startup logo for 3D games. `fade` is the 2D one.

Solid beetlebox: a cube body, 6 legs (3 per flank), a mandible, and two flaps that span the whole top with a black seam between them. Every stroke is 20px wide and every gap is 20px.

- Lighting: green where the face normal points at the light, black where it doesn't.
- Mandible shadow: one black tube under the stem.
- Legs: a leg whose hip is farther than the cutoff in `params.json` turns solid black, so at most 4 legs show.
- The 2D logo is a work in progress. It only guides where the eyes, mandible and legs sit.

Preview gif: three equal beats of about 1.5s, then a 1.2s hold. The beetle walks in, the flaps pop and eyeball-sized green dots spurt out, some with a snake trail of fixed length (2.5 dot widths, round ends), and land on the ground at wordmark height. Then they scuttle in stop-go pulses into the traced wordmark. A roughen warp is applied to the gif frames and lightly to the dots. It skips pixels that don't move and leaves the eyes as clean circles, and never touches the glb or blend. `GROUND=1` adds a ground grid, `ROUGHEN=0` drops the roughen.

Animation: swing `flap_left_pivot` and `flap_right_pivot` open, shake `beetle` by yaw and pitch, flood the screen green.

Preview gif: three equal beats of about 1.5s, then a 1.2s hold. The beetle walks in, the flaps pop and eyeball-sized green dots spurt out, some with a snake trail of fixed length (2.5 dot widths, round ends), and land on the ground at wordmark height. Then they scuttle in stop-go pulses into the traced wordmark. A roughen warp is applied to the gif frames and lightly to the dots. It skips pixels that don't move and leaves the eyes as clean circles, and never touches the glb or blend. `GROUND=1` adds a ground grid, `ROUGHEN=0` drops the roughen.

Rebuild: `pip install bpy trimesh shapely manifold3d svgpathtools scipy numpy`, then `python3 source/fit.py`, `python3 source/build.py logo.svg out`, `python3 source/render.py out/beetlebox.blend out '{"matched":{}}' 960 96`.
