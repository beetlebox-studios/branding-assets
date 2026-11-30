# Unity startup

Plays after the beetlebox startup. Same square frame and black background. The Unity cube sits in the middle like the beetlebox cube, with "made with Unity" along the bottom: "made with" in white Inter SemiBold, a stand-in for Unity's own font, then the Unity wordmark. Nothing moves except the same light roughen warp, applied to the whole frame.

The cube and wordmark are split from the white logo lockup in `assets/unity_logo_white.png`. Unity's trademark guidelines say the logos may not be altered, recolored or animated, so check the split and the roughen with Unity (trademarks@unity3d.com) before shipping.

Gif: `python3 source/anim.py assets/unity_logo_white.png ../../fonts/Inter-SemiBold.otf unity.gif 480`, or both startup gifs with `startup_animation/make_gifs.sh`.

Version: 0.6.0
