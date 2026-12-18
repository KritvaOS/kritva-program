#!/usr/bin/env python3
"""Check that each downstream copy of a shared tool equals its kritva-program template (audit finding KCI-X-23).

  check_template_drift.py                       compare every copy listed in shared_tools.json
  check_template_drift.py --summary FILE        also append the Markdown report to FILE ($GITHUB_STEP_SUMMARY)
  check_template_drift.py --write-known         rewrite known_drift.json with the drift found now (review the diff)

A copy passes when its SHA-256 equals the template's in this checkout, or when the copy declares itself a
local variant with the marker line (`kritva-template: local-variant`, in a comment within its first 30 lines;
see tools/repo-templates/README.md). Every other copy, or a listed copy that is missing, is drift.

Ratchet: known_drift.json lists the copies that drifted when the check was introduced. Known drift is reported
and does not fail; new drift (a copy not in that list) fails. A known entry that now matches is reported so the
list can shrink. Public repositories are cloned anonymously (shallow, no credential helper, no prompt); the
private repositories in shared_tools.json are reported as not checked.

Exit status: 0 no new drift, 1 new drift, 2 a repository could not be read. Standard library only.
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parent.parent
CONFIG = HERE / "shared_tools.json"
KNOWN = HERE / "known_drift.json"
BASE_URL = "https://github.com/KritvaOS"
MARKER_LINES = 30


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def declares_variant(path, marker):
    """True when one of the first MARKER_LINES lines of the file holds the marker."""
    with open(path, encoding="utf-8", errors="replace") as fh:
        for i, line in enumerate(fh):
            if i >= MARKER_LINES:
                return False
            if marker in line:
                return True
    return False


def run(cmd, cwd=None):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)


def clone(name, base_url, dest, runner):
    """Anonymous shallow clone. Returns an error string, or None."""
    r = runner(["git", "-c", "credential.helper=", "clone", "--depth", "1", "--quiet", f"{base_url}/{name}.git", str(dest)])
    if r.returncode != 0:
        tail = (r.stderr or "").strip().splitlines()
        return "clone failed: " + (tail[-1][:200] if tail else f"exit {r.returncode}")
    return None


def load_known(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return {(e["repo"], e["path"]) for e in data.get("known", [])}


def check(config, template_root, clones, known):
    """Compare every listed copy. clones maps repo -> checkout folder or an error string.

    Returns a list of row dicts: tool, repo, path, state, where state is one of
    match, local-variant, known-drift, new-drift, known-missing, new-missing, not-checked.
    """
    marker = config["marker"]
    rows = []
    for tool in config["tools"]:
        tpl = Path(template_root) / tool["template"]
        tpl_sha = sha256(tpl)
        for c in tool["copies"]:
            key = (c["repo"], c["path"])
            row = {"tool": tool["name"], "repo": c["repo"], "path": c["path"], "template": tool["template"],
                   "template_sha": tpl_sha, "sha": None}
            where = clones.get(c["repo"])
            if not isinstance(where, Path):
                row["state"] = "not-checked"
                row["note"] = where or "not cloned"
            else:
                f = where / c["path"]
                if not f.is_file():
                    row["state"] = "known-missing" if key in known else "new-missing"
                else:
                    row["sha"] = sha256(f)
                    if row["sha"] == tpl_sha:
                        row["state"] = "match"
                    elif declares_variant(f, marker):
                        row["state"] = "local-variant"
                    else:
                        row["state"] = "known-drift" if key in known else "new-drift"
            if row["state"] in ("match", "local-variant") and key in known:
                row["note"] = "listed in known_drift.json but passes now: remove the entry"
            rows.append(row)
    return rows


def render(rows, private):
    count = lambda *states: sum(1 for r in rows if r["state"] in states)  # noqa: E731
    out = ["# Template drift check", ""]
    out.append(f"{len(rows)} copies: {count('match')} match, {count('local-variant')} declared local variants, "
               f"{count('known-drift', 'known-missing')} known drift, {count('new-drift', 'new-missing')} new drift, "
               f"{count('not-checked')} not checked.")
    out.append("")
    out.append("| Tool | Repository | Path | Result |")
    out.append("|---|---|---|---|")
    label = {"match": "matches template", "local-variant": "declared local variant", "known-drift": "drift (known)",
             "new-drift": "**DRIFT (new)**", "known-missing": "missing (known)", "new-missing": "**MISSING (new)**",
             "not-checked": "not checked"}
    for r in rows:
        res = label[r["state"]]
        if r["state"].endswith("drift"):
            res += f": `{r['sha'][:12]}` vs template `{r['template_sha'][:12]}`"
        if r.get("note"):
            res += f" ({r['note']})"
        out.append(f"| {r['tool']} | {r['repo']} | `{r['path']}` | {res} |")
    out.append("")
    if private:
        out.append("Not checked (private repositories; a read-only token would be needed): " + ", ".join(private) + ".")
        out.append("")
    if count("new-drift", "new-missing"):
        out.append("New drift fails this check. Copy the template into the repository, add the local-variant marker "
                   "to a deliberate variant (tools/repo-templates/README.md), or, in a pull request that changes a "
                   "template on purpose, list the copies still to update in scripts/template_drift/known_drift.json.")
        out.append("")
    return "\n".join(out) + "\n"


def exit_code(rows):
    if any(r["state"] in ("new-drift", "new-missing") for r in rows):
        return 1
    if any(r["state"] == "not-checked" for r in rows):
        return 2
    return 0


def write_known(path, rows):
    known = sorted({(r["repo"], r["path"], r["tool"]) for r in rows
                    if r["state"] in ("known-drift", "new-drift", "known-missing", "new-missing")})
    data = {"_note": "Copies that differ from their kritva-program template and declare no local variant. "
                     "Listed copies are reported, not failed; any other drift fails. Shrink this list; add to it "
                     "only in a pull request that changes a template on purpose. See tools/repo-templates/README.md.",
            "known": [{"repo": r, "path": p, "tool": t} for r, p, t in known]}
    entries = ",\n".join("    " + json.dumps(e) for e in data["known"])
    text = "{\n  \"_note\": " + json.dumps(data["_note"]) + ",\n  \"known\": [\n" + entries + ("\n" if entries else "") + "  ]\n}\n"
    Path(path).write_text(text, encoding="utf-8")


def main(argv=None, runner=run):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--config", default=str(CONFIG))
    ap.add_argument("--known", default=str(KNOWN))
    ap.add_argument("--template-root", default=str(REPO_ROOT), help="checkout that holds the templates (default: this one)")
    ap.add_argument("--base-url", default=BASE_URL, help="where to clone from (tests use a local folder)")
    ap.add_argument("--workdir", help="folder for the clones (default: a temporary folder)")
    ap.add_argument("--summary", help="append the Markdown report to this file (for $GITHUB_STEP_SUMMARY)")
    ap.add_argument("--write-known", action="store_true", help="rewrite the known-drift list from this run")
    a = ap.parse_args(argv)
    os.environ["GIT_TERMINAL_PROMPT"] = "0"  # never prompt for credentials
    config = json.loads(Path(a.config).read_text(encoding="utf-8"))
    private = set(config.get("private_repos", []))
    known = load_known(a.known) if Path(a.known).exists() else set()
    repos = sorted({c["repo"] for t in config["tools"] for c in t["copies"]})
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(a.workdir or tmp)
        work.mkdir(parents=True, exist_ok=True)
        clones = {}
        for name in repos:
            if name in private:
                clones[name] = "private repository"
                continue
            dest = work / name
            err = None if (dest / ".git").exists() else clone(name, a.base_url, dest, runner)
            clones[name] = err or dest
        rows = check(config, a.template_root, clones, known)
    report = render(rows, sorted(private))
    sys.stdout.write(report)
    if a.summary:
        with open(a.summary, "a", encoding="utf-8") as fh:
            fh.write(report)
    if a.write_known:
        write_known(a.known, rows)
        print(f"wrote {a.known}")
        return 0
    return exit_code(rows)


if __name__ == "__main__":
    sys.exit(main())
