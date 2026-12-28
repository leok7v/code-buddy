#!/usr/bin/env python3
"""Print what a change to a function needs in the context.

    reach.py [--root <project>] outline <file> [<word>...]
    reach.py [--root <project>] read [--elsewhere] [--page <n>] <function>...

`read` prints each named function whole, then its reach. The reach is
the data definitions the function touches, with the type that holds it,
the functions it calls and its callers. The functions that write the
same state are in it too. Each line has its number and is printed once.
`--elsewhere` leaves out the files of the named functions, for a file
that was read whole. A name can be `<file>:<function>`.

A print holds PAGE characters at most, because the harness cuts a longer
one. The last line names the next page. A name with more than MANY
callers, and a definition of more than LONG lines, is listed with its
place and not printed. The list stands under NOT PRINTED.

`outline` prints the functions of a file, one line each. With words, it
prints the ones that hold a word.

The match is by name over the spans that lizard finds, and it is no call
graph. A call through a pointer, a protocol or a string that is built at
run time is not found. The script only reads. It exits 1 when lizard is
absent or no function has the name.
"""

from __future__ import annotations

import collections
import csv
import dataclasses
import io
import pathlib
import re
import subprocess
import sys
import tempfile

import dup_lint
import okfconf

PAGE = 20000
MANY = 12
SAME = 3
LONG = 200
CHARS = 2.5
FOREIGN = {".metal": ".cpp"}
WORD = re.compile(r"[A-Za-z_]\w*")
DOTTED = re.compile(r"(?:->|\.)\s*([A-Za-z_]\w*)")
DECLARED = re.compile(r"\b(?:let|var|val)\s+(\w+)")
TYPE = re.compile(r"\b(?:(?:struct|class|extension|protocol|interface|"
                  r"object|impl|trait|union|actor|enum(?: class)?)\s*(\w*))")
CONSTANTS = re.compile(r"\s*(?:typedef\s+)?enum\b")
C_LIKE = (".c", ".h", ".m", ".mm", ".cc", ".cpp", ".hpp", ".metal")
DECLARES = re.compile(r"\(\s*\*\s*(\w+)\s*\)|(\w+)\s*\(")
BROUGHT = re.compile(r"\s*(?:pub(?:\([^)]*\))?\s+)?(?:#\s*(?:include|"
                     r"import|pragma)|@?import|using|package|from|use)\b")
LINE_COMMENT = re.compile(r"(?<!:)//[^\n]*")
QUOTED = re.compile(r'"""(?:.*?)"""|"((?:\\.|[^"\\\n])*)"', re.S)
CODED = re.compile(r"[\w.:/-]+|.*(?:\\\(|\{).*", re.S)
WRITE = r"\s*(?:\[[^\]]*\]\s*)*(?:[-+*/|&^]?=(?!=)|\+\+|--)"
PLAIN = set("""
    static const struct enum typedef define include import union inline
    extern private public internal fileprivate final open class func fun
    var let val def extension protocol interface object impl trait int
    float double char void bool size_t int8_t int16_t int32_t int64_t
    uint8_t uint16_t uint32_t uint64_t constant String Int Bool Float
    Double data sealed abstract override pub mod use type
    async""".split()) | dup_lint.KEYWORDS
TITLES = (("self", "THE FUNCTION"), ("data", "DATA IT TOUCHES"),
          ("callees", "FUNCTIONS IT CALLS"), ("callers", "ITS CALLERS"),
          ("writers", "WRITERS OF THE SAME STATE"))


@dataclasses.dataclass(frozen=True)
class Block:
    """A run of lines outside every function, from one line at column 0
    to the next. The run is a type with its fields, a table or a
    macro."""
    path: str
    lines: tuple
    names: frozenset
    words: frozenset
    fields: frozenset
    typed: bool


@dataclasses.dataclass(frozen=True)
class Tree:
    """The sources of a repo, with the span and the words of each
    function and the blocks between the functions. A function is the
    key (path, name, first line)."""
    text: dict
    spans: dict
    body: dict
    words: dict
    blocks: list


def sources(root):
    """{path: lines} of every source that git tracks or does not ignore,
    without the vendored and the generated ones."""
    conf = okfconf.read(root)
    suffix = tuple(okfconf.many(conf, "source_suffix"))
    left_out = tuple(okfconf.many(conf, "vendored")
                     + okfconf.many(conf, "generated"))
    held = sorted(one for one in okfconf.tracked(root, new=True) or ()
                  if suffix and one.endswith(suffix)
                  and not one.startswith(left_out + ("tmp/", ".")))
    return {one: (root / one).read_text("utf-8", "replace").split("\n")
            for one in held if (root / one).is_file()}


def rows_of(text, tool):
    """[(path, csv row)] of lizard over the sources. A language that
    lizard does not know goes in under the suffix of its nearest one."""
    with tempfile.TemporaryDirectory() as scratch:
        named = {}
        for number, (path, lines) in enumerate(text.items()):
            suffix = pathlib.PurePath(path).suffix
            copy = pathlib.Path(scratch) / \
                f"{number}{FOREIGN.get(suffix, suffix)}"
            copy.write_bytes("\n".join(lines).encode("utf-8"))
            named[copy.name] = path
        run = subprocess.run(tool + ["--csv", "."], cwd=scratch,
                             capture_output=True, encoding="utf-8",
                             errors="replace")
    return [(named[pathlib.PurePath(row[6]).name], row)
            for row in csv.reader(io.StringIO(run.stdout))]


def spans_of(text, tool):
    """{(path, name, first): (first, last)} from lizard."""
    return {(path, re.split(r"::|\.", row[7])[-1], int(row[9])):
            (int(row[9]), int(row[10])) for path, row in rows_of(text, tool)}


def code(lines, numbers):
    """The text of the numbered lines, without the line comments and
    without the prose in quotes. A string of one name stays, because a
    kernel and a resource are called by such a string. A string with a
    value inside it stays too."""
    text = "\n".join(lines[n - 1] for n in numbers if n <= len(lines))
    return LINE_COMMENT.sub(" ", QUOTED.sub(
        lambda found: found.group(0)
        if CODED.fullmatch(found.group(1) or "") else " ", text))


def runs(path, lines, spans):
    """[[line number]] for each block of one file."""
    inside = {n for (one, _, _), (a, b) in spans.items() if one == path
              for n in range(a, b + 1)}
    out = [[]]
    quoted = 0
    for number, line in enumerate(lines, 1):
        fresh = quoted % 2 == 0
        quoted += line.count('"""')
        if number not in inside and line.strip():
            starts = fresh and (line.startswith("#define") or (
                not line[0].isspace() and line[0] not in "}#)/"))
            if starts and out[-1]:
                out.append([])
            out[-1].append(number)
    return [one for one in out if one]


def defined(path, text):
    """The names that a block defines. A type, a function type and a
    prototype give their name. A table gives the words before its value.
    An enum in C gives its constants too."""
    head, _, inner = text.partition("{")
    table = "=" in head
    head = head.partition("=")[0]
    kind = TYPE.search(head)
    called = DECLARES.search(head)
    names = {kind.group(1)} if kind and kind.group(1) and not table \
        else {called.group(1) or called.group(2)} if called and not kind \
        else set(WORD.findall(head))
    constants = path.endswith(C_LIKE) and CONSTANTS.match(head)
    return names | (set(WORD.findall(inner)) if constants else set())


def block(path, lines, numbers):
    """The block of some lines, with the names it defines."""
    text = code(lines, numbers)
    head = text.partition("{")[0].partition("=")[0]
    inner = text.partition("{")[2]
    typed = TYPE.search(head) is not None and "{" in text
    names = defined(path, text)
    return Block(path, tuple(numbers),
                 frozenset(set() if BROUGHT.match(text) else names - PLAIN),
                 frozenset(WORD.findall(text)),
                 frozenset(DECLARED.findall(inner)), typed)


def tree_of(text, tool):
    spans = spans_of(text, tool)
    body = {key: code(text[key[0]], range(a, b + 1))
            for key, (a, b) in spans.items()}
    blocks = [block(path, lines, numbers) for path, lines in text.items()
              for numbers in runs(path, lines, spans)]
    return Tree(text, spans, body,
                {key: set(WORD.findall(one)) for key, one in body.items()},
                blocks)


def lines_of(tree, key):
    first, last = tree.spans[key]
    return {(key[0], n) for n in range(first, last + 1)}


def home(tree, key):
    """The block of the type that holds a method, as a list of one or
    none."""
    path, _, first = key
    indented = tree.text[path][first - 1][:1].isspace()
    above = [one for one in tree.blocks if one.path == path
             and one.lines[0] < first]
    return above[-1:] if indented and above and above[-1].typed else []


def types_of(tree, blocks, used):
    """The words on each line of some blocks that declares a used name:
    the types of the fields that a function reaches."""
    return {word for one in blocks if one.typed for number in one.lines
            for found in [set(WORD.findall(
                tree.text[one.path][number - 1]))]
            if found & used for word in found}


def named(tree, key):
    """The blocks whose names a function holds. A table or a macro of
    its own file hides one of the same name in another file."""
    words = tree.words[key]
    found = [one for one in tree.blocks if one.names & words]
    own = set().union(*(one.names for one in found if one.path == key[0]))
    return [one for one in found if one.typed or one.path == key[0]
            or one.names & words - own]


def calls(tree, key, name, path):
    """Whether a function uses the function `name` of a file. In its own
    file each use of the word counts. Across files the use is a call, a
    member or a string that is the name."""
    return name in tree.words[key] and (key[0] == path or re.search(
        rf'\b{name}\s*[({{<]|(?:\.|->)\s*{name}\b|"{name}"',
        tree.body[key]) is not None)


def definitions(tree, key):
    """The blocks a function touches: its own type, each block it names,
    and the type of each field it uses, down the chain of fields."""
    held = home(tree, key)
    used = set(DOTTED.findall(tree.body[key])) | tree.words[key] \
        & set().union(*(one.fields for one in held))
    held += [one for one in named(tree, key) if one not in held]
    fresh = held
    while fresh:
        known = types_of(tree, fresh, used)
        fresh = [one for one in tree.blocks if one.typed and one not in held
                 and one.names & known and one.words & used]
        held = held + fresh
    return held


def unplaced(tree, key, held):
    """A line for each field the function uses and the printed blocks do
    not hold. At most SAME types declare it. The type of the value is
    inferred, so the match by name cannot choose."""
    known = set().union(*(one.words for one in held))
    out = []
    for field in sorted(set(DOTTED.findall(tree.body[key])) - known):
        found = [one for one in tree.blocks if field in one.fields]
        out += [f"field {field}, declared in "
                + ", ".join(f"{one.path}:{one.lines[0]}" for one in found)] \
            if 0 < len(found) <= SAME else []
    return out


def writers(tree, key, held):
    """The functions that write a field or a variable that this one
    uses. A bare name counts for a variable outside every function and
    for a field of the type that holds the method."""
    dotted = set(DOTTED.findall(tree.body[key])) & set().union(
        *(one.words for one in held if one.typed))
    bare = tree.words[key] & set().union(
        *(one.fields for one in home(tree, key)),
        *(one.names for one in held if not one.typed))
    names = "|".join(map(re.escape, sorted(dotted)))
    plain = "|".join(map(re.escape, sorted(bare)))
    parts = ([rf"(?:->|\.)\s*(?:{names}){WRITE}"] if names else []) \
        + ([rf"(?<![\w.>])(?<![\w*] )(?:{plain}){WRITE}"]
           if plain else [])
    find = re.compile("|".join(parts)) if parts else None
    near = {one.path for one in held}
    return [other for other, text in tree.body.items()
            if find and other != key and other[0] in near
            and find.search(text)]


def nearest(key, found):
    """The functions of one called name. The ones in the same file come
    first, then the ones in a file of the same suffix, then all."""
    suffix = pathlib.PurePath(key[0]).suffix
    same = [one for one in found if one[0] == key[0]]
    kind = [one for one in found
            if pathlib.PurePath(one[0]).suffix == suffix]
    return same or kind or found


def reach(tree, key, by_name):
    """({part: lines}, [what was left out]) for one function."""
    _, name, _ = key
    part = {title: set() for title, _ in TITLES}
    skipped = []
    part["self"] = lines_of(tree, key)
    held = definitions(tree, key)
    skipped += unplaced(tree, key, held)
    for one in held:
        if len(one.lines) <= LONG:
            part["data"] |= {(one.path, n) for n in one.lines}
        else:
            skipped.append(f"{one.path}:{one.lines[0]} a definition of "
                           f"{len(one.lines)} lines, named "
                           f"{' '.join(sorted(one.names & tree.words[key]))}")
    for word in sorted(tree.words[key] - {name}):
        found = nearest(key, [one for one in by_name.get(word, [])
                              if calls(tree, key, word, one[0])])
        if len(found) <= SAME:
            part["callees"] |= set().union(*(lines_of(tree, one)
                                             for one in found))
        else:
            skipped.append(f"{word}: {len(found)} functions have the name; "
                           + places(found))
    for title, found in (
            ("callers", [one for one in tree.spans if one[1] != name
                         and calls(tree, one, name, key[0])]),
            ("writers", writers(tree, key, held))):
        if len(found) <= MANY:
            part[title] |= set().union(*(lines_of(tree, one)
                                         for one in found))
        else:
            skipped.append(f"{title} of {name}, {len(found)}: "
                           + places(found))
    return part, skipped


def places(found):
    return ", ".join(f"{path}:{first} {name}"
                     for path, name, first in sorted(found))


def keys_of(named, by_name):
    """The functions of one name on the command line, which may carry
    its file."""
    path, _, name = named.rpartition(":")
    return [key for key in by_name.get(name, [])
            if key[0] == path or not path]


def printed(tree, part):
    """The print of a reach, as lines: each part under its title, each
    run of lines under its file."""
    out = []
    done = set()
    for title, words in TITLES:
        fresh = sorted(part[title] - done)
        done |= part[title]
        out += [f"== {words}"] if fresh else []
        last = None
        for path, number in fresh:
            out += [f"-- {path}"] if last != (path, number - 1) else []
            out.append(f"{number}\t{tree.text[path][number - 1]}")
            last = (path, number)
    return out


def paged(lines):
    """The lines cut into pages of at most PAGE characters."""
    pages = [[]]
    size = 0
    for line in lines:
        size += len(line) + 1
        if size > PAGE and pages[-1]:
            pages.append([])
            size = len(line) + 1
        pages[-1].append(line)
    return pages


def option(argv, name, default):
    """(the value after an option, the arguments without both)."""
    at = argv.index(name) if name in argv else -1
    return (argv[at + 1], argv[:at] + argv[at + 2:]) if at >= 0 \
        else (default, argv)


def read(tree, names, elsewhere, page):
    """The print of `read`, as lines, and the exit status."""
    by_name = collections.defaultdict(list)
    for key in tree.spans:
        by_name[key[1]].append(key)
    total = {title: set() for title, _ in TITLES}
    keys = [key for named in names for key in keys_of(named, by_name)]
    absent = [named for named in names if not keys_of(named, by_name)]
    skipped = []
    for key in keys:
        part, more = reach(tree, key, by_name)
        skipped += more
        for title in total:
            total[title] |= part[title]
    own = {key[0] for key in keys} if elsewhere else set()
    total = {title: {one for one in lines if one[0] not in own}
             for title, lines in total.items()}
    body = printed(tree, total)
    body += ["== NOT PRINTED, read what the change reaches"] \
        + sorted(set(skipped)) if skipped else []
    pages = paged(body)
    size = sum(len(line) + 1 for line in body)
    head = [f"reach of {' '.join(names)}: about {size / CHARS:.0f} tokens, "
            f"page {page} of {len(pages)}"]
    head += [f"no function {named}; `outline` lists the names"
             for named in absent]
    tail = [f"== read on: --page {page + 1}"] if page < len(pages) else []
    return head + (pages[page - 1] if page <= len(pages) else []) + tail, \
        1 if absent else 0


def outline(tree, path, words):
    """The functions of a file, as lines, and the exit status."""
    rows = [f"{first}-{tree.spans[(one, name, first)][1]} "
            f"{tree.text[one][first - 1].strip()}"
            for one, name, first in sorted(tree.spans, key=lambda k: k[2])
            if one == path]
    kept = [row for row in rows
            if not words or any(word in row for word in words)]
    return [f"{path}: {len(kept)} of {len(rows)} functions"] + kept, \
        0 if rows else 1


def main(argv):
    root = okfconf.root(argv)
    _, rest = option(argv[1:], "--root", "")
    page, rest = option(rest, "--page", "1")
    elsewhere = "--elsewhere" in rest
    words = [one for one in rest if one != "--elsewhere"]
    tool = okfconf.lizard()
    status = 1
    if len(words) < 2 or words[0] not in ("outline", "read"):
        lines = [__doc__.strip()]
    elif not tool:
        lines = ["reach: lizard is absent, so no function span is known. "
                 "Read the file whole, and find its callers with grep"]
    else:
        tree = tree_of(sources(root), tool)
        lines, status = outline(tree, words[1], words[2:]) \
            if words[0] == "outline" \
            else read(tree, words[1:], elsewhere, int(page))
    print("\n".join(lines))
    return status


if __name__ == "__main__":
    sys.exit(main(sys.argv))
