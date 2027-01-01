#!/usr/bin/env bash
# Builds a program of this folder: build.sh <name> [flags for cyrius build...] makes build/<name> of src/<name>.cyr, or
# $OUT.
#
# `cape` needs tawami with bodies that move, which it has since its 0.7.0, and that isn't released yet. Until it is, its
# bundle is taken from $TAWAMI, or from the folder beside this repository. Where that has none, or an older one, this
# ends with 77.
set -euo pipefail
cd "$(dirname "$0")"
name=$1
shift
parts=(../../dist/ayatsuri.cyr ../tell.cyr)
if [ "$name" = cape ]; then
    tawami=${TAWAMI:-../../../tawami}/dist/tawami.cyr
    grep -q '^fn tawami_body_lead(' "$tawami" 2> /dev/null || { echo "build.sh: no tawami with bodies that move: $tawami" >&2; exit 77; }
    parts+=("$tawami")
fi
mkdir -p build
[ -f lib/soorat-gltf.cyr ] || cyrius deps
for one in "${parts[@]}"; do                         # at once, as somebody else may be reading it
    cp "$one" "build/$$.part"
    mv "build/$$.part" "build/$(basename "$one")"
done
cyrius build "$@" "src/$name.cyr" "${OUT:-build/$name}"
