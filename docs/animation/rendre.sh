#!/bin/bash
# Refait les deux GIF du README. Prérequis : Blender 5, ffmpeg, polices Noto, et boitier/.venv (voir boitier/requirements.txt) avec Pillow.
set -e
cd "$(dirname "$(readlink -f "$0")")"; R=../..; PY=${PY:-$PWD/$R/boitier/.venv/bin/python}; I=.cache/images; export TOTAL=160
"$PY" assemblage.py
rendu() { env -i HOME="$HOME" PATH=/usr/bin:/bin LANG=C.UTF-8 TOTAL=$TOTAL XDG_RUNTIME_DIR="$XDG_RUNTIME_DIR" WAYLAND_DISPLAY="$WAYLAND_DISPLAY" DISPLAY="$DISPLAY" blender -b --factory-startup -P scene.py -- "$1" 0 $TOTAL "${3:-1}" 960 "$2" "$PWD/$I/$1"; }
rendu eclate 580; rendu cale 480
"$PY" gif.py eclate $I/eclate $R/docs/images/lily58-eclate.gif
"$PY" gif.py cale $I/cale $R/docs/images/lily58-cale.gif
