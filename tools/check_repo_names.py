#!/usr/bin/env python3
"""Check that tracked files use the Enterprise repository's canonical name, kritva-enterprise-program (D-246).

The old name with an underscore is reported wherever it appears, except in records that keep the name they were
written with: the decision log, the decision data, the review records and the copies under sources/ (each repository
fixes its own name). Tests are skipped too, since they may hold the old name as a fixture.

Audit finding KCI-X-18. Reads tracked files and writes nothing. Exit codes: 0 clean; 1 the old name appears;
2 the file list could not be read.
"""
import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OLD = "kritva-enterprise" + "_program"      # built here so that this file does not hold the old name
NEW = "kritva-enterprise-program"
RECORDS = ("v2/DECISIONS.md", "v2/planning/decisions.json")
RECORD_DIRS = ("v2/reviews/", "sources/", "tests/")


def is_record(path):
    return path in RECORDS or path.startswith(RECORD_DIRS)


def findings(files):
    """[(path, line number, line)] for each line that holds the old name outside the records."""
    out = []
    for path, text in sorted(files.items()):
        if is_record(path):
            continue
        for n, line in enumerate(text.splitlines(), 1):
            if OLD in line:
                out.append((path, n, line.strip()))
    return out


def tracked_files(root):
    names = subprocess.run(["git", "-C", str(root), "ls-files", "-z"], capture_output=True, check=True).stdout
    files = {}
    for name in names.decode("utf-8").split("\0"):
        if name:
            try:
                files[name] = (root / name).read_text(encoding="utf-8", errors="replace")
            except (OSError, IsADirectoryError):
                continue
    return files


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--root", type=Path, default=ROOT, help="repository root (default: this repository)")
    args = ap.parse_args(argv)
    try:
        found = findings(tracked_files(args.root))
    except (OSError, subprocess.CalledProcessError) as exc:
        print("check_repo_names: %s" % exc, file=sys.stderr)
        return 2
    for path, n, line in found:
        print("OLD NAME %s:%d: %s" % (path, n, line[:160]))
    if found:
        print("check_repo_names: %d line(s) use the old Enterprise repository name; use %s (D-246)" % (len(found), NEW))
        return 1
    print("check_repo_names: every live reference uses %s" % NEW)
    return 0


if __name__ == "__main__":
    sys.exit(main())
