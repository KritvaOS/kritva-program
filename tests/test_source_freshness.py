"""tools/check_source_freshness.py: report only, no token, no writes outside --summary."""
import datetime as dt
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import check_source_freshness as F  # noqa: E402

NOW = dt.datetime(2026, 12, 22, 12, 0, tzinfo=dt.timezone.utc)
A, B = "a" * 40, "b" * 40


def src(fetched_at, state="FETCHED", head=A, repo="KritvaOS/kritva-core"):
    return {"repo": repo, "ref": "main", "fetched_at": fetched_at, "state": state, "fetched_head": head}


def manifest(**sources):
    return {"warn_hours": 24, "stale_hours": 72, "sources": sources}


class Freshness(unittest.TestCase):
    def test_limits(self):
        self.assertEqual(F.freshness("2026-12-22T00:00:00Z", NOW, 24, 72)[1], "FRESH")
        self.assertEqual(F.freshness("2026-12-21T00:00:00Z", NOW, 24, 72)[1], "WARN")
        self.assertEqual(F.freshness("2026-12-19T12:00:00Z", NOW, 24, 72)[1], "WARN")
        self.assertEqual(F.freshness("2026-12-19T11:59:00Z", NOW, 24, 72)[1], "STALE")
        self.assertEqual(F.freshness("not a time", NOW, 24, 72), (None, "UNKNOWN"))

    def test_exit_codes(self):
        self.assertEqual(F.check(manifest(CORE=src("2026-12-22T00:00:00Z")), NOW)[1], 0)
        self.assertEqual(F.check(manifest(CORE=src("2026-12-21T00:00:00Z")), NOW)[1], 0)
        self.assertEqual(F.check(manifest(CORE=src("2026-12-10T00:00:00Z")), NOW)[1], 1)
        self.assertEqual(F.check(manifest(CORE=src(None)), NOW)[1], 1)
        self.assertEqual(F.check(manifest(), NOW)[1], 2)

    def test_failed_fetch_is_never_fresh(self):
        rows, code = F.check(manifest(CORE=src("2026-12-22T11:00:00Z", state="FETCH_FAILED")), NOW)
        self.assertEqual((rows[0]["freshness"], code), ("FETCH_FAILED", 1))

    def test_remote_moved_unchanged_and_not_checked(self):
        m = manifest(CORE=src("2026-12-22T00:00:00Z", head=A), SENSE=src("2026-12-22T00:00:00Z", head=A, repo="KritvaOS/kritva-sense"))
        heads = {"KritvaOS/kritva-core": (A, None), "KritvaOS/kritva-sense": (B, None)}
        rows, code = F.check(m, NOW, lambda repo, ref: heads[repo])
        self.assertEqual(code, 0)
        self.assertEqual(rows[0]["upstream"], "unchanged since the copy")
        self.assertEqual(rows[1]["upstream"], "moved to bbbbbbb")
        rows, code = F.check(m, NOW, lambda repo, ref: (None, "HTTP 404"))
        self.assertEqual(code, 2)
        self.assertIn("NOT_CHECKED", rows[0]["upstream"])

    def test_remote_head_sends_no_credential_and_refuses_other_repos(self):
        self.assertEqual(F.remote_head("someone/else", "main")[0], None)
        self.assertEqual(F.remote_head("KritvaOS/kritva-core", "main; rm")[0], None)
        self.assertEqual(F.remote_head("KritvaOS/kritva-core", "../../users")[0], None)
        seen = {}

        class Resp:
            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

            def read(self, n):
                return B.encode()

        def fake_open(req, timeout):
            seen["url"], seen["headers"] = req.full_url, {k.lower(): v for k, v in req.header_items()}
            return Resp()

        with mock.patch.dict("os.environ", {"GITHUB_TOKEN": "x", "GH_TOKEN": "y"}), mock.patch.object(F.urllib.request, "urlopen", fake_open):
            self.assertEqual(F.remote_head("KritvaOS/kritva-core", "main"), (B, None))
        self.assertEqual(seen["url"], "https://api.github.com/repos/KritvaOS/kritva-core/commits/main")
        self.assertNotIn("authorization", seen["headers"])

    def test_cli_writes_only_the_summary(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            (root / "sources").mkdir()
            mf = root / "sources" / "MANIFEST.json"
            mf.write_text(json.dumps(manifest(CORE=src("2026-12-10T00:00:00Z"))))
            before = mf.read_bytes()
            summary = root / "summary.md"
            r = subprocess.run([sys.executable, str(ROOT / "tools/check_source_freshness.py"), "--root", t, "--now", "2026-12-22T12:00:00Z",
                                "--summary", str(summary)], capture_output=True, text=True)
            self.assertEqual(r.returncode, 1, r.stderr)
            self.assertIn("| CORE | KritvaOS/kritva-core |", summary.read_text())
            self.assertIn("Nothing was refreshed", r.stdout)
            self.assertEqual(mf.read_bytes(), before)
            self.assertEqual(sorted(p.name for p in root.rglob("*")), ["MANIFEST.json", "sources", "summary.md"])
            r = subprocess.run([sys.executable, str(ROOT / "tools/check_source_freshness.py"), "--root", str(root / "missing")],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 2)


if __name__ == "__main__":
    unittest.main()
