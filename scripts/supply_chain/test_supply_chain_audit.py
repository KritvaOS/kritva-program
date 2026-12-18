#!/usr/bin/env python3
"""Self-tests for supply_chain_audit.py (audit finding KCI-X-16). Standard library only; no network.

Run: python3 scripts/supply_chain/test_supply_chain_audit.py -v
pip-audit and npm are replaced by a fake runner; git runs for real against local repositories.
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
from types import SimpleNamespace

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import supply_chain_audit as sca  # noqa: E402

SHA40 = "fbc6f3992d24b796d5a048ff273f7fcc4a7b6c09"
VULN_JSON = json.dumps({"dependencies": [{"name": "requests", "version": "2.19.0",
                                          "vulns": [{"id": "PYSEC-2018-28", "fix_versions": ["2.20.0"]}]}], "fixes": []})
CLEAN_JSON = json.dumps({"dependencies": [{"name": "attrs", "version": "26.1.0", "vulns": []}], "fixes": []})
NPM_CLEAN = json.dumps({"metadata": {"vulnerabilities": {"info": 0, "low": 0, "moderate": 0, "high": 0, "critical": 0, "total": 0}}})
NPM_HIGH = json.dumps({"metadata": {"vulnerabilities": {"info": 0, "low": 0, "moderate": 0, "high": 1, "critical": 0, "total": 1}}})


def write(root, rel, text):
    p = Path(root) / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    return p


def git_repo(path, files):
    for rel, text in files.items():
        write(path, rel, text)
    env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.invalid",
               GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.invalid")
    for cmd in (["git", "init", "-q", "-b", "main"], ["git", "add", "-A"], ["git", "commit", "-q", "-m", "x"]):
        subprocess.run(cmd, cwd=path, check=True, env=env, capture_output=True)


class FakeRunner:
    """Runs git for real; answers pip-audit and npm with canned output and records the requirement files."""

    def __init__(self, pip_out=CLEAN_JSON, npm_out=NPM_CLEAN):
        self.pip_out, self.npm_out, self.requirements = pip_out, npm_out, []

    def __call__(self, cmd, cwd=None):
        if cmd[0] == "git":
            return sca.run(cmd, cwd)
        if "audit" in cmd and "--package-lock-only" in cmd:
            return SimpleNamespace(returncode=0, stdout=self.npm_out, stderr="")
        self.requirements.append(Path(cmd[cmd.index("-r") + 1]).read_text())
        return SimpleNamespace(returncode=0, stdout=self.pip_out, stderr="")


class StaticScans(unittest.TestCase):
    def test_tag_pins_found_and_sha_pins_and_local_actions_ignored(self):
        with tempfile.TemporaryDirectory() as d:
            write(d, ".github/workflows/ci.yml", "jobs:\n  a:\n    steps:\n"
                  f"      - uses: actions/checkout@{SHA40} # v5.1.0\n"
                  "      - uses: actions/setup-python@v6\n"
                  "      - uses: ./.github/actions/local\n"
                  "      - uses: docker://alpine:3\n"
                  "      - uses: 'org/tool@main'\n")
            write(d, "sub/action.yml", "runs:\n  steps:\n    - uses: other/act@v1\n")
            found = sca.tag_pinned_actions(d)
        self.assertEqual([(f, n, r) for f, n, r in found],
                         [(".github/workflows/ci.yml", 5, "actions/setup-python@v6"),
                          (".github/workflows/ci.yml", 8, "org/tool@main"),
                          ("sub/action.yml", 3, "other/act@v1")])

    def test_unhashed_pip_installs(self):
        with tempfile.TemporaryDirectory() as d:
            write(d, "hashed.txt", "attrs==26.1.0 \\\n    --hash=sha256:" + "a" * 64 + "\n")
            write(d, "plain.txt", "attrs==26.1.0\n")
            write(d, ".github/workflows/t.yml",
                  "      - run: python3 -m pip install -r plain.txt\n"
                  "      - run: python3 -m pip install -r hashed.txt\n"
                  "      - run: pip install --require-hashes -r plain.txt\n"
                  "      # - run: pip install foo\n"
                  "      - run: echo 'try python3 -m pip install foo'\n")
            write(d, "Makefile", "deps:\n\tpip3 install jsonschema==4.26.0\n")
            write(d, "docs/notes.md", "pip install anything\n")
            found = sca.unhashed_pip_installs(d)
        self.assertEqual(sorted((f, n) for f, n, _ in found), [(".github/workflows/t.yml", 1), ("Makefile", 2)])

    def test_manifest_discovery_skips_dependency_folders(self):
        with tempfile.TemporaryDirectory() as d:
            for rel in ("requirements.txt", "tests/requirements-test.txt", "release/build-requirements.txt",
                        "pyproject.toml", "web/package-lock.json", "web/node_modules/x/package-lock.json", "ui/yarn.lock",
                        "notes.txt"):
                write(d, rel, "")
            reqs, py, locks, other = sca.find_manifests(d)
            names = lambda ps: sorted(sca.rel(p, d) for p in ps)  # noqa: E731
            self.assertEqual(names(reqs), ["release/build-requirements.txt", "requirements.txt", "tests/requirements-test.txt"])
            self.assertEqual(names(py), ["pyproject.toml"])
            self.assertEqual(names(locks), ["web/package-lock.json"])
            self.assertEqual(names(other), ["ui/yarn.lock"])


class DependencyLists(unittest.TestCase):
    def test_sanitize_keeps_named_requirements_only(self):
        text = ("# comment\n-r other.txt\n-e .\n.\n./pkg\nattrs==26.1.0 \\\n    --hash=sha256:abc\n"
                "jsonschema>=4 ; python_version >= '3.11'  # inline\n--index-url https://example.invalid/simple\n")
        keep, skipped = sca.sanitize_requirements(text)
        self.assertEqual(keep, ["attrs==26.1.0", "jsonschema>=4 ; python_version >= '3.11'"])
        self.assertEqual(skipped, 5)

    def test_pyproject_requirements_drop_self_reference(self):
        with tempfile.TemporaryDirectory() as d:
            p = write(d, "pyproject.toml", '[build-system]\nrequires = ["setuptools==80.9.0"]\n'
                      '[project]\nname = "kritva_demo"\ndependencies = ["attrs>=23"]\n'
                      '[project.optional-dependencies]\ntest = ["pytest==8.0", "kritva-demo[extra]"]\n'
                      '[dependency-groups]\nlint = ["ruff==0.6", {include-group = "test"}]\n')
            name, reqs = sca.pyproject_requirements(p)
        self.assertEqual(name, "kritva-demo")
        self.assertEqual(reqs, ["setuptools==80.9.0", "attrs>=23", "pytest==8.0", "ruff==0.6"])

    def test_parsers(self):
        self.assertEqual(sca.parse_pip_audit(VULN_JSON), ([("requests", "2.19.0", "PYSEC-2018-28", "2.20.0")], None))
        self.assertEqual(sca.parse_pip_audit(CLEAN_JSON), ([], None))
        vulns, err = sca.parse_pip_audit("Traceback", "ResolutionImpossible: no match")
        self.assertEqual(vulns, [])
        self.assertIn("ResolutionImpossible", err)
        self.assertEqual(sca.parse_npm_audit(NPM_HIGH)[0]["total"], 1)
        self.assertIsNotNone(sca.parse_npm_audit(json.dumps({"error": {"summary": "no lockfile"}}))[1])


class EndToEnd(unittest.TestCase):
    """Clone local repositories and check the report and the exit status."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name) / "origin"
        git_repo(self.base / "kritva-sense.git", {
            "pyproject.toml": '[project]\nname = "kritva-sense"\ndependencies = ["requests==2.19.0"]\n',
            ".github/workflows/ci.yml": "steps:\n  - uses: actions/checkout@v5\n  - run: pip install mypy==2.3.1\n",
        })
        git_repo(self.base / "kritva-raas.git", {"package-lock.json": "{}\n"})

    def tearDown(self):
        self.tmp.cleanup()

    def run_main(self, runner, repos=("kritva-sense", "kritva-raas")):
        summary = Path(self.tmp.name) / "summary.md"
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = sca.main(["--repos", *repos, "--base-url", str(self.base), "--summary", str(summary)], runner=runner)
        return rc, buf.getvalue(), summary.read_text()

    def test_advisory_fails_with_exit_1(self):
        runner = FakeRunner(pip_out=VULN_JSON)
        rc, out, summary = self.run_main(runner)
        self.assertEqual(rc, 1)
        self.assertEqual(out, summary)
        self.assertIn("requests 2.19.0: PYSEC-2018-28 (fixed in: 2.20.0)", out)
        self.assertEqual(runner.requirements, ["requests==2.19.0\n"])

    def test_clean_run_exits_0_and_reports_pins_and_private_repos(self):
        rc, out, _ = self.run_main(FakeRunner())
        self.assertEqual(rc, 0)
        self.assertIn("| kritva-sense | checked | 1 | 0 | 0 | 1 | 1 |", out)
        self.assertIn("`.github/workflows/ci.yml:2` actions/checkout@v5", out)
        self.assertIn("`.github/workflows/ci.yml:3` - run: pip install mypy==2.3.1", out)
        # A private repository is never cloned, even when it could be read: it is reported as not checked.
        self.assertIn("| kritva-raas | not checked (private; needs a read-only token, Owner action)", out)
        self.assertNotIn("## kritva-raas", out)

    def test_npm_advisory_fails(self):
        git_repo(self.base / "kritva-studio.git", {"web/package.json": "{}\n", "web/package-lock.json": "{}\n"})
        rc, out, _ = self.run_main(FakeRunner(npm_out=NPM_HIGH), repos=("kritva-studio",))
        self.assertEqual(rc, 1)
        self.assertIn("`web/package-lock.json` (npm audit): advisories: high 1", out)

    def test_clone_failure_exits_2(self):
        rc, out, _ = self.run_main(FakeRunner(), repos=("kritva-mind",))
        self.assertEqual(rc, 2)
        self.assertIn("clone failed", out)

    def test_tool_error_exits_2(self):
        rc, out, _ = self.run_main(FakeRunner(pip_out="not json"), repos=("kritva-sense",))
        self.assertEqual(rc, 2)
        self.assertIn("ERROR pip-audit gave no JSON", out)


if __name__ == "__main__":
    unittest.main()
