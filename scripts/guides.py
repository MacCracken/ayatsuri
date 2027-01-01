#!/usr/bin/env python3
"""guides.py: makes programs of the examples in the README and the guides, so that the gate can compile and run them.

    python3 scripts/guides.py build/gates/guides     # writes <guide>.cyr there, and says in which folder each is built

For each document with Cyrius in it there is a program of the same name in tests/guides/. Where an example belongs, it has
a line with a mark, and this puts the example there, word for word:

    #@ 3                                             # the third block of code of the document
    #@ 3.2                                           # its part after the first line that is only `...`
    #@ file 7 arm.cyml                               # writes the seventh block into a file of that name

Every block has to be used, and only once. The first line of a program says where it is built: `#@ in .`, or in one of
the projects under tests/, when it takes more than this library. And each version that a document names in a manifest has
to be the one that is used here.
"""
import pathlib
import re
import sys

FENCE = re.compile(r"^```(\w*)\n(.*?)^```", re.M | re.S)
PINS = {}


def pins():
    """The versions in this project's manifest, its own among them."""
    for name, tag in re.findall(r"^\[deps\.(\w+)\]\n(?:(?!\[).*\n)*?tag = \"(.*?)\"", pathlib.Path("cyrius.cyml").read_text(), re.M):
        PINS[name] = tag
    PINS["ayatsuri"] = pathlib.Path("VERSION").read_text().strip()
    PINS["cyrius"] = re.search(r'^cyrius = "(.*?)"', pathlib.Path("cyrius.cyml").read_text(), re.M)[1]


def versions(doc, text):
    """What a manifest in a document says otherwise than this project's."""
    wrong = []
    for name, tag in re.findall(r"^\[deps\.(\w+)\]\n(?:(?!\[).*\n)*?tag = \"(.*?)\"", text, re.M):
        if name in PINS and PINS[name] != tag:
            wrong.append(f"{doc}: {name} {tag}, and here it is {PINS[name]}")
    for tag in re.findall(r'^cyrius = "(.*?)"', text, re.M):
        if tag != PINS["cyrius"]:
            wrong.append(f"{doc}: cyrius {tag}, and here it is {PINS['cyrius']}")
    return wrong


def parts(block):
    """A block by the lines that stand for what is left out."""
    return re.split(r"^[ \t]*\.\.\.[ \t]*\n", block, flags=re.M)


def main():
    out = pathlib.Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    pins()
    wrong, used = [], 0
    docs = [pathlib.Path("README.md"), *sorted(pathlib.Path("docs/guides").glob("*.md"))]
    for doc in docs:
        text = doc.read_text()
        wrong += versions(doc, text)
        blocks = [m.groups() for m in FENCE.finditer(text) if m[1] in ("cyrius", "cyml")]
        if not blocks:
            continue
        name = doc.stem.lower()
        source = pathlib.Path("tests/guides") / f"{name}.cyr"
        if not source.exists():
            wrong.append(f"{doc}: there is no {source} for its examples")
            continue
        left = {(i + 1, k + 1) for i, (_, b) in enumerate(blocks) for k in range(len(parts(b)))}
        made, where = [], None
        for line in source.read_text().splitlines(keepends=True):
            mark = re.match(r"\s*#@ (.*)", line)
            if not mark:
                made.append(line)
                continue
            words = mark[1].split()
            if words[0] == "in":
                where = words[1]
                continue
            to_file = words[0] == "file"
            i, _, k = words[1 if to_file else 0].partition(".")
            i, k = int(i), int(k or 1)
            every = parts(blocks[i - 1][1]) if i <= len(blocks) else []
            if (i, k) not in left or (len(every) > 1 and "." not in mark[1]):
                wrong.append(f"{source}: the mark `{mark[1]}` has no example, or one that is used already or has parts")
                continue
            left.remove((i, k))
            used += 1
            if to_file:
                (out / words[2]).write_text(every[k - 1])
            else:
                made.append(every[k - 1])
        for i, k in sorted(left):
            wrong.append(f"{doc}: nothing runs its example {i}, part {k}")
        if where is None:
            wrong.append(f"{source}: it doesn't say where it is built")
        (out / f"{name}.cyr").write_text("".join(made))
        print(name, where)
    for w in wrong:
        print(w, file=sys.stderr)
    sys.exit(len(wrong) > 0)


main()
