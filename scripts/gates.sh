#!/usr/bin/env bash
# gates.sh — every check there is. CI runs this script, a section on a machine.
#
#   bash scripts/gates.sh                  # everything; logs in build/gates/
#   bash scripts/gates.sh x86_64           # a section
#   bash scripts/gates.sh hygiene suites   # some parts
#
# The sections, each of which stands alone:
#
#   sources    hygiene: format, comments, links, examples, dist/, what is frozen, and the tables of expected values
#   x86_64     suites, files, probes, kiran, clothes, guides
#   checked    bounds, fuzz: x86_64 once more with checked arrays, and the fuzzers with poisoned memory
#   aarch64    suites-aarch64, files-aarch64, probes-aarch64, kiran-aarch64: as they are on a machine of that kind, by
#              qemu elsewhere
#   windows    suites-windows, files-windows, probes-windows, kiran-windows: by wine
#   same       every number that the suites measured, and every file that the models wrote, is the same on each target
#              to the last digit (ADR 0008). On its own it compares what is in build/gates/same
#
# And a part by its name, as it needs more: a graphics card, gcc and mabda beside this repository:
#
#   screen     a figure that the card bends by its bones against the same one, bent here (tests/kiran/src/screen.cyr)
#
# The parts of all sections run at the same time. `files` is what the library writes: the models of tests/files.cyr and
# of docs/examples/models, and two figures with hair that tawami moves (tests/hair), with Khronos's validator, soorat,
# and readers that know only the specification. `probes` find again what M0 found (scripts/probes/run.sh), `kiran` is a
# small game with kiran's released bundles (tests/kiran), `clothes` a person who walks and runs in a cape of tawami's
# (tests/others), and `guides` are the examples of the README and the guides, which have to compile without a warning and
# do what they say (scripts/guides.py, tests/guides). It needs qemu-aarch64 and wine for the other targets, python3
# with numpy for the second calculations, and Khronos's gltf_validator, on the PATH or in $GLTF_VALIDATOR. At home what
# is missing is skipped by name; with $CI set, as on GitHub, that is a failure. $CORES says how many programs of a part
# run at the same time, when that is to be other than the number of processors, and $TOGETHER how many parts, when it is
# to be fewer than all: TOGETHER=3 CORES=4 on a machine that others work on as well.
set -u
cd "$(dirname "$0")/.." || exit 2
OUT=build/gates
SAME=$OUT/same                                       # what `same` compares: <target>.told and <target>.sums
mkdir -p "$SAME"
export WINEDEBUG=-all
CORES=${CORES:-$(nproc)}
# How a program for aarch64 is made and run: as it is on such a machine, and by qemu on any other.
ARM=qemu-aarch64
ARM_FLAGS=(--aarch64)
if [ "$(uname -m)" = aarch64 ]; then ARM=""; ARM_FLAGS=(); fi

have() { command -v "$1" > /dev/null; }
bad() { echo "FAILED: $*"; exit 1; }
skip() { [ -z "${CI:-}" ] || bad "$* is needed here"; echo "SKIPPED: no $*"; }

arm_ready() { [ -z "$ARM" ] || have "$ARM"; }

each() { # each <function> <things>...: the function for every thing, $CORES of them at the same time
    local what=$1 one jobs=() failed=0
    shift
    for one in "$@"; do
        while [ "$(jobs -rp | wc -l)" -ge "$CORES" ]; do wait -n; done
        "$what" "$one" & jobs+=($!)
    done
    for one in "${jobs[@]}"; do wait "$one" || failed=1; done
    [ $failed -eq 0 ] || exit 1
}

# ── the sources ─────────────────────────────────────────────────────────────────────────────────────────────────────

clean() { # clean <file>: what `cyrius audit` asks for: its form, no line too long, and a comment for every function
    cyrius fmt --check "$1" > /dev/null 2>&1 || bad "format of $1"
    ! cyrius lint "$1" 2>&1 | grep -E 'warn line|NOT run' || bad "lint of $1"
    ! cyrius doc --check "$1" 2>&1 | grep 'undocumented:' || bad "a function without a comment in $1"
}
formed() { # formed <file>: the same for a program of kiran's, which only compiles from its own folder
    cyrius fmt --check "$1" > /dev/null 2>&1 || bad "format of $1"
    ! LC_ALL=C.UTF-8 grep -nE '^.{121}' "$1" || bad "a line that is too long in $1"
    ! cyrius doc --check "$1" 2>&1 | grep 'undocumented:' || bad "a function without a comment in $1"
}
example() { # example <file>: it prints what is written beside it
    local made
    made="$OUT/example-$(basename "$1" .cyr)"
    cyrius fmt --check "$1" > /dev/null 2>&1 || bad "format of $1"
    # Those that take the second bundle get hisab, katachi and sharira in front of it.
    cyrius build --features rig "$1" "$made" > "$made.log" 2>&1 || { tail -5 "$made.log"; bad "building $1"; }
    ! grep 'warning:' "$made.log" || bad "warnings in $1"
    "$made" | diff - "${1%.cyr}.out" || bad "$1 prints something else"
}
table() { # table <script>: the table of expected values is what it writes
    local said
    said="$OUT/table-$(basename "$1").log"
    python3 "$1" --check > "$said" || { cat "$said"; bad "a table of expected values"; }
}
part_hygiene() {
    cyrius deps --verify > "$OUT/deps.log" 2>&1 || { tail -5 "$OUT/deps.log"; bad "cyrius.lock"; }
    # The probes are looked at by scripts/probes/run.sh, as they only compile from their own folder.
    each clean src/*.cyr programs/*.cyr tests/*.*cyr tests/soorat/src/*.cyr docs/examples/models/*.cyr
    each formed tests/kiran/src/*.cyr tests/others/src/*.cyr tests/hair/src/*.cyr tests/guides/*.cyr
    # src/lib.cyr and [lib] name the same modules in the same order, and so do src/rig.cyr and [lib.rig].
    listed() { sed -n "/^\[$1\]/,/^\]/s/^    \"\(.*\)\",\$/\1/p" cyrius.cyml; }
    included() { sed -n 's/^include "\(.*\)"$/\1/p' "$1"; }
    diff <(included src/lib.cyr) <(listed lib) || bad "src/lib.cyr and [lib] differ"
    diff <(included src/lib.cyr; included src/rig.cyr | grep -v '^src/lib.cyr$') <(listed 'lib\.rig') \
        || bad "src/rig.cyr and [lib.rig] differ"
    each table tests/reference/{pose,clip,bind,reach,mix,fade}.py
    each example docs/examples/*.cyr
    cyrius distlib --all --features rig --check > "$OUT/dist.log" 2>&1 || { tail -5 "$OUT/dist.log"; bad "dist/ is not current"; }
    cyrius build programs/smoke.cyr "$OUT/smoke" > "$OUT/smoke.log" 2>&1 || { tail -5 "$OUT/smoke.log"; bad "the smoke program"; }
    ! grep 'warning:' "$OUT/smoke.log" || bad "warnings in the smoke program"
    "$OUT/smoke" > /dev/null || bad "running the smoke program"
    # What is frozen stays until 2.0.0 (docs/adr/0036-what-is-frozen.md).
    cyrius build --features rig tests/frozen.cyr "$OUT/frozen" > "$OUT/frozen.log" 2>&1 || { tail -5 "$OUT/frozen.log"; bad "building tests/frozen.cyr"; }
    python3 scripts/frozen.py "$OUT/frozen" || bad "docs/frozen.txt and the code differ: what is in it stays until 2.0.0"
    # No public call escapes the fuzzers. ayatsuri_main reads a command line, and `files` tries it with wrong ones.
    python3 - <<'PY' || bad "a public call that no fuzzer makes"
import pathlib, re, sys
calls = set(re.findall(r"^fn (ayatsuri_\w+)\(", "\n".join(p.read_text() for p in pathlib.Path("src").glob("*.cyr")), re.M))
with_it = [*pathlib.Path("tests").glob("*.fcyr"), pathlib.Path("tests/state.cyr"), pathlib.Path("tests/loaded.cyr")]
made = set(re.findall(r"\b(ayatsuri_\w+)\(", "\n".join(re.sub(r"^\s*#.*$", "", p.read_text(), flags=re.M) for p in with_it)))
left = sorted(calls - made - {"ayatsuri_main"})
print(*left, sep="\n", end="\n" if left else "")
sys.exit(len(left) > 0)
PY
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

# ── the suites ──────────────────────────────────────────────────────────────────────────────────────────────────────

suites() { # suites <target> [flags...]: every suite, each with a log of its own
    local target=$1 dir="$OUT/$1" f
    shift
    local flags=("$@")
    rm -rf "${dir:?}"                                # a suite that is gone must not be counted
    mkdir -p "$dir"
    suite() {
        local log name
        name=$(basename "$1" .tcyr)
        log="$dir/$name.log"
        cyrius test "${flags[@]}" "$1" > "$log" 2>&1 || { grep -E 'FAIL|error' "$log" | head -10; bad "$name on $target"; }
        grep -q 'passed, 0 failed (' "$log" || { tail -5 "$log"; bad "$name didn't run on $target"; }
        ! grep 'warning:' "$log" || bad "warnings in $name on $target"
    }
    each suite tests/*.tcyr
    for f in "$dir"/*.log; do
        basename "$f" .log
        tr -d '\r' < "$f" | grep -E '^    .*: '
    done > "$SAME/$target.told"
    cat "$dir"/*.log | tr -d '\r' | awk '/^[0-9]+ passed, [0-9]+ failed \([0-9]+ total\)/ { s += $1 } END { print s " checks" }'
}
part_suites() { suites elf; }
part_bounds() { suites bounds --bounds; }
part_suites-aarch64() { if arm_ready; then suites aarch64 "${ARM_FLAGS[@]}"; else skip "$ARM"; fi; }

# A Wine for one part, made once, with a server that stays until the part ends. When it leaves between two programs, the
# next one can meet it on its way out, and then says nothing at all. Distributions keep the server in different places,
# most of them outside of the PATH (Ubuntu 24.04: /usr/lib/wine/wineserver64, 26.04: /usr/lib/x86_64-linux-gnu/wine). Where
# none is found, a program that waits for input keeps it.
wineserver_find() {
    command -v wineserver || find /usr/lib /usr/lib64 /usr/libexec /opt -name 'wineserver*' -type f -perm -u+x 2> /dev/null | sort | head -1
}
wine_ready() { # wine_ready <part>
    local server
    export WINEPREFIX="$PWD/$OUT/wine-$1"
    [ -f "$WINEPREFIX/system.reg" ] || { mkdir -p "$WINEPREFIX" && wine wineboot -i > /dev/null 2>&1; }
    server=$(wineserver_find)
    if [ -n "$server" ]; then
        export WINESERVER="$server"
        "$WINESERVER" -w
        "$WINESERVER" -p
        trap '"$WINESERVER" -k' EXIT
    else
        echo "no wineserver found: a waiting program keeps it"
        rm -f "$WINEPREFIX/wait"
        mkfifo "$WINEPREFIX/wait"
        exec 9<> "$WINEPREFIX/wait"                  # nobody writes into it, and it doesn't end
        wine cmd /c "set /p x=" <&9 > /dev/null 2>&1 &
        WINE_WAITS=$!
        trap 'kill "$WINE_WAITS" 2> /dev/null' EXIT
        sleep 3
    fi
}
part_suites-windows() { if have wine; then wine_ready pe; suites pe --win; else skip wine; fi; }
part_fuzz() {
    cyrius fuzz --poison tests > "$OUT/fuzz.log" 2>&1 || { tail -5 "$OUT/fuzz.log"; bad "fuzzing"; }
    ! grep 'warning:' "$OUT/fuzz.log" || bad "warnings in the fuzzers"
    grep -oE 'fuzz: [a-z0-9].*' "$OUT/fuzz.log" | sed 's/fuzz: //'
}
# ── what the library writes ─────────────────────────────────────────────────────────────────────────────────────────

# The sample models on one target: samples <name> <how to run> [flags...]. A program for Windows is found by its name.
samples() {
    local dir="$OUT/files/$1" how=$2
    shift 2
    rm -rf "${dir:?}"
    mkdir -p "$dir"
    cyrius build --features rig "$@" tests/files.cyr "$dir.exe" > "$dir.log" 2>&1 || { tail -5 "$dir.log"; return 1; }
    ! grep 'warning:' "$dir.log" || return 1
    # shellcheck disable=SC2086 # nothing, or a command
    (cd "$dir" && $how "../$(basename "$dir").exe") > "$dir.said" 2>&1 || { cat "$dir.said"; return 1; }
    cyrius build --features rig "$@" tests/warmth.cyr "$dir.warmth.exe" > "$dir.log" 2>&1 || { tail -5 "$dir.log"; return 1; }
    ! grep 'warning:' "$dir.log" || return 1
    # shellcheck disable=SC2086 # nothing, or a command
    (cd "$dir" && $how "../$(basename "$dir").warmth.exe") > "$dir.said" 2>&1 || { cat "$dir.said"; return 1; }
    commands "$dir" "$how" "$@" || return 1
    arm "$dir" "$how" "$@" || return 1
    horse "$dir" "$how" "$@" || return 1
    cyrius build --features rig "$@" tests/play.cyr "$dir.play.exe" > "$dir.log" 2>&1 || { tail -5 "$dir.log"; return 1; }
    ! grep 'warning:' "$dir.log" || return 1
    person "$dir" "$how" "$@" || return 1
    window "$dir" "$how" "$@" || return 1
    lists "$dir" "$how" "$@" || return 1
    hair "$dir" "$how" "$@" || return 1
    loads "$dir" "$how" "$@" || return 1
    mkdir -p "$dir/play"
    # shellcheck disable=SC2086 # nothing, or a command
    (cd "$dir/play" && $how "../../$(basename "$dir").play.exe") > "$dir.said" 2>&1 || { cat "$dir.said"; echo "the person who walks"; return 1; }
    (cd "$dir" && find . -type f -exec sha256sum -- {} + | sort -k 2) > "$SAME/$(basename "$dir").sums"
}
# The commands of a model, by way of the cart with its rider: into the folder "$dir/cart".
commands() { # commands <dir> <how to run> [flags...]
    local dir=$1 how=$2 one
    shift 2
    mkdir -p "$dir/cart"
    cyrius build --features rig "$@" docs/examples/models/cart.cyr "$dir.cart.exe" > "$dir.log" 2>&1 || { tail -5 "$dir.log"; return 1; }
    ! grep 'warning:' "$dir.log" || return 1
    for one in "build cart.glb" "build sampled.glb --sampled 60" "build plain.glb --plain" "pose duck 0.05 pose.glb" "film duck 6 film" \
        "table two.cyr --set pictures=2" "table five.cyr --set pictures=5" "check --set pictures=5"; do
        # shellcheck disable=SC2086 # the options are words
        (cd "$dir/cart" && $how "../../$(basename "$dir").cart.exe" $one) > "$dir.said" 2>&1 || { echo "cart $one"; cat "$dir.said"; return 1; }
    done
    # What `check` says about a sleeve with each of the mistakes that a rig can have, and about one with none.
    cyrius build --features rig "$@" tests/broken.cyr "$dir.broken.exe" > "$dir.log" 2>&1 || { tail -5 "$dir.log"; return 1; }
    for one in 0 1 2 3 4 5; do
        echo "mistake $one"
        # shellcheck disable=SC2086 # nothing, or a command
        $how "$dir.broken.exe" check --set mistake=$one
        echo "exit code $?"
        # shellcheck disable=SC2086
        $how "$dir.broken.exe" check --json --set mistake=$one
    done 2> /dev/null | tr -d '\r' > "$dir/broken.out"
}
# A model of docs/examples/models: what it says to each of the command lines in ORDERS, and its files, into "$dir/<model>".
sample() { # sample <dir> <how to run> <model> [flags...]
    local dir=$1 how=$2 model=$3 one
    shift 3
    mkdir -p "$dir/$model"
    cyrius build --features rig "$@" "docs/examples/models/$model.cyr" "$dir.$model.exe" > "$dir.log" 2>&1 || { tail -5 "$dir.log"; return 1; }
    ! grep 'warning:' "$dir.log" || return 1
    for one in "${ORDERS[@]}"; do
        # shellcheck disable=SC2086 # the options are words
        (cd "$dir/$model" && $how "../../$(basename "$dir").$model.exe" $one)
    done 2>&1 | grep -v '^[0-9a-f:]*fixme' | tr -d '\r' > "$dir/$model.out"
}
# The arm with elbow and wrist, with and without the bones that help.
arm() {
    local ORDERS=("check" "check --set help=0" "build arm.glb" "build straight.glb --sampled 60" "pose bend 1.5 bent.glb" "pose bend 1.5 without.glb --set help=0")
    sample "$1" "$2" arm "${@:3}"
}
# The horse with its four gaits, and a small one.
horse() {
    local ORDERS=("check" "build horse.glb" "pose gallop 0.2 gallop.glb" "build pony.glb --set hip=0.9")
    sample "$1" "$2" horse "${@:3}"
}
# The person who walks, runs and waves: one command line without a word.
person() {
    local ORDERS=("")
    sample "$1" "$2" person "${@:3}"
}
# What stands in for a window: the same.
window() {
    local ORDERS=("")
    sample "$1" "$2" window "${@:3}"
}
# The two figures with hair that tawami moves: one with a ponytail, and one whose loose hair is combed by a list. What
# they measure is compared as well. A game reads the second one's file.
hair() { # hair <dir> <how to run> [flags...]
    local dir=$1 how=$2 one
    shift 2
    hairy() { # hairy <folder> <program> <log> <its words...>: it runs, and has nothing to say against itself
        local at=$1 exe=$2 log=$3
        shift 3
        # shellcheck disable=SC2086 # nothing, or a command
        (cd "$dir/$at" && $how "../../$(basename "$dir").$exe.exe" "$@") 2> /dev/null | tr -d '\r' > "$dir/$at/$log"
        grep -q 'passed, 0 failed (' "$dir/$at/$log" || { grep -E 'FAIL|passed' "$dir/$at/$log"; echo "$exe $*"; return 1; }
    }
    for one in ponytail loose; do
        mkdir -p "$dir/$one"
        OUT="$PWD/$dir.$one.exe" tests/hair/build.sh "$one" --dce "$@" > "$dir.$one.log" 2>&1 || { tail -5 "$dir.$one.log"; return 1; }
        ! grep 'warning:' "$dir.$one.log" || return 1
        hairy "$one" "$one" said || return 1
    done
    OUT="$PWD/$dir.hair.exe" tests/others/build.sh hair --dce "$@" > "$dir.hair.log" 2>&1 || { tail -5 "$dir.hair.log"; return 1; }
    ! grep 'warning:' "$dir.hair.log" || return 1
    hairy loose hair game loose.glb loose.roots
}
# What the bones of two files are called, by way of soorat, into "$dir/names.out"; and eight threads that move figures of
# one rig, each to the same bits as alone, into "$dir/threads.out".
loads() { # loads <dir> <how to run> [flags...]
    local dir=$1 how=$2 one
    shift 2
    for one in names threads; do
        OUT="$PWD/$dir.$one.exe" tests/others/build.sh $one --dce "$@" > "$dir.$one.log" 2>&1 || { tail -5 "$dir.$one.log"; return 1; }
        ! grep 'warning:' "$dir.$one.log" || return 1
        # shellcheck disable=SC2086 # nothing, or a command
        (cd "$dir" && $how "../$(basename "$dir").$one.exe" horse/horse.glb person/person.glb) 2> /dev/null | tr -d '\r' > "$dir/$one.out"
        grep -q 'passed, 0 failed (' "$dir/$one.out" || { grep -E 'FAIL|passed' "$dir/$one.out"; echo "$one"; return 1; }
    done
}
# The same names, read from the files themselves.
names_right() { # names_right <dir>
    python3 - "$1" <<'PY'
import json, pathlib, struct, sys
here, want = pathlib.Path(sys.argv[1]), []
for one in ("horse", "person"):
    data = (here / one / f"{one}.glb").read_bytes()
    doc = json.loads(data[20:20 + struct.unpack_from("<I", data, 12)[0]])
    want += [doc["nodes"][j]["name"] for j in doc["skins"][0]["joints"]]
got = [line[6:] for line in (here / "names.out").read_text().splitlines() if line.startswith("name: ")]
if got != want:
    sys.exit(f"the names of bones: {got}, and the files say {want}")
print(f"{len(got)} bones of two files have the names that the files give them")
PY
}
# The loose hair swings while its figure looks around, and while it walks: on this machine only, as it takes a while.
swings() { # swings <dir>
    local one
    for one in look walk; do (cd "$1/loose" && "../../$(basename "$1").loose.exe" $one > "../../$one.said" 2>&1) & done
    wait
    for one in look walk; do
        grep -q 'passed, 0 failed (' "$1/../$one.said" || { grep -E 'FAIL|passed' "$1/../$one.said"; echo "loose hair: $one"; return 1; }
    done
    echo "300 loose strands swing through two movements, and none is in the figure"
}
# What a window saves: a list of random changes as CYML, as TOML and as a program. The first two are read again here.
lists() { # lists <dir> <how to run> [flags...]
    local dir=$1 how=$2 one
    shift 2
    mkdir -p "$dir/lists"
    cyrius build --features rig "$@" tests/lists.cyr "$dir.lists.exe" > "$dir.log" 2>&1 || { tail -5 "$dir.log"; return 1; }
    ! grep 'warning:' "$dir.log" || return 1
    for one in "" "random.cyml cyml.state" "random.toml toml.state"; do
        # shellcheck disable=SC2086 # the options are words
        (cd "$dir/lists" && $how "../../$(basename "$dir").lists.exe" $one) > "$dir.said" 2>&1 || { cat "$dir.said"; echo "lists $one"; return 1; }
    done
    for one in cyml toml; do cmp "$dir/lists/random.state" "$dir/lists/$one.state" || { echo "random.$one makes another rig"; return 1; }; done
}
# The third is compiled here, on this machine, and makes the same rig.
written() { # written <dir>
    local dir=$1 made=$OUT/files/written
    cyrius fmt --check "$dir/lists/random.cyr" > /dev/null 2>&1 || { echo "format of random.cyr"; return 1; }
    sed -e "/^fn written(/{r $dir/lists/random.cyr" -e 'd}' tests/lists.cyr > "$made.cyr"
    cyrius build --features rig "$made.cyr" "$made" > "$dir.log" 2>&1 || { tail -5 "$dir.log"; return 1; }
    ! grep 'warning:' "$dir.log" || return 1
    "$made" - "$made.state" && cmp "$dir/lists/random.state" "$made.state" || { echo "random.cyr makes another rig"; return 1; }
    echo "a list of $(grep -c '^\[\[entries\]\]$' "$dir/lists/random.cyml") random changes makes the same rig as CYML, as TOML and as a program"
}
# What these files have to be, and what the commands refuse.
commands_right() { # commands_right <dir>, on this machine
    local dir=$1 i one exe
    exe="$PWD/$dir.cart.exe"
    [ "$(find "$dir/cart/film" -name '*.glb' | wc -l)" -eq 6 ] || { echo "not six pictures"; return 1; }
    for i in 001 006; do cmp "$dir/cart/film/$i.glb" "$dir/cart/plain.glb" || { echo "picture $i isn't the model at rest"; return 1; }; done
    for i in 002 003 004 005; do ! cmp -s "$dir/cart/film/$i.glb" "$dir/cart/plain.glb" || { echo "picture $i is at rest"; return 1; }; done
    diff docs/examples/models/arm.out "$dir/arm.out" || { echo "what the arm says"; return 1; }
    diff docs/examples/models/horse.out "$dir/horse.out" || { echo "what the horse says"; return 1; }
    diff docs/examples/models/person.out "$dir/person.out" || { echo "what the person says"; return 1; }
    diff docs/examples/models/window.out "$dir/window.out" || { echo "what the window says"; return 1; }
    written "$dir" || return 1
    diff tests/broken.out "$dir/broken.out" || { echo "what check says about a broken rig"; return 1; }
    # katachi's own cart, as it is in its release, has the rider twice: the two ends of the movement have to be those.
    grep -v '^include "src/lib.cyr"' "${CYRIUS_HOME:-$HOME/.cyrius}/deps/katachi/$(sed -n '/^\[deps.katachi\]/,/^$/s/^tag = "\(.*\)"/\1/p' cyrius.cyml)/examples/cart.cyr" \
        > "$OUT/files/katachi-cart.cyr" && cyrius build --features rig "$OUT/files/katachi-cart.cyr" "$OUT/files/katachi-cart" > "$dir.log" 2>&1 \
        && "$OUT/files/katachi-cart" table "$OUT/files/katachi.cyr" > /dev/null || { tail -3 "$dir.log"; echo "katachi's cart"; return 1; }
    cmp "$OUT/files/katachi.cyr" "$dir/cart/two.cyr" || { echo "two riders from one rig aren't those of katachi's example"; return 1; }
    grep -q '^const CART_TRIANGLES = 128;' "$dir/cart/five.cyr" && grep -q '^const CART_MOST = 38;' "$dir/cart/five.cyr" || { echo "five riders"; return 1; }
    python3 scripts/probes/judge.py "$dir/cart/five.cyr" 2> /dev/null | tee "$dir.said" | grep -q ', 0 pixels wrong$' || { cat "$dir.said"; echo "the order of the rows"; return 1; }
    for one in "pose nod 0.1 none.glb" "pose duck 0.5 none.glb" "film nod 6 none" "build no/such/folder/none.glb"; do
        # shellcheck disable=SC2086 # the options are words
        (cd "$dir/cart" && "$exe" $one) > /dev/null 2>&1
        [ $? -eq 1 ] || { echo "cart $one"; return 1; }
    done
    for one in "" "nod" "build" "build a.glb b.glb" "build a.glb --sampled" "build a.glb --sampled 0" "build a.glb --plain --sampled 9" "pose duck" \
        "pose duck now none.glb" "pose duck -1 none.glb" "film duck 1 none" "film duck 6" "film duck 1000 none" "pose duck 0 none.glb --set nod=1" "build a.glb --fast" "check now" "check --fast"; do
        # shellcheck disable=SC2086 # the options are words
        (cd "$dir/cart" && "$exe" $one) > /dev/null 2>&1
        [ $? -eq 2 ] || { echo "a wrong command line: $one"; return 1; }
    done
    [ -z "$(find "$dir/cart" -name 'none*' -o -name 'a.glb')" ] || { echo "a file that shouldn't be there"; return 1; }
    echo "the commands of a model: six pictures of a movement, katachi's two riders from one rig, five in the right order, 5 broken rigs named, and 21 wrong lines refused"
}
part_files-aarch64() {
    arm_ready || { skip "$ARM"; return; }
    samples aarch64 "$ARM" "${ARM_FLAGS[@]}" || bad "the sample models"
    echo "$(wc -l < "$SAME/aarch64.sums") files of the sample models"
}
part_files-windows() {
    have wine || { skip wine; return; }
    wine_ready files
    samples pe wine --win || bad "the sample models"
    echo "$(wc -l < "$SAME/pe.sums") files of the sample models"
}
part_files() {
    local validator=${GLTF_VALIDATOR:-$(command -v gltf_validator || true)} t known
    samples elf "" || bad "the sample models"
    echo "$(find "$OUT/files/elf" -maxdepth 1 -name '*.txt' | wc -l) models with bones"
    commands_right "$OUT/files/elf" || bad "the commands of a model"
    python3 tests/reference/judge.py "$OUT/files/elf" 2> "$OUT/files/judge.log" || bad "what the files say"
    for t in ponytail loose; do python3 tests/reference/judge.py "$OUT/files/elf/$t" 2>> "$OUT/files/judge.log" || bad "what the file $t says"; done
    python3 tests/reference/hair.py "$OUT/files/elf/loose/loose" 2> "$OUT/files/hair.log" || { cat "$OUT/files/hair.log"; bad "the hair, combed a second time"; }
    swings "$OUT/files/elf" || bad "loose hair"
    names_right "$OUT/files/elf" || bad "the names of bones"
    OPENBLAS_NUM_THREADS=${OPENBLAS_NUM_THREADS:-4} python3 tests/reference/warm.py "$OUT/files/elf" 2> "$OUT/files/warm.log" \
        || { cat "$OUT/files/warm.log"; bad "the weights from the shape"; }
    python3 tests/reference/steps.py "$OUT/files/elf/horse/horse.glb" 2> "$OUT/files/steps.log" || { cat "$OUT/files/steps.log"; bad "the feet of the horse"; }
    python3 tests/reference/play.py "$OUT/files/elf/play" 2> "$OUT/files/play.log" || { cat "$OUT/files/play.log"; bad "the person who walks, played a second time"; }
    # soorat's loader is in a bundle that has its core in it as well, so its reader is a program with a manifest of its own.
    (cd tests/soorat && cyrius build src/read.cyr build/read) > "$OUT/files/read.log" 2>&1 \
        || { tail -5 "$OUT/files/read.log"; bad "building the reader with soorat"; }
    ! grep 'warning:' "$OUT/files/read.log" || bad "warnings in the reader with soorat"
    (cd "$OUT/files/elf" && for t in *.txt; do echo "${t%.txt}"; done | xargs ../../../../tests/soorat/build/read) || bad "what soorat reads"
    for t in ponytail loose; do (cd "$OUT/files/elf/$t" && ../../../../../tests/soorat/build/read "$t") || bad "what soorat reads of $t"; done
    if [ -z "$validator" ]; then skip gltf_validator; return; fi
    for t in "$OUT"/files/elf/*.glb "$OUT"/files/elf/ponytail/*.glb "$OUT"/files/elf/loose/*.glb "$OUT"/files/elf/cart/*.glb "$OUT"/files/elf/cart/film/*.glb "$OUT"/files/elf/arm/*.glb "$OUT"/files/elf/horse/*.glb "$OUT"/files/elf/play/*.glb "$OUT"/files/elf/person/*.glb "$OUT"/files/elf/window/*.glb; do
        "$validator" -o "$t" > "$t.json" 2> /dev/null || bad "Khronos's validator on $t"
        # A chunk that it doesn't know is the hair, for which glTF has no words (src/tress.cyr).
        known=0
        [ "${t%/loose/*}" = "$t" ] || [ "${t%.plain.glb}" != "$t" ] || known=1
        [ "$(grep -c GLB_UNKNOWN_CHUNK_TYPE "$t.json")" -eq $known ] || bad "the chunk with hair in $t"
        grep -q '"numErrors": 0' "$t.json" && grep -q "\"numWarnings\": $known," "$t.json" || bad "Khronos's validator on $t"
    done
    echo "Khronos's validator: no errors, and no warnings but for the chunk with hair"
}
# ── in kiran ────────────────────────────────────────────────────────────────────────────────────────────────────────

# A world of kiran on one target, with the sample person in it: scene <name> <how to run> [flags...]. Its parts run at
# the same time, and what they say has to be the same on each target.
SCENES=(alone fades steps strolls walks hurries leads others levels)
scene() {
    local dir="$OUT/kiran/$1" how=$2 one
    shift 2
    rm -rf "${dir:?}"
    mkdir -p "$dir"
    cyrius build --features rig docs/examples/models/person.cyr "$dir/person" > "$dir/person.log" 2>&1 || { tail -5 "$dir/person.log"; return 1; }
    (cd "$dir" && ./person) > /dev/null || return 1
    cyrius build --features rig docs/examples/models/arm.cyr "$dir/arm" > "$dir/person.log" 2>&1 || { tail -5 "$dir/person.log"; return 1; }
    (cd "$dir" && ./arm build arm.glb) > /dev/null || return 1
    OUT="$PWD/$dir/scene.exe" tests/kiran/build.sh scene --dce "$@" > "$dir/scene.log" 2>&1 || { tail -5 "$dir/scene.log"; return 1; }
    ! grep 'warning:' "$dir/scene.log" || return 1
    part() {
        # shellcheck disable=SC2086 # nothing, or a command
        (cd "$dir" && $how ./scene.exe "$1") 2> /dev/null | tr -d '\r' > "$dir/$1.said"
        grep -q 'passed, 0 failed (' "$dir/$1.said" || { grep -E 'FAIL|passed' "$dir/$1.said"; bad "the scene '$1'"; }
    }
    each part "${SCENES[@]}"
    for one in "${SCENES[@]}"; do
        echo "$one"
        cat "$dir/$one.said"
    done > "$SAME/$(basename "$dir").scene"
    awk '/^[0-9]+ passed, [0-9]+ failed \([0-9]+ total\)/ { s += $1 } END { print s " checks in a world of kiran" }' "$SAME/$(basename "$dir").scene"
}
# The same person runs into a ball of impetus's: its capsules are bodies there.
hit() { # hit <name> <how to run> [flags...], after its scene
    local dir="$OUT/kiran/$1" how=$2
    shift 2
    OUT="$PWD/$dir/hit.exe" tests/others/build.sh hit --dce "$@" > "$dir/hit.log" 2>&1 || { tail -5 "$dir/hit.log"; return 1; }
    ! grep 'warning:' "$dir/hit.log" || return 1
    # shellcheck disable=SC2086 # nothing, or a command
    (cd "$dir" && $how ./hit.exe person.glb) 2> /dev/null | tr -d '\r' > "$dir/hit.said"
    grep -q 'passed, 0 failed (' "$dir/hit.said" || { grep -E 'FAIL|passed' "$dir/hit.said"; return 1; }
    cat "$dir/hit.said" >> "$SAME/$(basename "$dir").scene"
    echo "and its capsules hit a ball of impetus's"
}
part_kiran() { { scene elf "" && hit elf ""; } || bad "figures in kiran"; }
part_kiran-aarch64() {
    arm_ready || { skip "$ARM"; return; }
    { scene aarch64 "$ARM" "${ARM_FLAGS[@]}" && hit aarch64 "$ARM" "${ARM_FLAGS[@]}"; } || bad "figures in kiran"
}
part_kiran-windows() {
    have wine || { skip wine; return; }
    wine_ready kiran
    { scene pe wine --win && hit pe wine --win; } || bad "figures in kiran"
}

# Three sample figures on a graphics card: the bones and movements of a file against the plain model of that moment, in
# all but 25 of 10,000 pixels, which is katachi's limit for its approved pictures. Another moment has to differ.
part_screen() {
    local dir="$OUT/screen" code one
    rm -rf "${dir:?}"
    mkdir -p "$dir"
    bash tests/kiran/graphics.sh screen "$dir/screen" > "$dir/build.log" 2>&1
    code=$?
    [ $code -ne 77 ] || { tail -1 "$dir/build.log"; skip "library for a graphics card"; return; }
    [ $code -eq 0 ] || { tail -5 "$dir/build.log"; bad "building what draws"; }
    film() { # film <model> <its file> <what makes the plain one>
        cyrius build --features rig "docs/examples/models/$1.cyr" "$dir/$1" > "$dir/$1.log" 2>&1 || { tail -5 "$dir/$1.log"; bad "building $1"; }
        # shellcheck disable=SC2086 # the options are words
        (cd "$dir" && "./$1" build "$1.glb" && "./$1" $2) > /dev/null || bad "the files of $1"
    }
    film arm "pose bend 1.5 arm.plain.glb" &
    film horse "pose gallop 0.2 horse.plain.glb" &
    film cart "pose duck 0.05 cart.plain.glb" &
    wait
    pixels() { # pixels <model> <movement> <seconds>: how many of 10,000 differ
        (cd "$dir" && timeout -k 3 60 ./screen "$1.glb" "$2" "$3" "$1.plain.glb" "$1.ppm") > "$dir/$1.said" 2>&1
        code=$?
        [ $code -ne 77 ] || { echo 77 > "$dir/none"; echo 0; return; }
        sed -n 's/^\([0-9]*\) of 10,000 pixels differ, and the figure covers [1-9][0-9]*$/\1/p' "$dir/$1.said"
    }
    for one in "arm bend 1.5" "horse gallop 0.2" "cart duck 0.05"; do
        # shellcheck disable=SC2086 # three words
        code=$(pixels $one)
        [ ! -f "$dir/none" ] || { skip "graphics card"; return; }
        [ "${code:-10000}" -le 25 ] || { tail -3 "$dir/${one%% *}.said"; bad "$one looks otherwise on the card"; }
        echo "$one: $code of 10,000 pixels differ"
    done
    [ "$(pixels arm bend 1.4)" -gt 100 ] || bad "another moment of the arm looks the same"
}

# A cape on a person who walks and runs: it stays outside of the figure, by tawami's count and by one of our own.
part_clothes() {
    local dir="$OUT/clothes" one
    rm -rf "${dir:?}"
    mkdir -p "$dir"
    OUT="$PWD/$dir/cape" tests/others/build.sh cape --dce > "$dir/build.log" 2>&1
    [ $? -eq 0 ] || { tail -5 "$dir/build.log"; bad "building the cape"; }
    cyrius build --features rig docs/examples/models/person.cyr "$dir/person" > "$dir/person.log" 2>&1 || { tail -5 "$dir/person.log"; bad "building the person"; }
    (cd "$dir" && ./person) > /dev/null || bad "the person's file"
    for one in carried led; do (cd "$dir" && ./cape person.glb $one > $one.said 2>&1) & done
    wait
    for one in carried led; do
        grep -q 'passed, 0 failed (' "$dir/$one.said" || { grep -E 'FAIL|passed' "$dir/$one.said"; bad "the cape is in the figure"; }
        grep '^    .*metres:' "$dir/$one.said"
    done
}

# ── the guides ──────────────────────────────────────────────────────────────────────────────────────────────────────

# Every example of the README and the guides, word for word, in a program that says what it has to do.
part_guides() {
    local dir="$PWD/$OUT/guides"
    rm -rf "${dir:?}"
    mkdir -p "$dir/person"
    python3 scripts/guides.py "$dir" > "$dir/list" || bad "examples and their programs"
    cyrius build --features rig docs/examples/models/person.cyr "$dir/person/person" > "$dir/person.log" 2>&1 || { tail -5 "$dir/person.log"; bad "building the person"; }
    (cd "$dir/person" && ./person) > /dev/null || bad "the person's file"
    # The other projects have their own libraries, which their build.sh gets, and the bundles that are built here.
    OUT="$dir/other.exe" tests/others/build.sh hair > "$dir/others.log" 2>&1 || { tail -5 "$dir/others.log"; bad "tests/others"; }
    OUT="$dir/other.exe" tests/hair/build.sh ponytail > "$dir/others.log" 2>&1 || { tail -5 "$dir/others.log"; bad "tests/hair"; }
    OUT="$dir/other.exe" tests/kiran/build.sh scene > "$dir/others.log" 2>&1 || { tail -5 "$dir/others.log"; bad "tests/kiran"; }
    guide() { # guide <name>, whose folder is in the list
        local name=$1 where words=() flags=()
        where=$(sed -n "s/^$1 //p" "$dir/list")
        [ "$where" != . ] || flags=(--features rig)
        [ "$name" != a-model-with-commands ] || words=(build cart.glb)
        [ "$where" != tests/others ] || words=(person.glb)
        mkdir -p "$where/build"
        cp "$dir/$name.cyr" "$where/build/guide-$name.cyr"
        (cd "$where" && cyrius build "${flags[@]}" "build/guide-$name.cyr" "$dir/$name.exe") > "$dir/$name.log" 2>&1 || { grep -A3 'error:' "$dir/$name.log" | head -8; bad "the examples of $name don't compile"; }
        rm "$where/build/guide-$name.cyr"
        ! grep -A2 'warning:' "$dir/$name.log" || bad "the compiler warns of the examples of $name"
        mkdir -p "$dir/run/$name/models"
        cp "$dir"/*.cyml "$dir/person/person.glb" "$dir/run/$name/"
        cp "$dir/person/person.glb" "$dir/run/$name/models/guard.glb"
        (cd "$dir/run/$name" && "$dir/$name.exe" "${words[@]}") > "$dir/$name.said" 2>&1 || { grep -E 'FAIL|passed' "$dir/$name.said"; bad "the examples of $name"; }
    }
    local names
    mapfile -t names < <(cut -d ' ' -f 1 "$dir/list")
    each guide "${names[@]}"
    echo "$(grep -hcE '^\s*#@ [0-9f]' tests/guides/*.cyr | awk '{ s += $1 } END { print s }') examples of ${#names[@]} documents do what they say"
}

# ── what M0 found ───────────────────────────────────────────────────────────────────────────────────────────────────

part_probes() { bash scripts/probes/run.sh elf; }
part_probes-aarch64() { if arm_ready; then bash scripts/probes/run.sh aarch64; else skip "$ARM"; fi; }
part_probes-windows() { if have wine; then wine_ready probes; bash scripts/probes/run.sh pe; else skip wine; fi; }

# ── the same everywhere ─────────────────────────────────────────────────────────────────────────────────────────────

# What a target measured (.told) or wrote (.sums), and what a world of kiran said there (.scene), is what x86_64 did. A
# list that isn't there is left out at home.
part_same() {
    local one kind what failed=0
    for one in bounds.told aarch64.told pe.told aarch64.sums pe.sums aarch64.scene pe.scene; do
        kind=${one#*.}
        what="numbers, to the last digit"
        [ "$kind" != sums ] || what="files, to the last byte"
        if [ ! -s "$SAME/elf.$kind" ] || [ ! -s "$SAME/$one" ]; then skip "$one or elf.$kind"; continue; fi
        if diff "$SAME/elf.$kind" "$SAME/$one" > "$OUT/$one.diff"; then
            echo "${one%.*}: $(grep -cE '^    |^[0-9a-f]{64} ' "$SAME/$one") $what"
        else
            echo "FAILED: ${one%.*} differs from x86_64 in its ${what%%,*}"
            head -6 "$OUT/$one.diff"
            failed=1
        fi
    done
    return $failed
}

report() { # report <part> <how it ended>: what it said
    if [ "$2" = 0 ]; then echo "=== $1: ok"; else
        echo "=== $1: FAILED"
        FAILED=1
        # On GitHub also as a note on the run, which can be read without signing in; the log can't.
        [ -z "${GITHUB_ACTIONS:-}" ] || echo "::error title=$1::$(tail -12 "$OUT/$1.out" | tr -d '\r' | sed 's/%/%25/g' | sed ':a;N;$!ba;s/\n/%0A/g')"
    fi
    sed 's/^/    /' "$OUT/$1.out"
}

FAILED=0
PARTS=()
SAME_TOO=0
[ $# -gt 0 ] || set -- sources x86_64 checked aarch64 windows same
for p in "$@"; do
    case $p in
        sources) PARTS+=(hygiene) ;;
        x86_64) PARTS+=(suites files probes kiran clothes guides) ;;
        checked) PARTS+=(bounds fuzz) ;;
        aarch64 | windows) PARTS+=("suites-$p" "files-$p" "probes-$p" "kiran-$p") ;;
        same) SAME_TOO=1 ;;
        *) if declare -F "part_$p" > /dev/null; then PARTS+=("$p"); else echo "gates.sh: there is no section or part '$p'" >&2; exit 2; fi ;;
    esac
done
if [ ${#PARTS[@]} -gt 0 ]; then
    # So that nothing older is compared.
    rm -f build/gates/same/elf.told build/gates/same/bounds.told build/gates/same/aarch64.told build/gates/same/pe.told
    rm -f build/gates/same/elf.sums build/gates/same/aarch64.sums build/gates/same/pe.sums
    rm -f build/gates/same/elf.scene build/gates/same/aarch64.scene build/gates/same/pe.scene
    cyrius deps --features rig > "$OUT/resolve.log" 2>&1 || { tail -5 "$OUT/resolve.log"; exit 1; }
    if [[ " ${PARTS[*]} " == *" probes"* ]]; then    # once for all of them, which share its lib/
        (cd scripts/probes && cyrius deps) > "$OUT/resolve-probes.log" 2>&1 || { tail -5 "$OUT/resolve-probes.log"; exit 1; }
    fi
    # And the projects under tests/ that these parts build, one after the other, as they share a cache as well.
    need() { # need <project> <parts...>: gets its libraries, when one of these parts runs
        local project=$1 one
        shift
        for one in "$@"; do
            [[ " ${PARTS[*]} " == *" $one"* ]] || continue
            (cd "tests/$project" && { cyrius deps --verify || cyrius deps; }) > "$OUT/resolve-$project.log" 2>&1 \
                || { tail -5 "$OUT/resolve-$project.log"; exit 1; }
            return
        done
    }
    need soorat files
    need hair files guides
    need others files kiran clothes guides
    need kiran kiran guides
fi
PIDS=()
for p in "${PARTS[@]}"; do
    while [ "$(jobs -rp | wc -l)" -ge "${TOGETHER:-99}" ]; do wait -n; done
    ("part_$p") > "$OUT/$p.out" 2>&1 &
    PIDS+=($!)
done
for i in "${!PARTS[@]}"; do
    wait "${PIDS[$i]}"
    report "${PARTS[$i]}" $?
done
if [ $SAME_TOO = 1 ]; then
    (part_same) > "$OUT/same.out" 2>&1
    report same $?
fi
exit $FAILED
