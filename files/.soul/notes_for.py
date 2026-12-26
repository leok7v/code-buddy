#!/usr/bin/env python3
"""Print the concepts that name a source, so a session reads them with
the source.

    notes_for.py [--root <project>] <source>...
    notes_for.py [--root <project>] --partners <source>...
    notes_for.py [--root <project>] --staged
    notes_for.py --hook

A concept names a source through a `sources:` entry under the
`code_url` of notes.conf. The File concept of a source gives its top
part, the body up to its first `---` line. The cap of the bundle gate
limits that part. Every other concept is one line: its path, its type
and its title.

The concepts come in three groups. The File concept is first. A
Constraint and a Rule follow, as what a reader must read whole. The
rest follows, as what a reader may read by its title.

`--partners` adds the partners of each source and the paths of their
concepts. A partner is a source of the repo that the file names by
stem, or one that names the file by stem. Every tracked file with a
source suffix is searched, covered or not. A source that one concept binds
beside the file is a partner too. The match is by word, so the list can
hold a file that only shares a word. `--staged` takes the staged
sources and implies `--partners`.

`--hook` serves two hooks of the harness, and the payload on stdin
says which. Before a `Read`, an `Edit` or a `Write`, the script prints
the notes of the file. So the notes are in the context before the
source. After an `Edit` or a `Write`, the script prints the partners
and one line that names the skills of the source. The print goes back
to the session as context.

A hook print is cut to BUDGET bytes, with one line that says how many
lines were cut. The harness moves a larger print to a file and shows a
preview of 2 KB. A session gets the notes of a file once, and again
with each whole-file `Read`.

A project whose settings have only the hook after the call gets the
notes there, as before.

The first `Read` or `Edit` of a source is refused until its File
concept was read. An `Edit` or a `Write` of a file of the project is
refused until the session read AGENT.md. A compaction empties the
record, so both refusals hold after it too.

A File concept whose top part the hook prints whole counts as read, so
the session does not pay for the same text twice. In a project with
`orchestrator on`, an `Edit` or a `Write` of a source by the main
session is refused. A subagent passes, and so does the main session
while tmp/orchestrator-yes exists.

After an edit the partners are one line with their count and the
command that lists them. At a commit each staged covered source is one
line with its counts and that command.

The root is CLAUDE_PROJECT_DIR, else the cwd. The script prints nothing
for a file that is not a source, and the exit status is 0 in every
mode.
"""

from __future__ import annotations

import json
import os
import pathlib
import re
import subprocess
import sys

import okfconf  # noqa: E402

PAYLOAD = okfconf.payload() if "--hook" in sys.argv else {}
READER = "-".join(filter(None, [PAYLOAD.get("session_id", ""),
                                PAYLOAD.get("agent_id", "")]))
HOME = okfconf.toplevel((PAYLOAD.get("tool_input") or {})
                        .get("file_path") or ".") \
    or os.environ.get("CLAUDE_PROJECT_DIR")
if "--hook" in sys.argv and HOME:
    os.chdir(HOME)

import okf_lint  # noqa: E402
import siblings  # noqa: E402

ROOT = okf_lint.ROOT
BUNDLE = ROOT / "notes"
EDITS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}
SKILLS = {".c": "c-code", ".h": "c-code", ".m": "c-code",
          ".cpp": "cpp-code", ".cc": "cpp-code", ".hpp": "cpp-code",
          ".mm": "cpp-code", ".swift": "swift-code", ".py": "python-code",
          ".js": "js-code", ".ts": "js-code", ".jsx": "js-code",
          ".tsx": "js-code", ".go": "go-code", ".rs": "rust-code",
          ".sh": "shell"}
BEFORE, AFTER = "PreToolUse", "PostToolUse"
RANK = {"File": 0, "Constraint": 1, "Rule": 1}
HEADS = {1: "MUST read before the source; the hook prints the "
            "instruction part of each, and a cut one is read whole:",
         2: "may read, by its title, when the task touches it:"}
BUDGET = 8000
STEM = 3
PARTNERS = 12


def bindings():
    """{relative source path: [concept path]} over the bundle."""
    out = {}
    url = okf_lint.CODE_URL
    for path in okf_lint.concepts(BUNDLE) if BUNDLE.is_dir() else []:
        front = okf_lint.frontmatter(path.read_text("utf-8"))
        for one in front.get("sources") or []:
            if url and one.startswith(url):
                out.setdefault(one[len(url):], []).append(path)
    return out


def covered(rel):
    """Whether a relative path is a source of a covered area."""
    inside = any(rel == area or rel.startswith(area.rstrip("/") + "/")
                 for area in okf_lint.COVERED)
    return inside and not okf_lint.scratch(rel) \
        and pathlib.PurePath(rel).suffix in okf_lint.SOURCE_SUFFIX


def source(rel, bound):
    """Whether the notes of a path are owed: a covered source, or a file
    outside the bundle that a concept names."""
    return bool(rel) and not rel.startswith("notes/") \
        and (rel in bound or covered(rel))


def texts():
    """{relative path: text} of every source of the repo: each tracked
    file with a source suffix, and each covered source. A partner can
    sit outside the covered areas."""
    run = subprocess.run(["git", "ls-files"], cwd=ROOT,
                         capture_output=True, encoding="utf-8")
    tracked = [rel for rel in run.stdout.split("\n")
               if pathlib.PurePath(rel).suffix in okf_lint.SOURCE_SUFFIX
               and not okf_lint.scratch(rel)]
    walked = [one.relative_to(ROOT).as_posix()
              for area in okf_lint.COVERED
              for one in okfconf.walk(ROOT / area)]
    return {rel: (ROOT / rel).read_text("utf-8", "replace")
            for rel in sorted(set(tracked) | {w for w in walked if covered(w)})
            if (ROOT / rel).is_file()}


def word(stem, text):
    """Whether a stem of STEM characters or more stands in a text as a
    whole word."""
    return len(stem) >= STEM and re.search(
        rf"(?<!\w){re.escape(stem)}(?!\w)", text) is not None


def partners(rel, bound):
    """The partners of one source, sorted: by stem word in either
    direction, and by a concept that binds both."""
    found = texts()
    stem = pathlib.PurePath(rel).stem
    mine = found.get(rel, "")
    out = {other for other, text in found.items()
           if word(pathlib.PurePath(other).stem, mine) or word(stem, text)
           or pathlib.PurePath(other).stem == stem}
    for path in bound.get(rel, []):
        out |= {one for one, paths in bound.items() if path in paths}
    return sorted(out - {rel})


def concept(path):
    """The lines for one concept: its path, type and title. A File
    concept, a Constraint and a Rule add their top part, up to the cap
    of the bundle gate."""
    text = path.read_text("utf-8")
    front = okf_lint.frontmatter(text)
    kind = front.get("type", "?")
    out = [f"  {path.relative_to(ROOT).as_posix()} ({kind}): "
           f"{front.get('title', '')}"]
    name = out[0].split()[0]
    if RANK.get(kind, 2) <= 1 and f"note {name}" not in KNOWN:
        top, most = top_part(path)
        out += [f"    {one}" for one in top[:most]]
        out += [f"    ... {len(top) - most} more lines; read the "
                "concept"] if len(top) > most else []
    return out


def top_part(path):
    """(the lines of the top part of a File concept, the cap of the
    print). The top part is the body up to its first `---` line."""
    text = path.read_text("utf-8")
    body = text.partition("\n---\n")[2]
    front = okf_lint.frontmatter(text)
    return (body.partition("\n---\n")[0].strip().splitlines(),
            okf_lint.limit(front.get("sources") or []))


def near(rel, bound):
    """The lines for the partners of one source. A hook prints one line
    with the counts and the command that lists them."""
    found = partners(rel, bound)
    told = sum(len(bound.get(other, [])) for other in found)
    command = f"python3 .soul/notes_for.py --root . --partners {rel}"
    return [f"partners of {rel}: {len(found)} source(s), {told} "
            f"concept(s); after the edit, check them: {command}"] \
        if "--partners" not in sys.argv and found \
        else every(rel, found, bound)


def counted(rel, bound):
    """The one line of a staged source at a commit: its concepts, its
    partners and the command that lists them."""
    found = partners(rel, bound)
    return [f"{rel}: {len(bound.get(rel, []))} concept(s), {len(found)} "
            "partner(s); check each against the diff: python3 "
            f".soul/notes_for.py --root . --partners {rel}"]


def every(rel, found, bound):
    """The lines that list each partner of one source with its
    concepts."""
    out = [f"partners of {rel}; after the edit, check that every "
           "sentence of each concept below is still true:"] if found \
        else [f"{rel} has no partner"]
    for other in found[:PARTNERS]:
        names = " ".join(p.relative_to(ROOT).as_posix()
                         for p in bound.get(other, []))
        out.append(f"  {other}: {names or 'no concept'}")
    if len(found) > PARTNERS:
        out.append(f"  and {len(found) - PARTNERS} more; run "
                   f".soul/notes_for.py --root . --partners {rel}")
    return out


def skills(rel):
    """The line that names the skills of one source, for an edit. A skill
    the project does not carry is left out."""
    names = ["code", SKILLS.get(pathlib.PurePath(rel).suffix, "")]
    held = [f"{name}-skill" for name in names
            if (ROOT / ".claude" / "skills" / f"{name}-skill"
                / "SKILL.md").is_file()]
    return [f"skills of {rel}; invoke each, or read its SKILL.md whole, "
            f"once in a session, before the first edit: {' '.join(held)}"] \
        if held else []


def notes(rel, bound, deep, plain=True):
    """The lines for one source: its notes when `plain`, then its
    partners and its skills when `deep`."""
    found = ranked(bound.get(rel, []))
    out = siblings.told(ROOT, rel, okf_lint.CONF)
    out += [f"notes of {rel}; read them BEFORE the source:"] if found \
        else [f"no concept names {rel}; write its File concept in the "
              "same commit"]
    for group in sorted({rank for rank, _ in found}):
        out += [HEADS[group]] if group else []
        for path in (p for r, p in found if r == group):
            out += concept(path)
    return (out if plain else []) \
        + (near(rel, bound) + skills(rel) if deep else [])


def ranked(paths):
    """[(rank, path)] of the concepts of one source: its File concept,
    then what binds a reader, then what a reader may want."""
    return sorted((RANK.get(okf_lint.frontmatter(path.read_text("utf-8"))
                            .get("type", ""), 2), path) for path in paths)


def fitted(lines, rel):
    """The lines of a hook print cut to BUDGET bytes, with one line that
    says how many were cut and how to get them. The harness moves a
    larger print to a file and shows a short preview."""
    kept = []
    size = 0
    for line in lines:
        size += len(line.encode()) + 1
        if size > BUDGET:
            break
        kept.append(line)
    cut = len(lines) - len(kept)
    return kept + ([f"... {cut} more line(s) did not fit; run "
                    f"`python3 .soul/notes_for.py --root . {rel}`"]
                   if cut else [])


def relative(name):
    """A path as given, relative to the root when the path is inside."""
    path = pathlib.Path(name).resolve()
    return path.relative_to(ROOT).as_posix() if path.is_relative_to(ROOT) \
        else ""


def before_wired():
    """Whether the settings of the project run this script before a
    tool call. The hook after the call then leaves the notes out."""
    text = ""
    project = os.environ.get("CLAUDE_PROJECT_DIR") or str(ROOT)
    path = pathlib.Path(project) / ".claude" / "settings.json"
    try:
        held = json.loads(path.read_text("utf-8")).get("hooks", {})
        text = json.dumps(held.get(BEFORE, []))
    except (OSError, ValueError, AttributeError):
        pass
    return "notes_for" in text


def hooked():
    """(relative path, plain, deep, event) from the hook payload on
    stdin. The path is empty for a file outside the root and for a
    payload with no file. Before a call the notes are owed. After a
    call the partners of an edit are owed, and the notes too when no
    hook ran before."""
    payload = PAYLOAD
    tool = payload.get("tool_input") or {}
    name = tool.get("file_path", "")
    event = payload.get("hook_event_name") or AFTER
    edit = payload.get("tool_name") in EDITS
    plain = event == BEFORE or not before_wired()
    deep = edit and event != BEFORE
    rel = relative(name) if name and (plain or deep) else ""
    whole = not edit and "offset" not in tool and "limit" not in tool
    again = bool(rel) and said(READER, f"{event} {rel}")
    return "" if again and not whole else rel, plain, deep, event


def record(session):
    """The file of the record of one reader. The record lives in the
    project of the session, so a worktree and its checkout share it."""
    home = os.environ.get("CLAUDE_PROJECT_DIR")
    return (pathlib.Path(home) if home else ROOT) / "tmp" / "notes_said" \
        / (session or "none")


def heard(session):
    """The keys on record for one reader: the prints it got and the
    File concepts it read."""
    held = record(session)
    try:
        out = set(held.read_text("utf-8").splitlines()) \
            if held.is_file() else set()
    except OSError:
        out = set()
    return out


def said(session, key):
    """Whether this session already got a print, and the record of it.
    A session gets the notes of a file once, and again with each
    whole-file `Read`. The record is under `./tmp`, and a session with
    no id gets every print."""
    held = record(session)
    seen = heard(session)
    try:
        if session and key not in seen:
            held.parent.mkdir(parents=True, exist_ok=True)
            text = "\n".join(sorted(seen | {key})) + "\n"
            held.write_bytes(text.encode("utf-8"))
    except OSError:
        pass
    return bool(session) and key in seen


KNOWN = heard(READER) if PAYLOAD else set()


def refusing(tools):
    """Whether this run is a hook before a call of one of the tools. The
    reader has an id, and the project keeps the refusals on."""
    return PAYLOAD.get("hook_event_name") == BEFORE \
        and PAYLOAD.get("tool_name") in tools and bool(READER) \
        and okfconf.one(okf_lint.CONF, "notes_first", "on") != "off"


def untriggered():
    """The refusal of an edit by a session that did not read AGENT.md
    since its start or its last compaction, or ''. Scratch under ./tmp,
    a subagent and another checkout get no refusal."""
    name = (PAYLOAD.get("tool_input") or {}).get("file_path", "")
    rel = relative(name) if refusing(EDITS) else ""
    home = os.environ.get("CLAUDE_PROJECT_DIR")
    mine = bool(home) and pathlib.Path(home).resolve() == ROOT
    late = rel and mine and not PAYLOAD.get("agent_id") \
        and not rel.startswith("tmp/") and (ROOT / "AGENT.md").is_file() \
        and "read AGENT.md" not in heard(READER)
    return ("trigger: read AGENT.md whole, with the Read tool, before you "
            f"change {rel}. Then do the rest of its section 2. A summary "
            "holds the work and not the rules. Then make the edit "
            "again.") if late else ""


def delegated():
    """The refusal of an edit of a source by the main session of a
    project with `orchestrator on`, or ''. The main session plans and
    reviews, and a subagent writes the code."""
    name = (PAYLOAD.get("tool_input") or {}).get("file_path", "")
    rel = relative(name) \
        if PAYLOAD.get("hook_event_name") == BEFORE \
        and PAYLOAD.get("tool_name") in EDITS else ""
    late = bool(rel) and covered(rel) and not PAYLOAD.get("agent_id") \
        and okfconf.one(okf_lint.CONF, "orchestrator", "off") == "on" \
        and not (ROOT / "tmp" / "orchestrator-yes").is_file()
    return (f"orchestrator: the main session does not edit {rel}. "
            "delegate it to a subagent with the standard brief. Or say "
            "to Human what the edit here costs in percent of your context, "
            "and when Human chooses it, write the reason to "
            "tmp/orchestrator-yes and make the edit again.") if late else ""


def owed(bound):
    """The refusal of a `Read` or an edit of a source whose File concept
    this reader did not read whole yet, or ''. A `Read` of a File concept from its
    first line is put on record. A reader with no id, a source with no
    File concept and a project with `notes_first off` get no refusal."""
    tool = PAYLOAD.get("tool_input") or {}
    rel = relative(tool.get("file_path", "")) \
        if refusing({"Read"} | EDITS) else ""
    first = PAYLOAD.get("tool_name") == "Read" \
        and int(tool.get("offset") or 1) <= 1
    if first and rel.startswith("notes/files/"):
        said(READER, f"note {rel}")
    elif first and rel == "AGENT.md":
        said(READER, f"read {rel}")
    seen = heard(READER) if rel else set()
    missing = [p.relative_to(ROOT).as_posix() for p in bound.get(rel, [])
               if p.parent.name == "files"
               and f"note {p.relative_to(ROOT).as_posix()}" not in seen
               and len(top_part(p)[0]) > top_part(p)[1]]
    return (f"notes-first: read {' and '.join(missing)} whole, with the "
            f"Read tool, before {rel}. The File concept holds the "
            "contracts, the invariants and the traps of the source. Then "
            "make the call again.") if missing else ""


def staged():
    """The staged paths, relative to the root."""
    run = subprocess.run(["git", "diff", "--staged", "--name-only",
                          "--diff-filter=ACMR"], cwd=ROOT,
                         capture_output=True, encoding="utf-8")
    return run.stdout.split()


def answered(argv, bound):
    """The lines of the print for one run, and the event of a hook."""
    deep = "--partners" in argv or "--staged" in argv
    plain, event = True, AFTER
    if "--hook" in argv:
        rel, plain, deep, event = hooked()
        rels = [rel]
    elif "--staged" in argv:
        rels = staged()
    else:
        rels = [relative(a) for a in argv[1:] if not a.startswith("--")
                and argv[argv.index(a) - 1] != "--root"]
    lines = [line for rel in rels
             if (covered(rel) if "--staged" in argv else source(rel, bound))
             for line in (counted(rel, bound) if "--staged" in argv
                          else notes(rel, bound, deep, plain))]
    lines += siblings.lone(ROOT, okf_lint.CONF, set(rels)) \
        if "--staged" in argv else []
    kept = fitted(lines, rels[0]) if "--hook" in argv else lines
    credit(kept, [p for rel in rels for p in bound.get(rel, [])])
    return kept, event


def credit(kept, paths):
    """Put on record each File concept, Constraint and Rule whose top
    part this print holds whole. The hook then does not ask for the same
    text again."""
    printed = set(kept)
    for path in paths if READER and "--hook" in sys.argv else []:
        top, most = top_part(path)
        kind = okf_lint.frontmatter(path.read_text("utf-8")).get("type")
        whole = RANK.get(kind, 2) <= 1 and len(top) <= most and \
            all(f"    {line}" in printed for line in top)
        if whole:
            said(READER, f"note {path.relative_to(ROOT).as_posix()}")


def main(argv):
    bound = bindings()
    refusal = owed(bound) or untriggered() or delegated() \
        if "--hook" in argv else ""
    lines, event = ([], AFTER) if refusal else answered(argv, bound)
    text = "\n".join(lines)
    if refusal:
        print(refusal, file=sys.stderr)
    elif lines and "--hook" in argv:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": event, "additionalContext": text}}))
    elif lines:
        print(text)
    return 2 if refusal else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
