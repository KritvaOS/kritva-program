#!/usr/bin/env python3
"""Weekly supply-chain audit of the public KritvaOS repositories (audit finding KCI-X-16).

  supply_chain_audit.py                       clone each public repository anonymously and report
  supply_chain_audit.py --summary FILE        also append the Markdown report to FILE ($GITHUB_STEP_SUMMARY)
  supply_chain_audit.py --repos kritva-sense  only these repositories (names from PUBLIC_REPOS or PRIVATE_REPOS)

For each public repository it:
  - runs pip-audit on every *requirements*.txt file and on the dependencies declared in every pyproject.toml;
  - runs `npm audit --package-lock-only` next to every package-lock.json or npm-shrinkwrap.json;
  - lists `uses:` references in workflows and actions that are pinned to a tag or branch, not a 40-character SHA;
  - lists `pip install` lines in workflows, Makefiles, shell scripts and Dockerfiles that do not check hashes.

It reports only: it opens no issue, pushes nothing, needs no secret and changes no repository. Clones are
anonymous (no credential helper, no prompt), so a private repository cannot be read; the repositories in
PRIVATE_REPOS are listed as "not checked" until a read-only token is configured (an Owner action).

Exit status: 0 nothing found, 1 at least one known advisory (pip-audit or npm audit), 2 no advisory but a
check could not run (clone failure, audit tool error). Tag-pinned actions and unhashed pip installs are
reported but do not change the exit status. Standard library only; pip-audit and npm are external tools.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

# The 13 repositories in the scope of audit AUD-2026-12-14-full. Edit these two lists to change the scope.
PUBLIC_REPOS = [
    "kritva-program", "kritva-core", "kritvaos-community", "kritva-sense", "kritva-motion", "kritva-mind",
    "kritva-skill", "kritva-sdk", "kritva-studio", "kritva-sim", "kritva-standard",
]
PRIVATE_REPOS = ["kritva-enterprise-program", "kritva-raas"]
BASE_URL = "https://github.com/KritvaOS"

SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", "dist", "build", ".tox"}
SHA = re.compile(r"^[0-9a-f]{40}$")
USES = re.compile(r"""^\s*(?:-\s*)?uses:\s*["']?([^"'\s#]+)""")
PIP_INSTALL = re.compile(r"\b(?:pip3?|python3?\s+-m\s+pip|uv\s+pip)\s+install\b")
REQ_FILE = re.compile(r"(?:^|\s)(?:-r|--requirement)[\s=]+(\S+)")
NAME = re.compile(r"^([A-Za-z0-9][A-Za-z0-9._-]*)")


def canon(name):
    return re.sub(r"[-_.]+", "-", name).lower()


def walk(root):
    """Yield every file under root, skipping VCS, virtualenv and dependency folders."""
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for f in sorted(filenames):
            yield Path(dirpath) / f


def rel(path, root):
    return Path(path).relative_to(root).as_posix()


# ---------------------------------------------------------------- file discovery and static scans

def find_manifests(root):
    """Return (requirements files, pyproject files, npm lockfiles, unsupported lockfiles), as paths."""
    reqs, pyprojects, locks, other = [], [], [], []
    for p in walk(root):
        n = p.name
        if n.endswith(".txt") and "requirements" in n:
            reqs.append(p)
        elif n == "pyproject.toml":
            pyprojects.append(p)
        elif n in ("package-lock.json", "npm-shrinkwrap.json"):
            locks.append(p)
        elif n in ("yarn.lock", "pnpm-lock.yaml"):
            other.append(p)
    return reqs, pyprojects, locks, other


def tag_pinned_actions(root):
    """Return [(file, line, reference)] for `uses:` references not pinned to a full commit SHA."""
    files = []
    wf = Path(root) / ".github" / "workflows"
    if wf.is_dir():
        files += sorted(p for p in wf.iterdir() if p.suffix in (".yml", ".yaml"))
    files += [p for p in walk(root) if p.name in ("action.yml", "action.yaml")]
    out = []
    for f in files:
        for i, line in enumerate(f.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            m = USES.match(line)
            if not m:
                continue
            ref = m.group(1)
            if ref.startswith(("./", "docker://")) or "@" not in ref:
                continue
            if not SHA.match(ref.rsplit("@", 1)[1]):
                out.append((rel(f, root), i, ref))
    return out


def requirement_lines(text):
    """Join backslash continuations and drop comments; return the logical lines."""
    out, cur = [], ""
    for raw in text.splitlines():
        line = raw.split(" #", 1)[0].rstrip() if not raw.lstrip().startswith("#") else ""
        if line.endswith("\\"):
            cur += line[:-1] + " "
            continue
        cur += line
        if cur.strip():
            out.append(cur.strip())
        cur = ""
    if cur.strip():
        out.append(cur.strip())
    return out


def fully_hashed(path):
    """True when every requirement in the file carries --hash (pip then checks hashes for all of them)."""
    try:
        lines = requirement_lines(Path(path).read_text(encoding="utf-8", errors="replace"))
    except OSError:
        return False
    reqs = [l for l in lines if not l.startswith("-")]
    return bool(reqs) and all("--hash=" in l for l in reqs)


def unhashed_pip_installs(root):
    """Return [(file, line, text)] for pip install commands that do not check hashes."""
    out = []
    root = Path(root)
    for p in walk(root):
        n = p.name
        in_wf = ".github" in p.relative_to(root).parts and p.suffix in (".yml", ".yaml")
        if not (in_wf or n.startswith("Makefile") or n.endswith((".mk", ".sh")) or n.startswith(("Dockerfile", "Containerfile"))):
            continue
        for i, line in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            s = line.strip()
            m = PIP_INSTALL.search(s)
            if s.startswith("#") or not m or "--require-hashes" in s or "echo" in s[:m.start()]:
                continue
            files = REQ_FILE.findall(s)
            if files and all(fully_hashed(root / f) or fully_hashed(p.parent / f) for f in files):
                continue
            out.append((rel(p, root), i, s[:160]))
    return out


# ---------------------------------------------------------------- dependency lists for pip-audit

def sanitize_requirements(text):
    """Keep only named requirements; drop options, includes, editable and local-path installs.

    Returns (lines, skipped). Includes (-r) are not followed because every requirements*.txt file is
    audited on its own; local paths and editable installs would install the repository itself.
    """
    keep, skipped = [], 0
    for line in requirement_lines(text):
        req = line.split(" --", 1)[0].strip()
        if req.startswith(("-", ".", "/", "file:", "git+")) or "@ file:" in req or not NAME.match(req):
            skipped += 1
            continue
        keep.append(req)
    return keep, skipped


def pyproject_requirements(path):
    """Return (project name, requirements) from [build-system] requires, [project] dependencies and
    optional-dependencies, and [dependency-groups]; requirements on the project itself are dropped."""
    data = tomllib.loads(Path(path).read_text(encoding="utf-8"))
    project = data.get("project", {})
    name = canon(project.get("name", ""))
    reqs = list(data.get("build-system", {}).get("requires", [])) + list(project.get("dependencies", []))
    for extra in project.get("optional-dependencies", {}).values():
        reqs += extra
    for group in data.get("dependency-groups", {}).values():
        reqs += [r for r in group if isinstance(r, str)]
    out = []
    for r in reqs:
        m = NAME.match(r.strip())
        if m and canon(m.group(1)) != name and r not in out:
            out.append(r.strip())
    return name, out


# ---------------------------------------------------------------- running the audit tools

def run(cmd, cwd=None):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)


def parse_pip_audit(stdout, stderr=""):
    """Return (vulns, error). vulns is [(package, version, advisory id, fixed versions)]."""
    try:
        data = json.loads(stdout)
    except ValueError:
        tail = (stderr or stdout).strip().splitlines()
        return [], "pip-audit gave no JSON: " + (tail[-1][:200] if tail else "no output")
    deps = data.get("dependencies", data if isinstance(data, list) else [])
    vulns = []
    for d in deps:
        for v in d.get("vulns", []):
            item = (d.get("name", "?"), d.get("version", "?"), v.get("id", "?"), ", ".join(v.get("fix_versions", [])) or "none")
            if item not in vulns:
                vulns.append(item)
    return vulns, None


def parse_npm_audit(stdout):
    """Return (counts by severity with 'total', error)."""
    try:
        data = json.loads(stdout)
    except ValueError:
        return {}, "npm audit gave no JSON"
    if "error" in data:
        err = data["error"]
        return {}, "npm audit error: " + str(err.get("summary", err) if isinstance(err, dict) else err)[:200]
    counts = data.get("metadata", {}).get("vulnerabilities", {})
    if "total" not in counts:
        counts = dict(counts, total=sum(v for v in counts.values() if isinstance(v, int)))
    return counts, None


def audit_python(req_list, label, pip_audit, runner):
    """Run pip-audit over a list of requirement strings. Returns a result dict."""
    if not req_list:
        return {"target": label, "tool": "pip-audit", "status": "no dependencies", "vulns": []}
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as fh:
        fh.write("\n".join(req_list) + "\n")
        tmp = fh.name
    try:
        r = runner(pip_audit + ["-r", tmp, "--format", "json", "--progress-spinner", "off"])
    finally:
        os.unlink(tmp)
    vulns, err = parse_pip_audit(r.stdout, r.stderr)
    status = "error" if err else ("advisories" if vulns else "clean")
    return {"target": label, "tool": "pip-audit", "status": status, "vulns": vulns, "error": err}


def audit_repo(name, root, pip_audit, npm, runner):
    """Scan one cloned repository. Returns the per-repository result dict."""
    root = Path(root)
    reqs, pyprojects, locks, other = find_manifests(root)
    results = []
    for f in reqs:
        lines, skipped = sanitize_requirements(f.read_text(encoding="utf-8", errors="replace"))
        res = audit_python(lines, rel(f, root), pip_audit, runner)
        if skipped:
            res["note"] = f"{skipped} line(s) skipped (options, includes, local or editable installs)"
        results.append(res)
    for f in pyprojects:
        try:
            _, lines = pyproject_requirements(f)
        except (tomllib.TOMLDecodeError, OSError) as e:
            results.append({"target": rel(f, root), "tool": "pip-audit", "status": "error", "vulns": [], "error": f"cannot read: {e}"})
            continue
        results.append(audit_python(lines, rel(f, root), pip_audit, runner))
    for f in locks:
        r = runner(npm + ["audit", "--package-lock-only", "--json"], cwd=str(f.parent))
        counts, err = parse_npm_audit(r.stdout)
        total = counts.get("total", 0)
        results.append({"target": rel(f, root), "tool": "npm audit", "status": "error" if err else ("advisories" if total else "clean"),
                        "counts": counts, "error": err})
    for f in other:
        results.append({"target": rel(f, root), "tool": "-", "status": "not checked (yarn or pnpm lockfile)"})
    return {"repo": name, "status": "checked", "results": results,
            "tag_pins": tag_pinned_actions(root), "unhashed_pip": unhashed_pip_installs(root)}


def clone(name, base_url, dest, runner):
    """Anonymous shallow clone. Returns an error string, or None."""
    cmd = ["git", "-c", "credential.helper=", "clone", "--depth", "1", "--quiet",
           f"{base_url}/{name}.git", str(dest)]
    r = runner(cmd)
    if r.returncode != 0:
        tail = (r.stderr or "").strip().splitlines()
        return "clone failed: " + (tail[-1][:200] if tail else f"exit {r.returncode}")
    return None


# ---------------------------------------------------------------- report

def advisory_count(repo):
    n = 0
    for r in repo.get("results", []):
        n += len(r.get("vulns", [])) if r["tool"] == "pip-audit" else r.get("counts", {}).get("total", 0) if r["tool"] == "npm audit" else 0
    return n


def error_count(repo):
    return (1 if repo["status"] == "error" else 0) + sum(1 for r in repo.get("results", []) if r.get("status") == "error")


def render(repos, private, limit=20):
    out = ["# Supply-chain audit", ""]
    out.append("Report only: this run opens no issue, pushes nothing and uses no secret.")
    out.append("")
    out.append("| Repository | Status | Python and npm targets | Known advisories | Errors | Tag-pinned actions | Unhashed pip installs |")
    out.append("|---|---|---|---|---|---|---|")
    for r in repos:
        if r["status"] == "checked":
            out.append(f"| {r['repo']} | checked | {len(r['results'])} | {advisory_count(r)} | {error_count(r)} | {len(r['tag_pins'])} | {len(r['unhashed_pip'])} |")
        else:
            out.append(f"| {r['repo']} | {r['status']} | - | - | {error_count(r)} | - | - |")
    for name in private:
        out.append(f"| {name} | not checked (private; needs a read-only token, Owner action) | - | - | - | - | - |")
    out.append("")
    for r in repos:
        if r["status"] != "checked":
            out += [f"## {r['repo']}", "", f"- {r.get('error', r['status'])}", ""]
            continue
        lines = []
        for res in r["results"]:
            extra = f" ({res['note']})" if res.get("note") else ""
            if res.get("error"):
                lines.append(f"- `{res['target']}` ({res['tool']}): ERROR {res['error']}")
            elif res["tool"] == "npm audit":
                c = res["counts"]
                sev = ", ".join(f"{k} {c[k]}" for k in ("critical", "high", "moderate", "low", "info") if c.get(k))
                lines.append(f"- `{res['target']}` (npm audit): {res['status']}" + (f": {sev}" if sev else ""))
            else:
                lines.append(f"- `{res['target']}` ({res['tool']}): {res['status']}{extra}")
                for pkg, ver, vid, fix in res.get("vulns", []):
                    lines.append(f"  - {pkg} {ver}: {vid} (fixed in: {fix})")
        if r["tag_pins"]:
            lines.append(f"- Tag-pinned actions ({len(r['tag_pins'])}):")
            lines += [f"  - `{f}:{n}` {ref}" for f, n, ref in r["tag_pins"][:limit]]
            if len(r["tag_pins"]) > limit:
                lines.append(f"  - ... and {len(r['tag_pins']) - limit} more")
        if r["unhashed_pip"]:
            lines.append(f"- Unhashed pip installs ({len(r['unhashed_pip'])}):")
            lines += [f"  - `{f}:{n}` {txt}" for f, n, txt in r["unhashed_pip"][:limit]]
            if len(r["unhashed_pip"]) > limit:
                lines.append(f"  - ... and {len(r['unhashed_pip']) - limit} more")
        if lines:
            out += [f"## {r['repo']}", ""] + lines + [""]
    adv = sum(advisory_count(r) for r in repos)
    errs = sum(error_count(r) for r in repos)
    out.append(f"Total: {adv} known advisories, {errs} check(s) that could not run, "
               f"{len(private)} private repositories not checked.")
    return "\n".join(out) + "\n"


def exit_code(repos):
    if any(advisory_count(r) for r in repos):
        return 1
    if any(error_count(r) for r in repos):
        return 2
    return 0


def main(argv=None, runner=run):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--repos", nargs="*", help="limit to these repository names")
    ap.add_argument("--base-url", default=BASE_URL, help="where to clone from (tests use a local folder)")
    ap.add_argument("--workdir", help="folder for the clones (default: a temporary folder)")
    ap.add_argument("--summary", help="append the Markdown report to this file (for $GITHUB_STEP_SUMMARY)")
    ap.add_argument("--pip-audit", default=f"{sys.executable} -m pip_audit", help="pip-audit command")
    ap.add_argument("--npm", default="npm", help="npm command")
    a = ap.parse_args(argv)
    os.environ["GIT_TERMINAL_PROMPT"] = "0"  # never prompt for credentials: a private repository just fails to clone
    names = set(a.repos) if a.repos else None
    public = [n for n in PUBLIC_REPOS if names is None or n in names]
    private = [n for n in PRIVATE_REPOS if names is None or n in names]
    unknown = sorted((names or set()) - set(PUBLIC_REPOS) - set(PRIVATE_REPOS))
    if unknown:
        ap.error("unknown repositories: " + ", ".join(unknown))
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(a.workdir or tmp)
        work.mkdir(parents=True, exist_ok=True)
        repos = []
        for name in public:
            dest = work / name
            err = None if dest.is_dir() and (dest / ".git").exists() else clone(name, a.base_url, dest, runner)
            if err:
                repos.append({"repo": name, "status": "error", "error": err})
                continue
            repos.append(audit_repo(name, dest, a.pip_audit.split(), a.npm.split(), runner))
    report = render(repos, private)
    sys.stdout.write(report)
    if a.summary:
        with open(a.summary, "a", encoding="utf-8") as fh:
            fh.write(report)
    return exit_code(repos)


if __name__ == "__main__":
    sys.exit(main())
