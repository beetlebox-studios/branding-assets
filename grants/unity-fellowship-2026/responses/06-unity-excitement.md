---
id: 06-unity-excitement
order: 6
owner: Ryan
required: true
status: draft
---

<!-- prompt:start -->
> **What excites you most about how you’re using Unity in your game?**
<!-- prompt:end -->

<!-- response:start -->
Unity's biggest gift to KATAMI is iteration speed, and we built our own tools to get more of it. The only way to know whether a fold-and-cut puzzle feels right is to play it, so we built a level editor, a world editor, a sound editor and a settings window inside Unity.

In the level editor we draw the starting paper and the target shape, cut holes, add glue, pick the paper and pattern, set the fold and cut limits, and write the tutorial steps. It refuses to save a broken puzzle: a missing goal, a shape with fewer than three points, or a tangram goal with no glue. One click on Play Level, from the editor or from any level asset's right-click menu, saves the level and drops us into it. We also added Start Game and Dev Level Viewer buttons to the main toolbar with Unity 6.3's toolbar API. That loop is how a small team has authored 135 levels, 77 of them wired into the world map across 8 worlds today.

URP and Render Graph give KATAMI its look. Our PaperLightingFeature renders light and shadow shapes into a mask at one sixth of screen resolution, then composites it over the scene, which gives the paper warm light and soft shadows. Glue is shaded from a distance field we bake once per level, and a brush-stroke shader paints each drawing in when you solve a puzzle. It is a handmade look made with code instead of a large art budget, and it is the part of Unity we most want to push further with help from Unity's graphics engineers.
<!-- response:end -->
