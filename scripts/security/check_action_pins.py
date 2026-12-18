#!/usr/bin/env python3
"""Fail when a GitHub Actions `uses:` reference is not pinned to a commit SHA.

Usage: check_action_pins.py [--root DIR] [PATH...]
PATH defaults to .github (relative to --root, default the current
directory). Every *.yml and *.yaml file under each PATH is read, and so is
every action.yml or action.yaml anywhere under --root (composite actions).

A remote reference passes only as owner/repo[/path]@<40 hex digits> followed
by a version comment, for example
    uses: actions/checkout@<sha> # v5.1.0
Local actions (./ or ../) pass. A docker:// image passes only with an
@sha256: digest. Commented-out lines are ignored. The allowed number of
unpinned references is zero: the ratchet started at zero once every
reference was pinned, so any new tag or branch pin fails.

Exit 0 when every reference is pinned, 1 when any is not (printing
PATH:LINE and the reference), 2 on a usage error or an unreadable file.
Standard library only.
"""
import os
import re
import sys

USES = re.compile(r"""^\s*(?:-\s+)?uses:\s*(?P<q>['"]?)(?P<ref>[^\s'"#]+)(?P=q)(?P<rest>.*)$""")
REMOTE_SHA = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+(?:/[^@\s]+)?@[0-9a-f]{40}$")
DOCKER_DIGEST = re.compile(r"^docker://[^\s@]+@sha256:[0-9a-f]{64}$")
VERSION_COMMENT = re.compile(r"^\s+#\s*\S")
SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__"}


def check_line(text):
    """Return None when the line is fine, else a short reason string."""
    if text.lstrip().startswith("#"):
        return None
    m = USES.match(text)
    if not m:
        return None
    ref, rest = m.group("ref"), m.group("rest")
    if ref.startswith("./") or ref.startswith("../"):
        return None
    if ref.startswith("docker://"):
        return None if DOCKER_DIGEST.match(ref) else "docker image without an @sha256: digest: " + ref
    if not REMOTE_SHA.match(ref):
        return "not pinned to a full commit SHA: " + ref
    if not VERSION_COMMENT.match(rest):
        return "SHA pin without a version comment (# vX.Y.Z): " + ref
    return None


def check_file(path):
    """Return a list of (line number, reason) for one file."""
    with open(path, encoding="utf-8") as f:
        lines = f.read().splitlines()
    out = []
    for n, line in enumerate(lines, 1):
        reason = check_line(line)
        if reason:
            out.append((n, reason))
    return out


def collect(root, paths):
    """Return the sorted workflow and action files to check."""
    found = set()
    for p in paths:
        full = os.path.join(root, p)
        if os.path.isfile(full):
            found.add(os.path.normpath(full))
            continue
        for d, dirs, files in os.walk(full):
            dirs[:] = [x for x in dirs if x not in SKIP_DIRS]
            for name in files:
                if name.endswith((".yml", ".yaml")):
                    found.add(os.path.normpath(os.path.join(d, name)))
    for d, dirs, files in os.walk(root):
        dirs[:] = [x for x in dirs if x not in SKIP_DIRS]
        for name in files:
            if name in ("action.yml", "action.yaml"):
                found.add(os.path.normpath(os.path.join(d, name)))
    return sorted(found)


def main(argv):
    root, paths = ".", []
    args = list(argv)
    while args:
        a = args.pop(0)
        if a == "--root":
            if not args:
                print("usage: check_action_pins.py [--root DIR] [PATH...]", file=sys.stderr)
                return 2
            root = args.pop(0)
        elif a in ("-h", "--help"):
            print(__doc__)
            return 0
        elif a.startswith("-"):
            print("unknown option: " + a, file=sys.stderr)
            return 2
        else:
            paths.append(a)
    if not os.path.isdir(root):
        print("not a directory: " + root, file=sys.stderr)
        return 2
    for p in paths or [".github"]:
        if not os.path.exists(os.path.join(root, p)):
            print("path not found: " + p, file=sys.stderr)
            return 2
    bad = 0
    files = collect(root, paths or [".github"])
    for path in files:
        try:
            problems = check_file(path)
        except (OSError, UnicodeDecodeError) as e:
            print("cannot read {}: {}".format(os.path.relpath(path, root), e), file=sys.stderr)
            return 2
        for n, reason in problems:
            print("{}:{}: {}".format(os.path.relpath(path, root), n, reason))
            bad += 1
    if bad:
        print("{} unpinned action reference(s); pin each to a full commit SHA with a version comment".format(bad))
        return 1
    print("action pins OK: {} file(s) checked".format(len(files)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
