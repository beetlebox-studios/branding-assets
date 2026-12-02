# Startup animations

| name | for | status |
| --- | --- | --- |
| `fade` | 2D games, the signature fade-in | uses the existing boot assets in `logo/` (`beetlebox_boot_logo.png`, `beetlebox_boot_text.png`, `beetle_boot_96.png`) |
| `3d` | 3D games | `3d/` holds the 3D logo model and its previews |
| `unity` | the Unity logo, plays after `3d` | `unity/` holds the unaltered logo and the gif script |
| `morph` | both as one gif, the box flips into the Unity cube | `morph/` chains the two and adds the flip and morph |

The gifs are square. `make_gifs.sh [outdir] [size]` renders all three together.

## Exports

Renders at 480px from `make_gifs.sh`, committed so they can be previewed on the branch (`morph.gif` is the script's `beetlebox_unity.gif`).

| export | what | file |
| --- | --- | --- |
| 3d | beetle walks in over a sphere, flaps pop, dots form the wordmark | [exports/3d.gif](exports/3d.gif) |
| unity | the Unity logo startup | [exports/unity.gif](exports/unity.gif) |
| morph | 3d into unity as one gif | [exports/morph.gif](exports/morph.gif) |
