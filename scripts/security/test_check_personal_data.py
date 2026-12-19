"""Tests for check_personal_data.py.

Every personal-looking value is built at run time from parts (see the helpers below), so this
file itself holds nothing the checker would report.
"""
import hashlib, json, os, re, subprocess, sys, tempfile, time, unittest
HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "check_personal_data.py")
AT, DOT = "@", "."
EMAIL = "pat" + DOT + "lee" + AT + "corp-mail" + DOT + "io"
PHONE = "+" + "44" + " 20 7946 " + "0958"
IPV4 = DOT.join(["10", "20", "30", "40"])
HOME_LINUX = "/" + "home" + "/" + "patlee" + "/work/repo"
HOME_MAC = "/" + "Users" + "/" + "patlee" + "/work"
HOME_WIN = "C:" + "\\" + "Users" + "\\" + "patlee" + "\\work"
REPORT_LINE = re.compile(r"^.+:\d+: (email|phone|ipv4|home_path)$")


def sha(value):
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


class T(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = self.tmp.name
        self.allow = os.path.join(self.dir, "allow.json")
        self.write_allow([])

    def tearDown(self):
        self.tmp.cleanup()

    def write_allow(self, entries, raw=None):
        with open(self.allow, "w", encoding="utf-8") as f:
            f.write(raw if raw is not None else json.dumps({"entries": entries}))

    def write(self, name, content, mode="w", encoding="utf-8"):
        path = os.path.join(self.dir, name)
        if mode == "wb":
            with open(path, "wb") as f:
                f.write(content)
        else:
            with open(path, "w", encoding=encoding) as f:
                f.write(content)
        return name

    def run_on(self, *names, extra=()):
        cmd = [sys.executable, SCRIPT, "--allowlist", self.allow, *extra, *names]
        return subprocess.run(cmd, capture_output=True, text=True, cwd=self.dir)

    def hits(self, result):
        return [l for l in result.stdout.splitlines() if not l.startswith("personal-data:")]

    def assert_value_free(self, result, *values):
        for value in values:
            self.assertNotIn(value, result.stdout + result.stderr)
        for line in self.hits(result):
            self.assertRegex(line, REPORT_LINE)

    # Patterns found
    def test_clean_file_passes(self):
        r = self.run_on(self.write("a.md", "nothing personal here\n"))
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_each_kind_is_reported_with_file_and_line_only(self):
        name = self.write("a.md", "\n".join(["x", EMAIL, PHONE, IPV4, HOME_LINUX, HOME_MAC, HOME_WIN]) + "\n")
        r = self.run_on(name)
        self.assertEqual(r.returncode, 1)
        self.assertEqual(self.hits(r), ["a.md:2: email", "a.md:3: phone", "a.md:4: ipv4",
                                        "a.md:5: home_path", "a.md:6: home_path", "a.md:7: home_path"])
        self.assert_value_free(r, EMAIL, PHONE, IPV4, "patlee")

    # False positives that must pass
    def test_reserved_and_role_addresses_pass(self):
        safe = ["a" + AT + "example" + DOT + "com", "b" + AT + "example" + DOT + "org", "c" + AT + "x" + DOT + "invalid",
                "d" + AT + "host" + DOT + "test", "e" + AT + "x" + DOT + "example", "1+me" + AT + "users.noreply.github" + DOT + "com",
                "noreply" + AT + "vendor" + DOT + "com", "git" + AT + "github" + DOT + "com"]
        r = self.run_on(self.write("a.md", "\n".join(safe) + "\n"))
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_numbers_that_are_not_phones_or_addresses_pass(self):
        lines = ["2026-12-19", "version 0.3.1.0", "v1.2.3.4", "1.2.3.4.5", "999.1.1.1", "127.0.0.1", "0.0.0.0",
                 DOT.join(["192", "0", "2", "10"]), DOT.join(["203", "0", "113", "5"]), "sha 3b53650a", "+12 -3 lines",
                 "issue #12345678", "2026-12-18T10:00:00+05:30", "4444 3333 2222 1111"]
        r = self.run_on(self.write("a.md", "\n".join(lines) + "\n"))
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_generic_and_placeholder_home_folders_pass(self):
        lines = ["/home/runner/work", "/home/user/x", "/Users/Shared/x", "/home/<user>/x", "/home/$USER/x", "~/x", "$HOME/x"]
        r = self.run_on(self.write("a.md", "\n".join(lines) + "\n"))
        self.assertEqual(r.returncode, 0, r.stdout)

    # Allow-list
    def test_allowlist_matches_exact_path_kind_and_hash(self):
        a = self.write("a.md", EMAIL + "\n")
        b = self.write("b.md", EMAIL + "\n")
        self.write_allow([{"path": "a.md", "kind": "email", "sha256": sha(EMAIL), "reason": "test"}])
        r = self.run_on(a, b)
        self.assertEqual(r.returncode, 1)
        self.assertEqual(self.hits(r), ["b.md:1: email"])

    def test_changed_value_is_reported(self):
        a = self.write("a.md", EMAIL.replace("pat", "pam") + "\n")
        self.write_allow([{"path": "a.md", "kind": "email", "sha256": sha(EMAIL), "reason": "test"}])
        self.assertEqual(self.run_on(a).returncode, 1)

    def test_wrong_kind_does_not_match(self):
        a = self.write("a.md", EMAIL + "\n")
        self.write_allow([{"path": "a.md", "kind": "phone", "sha256": sha(EMAIL), "reason": "test"}])
        self.assertEqual(self.run_on(a).returncode, 1)

    def test_malformed_allowlist_exits_2(self):
        a = self.write("a.md", "clean\n")
        good = {"path": "a.md", "kind": "email", "sha256": "0" * 64, "reason": "r"}
        cases = [None, {"entries": "x"}, {"entries": [{**good, "extra": 1}]}, {"entries": [{**good, "sha256": "ABC"}]},
                 {"entries": [{**good, "kind": "name"}]}, {"entries": [{**good, "path": "/abs/a.md"}]},
                 {"entries": [{**good, "path": "../a.md"}]}, {"entries": [{**good, "reason": " "}]}]
        for case in cases:
            with self.subTest(case=case):
                self.write_allow([], raw="{not json" if case is None else json.dumps(case))
                r = self.run_on(a)
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)

    def test_shipped_allowlist_is_valid_and_value_free(self):
        shipped = os.path.join(HERE, "personal_data_allowlist.json")
        with open(shipped, encoding="utf-8") as f:
            data = json.load(f)
        self.assertIsInstance(data["entries"], list)
        r = subprocess.run([sys.executable, SCRIPT, "--allowlist", shipped, shipped], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    # Input handling
    def test_binary_file_is_skipped(self):
        r = self.run_on(self.write("a.bin", b"\0\1\2" + EMAIL.encode(), mode="wb"))
        self.assertEqual(r.returncode, 0)
        self.assertIn("1 skipped", r.stdout)

    def test_symlink_is_not_followed(self):
        target = self.write("t.md", EMAIL + "\n")
        os.symlink(os.path.join(self.dir, target), os.path.join(self.dir, "link.md"))
        r = self.run_on("link.md")
        self.assertEqual(r.returncode, 0)
        self.assertIn("1 skipped", r.stdout)
        self.assertEqual(self.run_on(target).returncode, 1)

    def test_encodings(self):
        cases = {"utf8.md": ("\n" + EMAIL + "\n").encode("utf-8"),
                 "bom.md": b"\xef\xbb\xbf" + ("x " + EMAIL + "\n").encode("utf-8"),
                 "u16le.md": ("x\n" + EMAIL + "\n").encode("utf-16"),
                 "u16be.md": b"\xfe\xff" + ("x\n" + EMAIL + "\n").encode("utf-16-be"),
                 "latin.md": b"caf\xe9 \xff " + EMAIL.encode("ascii") + b"\n"}
        for name, data in cases.items():
            with self.subTest(name=name):
                r = self.run_on(self.write(name, data, mode="wb"))
                self.assertEqual(r.returncode, 1, r.stdout)
                self.assert_value_free(r, EMAIL)

    def test_missing_and_directory_paths_are_skipped(self):
        os.mkdir(os.path.join(self.dir, "d"))
        r = self.run_on("missing.md", "d")
        self.assertEqual(r.returncode, 0)
        self.assertIn("2 skipped", r.stdout)

    def test_long_line_finishes_quickly(self):
        name = self.write("big.md", "a" * 2_000_000 + AT + "b" * 2_000_000 + "\n" + "1." * 500_000 + "\n")
        start = time.monotonic()
        r = self.run_on(name)
        self.assertLess(time.monotonic() - start, 30)
        self.assertIn(r.returncode, (0, 1))

    def test_all_needs_a_git_work_tree(self):
        r = self.run_on(extra=["--all"])
        self.assertEqual(r.returncode, 2)

    def test_all_reads_tracked_files_only(self):
        subprocess.run(["git", "init", "-q", self.dir], check=True)
        tracked = self.write("tracked.md", EMAIL + "\n")
        self.write("untracked.md", EMAIL + "\n")
        subprocess.run(["git", "-C", self.dir, "add", tracked], check=True)
        r = self.run_on(extra=["--all"])
        self.assertEqual(self.hits(r), ["tracked.md:1: email"])

    def test_no_files_passes(self):
        self.assertEqual(self.run_on().returncode, 0)


unittest.main()
