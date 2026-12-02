# Morph startup

The beetlebox startup and the Unity startup as one gif. The box opens, the dots form BEETLEBOX, then the box closes up, pulls its legs, mandible and eyes in, squashes and flips like a die with motion blur. It morphs into the Unity cube, which lands in the same place at the box's width, and the wordmark morphs into "made with Unity".

The gif is black and green until the flash, then black and white only. Flash and blur use ordered dither so nothing gray appears. The two existing gifs are untouched: `source/anim.py` runs the 3d `anim.py` for the first part and the cube mock from `unity/` for the second.

Gif: `startup_animation/make_gifs.sh` builds the cube scene and writes `beetlebox_unity.gif` next to the other two. It needs Blender's `bpy` and takes several minutes on a few cores.

Unity's trademark guidelines say the logos may not be altered, recolored or animated, so check the morph with Unity (trademarks@unity3d.com) before shipping.

Export: [../exports/morph.gif](../exports/morph.gif)

Version: 0.10.0
