import json
import math
import os
import sys

import bpy

import lib

blend, out_dir = sys.argv[1], sys.argv[2]
poses = json.loads(sys.argv[3])
res = int(sys.argv[4]) if len(sys.argv) > 4 else 960
samples = int(sys.argv[5]) if len(sys.argv) > 5 else 64
bpy.ops.wm.open_mainfile(filepath=blend)
NOCULL = os.environ.get("NOCULL") == "1"
scene = bpy.context.scene
lib.setup_render(scene, res, samples)
if NOCULL:
    mr = [
        n
        for n in bpy.data.materials["leg_depth_fade"].node_tree.nodes
        if n.bl_idname == "ShaderNodeMath"
    ][0]
    mr.inputs[1].default_value = 1e6
ob = bpy.data.objects
D = math.radians
for name, p in poses.items():
    ob["flap_left_pivot"].rotation_euler = (0, -D(p.get("f", 0)), 0)
    ob["flap_right_pivot"].rotation_euler = (0, D(p.get("f", 0)), 0)
    ob["beetle"].rotation_euler = (D(p.get("pitch", 0)), 0, D(p.get("yaw", 0)))
    for n in ("flap_left_lines", "flap_right_lines"):
        ob[n].hide_render = p.get("f", 0) > 4
    for n in ("flap_left", "flap_right"):
        ob[n].material_slots[0].material = bpy.data.materials[
            "inner_black" if p.get("f", 0) > 4 else "flat_green"
        ]
        ob[n + "_rim"].hide_render = p.get("f", 0) <= 4
    scene.render.filepath = os.path.join(out_dir, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("rendered", name)
