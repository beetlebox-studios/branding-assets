---
id: 07-technical-challenges
order: 7
owner: Ryan
required: false
status: draft
---

<!-- prompt:start -->
> **What technical challenges is your project facing? (optional)**
>
> e.g., performance on lower-end devices, crashes, uncertainty about how best to use a specific Unity feature.
<!-- prompt:end -->

<!-- response:start -->
1. **Rendering performance (in progress).** We launch on PC through Steam first, and the playable build today is WebGL, so the Windows build is the next one we make. We have not yet profiled on low-end PC hardware, which is the first thing we want to do. Our lighting already keeps cost down with a mask at one sixth of screen resolution and a glue distance field baked once per level. Touch input, a landscape lock and a safe-area layout are already in for the mobile and tablet versions after launch. Where Unity could help: a graphics engineer's review of our URP renderer feature on low-end hardware.

2. **Saving progress (not started).** Progress lives in memory today, so a reload starts over. A save system is the first item on our roadmap, with Steam Cloud saves after it.

3. **Paper geometry (built, still being tuned).** Every fold stacks a layer, one cut slices all layers, and the unfolded pieces are checked against the goal shape. It is built on Clipper2 and Triangle.NET. We are hardening edge cases from playtests [N open].

4. **Curation (in progress).** We have 135 level assets, 77 wired into 8 worlds, and 4 of the 12 planned world slots still empty. The launch plan is 100+ puzzles across 12 worlds, so the job now is choosing, ordering and filling the gaps with the best set.

5. **Tool upkeep.** Every new mechanic means teaching the editor to build, validate and play it. That is why the editor validates every puzzle before it saves.
<!-- response:end -->
