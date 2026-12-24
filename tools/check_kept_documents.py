#!/usr/bin/env python3
"""Check that no kept program document under v2/ is still a skeleton or a template, or says TBD.

A kept document is a Markdown file directly under v2/ whose **Status:** line does not start with RETIRED.
It fails when it contains the word SKELETON or TBD, or when its status is TEMPLATE. A retired document
(D-245) is a record kept as it was, so it is skipped, and so is the decision log. Documents listed in KNOWN are reported but do not
fail; each entry says why, and the list only shrinks.

Audit finding KCI-PROG-04. Reads files and writes nothing. Exit codes: 0 clean; 1 a kept document fails;
2 v2/ could not be read.
"""
import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATUS = re.compile(r"^\*\*Status:\*\*\s*(.*)$", re.M)
MARKERS = re.compile(r"\b(SKELETON|TBD)\b")

# Records, not plans: the decision log quotes these words when it records a decision about them.
RECORDS = {"DECISIONS.md"}

# Kept documents that still say TBD and that the Owner's choice of 2026-12-24 (D-245) did not cover.
KNOWN = {
    "WORKSTREAM_STATUS.md": "planning-discussion statuses marked UNVERIFIED; not in the set D-245 retired",
}


def status(text):
    m = STATUS.search(text)
    return m.group(1).strip() if m else ""


def problems(name, text):
    """Problems for one document, or [] when it is retired or clean."""
    st = status(text)
    if st.upper().startswith("RETIRED"):
        return []
    out = []
    if st.upper().startswith("TEMPLATE"):
        out.append("status is TEMPLATE")
    found = sorted(set(MARKERS.findall(text)))
    if found:
        out.append("says " + " and ".join(found))
    return out


def check(v2):
    """(failures, known) as lists of (name, problems)."""
    failures, known = [], []
    for p in sorted(v2.glob("*.md")):
        if p.name in RECORDS:
            continue
        probs = problems(p.name, p.read_text(encoding="utf-8"))
        if probs:
            (known if p.name in KNOWN else failures).append((p.name, probs))
    return failures, known


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--root", type=Path, default=ROOT, help="repository root (default: this repository)")
    args = ap.parse_args(argv)
    v2 = args.root / "v2"
    if not v2.is_dir():
        print("check_kept_documents: %s is not a directory" % v2, file=sys.stderr)
        return 2
    try:
        failures, known = check(v2)
    except OSError as exc:
        print("check_kept_documents: %s" % exc, file=sys.stderr)
        return 2
    for name, probs in known:
        print("KNOWN v2/%s: %s (%s)" % (name, "; ".join(probs), KNOWN[name]))
    for name, probs in failures:
        print("FAIL v2/%s: %s" % (name, "; ".join(probs)))
    if failures:
        print("check_kept_documents: %d kept document(s) still unfinished" % len(failures))
        return 1
    print("check_kept_documents: no kept document under v2/ is a skeleton or template or says TBD")
    return 0


if __name__ == "__main__":
    sys.exit(main())
