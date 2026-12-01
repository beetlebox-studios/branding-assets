#!/usr/bin/env bash
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
script="${1:?usage: run.sh <anim.py|render.py|...> args...}"
shift
case "$script" in /*) ;; *) script="$here/$script" ;; esac

if python3 -c "import bpy" 2>/dev/null; then
  exec python3 "$script" "$@"
fi
blender="${BLENDER:-$HOME/.local/opt/blender-5.0.1/blender}"
[ -x "$blender" ] || blender=blender
exec "$blender" --background --python "$script" -- "$@"
