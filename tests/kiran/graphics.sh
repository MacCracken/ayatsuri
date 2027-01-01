#!/usr/bin/env bash
# Puts together a program of this folder that draws on a graphics card, as a game on kiran is:
#
#     tests/kiran/graphics.sh <name> <where it goes>         # src/<name>.cyr, with a mabda_main in the place of main
#
# Such a program is an object that is linked with mabda's C starter and its graphics library, wgpu-native; `cyrius build`
# alone can't do that (mabda's docs/stdlib-integration.md). Needed are gcc, objcopy, git and python3, and mabda beside this
# repository, or where $MABDA says, with its library: mabda's deps/fetch-wgpu.sh gets it. What the program stands on
# comes from cyrius.cyml, with the feature `card`. Where there is no library it ends with 77.
set -euo pipefail
name=$1 out=$(realpath -m "$2")
cd "$(dirname "$0")"
mabda=$(realpath "${MABDA:-../../../mabda}")
library="$mabda/deps/wgpu-native"
[ -f "$library/lib/libwgpu_native.a" ] || { echo "graphics.sh: no $library/lib/libwgpu_native.a: run mabda's deps/fetch-wgpu.sh" >&2; exit 77; }
mkdir -p build "$(dirname "$out")"
[ -f lib/mabda.cyr ] || cyrius deps --features card > "$out.log" 2>&1 || { tail -5 "$out.log" >&2; exit 1; }
for one in ../../dist/ayatsuri.cyr ../tell.cyr; do   # at once, as somebody else may be reading it
    cp "$one" "build/$$.part"
    mv "build/$$.part" "build/$(basename "$one")"
done
starter="build/starter"
tag=$(sed -n '/^\[deps.mabda\]/,/^$/s/^tag = "\(.*\)"/\1/p' cyrius.cyml)
git -C "$mabda" show "$tag:deps/wgpu_main.c" > "$starter.c"
gcc -c "$starter.c" -I"$mabda/deps" -I"$library/include" -O2 -o "$starter.o"
python3 - "$name" > "$out.unit.cyr" <<'PY'
import re, sys
text = open("cyrius.cyml", encoding="utf-8").read()
leaves = re.findall(r'"([^"]+)"', re.search(r"^stdlib = \[(.*?)\]", text, re.S | re.M).group(1))
print("object;")
for leaf in dict.fromkeys(leaves + ["mmap", "dynlib", "sakshi", "tagged", "chrono", "thread_local", "assert"]):
    print(f'include "lib/{leaf}.cyr"')
for one in ("lib/hisab", "lib/sankoch-zlib", "lib/chitra", "lib/kiran", "lib/raasta", "lib/kiran-navigation",
            "lib/soorat-gpu-gltf", "lib/kiran-models", "lib/kiran-card_kiran-rendering", "lib/mabda-wlclient", "build/ayatsuri"):
    print(f'include "{one}.cyr"')
print(f'include "src/{sys.argv[1]}.cyr"')
PY
cycc < "$out.unit.cyr" > "$out.o" 2> "$out.log" || { grep -v '^note' "$out.log" | head -30 >&2; exit 1; }
# These have the names of functions in C's library, which the graphics library calls.
objcopy -L memcpy -L memset -L memchr -L strlen -L strchr -L strstr -L memeq -L atoi -L print_num -L println "$out.o"
gcc "$starter.o" "$out.o" "$library/lib/libwgpu_native.a" -lpthread -ldl -lm -o "$out"
