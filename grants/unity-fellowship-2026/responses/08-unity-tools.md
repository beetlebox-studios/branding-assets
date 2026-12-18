---
id: 08-unity-tools
order: 8
owner: Ryan
required: false
status: draft
---

<!-- prompt:start -->
> **Which Unity tools or features have been most helpful in developing this game? (optional)**
<!-- prompt:end -->

<!-- response:start -->
- **URP and Render Graph:** our custom lighting is one renderer feature with a mask pass, a scene copy and a composite pass, alongside 11 custom shaders for paper, glue, shadows and the brush-stroke reveal.
- **Editor scripting:** custom windows for levels, worlds, drawings, sound and settings, custom inspectors, a property drawer, project-window level icons, and a right-click Play Level on any level asset.
- **Unity 6.3 main-toolbar API with UI Toolkit:** Start Game and Dev Level Viewer buttons in the editor toolbar.
- **ScriptableObjects:** about 20 asset types hold levels, worlds, settings and palettes, which keeps design separate from code.
- **AssetPostprocessor:** levels are sorted into a folder per world as they are created.
- **Gizmos and Handles:** shapes and solution checks drawn in the Scene view make paper-geometry bugs visible.
<!-- response:end -->
