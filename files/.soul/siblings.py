"""Say where a capability goes when a source has siblings.

A sibling set is a group of sources with one role, one per family: the
engine of each model, the backend of each platform. notes.conf names
each set and the shared files above it:

    siblings.<role>   <file or glob> ...
    above.<role>      <file or glob> ...
    twin_suffix       -iOS.swift -macOS.swift

`notes_for.py` asks `told()` before a read or an edit of a source. The
answer names the siblings of the file and the shared files above the
seam, with the functions those files already offer. So the agent sees
what exists before it writes a second one.

A twin is another kind of set. Two files with the suffixes of
`twin_suffix` declare the same symbols on purpose. The answer for a
twin says to keep the symbols equal.

`lone()` serves the commit. Some commits change one member of a set,
and no sibling and no file above the seam. Such a commit gets one line
that asks whether the capability is specific. The line fails nothing.
"""

from __future__ import annotations

import re

import okfconf

OFFER = re.compile(r"^\s*(?:(?:public|open|internal|static|final|pub|"
                   r"export|async|@\w+)\s+)*(?:func|def|fn|function)\s+"
                   r"(\w+)", re.M)
NAMES = 14
SHOWN = 8


def expanded(root, patterns):
    """The files that a list of paths and globs names, as relative
    paths, in the order given."""
    out = []
    for pattern in patterns:
        found = sorted(root.glob(pattern)) if any(c in pattern
                                                  for c in "*?[") \
            else [root / pattern]
        out += [p.relative_to(root).as_posix() for p in found
                if p.is_file()]
    return list(dict.fromkeys(out))


def sets(root, conf):
    """{role: (members, files above)} from the keys of notes.conf."""
    return {key.partition(".")[2]: (
        expanded(root, values),
        expanded(root, okfconf.many(conf, "above." + key.partition(".")[2])))
        for key, values in conf.items() if key.startswith("siblings.")}


def offered(root, rel):
    """The names of the functions that one file declares, the first
    NAMES of them, with no name that starts with an underscore."""
    path = root / rel
    text = path.read_text("utf-8", "replace") if path.is_file() else ""
    names = [n for n in dict.fromkeys(OFFER.findall(text))
             if not n.startswith("_")]
    more = [f"and {len(names) - NAMES} more"] if len(names) > NAMES else []
    return names[:NAMES] + more


def twin(root, rel, conf):
    """The other file of a platform pair, or ''."""
    suffixes = okfconf.many(conf, "twin_suffix")
    mine = [s for s in suffixes if rel.endswith(s)]
    others = [rel[:-len(mine[0])] + s for s in suffixes
              if mine and s != mine[0]]
    found = [o for o in others if (root / o).is_file()]
    return found[0] if found else ""


def told(root, rel, conf):
    """The lines for one source: its siblings and what stands above the
    seam, or the rule of a twin. Empty for a source with no sibling."""
    out = []
    pair = twin(root, rel, conf)
    if pair:
        out.append(f"twin of {rel}: {pair}. Keep the symbols of the two "
                   "files equal. A body that both need goes to the file "
                   "with no platform suffix.")
    for role, (members, above) in sets(root, conf).items():
        if rel in members:
            others = [m for m in members if m != rel]
            out.append(f"siblings of {rel}, set `{role}`: "
                       f"{' '.join(others[:SHOWN])}")
            out.append("  A capability that a sibling needs, or may "
                       "need, goes ABOVE the seam. Only a number that "
                       "was measured for this family stays here, with "
                       "its finding named.")
            out += [f"  above the seam, {one} offers: "
                    f"{', '.join(offered(root, one)) or 'no function'}"
                    for one in above[:SHOWN]]
    return out


def lone(root, conf, staged):
    """One line for each sibling set in which a commit changes exactly
    one member and no file above the seam."""
    out = []
    for role, (members, above) in sets(root, conf).items():
        hit = [m for m in members if m in staged]
        if len(hit) == 1 and not any(a in staged for a in above):
            out.append(f"one sibling only, set `{role}`: {hit[0]}. Is the "
                       "capability specific to it? Name the finding in "
                       "the commit message, or move the code above the "
                       "seam.")
    return out
