#!/usr/bin/env bash
# Builds a program of this folder: build.sh <name> [flags for cyrius build...] makes build/<name> of src/<name>.cyr, or
# $OUT.
set -euo pipefail
cd "$(dirname "$0")"
name=$1
shift
parts=(../../dist/ayatsuri.cyr ../tell.cyr)
mkdir -p build
mkdir -p ../../build
(flock 9; [ -f lib/tawami.cyr ] || cyrius deps) 9> ../../build/deps.lock        # one project at a time: they share a cache
for one in "${parts[@]}"; do                         # at once, as somebody else may be reading it
    cp "$one" "build/$$.part"
    mv "build/$$.part" "build/$(basename "$one")"
done
cyrius build "$@" "src/$name.cyr" "${OUT:-build/$name}"
