#!/usr/bin/env python3
"""Report how fresh the committed copies in sources/ are. Report only: it changes nothing.

Reads sources/MANIFEST.json (written by tools/refresh_sources.py) and, for each source, reports the age of the
copy against the manifest's own limits: FRESH <= warn_hours, WARN <= stale_hours, STALE beyond. A source whose
last fetch failed is reported as FETCH_FAILED and never as fresh.

With --remote it also reads the current head of each source's ref from the public GitHub API, without any token or
credential, and reports whether the repository has moved since the copy was fetched. A repository that cannot be
read anonymously (private, renamed or rate-limited) is reported as NOT_CHECKED.

It never refreshes sources/, writes to a repository, opens an issue or pull request, or fixes anything. The only file
it may write is the Markdown summary named by --summary (the job summary in CI). Refreshing stays a manual step:
python3 tools/refresh_sources.py.

Exit codes: 0 no source is STALE or FETCH_FAILED; 1 at least one is; 2 the manifest could not be read, or --remote
could not check a source.
"""
import argparse
import datetime as dt
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

API = "https://api.github.com"
REPO = re.compile(r"^KritvaOS/[A-Za-z0-9._-]+$")
REF = re.compile(r"^[A-Za-z0-9._/-]+$")
SHA = re.compile(r"^[0-9a-f]{40}$")
DEFAULT_WARN, DEFAULT_STALE = 24, 72


def parse_ts(s):
    return dt.datetime.fromisoformat(str(s).replace("Z", "+00:00"))


def freshness(fetched_at, now, warn_hours, stale_hours):
    try:
        hours = (now - parse_ts(fetched_at)).total_seconds() / 3600
    except (TypeError, ValueError):
        return None, "UNKNOWN"
    return hours, "FRESH" if hours <= warn_hours else ("WARN" if hours <= stale_hours else "STALE")


def remote_head(repo, ref, timeout=20):
    """Current commit of ref, read anonymously. Returns (sha, None) or (None, reason). Sends no credential."""
    if not REPO.match(str(repo)) or not REF.match(str(ref)) or ".." in str(ref) or ".." in str(repo):
        return None, "not a KritvaOS repository and branch name"
    req = urllib.request.Request(f"{API}/repos/{repo}/commits/{ref}",
                                 headers={"Accept": "application/vnd.github.sha", "User-Agent": "kritva-source-freshness"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            sha = r.read(100).decode("ascii", "replace").strip()
    except urllib.error.HTTPError as e:
        return None, f"HTTP {e.code}"
    except (urllib.error.URLError, OSError) as e:
        return None, f"not reachable ({type(e).__name__})"
    return (sha, None) if SHA.match(sha) else (None, "unexpected answer")


def check(manifest, now, remote=None):
    """-> (rows, exit_code). remote: callable(repo, ref) -> (sha, reason), or None to skip the remote check."""
    warn = manifest.get("warn_hours", DEFAULT_WARN)
    stale = manifest.get("stale_hours", DEFAULT_STALE)
    rows, worst = [], 0
    for ws, s in sorted((manifest.get("sources") or {}).items()):
        hours, fresh = freshness(s.get("fetched_at"), now, warn, stale)
        if s.get("state") not in (None, "FETCHED"):
            fresh = str(s.get("state"))
        row = {"source": ws, "repo": s.get("repo", ""), "ref": s.get("ref", ""), "fetched_at": s.get("fetched_at", ""),
               "age_hours": None if hours is None else round(hours, 1), "freshness": fresh,
               "fetched_head": s.get("fetched_head", ""), "upstream": "not checked"}
        if fresh not in ("FRESH", "WARN"):
            worst = max(worst, 1)
        if remote is not None:
            sha, why = remote(row["repo"], row["ref"])
            if sha is None:
                row["upstream"] = f"NOT_CHECKED: {why}"
                worst = 2
            elif sha == row["fetched_head"]:
                row["upstream"] = "unchanged since the copy"
            else:
                row["upstream"] = f"moved to {sha[:7]}"
        rows.append(row)
    if not rows:
        worst = 2
    return rows, worst


def markdown(rows, now, code, stale_hours):
    n_stale = sum(r["freshness"] not in ("FRESH", "WARN") for r in rows)
    head = ("No source copy is past its limit." if code == 0 else
            f"{n_stale} of {len(rows)} source copies are past the {stale_hours}-hour limit or failed to fetch." if code == 1 else
            "The check could not finish; see the rows marked NOT_CHECKED.")
    out = ["## Source freshness (report only)", "", f"Checked {now.strftime('%Y-%m-%d %H:%M UTC')}. {head}",
           "Nothing was refreshed or changed. To refresh: `python3 tools/refresh_sources.py`, then review the pull request.", "",
           "| Source | Repository | Fetched | Age (hours) | Freshness | Upstream since the copy |", "|---|---|---|---|---|---|"]
    for r in rows:
        out.append(f"| {r['source']} | {r['repo']} | {r['fetched_at']} | {'' if r['age_hours'] is None else r['age_hours']} "
                   f"| {r['freshness']} | {r['upstream']} |")
    return "\n".join(out) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=str(Path(__file__).resolve().parents[1]))
    ap.add_argument("--now", help="ISO time (tests)")
    ap.add_argument("--remote", action="store_true", help="also read each source's current head anonymously")
    ap.add_argument("--summary", help="append the Markdown report to this file (for example $GITHUB_STEP_SUMMARY)")
    a = ap.parse_args(argv)
    now = parse_ts(a.now) if a.now else dt.datetime.now(dt.timezone.utc)
    try:
        manifest = json.loads((Path(a.root) / "sources" / "MANIFEST.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        print(f"cannot read sources/MANIFEST.json: {e}", file=sys.stderr)
        return 2
    rows, code = check(manifest, now, remote_head if a.remote else None)
    text = markdown(rows, now, code, manifest.get("stale_hours", DEFAULT_STALE))
    print(text, end="")
    if a.summary:
        with open(a.summary, "a", encoding="utf-8") as f:
            f.write(text)
    return code


if __name__ == "__main__":
    sys.exit(main())
