#!/usr/bin/env bash
# Builds a program of this folder: build.sh <name> [flags for cyrius build...] makes build/<name> of src/<name>.cyr.
#
# A game has ayatsuri's bundle in its lib/, where `cyrius deps` puts it from a release. Here it is the one that is being
# worked on, in build/, so that the lock file stays as it is, and with it goes what the suites share.
set -euo pipefail
cd "$(dirname "$0")"
name=$1
shift
mkdir -p build
mkdir -p ../../build
(flock 9; [ -f lib/kiran.cyr ] || cyrius deps) 9> ../../build/deps.lock        # one project at a time: they share a cache
for one in ../../dist/ayatsuri.cyr ../tell.cyr; do   # at once, as somebody else may be reading it
    cp "$one" "build/$$.part"
    mv "build/$$.part" "build/$(basename "$one")"
done
cyrius build "$@" "src/$name.cyr" "${OUT:-build/$name}"
