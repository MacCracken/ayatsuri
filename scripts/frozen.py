#!/usr/bin/env python3
"""frozen.py: compares docs/frozen.txt, which has a line for everything that stays as it is until 2.0.0, with the code.

    python3 scripts/frozen.py build/frozen           # compares, and names each line that is gone, changed or new
    python3 scripts/frozen.py build/frozen --add     # writes what is new into the file, and nothing else

The word is tests/frozen.cyr, built: it says what lists of steps have in files. The rest is read from the sources, in the
order of cyrius.cyml. What is frozen and what isn't, and why, is in docs/adr/0036-what-is-frozen.md.
"""
import pathlib
import re
import subprocess
import sys

FILE = pathlib.Path("docs/frozen.txt")
# Records whose fields a program may read or set, up to this one. Of all others only the name is promised.
OPEN = {
    "AyatsuriCapsule": "spin",
    "AyatsuriTress": "places",
    "AyatsuriProblem": "error",
    "AyatsuriKeyed": "w",
    "AyatsuriHandle": "level",
    "AyatsuriGait": "when",
}


def bare(text):
    """The code without its comments, in one line."""
    return " ".join(re.sub(r"#.*", "", text).split())


def modules(name):
    """The sources of a bundle, in order."""
    block = re.search(r"^\[" + re.escape(name) + r"\]\nmodules = \[\n(.*?)^\]", pathlib.Path("cyrius.cyml").read_text(), re.M | re.S)
    return re.findall(r'"(.*?)"', block[1])


def calls(text):
    """Every public call: its name, its arguments and what it gives."""
    return [bare(m[1]) for m in re.finditer(r"^(fn ayatsuri_\w+\([^{]*?)\s*\{", text, re.M)]


def constants(text):
    """Every public constant with its value."""
    return [f"{m[1]} = {m[2]}" for m in re.finditer(r"^(?:const|    )\s*(AYATSURI_\w+) = ([^;]+);", text, re.M)]


def records(text, signatures):
    """The records that calls speak of: the fields that are promised, or the name alone."""
    wanted = set(re.findall(r"\*(Ayatsuri\w+)", "\n".join(signatures)))
    lines = []
    for m in re.finditer(r"^struct (Ayatsuri\w+) \{(.*?)\}", text, re.M | re.S):
        name = m[1]
        if name not in wanted:
            continue
        wanted.discard(name)
        if name not in OPEN:
            lines.append(f"struct {name}")
            continue
        fields = [f.strip() for f in bare(m[2]).split(";") if f.strip()]
        last = [f.split(":")[0] for f in fields].index(OPEN[name])
        lines.append(f"struct {name} {{ {'; '.join(fields[:last + 1])}; }}")
    if wanted:
        sys.exit(f"frozen.py: no record for {sorted(wanted)}")
    return lines


def now():
    """The file as the code would have it."""
    first, second = modules("lib"), modules("lib.rig")
    one = "\n".join(pathlib.Path(p).read_text() for p in first)
    both = "\n".join(pathlib.Path(p).read_text() for p in second)
    games, all_calls = calls(one), calls(both)
    usage = re.search(r"^fn _ayatsuri_usage.*?^\}", both, re.M | re.S)[0]
    commands = [line.strip() for line in re.findall(r'title, "(.*?)"\)', usage)]
    parts = [
        ("Calls in both bundles: names, arguments and their order, and what comes back", games),
        ("Calls in the second bundle alone", [c for c in all_calls if c not in games]),
        ("Constants", constants(both)),
        ("Records: what a program may read or set of them, or the name alone", records(both, all_calls)),
        ("Commands of a model, each with --set NAME=VALUE, and all but params with --images FOLDER", commands),
    ]
    text = "# What stays as it is until 2.0.0 (docs/adr/0036-what-is-frozen.md). scripts/frozen.py compares it with the code.\n"
    for title, lines in parts:
        text += f"\n# {title}\n" + "".join(line + "\n" for line in lines)
    return text + "\n" + subprocess.run([sys.argv[1]], check=True, capture_output=True, text=True).stdout


def main():
    """Compares, or adds."""
    made = now()
    there = FILE.read_text() if FILE.exists() else ""
    if made == there:
        lines = [line for line in made.split("\n") if line and not line.startswith("#")]
        print(f"{len(lines)} names and numbers are as they were frozen")
        return 0
    gone = [line for line in there.split("\n") if line and line not in made.split("\n")]
    new = [line for line in made.split("\n") if line and line not in there.split("\n")]
    if sys.argv[2:] == ["--add"] and not gone:
        FILE.write_text(made)
        print(f"{len(new)} new lines are frozen")
        return 0
    for line in gone:
        print(f"gone or changed: {line}")
    for line in new:
        print(f"new: {line}")
    if not gone and not new:
        print("the same lines in another order")
    return 1


sys.exit(main())
