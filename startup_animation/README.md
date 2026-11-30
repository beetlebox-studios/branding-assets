# Startup animations

| name | for | status |
| --- | --- | --- |
| `fade` | 2D games, the signature fade-in | uses the existing boot assets in `logo/` (`beetlebox_boot_logo.png`, `beetlebox_boot_text.png`, `beetle_boot_96.png`) |
| `gamecube` | 3D games, inspired by the GameCube startup | `gamecube/` holds the 3D logo model and its previews |
| `unity` | the Unity logo, plays after `gamecube` | `unity/` holds the unaltered logo and the gif script |

Both gifs are square. `make_gifs.sh [outdir] [size]` renders them together.
