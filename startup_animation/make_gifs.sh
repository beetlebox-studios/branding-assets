#!/usr/bin/env bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
out=${1:-${TMPDIR:-/tmp}/startup_gifs}
res=${2:-480}
mkdir -p "$out"
python3 "$here/gamecube/source/anim.py" "$here/gamecube/beetlebox.blend" "$out/gamecube.gif" "$res" 24 "$here/../logo/bbtextpng.png"
python3 "$here/unity/source/anim.py" "$here/unity/assets/unity_logo_white.png" "$here/../fonts/Inter-SemiBold.otf" "$out/unity.gif" "$res"
echo "$out"
