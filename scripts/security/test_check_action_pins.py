#!/usr/bin/env python3
"""Tests for check_action_pins.py (standard library only).

Each rule has an input the checker must reject; the last test runs the
checker on this repository and expects every action reference to be pinned.
"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
_CANDIDATES = [os.path.join(HERE, "check_action_pins.py"),
               os.path.join(HERE, "..", "..", "scripts", "check_action_pins.py")]
SCRIPT = next((p for p in _CANDIDATES if os.path.isfile(p)), _CANDIDATES[0])
SHA = "fbc6f3992d24b796d5a048ff273f7fcc4a7b6c09"
DIGEST = "a" * 64


def repo_root():
    d = HERE
    while d != os.path.dirname(d):
        if os.path.isdir(os.path.join(d, ".github")):
            return d
        d = os.path.dirname(d)
    return None


class CheckActionPins(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        os.makedirs(os.path.join(self.tmp, ".github", "workflows"))

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def run_on(self, text, name=".github/workflows/w.yml", extra=()):
        path = os.path.join(self.tmp, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        return subprocess.run([sys.executable, SCRIPT, "--root", self.tmp] + list(extra),
                              capture_output=True, text=True)

    def assertFails(self, text, **kw):
        r = self.run_on(text, **kw)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        return r

    def assertPasses(self, text, **kw):
        r = self.run_on(text, **kw)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return r

    def test_tag_pin_fails(self):
        r = self.assertFails("steps:\n  - uses: actions/checkout@v5\n")
        self.assertIn("w.yml:2:", r.stdout)

    def test_branch_pin_fails(self):
        self.assertFails("    uses: actions/setup-python@main\n")

    def test_short_sha_fails(self):
        self.assertFails("  - uses: actions/checkout@fbc6f39 # v5.1.0\n")

    def test_unpinned_fails(self):
        self.assertFails("  - uses: actions/checkout\n")

    def test_quoted_tag_pin_fails(self):
        self.assertFails("  - uses: 'actions/checkout@v5'\n")

    def test_reusable_workflow_tag_fails(self):
        self.assertFails("    uses: org/repo/.github/workflows/ci.yml@v1\n")

    def test_sha_without_version_comment_fails(self):
        self.assertFails("  - uses: actions/checkout@%s\n" % SHA)

    def test_docker_tag_fails(self):
        self.assertFails("  - uses: docker://alpine:3.20\n")

    def test_composite_action_outside_github_is_checked(self):
        self.assertFails("runs:\n  steps:\n    - uses: actions/cache@v4\n", name="tools/act/action.yml")

    def test_extra_path_is_checked(self):
        self.assertFails("  - uses: actions/checkout@v5\n", name="templates/t.yml", extra=[".github", "templates"])

    def test_sha_with_version_comment_passes(self):
        self.assertPasses("  - uses: actions/checkout@%s # v5.1.0\n    with:\n      fetch-depth: 0\n" % SHA)

    def test_reusable_workflow_sha_passes(self):
        self.assertPasses("    uses: org/repo/.github/workflows/ci.yml@%s # v1.2.0\n" % SHA)

    def test_local_action_passes(self):
        self.assertPasses("  - uses: ./.github/actions/setup\n  - uses: ../shared\n")

    def test_docker_digest_passes(self):
        self.assertPasses("  - uses: docker://alpine@sha256:%s\n" % DIGEST)

    def test_commented_line_is_ignored(self):
        self.assertPasses("  #   - uses: actions/checkout@v5\n# uses: actions/checkout@v4\n")

    def test_missing_path_is_usage_error(self):
        r = subprocess.run([sys.executable, SCRIPT, "--root", self.tmp, "no-such-dir"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)

    def test_this_repository_is_pinned(self):
        root = repo_root()
        self.assertIsNotNone(root, "no .github directory above the test")
        r = subprocess.run([sys.executable, SCRIPT, "--root", root], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
