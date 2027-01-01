#!/usr/bin/env python3
"""rename.py: brings a project that was written for ayatsuri 0.8.0 or before to the names of 0.9.0, which stay.

    python3 scripts/rename.py FOLDER                 # says what it would change
    python3 scripts/rename.py FOLDER --write         # changes it

It takes programs (.cyr, .tcyr, .bcyr, .fcyr) and documents (.md, but no CHANGELOG). lib/, dist/ and build/ are left
alone. Lists of steps (.cyml, .toml) need nothing: their words have stayed. Two calls take other numbers now, which no
script can know: the places for that are named at the end. docs/guides/moving-to-0.9.md says the same for people. It can
be run again and again.
"""
import pathlib
import re
import sys

NAMES = {
    "ayatsuri_end": "ayatsuri_bone_end",
    "ayatsuri_cold": "ayatsuri_bone_cold",
    "ayatsuri_find": "ayatsuri_bone_find",
    "ayatsuri_hair_grow": "ayatsuri_hair_comb",
    "ayatsuri_edit_run": "ayatsuri_edit_bind_run",
    "ayatsuri_edit_vertex": "ayatsuri_edit_bind_vertex",
    "ayatsuri_edit_weights": "ayatsuri_edit_bind_weights",
    "ayatsuri_edit_warm": "ayatsuri_edit_bind_warm",
    "ayatsuri_edit_like": "ayatsuri_edit_bind_like",
    "ayatsuri_edit_key": "ayatsuri_edit_key_set",
}
BY_HAND = {
    "ayatsuri_problem": "counts from 1, and no longer from 0",
    "ayatsuri_root": "takes the number of vertices behind `vertices`",
}
OLD = re.compile(r"(?<!\w)(" + "|".join(NAMES) + r")(?!\w)")
HAND = re.compile(r"(?<!\w)(" + "|".join(BY_HAND) + r")\(")


def main():
    """Goes through the folder."""
    if len(sys.argv) not in (2, 3) or not pathlib.Path(sys.argv[1]).is_dir() or sys.argv[2:] not in ([], ["--write"]):
        print("\n".join(line.strip() for line in __doc__.split("\n")[2:4]), file=sys.stderr)
        return 2
    here, many, hand = pathlib.Path(sys.argv[1]), 0, []
    for path in sorted(here.rglob("*")):
        inner = path.relative_to(here)
        if set(inner.parts[:-1]) & {"lib", "dist", "build", ".git"} or path.name == "CHANGELOG.md" or not path.is_file():
            continue
        if path.suffix not in (".cyr", ".tcyr", ".bcyr", ".fcyr", ".md"):
            continue
        text = path.read_bytes().decode("utf-8", "surrogateescape")
        made, n = OLD.subn(lambda m: NAMES[m[1]], text)
        for i, line in enumerate(text.split("\n"), 1):
            for m in HAND.finditer(line):
                hand.append(f"{inner}:{i}: {m[1]} {BY_HAND[m[1]]}")
        if n == 0:
            continue
        many += n
        print(f"{inner}: {n}")
        if sys.argv[2:]:
            path.write_bytes(made.encode("utf-8", "surrogateescape"))
    print(f"{many} names {'changed' if sys.argv[2:] else 'to change'}")
    if hand:
        print("\nto be looked at, unless it is done already:")
        print("\n".join(hand))
    return 0


sys.exit(main())
