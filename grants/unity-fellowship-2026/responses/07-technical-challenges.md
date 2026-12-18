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
1. **Mobile performance (in progress).** Touch input, a landscape lock and a safe-area layout are in, and the game targets 60 fps on mobile. We have not yet profiled on low-end Android or iOS devices, which is the first thing we want to do. Our lighting already keeps cost down with a mask at one sixth of screen resolution and a glue distance field baked once per level. Where Unity could help: a graphics engineer's review of our URP renderer feature on those devices.

2. **Saving progress (not started).** Progress lives in memory today, so a reload starts over. A save system is the first item on our roadmap; cloud saves come after it.

3. **Paper geometry (built, still being tuned).** Every fold stacks a layer, one cut slices all layers, and the unfolded pieces are checked against the goal shape. It is built on Clipper2 and Triangle.NET. We are hardening edge cases from playtests [N open].

4. **Curation (in progress).** We have 135 level assets, 77 wired into 8 worlds, and 4 world slots still empty. The job now is choosing and ordering the best set, not inventing more.

5. **Tool upkeep.** Every new mechanic means teaching the editor to build, validate and play it. That is why the editor validates every puzzle before it saves.
<!-- response:end -->
