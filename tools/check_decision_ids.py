#!/usr/bin/env python3
"""Check that every decision ID cited in this repository has a row in v2/DECISIONS.md or is a withheld ID.

A cited ID is any D-nnn in a tracked file (git ls-files). It is accounted for when:
  - v2/DECISIONS.md has a row for it (a table line starting "| D-nnn"), or
  - it is named in the withheld-IDs sentence of v2/DECISIONS.md, the one that says the decisions "concern private
    records" (single IDs and D-aaa..D-bbb ranges are read from that sentence; this tool names none itself), or
  - every file that cites it is under tests/ (test fixtures such as D-900 and D-999 are placeholders, not decisions).
Anything else is a dangling ID, reported with the files that cite it.

This is audit finding KCI-PROG-02's check: the withheld list already exists, so the check only stops new dangling
IDs. It reads files and writes nothing. Exit codes: 0 no dangling ID; 1 at least one; 2 DECISIONS.md or its withheld
sentence could not be read.
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DECISIONS = "v2/DECISIONS.md"
ID = re.compile(r"\bD-(\d{3,4})\b")
ROW = re.compile(r"^\|\s*D-(\d{3,4})\b", re.M)
RANGE = re.compile(r"\bD-(\d{3,4})\s*\.\.\s*D-(\d{3,4})\b")
WITHHELD_MARK = "concern private records"


def fmt(n):
    return "D-%03d" % n


def rows(text):
    return {fmt(int(n)) for n in ROW.findall(text)}


def withheld(text):
    """The IDs named in the withheld sentence, or None when there is no such sentence."""
    lines = [line for line in text.splitlines() if WITHHELD_MARK in line and not line.lstrip().startswith("|")]
    if not lines:
        return None
    out = set()
    for line in lines:
        for a, b in RANGE.findall(line):
            lo, hi = int(a), int(b)
            if lo > hi:
                raise ValueError("range D-%s..D-%s runs backwards" % (a, b))
            out.update(fmt(n) for n in range(lo, hi + 1))
        out.update(fmt(int(n)) for n in ID.findall(RANGE.sub("", line)))
    return out


def citations(files):
    """{ID: set of files that cite it} over the given {path: text}."""
    cited = {}
    for path, text in files.items():
        for n in ID.findall(text):
            cited.setdefault(fmt(int(n)), set()).add(path)
    return cited


def dangling(decisions_text, files):
    """Sorted list of (ID, sorted files) for cited IDs that are not accounted for."""
    known = rows(decisions_text)
    held = withheld(decisions_text)
    if held is None:
        raise ValueError("%s has no withheld-IDs sentence (%r)" % (DECISIONS, WITHHELD_MARK))
    out = []
    for did, paths in sorted(citations(files).items()):
        if did in known or did in held:
            continue
        if all(p.startswith("tests/") for p in paths):
            continue
        out.append((did, sorted(paths)))
    return out


def tracked_files(root):
    names = subprocess.run(["git", "-C", str(root), "ls-files", "-z"], capture_output=True, check=True).stdout
    files = {}
    for name in names.decode("utf-8").split("\0"):
        if not name:
            continue
        p = root / name
        try:
            files[name] = p.read_text(encoding="utf-8", errors="replace")
        except (OSError, IsADirectoryError):
            continue
    return files


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--root", type=Path, default=ROOT, help="repository root (default: this repository)")
    args = ap.parse_args(argv)
    try:
        text = (args.root / DECISIONS).read_text(encoding="utf-8")
        found = dangling(text, tracked_files(args.root))
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        print("check_decision_ids: %s" % exc, file=sys.stderr)
        return 2
    if not found:
        print("check_decision_ids: every cited decision ID has a row in %s or is withheld there" % DECISIONS)
        return 0
    for did, paths in found:
        print("DANGLING %s cited in %s" % (did, ", ".join(paths)))
    print("check_decision_ids: %d cited decision ID(s) without a row in %s and not withheld" % (len(found), DECISIONS))
    return 1


if __name__ == "__main__":
    sys.exit(main())
