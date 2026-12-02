#!/usr/bin/env bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
out=${1:-${TMPDIR:-/tmp}/startup_gifs}
res=${2:-480}
mkdir -p "$out"
"$here/3d/source/run.sh" "$here/3d/source/anim.py" "$here/3d/beetlebox.blend" "$out/3d.gif" "$res" 24 "$here/../logo/bbtextpng.png"
python3 "$here/unity/source/anim.py" "$here/unity/assets/unity_logo_white.png" "$here/../fonts/Inter-SemiBold.otf" "$out/unity.gif" "$res"
PYTHONPATH="$here/3d/source" "$here/3d/source/run.sh" "$here/unity/source/build_cube.py" "$here/unity/cube_fit.json" "$here/3d/beetlebox.blend" "$out/unity_cube.blend"
"$here/3d/source/run.sh" "$here/morph/source/anim.py" "$out/unity_cube.blend" "$out/beetlebox_unity.gif" "$res" 24 "$here/../logo/bbtextpng.png" "$here/unity/assets/unity_logo_white.png" "$here/../fonts/Inter-SemiBold.otf" "$here/3d/source/anim.py"
echo "$out"
