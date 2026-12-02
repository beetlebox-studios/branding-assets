#!/usr/bin/env bash
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
script="${1:?usage: run.sh <anim.py|render.py|...> args...}"
shift
case "$script" in /*) ;; *) script="$here/$script" ;; esac
if python3 -c "import bpy" 2>/dev/null; then exec python3 "$script" "$@"; fi
steam="$HOME/snap/steam/common/.local/share/Steam/steamapps/common/Blender/blender"
blender="${BLENDER:-$steam}"
deps="${BLENDER_DEPS:-$HOME/.local/opt/blender-pydeps}"
[ -d "$deps" ] && export PYTHONPATH="$deps${PYTHONPATH:+:$PYTHONPATH}"
[ -x "$blender" ] || blender=blender
launch='import os, runpy, sys; a = sys.argv[sys.argv.index("--") + 1 :]; sys.argv = a; sys.path.insert(0, os.path.dirname(os.path.abspath(a[0]))); runpy.run_path(a[0], run_name="__main__")'
exec "$blender" --background --python-use-system-env --python-expr "$launch" -- "$script" "$@"
