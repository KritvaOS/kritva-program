#!/usr/bin/env python3
"""Self-tests for check_template_drift.py (audit finding KCI-X-23). Standard library only; no network.

Run: python3 scripts/template_drift/test_check_template_drift.py -v
Downstream repositories are local git repositories; git runs for real.
"""
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import check_template_drift as ctd  # noqa: E402

TEMPLATE = "#!/usr/bin/env python3\nprint('template')\n"
VARIANT = "#!/usr/bin/env python3\n# kritva-template: local-variant (repository-specific paths)\nprint('variant')\n"


def write(root, rel, text):
    p = Path(root) / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def git_repo(path, files):
    for rel, text in files.items():
        write(path, rel, text)
    env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.invalid",
               GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.invalid")
    for cmd in (["git", "init", "-q", "-b", "main"], ["git", "add", "-A"], ["git", "commit", "-q", "-m", "x"]):
        subprocess.run(cmd, cwd=path, check=True, env=env, capture_output=True)


class Drift(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        t = Path(self.tmp.name)
        self.tpl_root, self.base = t / "template", t / "origin"
        write(self.tpl_root, "scripts/tool.py", TEMPLATE)
        self.config = t / "shared_tools.json"
        self.known = t / "known_drift.json"
        self.config.write_text(json.dumps({
            "marker": "kritva-template: local-variant",
            "private_repos": ["kritva-raas"],
            "tools": [{"name": "tool.py", "template": "scripts/tool.py", "copies": [
                {"repo": "same", "path": "scripts/tool.py"},
                {"repo": "variant", "path": "scripts/tool.py"},
                {"repo": "drifted", "path": "scripts/tool.py"},
            ]}]}))
        self.known.write_text(json.dumps({"known": []}))
        git_repo(self.base / "same.git", {"scripts/tool.py": TEMPLATE})
        git_repo(self.base / "variant.git", {"scripts/tool.py": VARIANT})
        git_repo(self.base / "drifted.git", {"scripts/tool.py": TEMPLATE + "# edited by hand\n"})

    def tearDown(self):
        self.tmp.cleanup()

    def main(self, *extra):
        summary = Path(self.tmp.name) / "summary.md"
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = ctd.main(["--config", str(self.config), "--known", str(self.known), "--template-root", str(self.tpl_root),
                           "--base-url", str(self.base), "--summary", str(summary), *extra])
        return rc, buf.getvalue()

    def set_known(self, *entries):
        self.known.write_text(json.dumps({"known": [{"repo": r, "path": p, "tool": "tool.py"} for r, p in entries]}))

    def test_new_drift_fails(self):
        rc, out = self.main()
        self.assertEqual(rc, 1)
        self.assertIn("| tool.py | same | `scripts/tool.py` | matches template |", out)
        self.assertIn("| tool.py | variant | `scripts/tool.py` | declared local variant |", out)
        self.assertIn("| tool.py | drifted | `scripts/tool.py` | **DRIFT (new)**", out)
        self.assertIn("Not checked (private repositories; a read-only token would be needed): kritva-raas.", out)

    def test_known_drift_is_reported_and_passes(self):
        self.set_known(("drifted", "scripts/tool.py"))
        rc, out = self.main()
        self.assertEqual(rc, 0)
        self.assertIn("drift (known)", out)
        self.assertIn("3 copies: 1 match, 1 declared local variants, 1 known drift, 0 new drift, 0 not checked.", out)

    def test_marker_after_line_30_does_not_count(self):
        git_repo(self.base / "late.git", {"scripts/tool.py": "x = 1\n" * 30 + "# kritva-template: local-variant\n"})
        cfg = json.loads(self.config.read_text())
        cfg["tools"][0]["copies"].append({"repo": "late", "path": "scripts/tool.py"})
        self.config.write_text(json.dumps(cfg))
        self.set_known(("drifted", "scripts/tool.py"))
        rc, out = self.main()
        self.assertEqual(rc, 1)
        self.assertIn("| tool.py | late | `scripts/tool.py` | **DRIFT (new)**", out)

    def test_missing_copy_is_new_drift(self):
        git_repo(self.base / "nofile.git", {"README.md": "x\n"})
        cfg = json.loads(self.config.read_text())
        cfg["tools"][0]["copies"].append({"repo": "nofile", "path": "scripts/tool.py"})
        self.config.write_text(json.dumps(cfg))
        self.set_known(("drifted", "scripts/tool.py"))
        rc, out = self.main()
        self.assertEqual(rc, 1)
        self.assertIn("**MISSING (new)**", out)

    def test_template_change_turns_every_copy_into_new_drift(self):
        write(self.tpl_root, "scripts/tool.py", TEMPLATE + "print('changed')\n")
        self.set_known(("drifted", "scripts/tool.py"))
        rc, out = self.main()
        self.assertEqual(rc, 1)
        self.assertIn("| tool.py | same | `scripts/tool.py` | **DRIFT (new)**", out)

    def test_fixed_known_entry_is_flagged_for_removal(self):
        self.set_known(("drifted", "scripts/tool.py"), ("same", "scripts/tool.py"))
        rc, out = self.main()
        self.assertEqual(rc, 0)
        self.assertIn("listed in known_drift.json but passes now: remove the entry", out)

    def test_unreadable_repository_exits_2(self):
        cfg = json.loads(self.config.read_text())
        cfg["tools"][0]["copies"].append({"repo": "absent", "path": "scripts/tool.py"})
        self.config.write_text(json.dumps(cfg))
        self.set_known(("drifted", "scripts/tool.py"))
        rc, out = self.main()
        self.assertEqual(rc, 2)
        self.assertIn("not checked (clone failed", out)

    def test_private_repository_is_never_cloned(self):
        git_repo(self.base / "kritva-raas.git", {"scripts/tool.py": TEMPLATE})
        cfg = json.loads(self.config.read_text())
        cfg["tools"][0]["copies"].append({"repo": "kritva-raas", "path": "scripts/tool.py"})
        self.config.write_text(json.dumps(cfg))
        self.set_known(("drifted", "scripts/tool.py"))
        rc, out = self.main()
        self.assertEqual(rc, 2)
        self.assertIn("| tool.py | kritva-raas | `scripts/tool.py` | not checked (private repository) |", out)

    def test_write_known_records_current_drift(self):
        rc, _ = self.main("--write-known")
        self.assertEqual(rc, 0)
        self.assertEqual(json.loads(self.known.read_text())["known"],
                         [{"repo": "drifted", "path": "scripts/tool.py", "tool": "tool.py"}])
        self.assertEqual(self.main()[0], 0)


class Records(unittest.TestCase):
    """The committed configuration and known-drift list are consistent with this repository."""

    def test_every_template_exists_and_known_entries_are_listed_copies(self):
        cfg = json.loads(ctd.CONFIG.read_text())
        copies = set()
        for tool in cfg["tools"]:
            self.assertTrue((ctd.REPO_ROOT / tool["template"]).is_file(), tool["template"])
            copies |= {(c["repo"], c["path"]) for c in tool["copies"]}
        self.assertIn("scripts/pipeline/pr_gate.py", [t["template"] for t in cfg["tools"]])
        self.assertIn("tools/repo-templates/progress_report.py", [t["template"] for t in cfg["tools"]])
        for e in json.loads(ctd.KNOWN.read_text())["known"]:
            self.assertIn((e["repo"], e["path"]), copies)

    def test_marker_is_documented(self):
        readme = (ctd.REPO_ROOT / "tools" / "repo-templates" / "README.md").read_text()
        self.assertIn(json.loads(ctd.CONFIG.read_text())["marker"], readme)


if __name__ == "__main__":
    unittest.main()
