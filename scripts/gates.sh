#!/usr/bin/env bash
# gates.sh — every check there is. CI runs this script whole.
#
#   bash scripts/gates.sh                  # everything; logs in build/gates/
#   bash scripts/gates.sh hygiene elf      # some parts
#
# The parts run at the same time: hygiene, elf, bounds, aarch64, pe and fuzz look at the library, files at what it writes
# (the models of tests/files.cyr: the same bytes on every target, Khronos's validator, soorat, and a reader that knows
# only the specification), and probes, probes-aarch64 and probes-pe find again what M0 found (scripts/probes/run.sh). It needs qemu-aarch64 and wine for the
# other targets, python3 with numpy for the second calculations, and Khronos's gltf_validator, on the PATH or in
# $GLTF_VALIDATOR. At home what is missing is skipped by name; with $CI set, as on GitHub, that is a failure.
#
# After them, `same` compares what the suites measured on each target, to the last digit (ADR 0008).
set -u
cd "$(dirname "$0")/.." || exit 2
OUT=build/gates
mkdir -p "$OUT"
export WINEDEBUG=-all

have() { command -v "$1" > /dev/null; }
bad() { echo "FAILED: $*"; exit 1; }
skip() { [ -z "${CI:-}" ] || bad "$* is needed here"; echo "SKIPPED: no $*"; }

part_hygiene() {
    local f
    cyrius deps --verify > "$OUT/deps.log" 2>&1 || { tail -5 "$OUT/deps.log"; bad "cyrius.lock"; }
    for f in src/*.cyr programs/*.cyr tests/*.*cyr tests/soorat/src/*.cyr; do
        cyrius fmt --check "$f" > /dev/null 2>&1 || bad "format of $f"
        # The same as `cyrius audit` asks for: no line is too long, and every function has a comment. The probes are
        # looked at by scripts/probes/run.sh, as they only compile from their own folder.
        ! cyrius lint "$f" 2>&1 | grep -E 'warn line|NOT run' || bad "lint of $f"
        ! cyrius doc --check "$f" 2>&1 | grep 'undocumented:' || bad "a function without a comment in $f"
    done
    # src/lib.cyr and [lib] name the same modules in the same order, and so do src/rig.cyr and [lib.rig].
    listed() { sed -n "/^\[$1\]/,/^\]/s/^    \"\(.*\)\",\$/\1/p" cyrius.cyml; }
    included() { sed -n 's/^include "\(.*\)"$/\1/p' "$1"; }
    diff <(included src/lib.cyr) <(listed lib) || bad "src/lib.cyr and [lib] differ"
    diff <(included src/lib.cyr; included src/rig.cyr | grep -v '^src/lib.cyr$') <(listed 'lib\.rig') \
        || bad "src/rig.cyr and [lib.rig] differ"
    # The tables of expected values are what their scripts write.
    for f in pose clip bind; do
        python3 "tests/reference/$f.py" --check > "$OUT/reference.log" || { cat "$OUT/reference.log"; bad "a table of expected values"; }
    done
    # The examples print what is written beside them.
    for f in docs/examples/*.cyr; do
        cyrius fmt --check "$f" > /dev/null 2>&1 || bad "format of $f"
        # Those that take the second bundle get hisab and katachi in front of it.
        cyrius build --features rig "$f" "$OUT/example" > "$OUT/example.log" 2>&1 || { tail -5 "$OUT/example.log"; bad "building $f"; }
        ! grep 'warning:' "$OUT/example.log" || bad "warnings in $f"
        "$OUT/example" | diff - "${f%.cyr}.out" || bad "$f prints something else"
    done
    cyrius distlib --all --check > "$OUT/dist.log" 2>&1 || { tail -5 "$OUT/dist.log"; bad "dist/ is not current"; }
    cyrius build programs/smoke.cyr "$OUT/smoke" > "$OUT/smoke.log" 2>&1 || { tail -5 "$OUT/smoke.log"; bad "the smoke program"; }
    ! grep 'warning:' "$OUT/smoke.log" || bad "warnings in the smoke program"
    "$OUT/smoke" > /dev/null || bad "running the smoke program"
    # Every link from one of our documents to another file leads somewhere.
    python3 - <<'PY' || bad "a link in a document leads nowhere"
import pathlib, re, sys
wrong = 0
for doc in [*pathlib.Path(".").glob("*.md"), *pathlib.Path("docs").rglob("*.md"), *pathlib.Path("scripts").glob("*/*.md")]:
    if doc.name == "template.md":
        continue
    for to in re.findall(r"\]\(([^)\s]+)\)", doc.read_text()):
        path, _, spot = to.partition("#")
        if "://" in to or path.startswith("../../security"):
            continue
        there = doc.parent / path if path else doc
        if not there.exists():
            print(f"{doc}: {to}")
            wrong += 1
        elif spot and there.suffix == ".md":
            heads = [re.sub(r"[^\w\- ]", "", h.lower()).strip().replace(" ", "-")
                     for h in re.findall(r"^#+ (.*)$", there.read_text(), re.M)]
            if spot not in heads:
                print(f"{doc}: {to}")
                wrong += 1
sys.exit(wrong > 0)
PY
}

suites() { # suites <name> [flags...]: every suite at the same time, each with a log of its own
    local name=$1 dir="$OUT/$1" f jobs=() names=() i
    shift
    rm -rf "$dir"                                    # a suite that is gone must not be counted
    mkdir -p "$dir"
    : > "$OUT/$name.told"
    for f in tests/*.tcyr; do
        cyrius test "$@" "$f" > "$dir/$(basename "$f" .tcyr).log" 2>&1 & jobs+=($!)
        names+=("$(basename "$f" .tcyr)")
    done
    for i in "${!jobs[@]}"; do
        wait "${jobs[$i]}" || { grep -E 'FAIL|error' "$dir/${names[$i]}.log" | head -10; bad "${names[$i]} on $name"; }
        grep -q 'passed, 0 failed (' "$dir/${names[$i]}.log" || { tail -5 "$dir/${names[$i]}.log"; bad "${names[$i]} didn't run on $name"; }
        ! grep 'warning:' "$dir/${names[$i]}.log" || bad "warnings in ${names[$i]} on $name"
        { echo "${names[$i]}"; tr -d '\r' < "$dir/${names[$i]}.log" | grep -E '^    .*: '; } >> "$OUT/$name.told"
    done
    cat "$dir"/*.log | tr -d '\r' | awk '/^[0-9]+ passed, [0-9]+ failed \([0-9]+ total\)/ { s += $1 } END { print s " checks" }'
}
part_elf() { suites elf; }
part_bounds() { suites bounds --bounds; }
part_aarch64() { if have qemu-aarch64; then suites aarch64 --aarch64; else skip qemu-aarch64; fi; }

# A Wine for one part, made once, with a server that stays until the part ends. When it leaves between two programs, the
# next one can meet it on its way out, and then says nothing at all. Ubuntu has the server outside of the PATH: until
# 2026-12-29 this found none there, and went well only as long as few programs were started at once.
wine_ready() { # wine_ready <part>
    local at
    for at in "$(command -v wineserver)" /usr/lib/wine/wineserver64 /usr/lib/wine/wineserver; do
        [ ! -x "$at" ] || break
    done
    [ -x "$at" ] || bad "there is a wine, but no wineserver"
    export WINESERVER="$at" WINEPREFIX="$PWD/$OUT/wine-$1"
    [ -f "$WINEPREFIX/system.reg" ] || { mkdir -p "$WINEPREFIX" && wine wineboot -i > /dev/null 2>&1; }
    "$WINESERVER" -w
    "$WINESERVER" -p
    trap '"$WINESERVER" -k' EXIT
}
part_pe() { if have wine; then wine_ready pe; suites pe --win; else skip wine; fi; }
part_fuzz() {
    cyrius fuzz --poison tests > "$OUT/fuzz.log" 2>&1 || { tail -5 "$OUT/fuzz.log"; bad "fuzzing"; }
    ! grep 'warning:' "$OUT/fuzz.log" || bad "warnings in the fuzzers"
    grep -oE 'fuzz: [a-z0-9].*' "$OUT/fuzz.log" | sed 's/fuzz: //'
}
# The sample models on one target: samples <name> <how to run> [flags...]. A program for Windows is found by its name.
samples() {
    local dir="$OUT/files/$1" how=$2
    shift 2
    rm -rf "$dir"
    mkdir -p "$dir"
    cyrius build --features rig "$@" tests/files.cyr "$dir.exe" > "$dir.log" 2>&1 || { tail -5 "$dir.log"; return 1; }
    ! grep 'warning:' "$dir.log" || return 1
    # shellcheck disable=SC2086 # nothing, or a command
    (cd "$dir" && $how "../$(basename "$dir").exe") > "$dir.said" 2>&1 || { cat "$dir.said"; return 1; }
    (cd "$dir" && sha256sum -- * | sort -k 2) > "$dir.sums"
}
part_files() {
    local validator=${GLTF_VALIDATOR:-$(command -v gltf_validator || true)} jobs=() names=(elf) t n
    mkdir -p "$OUT/files"
    samples elf "" & jobs+=($!)
    if have qemu-aarch64; then samples aarch64 qemu-aarch64 --aarch64 & jobs+=($!); names+=(aarch64); else skip qemu-aarch64; fi
    if have wine; then wine_ready files; samples pe wine --win & jobs+=($!); names+=(pe); else skip wine; fi
    for t in "${jobs[@]}"; do wait "$t" || bad "the sample models"; done
    n=$(find "$OUT/files/elf" -name '*.txt' | wc -l)
    for t in "${names[@]}"; do diff "$OUT/files/elf.sums" "$OUT/files/$t.sums" || bad "the bytes of the sample models on $t"; done
    echo "$n models with bones, the same bytes on: ${names[*]}"
    python3 tests/reference/judge.py "$OUT/files/elf" 2> "$OUT/files/judge.log" || bad "what the files say"
    # soorat's loader is in a bundle that has its core in it as well, so its reader is a program with a manifest of its own.
    (cd tests/soorat && { cyrius deps --verify || cyrius deps; } && cyrius build src/read.cyr build/read) > "$OUT/files/read.log" 2>&1 \
        || { tail -5 "$OUT/files/read.log"; bad "building the reader with soorat"; }
    ! grep 'warning:' "$OUT/files/read.log" || bad "warnings in the reader with soorat"
    (cd "$OUT/files/elf" && for t in *.txt; do echo "${t%.txt}"; done | xargs ../../../../tests/soorat/build/read) || bad "what soorat reads"
    if [ -z "$validator" ]; then skip gltf_validator; return; fi
    for t in "$OUT"/files/elf/*.glb; do
        "$validator" -o "$t" > "$t.json" 2> /dev/null || bad "Khronos's validator on $t"
        grep -q '"numErrors": 0' "$t.json" && grep -q '"numWarnings": 0' "$t.json" || bad "Khronos's validator on $t"
    done
    echo "Khronos's validator: no errors, no warnings"
}
part_probes() { bash scripts/probes/run.sh elf; }
part_probes-aarch64() { if have qemu-aarch64; then bash scripts/probes/run.sh aarch64; else skip qemu-aarch64; fi; }
part_probes-pe() { if have wine; then wine_ready probes; bash scripts/probes/run.sh pe; else skip wine; fi; }

PARTS=("$@")
[ $# -gt 0 ] || PARTS=(hygiene elf bounds aarch64 pe fuzz files probes probes-aarch64 probes-pe)
cyrius deps --features rig > "$OUT/resolve.log" 2>&1 || { tail -5 "$OUT/resolve.log"; exit 1; }
if [[ " ${PARTS[*]} " == *" probes"* ]]; then        # once for the three of them, which share its lib/
    (cd scripts/probes && cyrius deps) > "$OUT/resolve-probes.log" 2>&1 || { tail -5 "$OUT/resolve-probes.log"; exit 1; }
fi
PIDS=()
for p in "${PARTS[@]}"; do
    declare -F "part_$p" > /dev/null || { echo "gates.sh: there is no part '$p'" >&2; exit 2; }
    ("part_$p") > "$OUT/$p.out" 2>&1 &
    PIDS+=($!)
done
FAILED=0
RAN=" ${PARTS[*]} "
for i in "${!PARTS[@]}"; do
    if wait "${PIDS[$i]}"; then echo "=== ${PARTS[$i]}: ok"; else
        echo "=== ${PARTS[$i]}: FAILED"
        FAILED=1
        # On GitHub also as a note on the run, which can be read without signing in; the log can't.
        [ -z "${GITHUB_ACTIONS:-}" ] || echo "::error title=${PARTS[$i]}::$(tail -12 "$OUT/${PARTS[$i]}.out" | tr -d '\r' | sed 's/%/%25/g' | sed ':a;N;$!ba;s/\n/%0A/g')"
    fi
    sed 's/^/    /' "$OUT/${PARTS[$i]}.out"
done
# Every number that a suite measured, on every target that ran just now.
for t in bounds aarch64 pe; do
    [[ $RAN == *" elf "* && $RAN == *" $t "* ]] || continue
    ! grep -q SKIPPED "$OUT/$t.out" || continue
    if [ -s "$OUT/elf.told" ] && diff "$OUT/elf.told" "$OUT/$t.told" > "$OUT/$t.diff"; then
        echo "=== same on $t: $(grep -c '^    ' "$OUT/$t.told") numbers, to the last digit"
    else
        echo "=== same on $t: FAILED"
        [ -z "${GITHUB_ACTIONS:-}" ] || echo "::error title=same on $t::$(head -5 "$OUT/$t.diff" | sed ':a;N;$!ba;s/\n/%0A/g')"
        head -5 "$OUT/$t.diff"
        FAILED=1
    fi
done
exit $FAILED
