# Unity startup

Plays after the beetlebox startup. Same square frame and black background. The Unity cube sits in the middle like the beetlebox cube, with "made with Unity" along the bottom: "made with" in white Inter SemiBold, a stand-in for Unity's own font, then the Unity wordmark. Nothing moves except the same light roughen warp, applied to the whole frame.

The cube and wordmark are split from the white logo lockup in `assets/unity_logo_white.png`. Unity's trademark guidelines say the logos may not be altered, recolored or animated, so check the split and the roughen with Unity (trademarks@unity3d.com) before shipping.

Gif: `python3 source/anim.py assets/unity_logo_white.png ../../fonts/Inter-SemiBold.otf unity.gif 480`, or both startup gifs with `startup_animation/make_gifs.sh`.

Version: 0.6.0

Cube mock for the morph: `source/fit_cube.py assets/unity_logo_white.png cube_fit.json` fits a black cube with white inset outlines and three corner slits to the Unity cube by pixel overlap (IoU 0.92), placed on the beetlebox cube's centre and size. `source/build_cube.py cube_fit.json ../3d/beetlebox.blend out.blend render.png` builds that cube in 3D in the beetlebox camera, with the white frames lifted onto the faces, and renders it (IoU 0.91 against the logo).

Export: [../exports/unity.gif](../exports/unity.gif)

Version: 0.10.0
