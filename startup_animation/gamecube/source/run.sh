#!/usr/bin/env bash
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
script="${1:?usage: run.sh <anim.py|render.py|...> args...}"
shift
case "$script" in /*) ;; *) script="$here/$script" ;; esac

if python3 -c "import bpy" 2>/dev/null; then
  exec python3 "$script" "$@"
fi
steam="$HOME/snap/steam/common/.local/share/Steam/steamapps/common/Blender/blender"
blender="${BLENDER:-$steam}"
deps="${BLENDER_DEPS:-$HOME/.local/opt/blender-pydeps}"
[ -d "$deps" ] && export PYTHONPATH="$deps${PYTHONPATH:+:$PYTHONPATH}"
[ -x "$blender" ] || blender=blender
exec "$blender" --background --python-use-system-env --python "$script" -- "$@"
