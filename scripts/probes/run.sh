#!/usr/bin/env bash
# run.sh — runs the probes and compares what they find with what is written in expected/.
#
#   bash scripts/probes/run.sh                    # on this machine, with the second calculations in Python
#   bash scripts/probes/run.sh aarch64            # by qemu-aarch64, or as they are on a machine of that kind
#   bash scripts/probes/run.sh pe                 # as Windows programs, by wine
#   bash scripts/probes/run.sh record             # writes expected/ anew: look at the difference before you keep it
#
# The probes run at the same time, and so may several targets: each has a folder of its own, build/<target>/.
#
# What a probe finds goes to its standard output and is the same everywhere, and so are the files it writes. How long it
# took goes to build/<target>/<probe>.<part>.time. The second calculations need python3 with numpy. $GLTF_VALIDATOR, or
# gltf_validator on the PATH, is asked about the files with bones.
set -u
export OPENBLAS_NUM_THREADS=${OPENBLAS_NUM_THREADS:-4}
cd "$(dirname "$0")" || exit 2
TARGET=${1:-elf}
HOW=""
FLAGS=""
END=""
case $TARGET in
    elf | record) ;;
    aarch64) [ "$(uname -m)" = aarch64 ] || { HOW=qemu-aarch64; FLAGS=--aarch64; } ;;
    pe) HOW=wine; FLAGS=--win; END=.exe; export WINEDEBUG=-all ;;
    *) echo "run.sh: there is no target '$TARGET'" >&2; exit 2 ;;
esac
OUT=build/$TARGET
rm -rf "$OUT"
mkdir -p "$OUT/build"
bad() { echo "FAILED: $*"; exit 1; }

cyrius deps --verify > "$OUT/deps.log" 2>&1 || cyrius deps > "$OUT/deps.log" 2>&1 \
    || { tail -5 "$OUT/deps.log"; bad "the dependencies"; }
# From katachi's sources at the pinned version: its cart without the commands at the end, and its writer with
# writer.patch, whose names then begin with bones_ in place of katachi_, so that both writers fit into one program.
KATACHI=${CYRIUS_HOME:-$HOME/.cyrius}/deps/katachi/$(sed -n '/^\[deps.katachi\]/,/^$/s/^tag = "\(.*\)"/\1/p' cyrius.cyml)
[ -f "$KATACHI/src/glb.cyr" ] || bad "no sources of katachi in $KATACHI"
grep -v '^include "src/lib.cyr"' "$KATACHI/examples/cart.cyr" | head -n -2 > "$OUT/cart_parts.cyr"
cp "$KATACHI/src/glb.cyr" "$OUT/writer.cyr"
patch -s "$OUT/writer.cyr" writer.patch || bad "writer.patch doesn't fit katachi's writer"
sed -i -e 's/\b_katachi_\(glb_buf\|put[a-z0-9_]*\|accessor\|f32_at\|point\|primitive\|assemble\|glb_drop\)\b/_bones_\1/g' \
    -e 's/\bkatachi_\(glb\|glb_with\|save\)\b/bones_\1/g' -e 's/\bKatachi\(Glb\|Summary\|Extra\)\b/Bones\1/g' \
    -e 's/\b_KATACHI_POINT\b/_BONES_POINT/g' "$OUT/writer.cyr"
for p in cart_parts writer; do mv "$OUT/$p.cyr" "build/$p.cyr"; done            # all at once, as another target may read it

if [ "$TARGET" = elf ] || [ "$TARGET" = record ]; then
    for f in src/*.cyr; do
        cyrius fmt --check "$f" > /dev/null 2>&1 || bad "format of $f"
        ! cyrius lint "$f" 2>&1 | grep -E 'warn line|NOT run' || bad "lint of $f"
        ! cyrius doc --check "$f" 2>&1 | grep 'undocumented:' || bad "a function without a comment in $f"
    done
fi

told() { # told <name>: compares build/<target>/<name>.txt with expected/<name>.txt
    if [ "$TARGET" = record ]; then mkdir -p expected && cp "$OUT/$1.txt" "expected/$1.txt"; return; fi
    diff "expected/$1.txt" "$OUT/$1.txt" || bad "$1 finds something else"
}
probe() { # probe <name> <parts>...: builds it, runs its parts at the same time and compares what they find
    # shellcheck disable=SC2086 # the flags are words
    cyrius build $FLAGS "src/$1.cyr" "$OUT/$1$END" > "$OUT/$1.log" 2>&1 || { tail -5 "$OUT/$1.log"; bad "building $1"; }
    ! grep 'warning:' "$OUT/$1.log" | grep -v 'warning: large static data' || bad "warnings in $1"
    local name=$1 part jobs=()
    shift
    for part in "$@"; do
        # shellcheck disable=SC2086 # nothing, or a command
        (cd "$OUT" && $HOW "./$name$END" "$part" 2> "$name.$part.time" > "$name.$part.raw") & jobs+=($!)
    done
    for part in "${jobs[@]}"; do wait "$part" || { cat "$OUT/$name".*.raw; bad "running $name"; }; done
    cat "$OUT/$name".*.raw | tr -d '\r' > "$OUT/$name.txt"
    told "$name"
}
all() { # all <pid>...: waits for all of them
    local i failed=0
    for i in "$@"; do wait "$i" || failed=1; done
    [ $failed -eq 0 ] || exit 1
}
JOBS=()
(probe bones 0) & JOBS+=($!)
(probe feet 0) & JOBS+=($!)
(probe poses 1 2 3) & JOBS+=($!)
(probe heat 1 2 3 4) & JOBS+=($!)
all "${JOBS[@]}"
(cd "$OUT/build" && sha256sum bones-*.glb poses-*.glb poses-*.table heat-*.bin) > "$OUT/files.txt"
told files
if [ "$TARGET" = aarch64 ] || [ "$TARGET" = pe ]; then echo "4 probes find the same on $TARGET, and write the same $(wc -l < "$OUT/files.txt") files"; exit 0; fi

if ! python3 -c 'import numpy' 2> /dev/null; then
    [ -z "${CI:-}" ] || bad "python3 with numpy is needed here"
    echo "SKIPPED: the second calculations, for want of python3 with numpy"
else
    MADE=$OUT/build
    second() { # second <name> <files>...: runs <name>.py
        python3 "$1.py" "${@:2}" > "$OUT/$1.second" 2> "$OUT/$1.second.time" \
            || { cat "$OUT/$1.second"; tail -3 "$OUT/$1.second.time"; bad "the second calculation $1.py"; }
    }
    JOBS=()
    (second skin "$MADE/bones-carried.glb" "$MADE/bones-found.glb") & JOBS+=($!)
    (second judge "$MADE"/poses-{example,2,5,10,14,24}.table) & JOBS+=($!)
    (second heat "$MADE/heat-small.bin" "$MADE/heat-body.bin") & JOBS+=($!)
    all "${JOBS[@]}"
    cat "$OUT"/{skin,judge,heat}.second > "$OUT/second.txt"
    told second
fi
VALIDATOR=${GLTF_VALIDATOR:-$(command -v gltf_validator || true)}
if [ -z "$VALIDATOR" ]; then
    [ -z "${CI:-}" ] || bad "gltf_validator is needed here"
    echo "SKIPPED: no gltf_validator"
else
    for f in "$OUT"/build/bones-*.glb; do
        "$VALIDATOR" -o "$f" > "$OUT/validator.json" 2> /dev/null || bad "Khronos's validator on $f"
        grep -q '"numErrors": 0' "$OUT/validator.json" && grep -q '"numWarnings": 0' "$OUT/validator.json" \
            || bad "Khronos's validator on $f"
    done
    echo "Khronos's validator: no errors, no warnings"
fi
echo "4 probes find what is written in expected/"
