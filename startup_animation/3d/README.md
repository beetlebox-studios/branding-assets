# 3d

3D startup logo for 3D games. `fade` is the 2D one.

Solid beetlebox: a cube body, 6 legs (3 per flank), a mandible, and two flaps that span the whole top with a black seam between them. Every stroke is 20px wide and every gap is 20px.

- Lighting: green where the face normal points at the light, black where it doesn't.
- Mandible shadow: one black tube under the stem.
- Legs: a leg whose hip is farther than the cutoff in `params.json` turns solid black, so at most 4 legs show.
- The 2D logo is a work in progress. It only guides where the eyes, mandible and legs sit.

Preview gif: `source/run.sh anim.py beetlebox.blend 3d.gif 480 24 ../../logo/bbtextpng.png` (Blender 5 or newer, or `bpy` on Python 3.11; set `BLENDER` to the binary, the Steam copy is the default; `TAIL=1` stretches a tail behind the walk, `GROUND=1` shows the ground sphere, `ROUGHEN=0` drops the roughen), or both startup gifs at once with `startup_animation/make_gifs.sh`. The gif is square. It has three beats of about 1.5s and a 1.2s hold. The beetle walks in over a sphere from the bottom right, the flaps pop open and eyeball-sized green dots spurt out, some with a fixed-length snake trail. They arc around the sides of the box, stay inside the frame, land at wordmark height and scuttle in stop-go pulses into the traced wordmark. The open flaps are black with a green outline, and the inside of the box stays black with green outlines on the interior crease and floor edge, all at the same 20px stroke. The back wall inside the box is filled green. Dots burst up and out to the sides, never over the face, and land on the ground at the beetle's feet before they scuttle into the wordmark. The sketches in `reference/` show the interior and the dot spread. A roughen warp is applied to the gif frames and lightly to the dots. It skips pixels that don't move, leaves the eyes as clean circles and never touches the glb or blend. `GROUND=1` adds a ground grid, `ROUGHEN=0` drops the roughen.

Animation: swing `flap_left_pivot` and `flap_right_pivot` open, shake `beetle` by yaw and pitch, flood the screen green.


Rebuild: `pip install bpy trimesh shapely manifold3d svgpathtools scipy numpy`, then `python3 source/fit.py`, `python3 source/build.py logo.svg out`, `python3 source/render.py out/beetlebox.blend out '{"matched":{}}' 960 96`.

Export: [../exports/3d.gif](../exports/3d.gif)

Version: 0.10.0
