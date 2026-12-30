"""Leak tests for the public snapshot. Run from the repository root:

    python3 -m unittest discover -s tools/public_snapshot -v

Tests the committed HEAD. With `dart` on PATH it also builds and tests the
snapshot on its own, outside the private repository.
"""
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

import snapshot as s

REPO = Path(__file__).resolve().parents[2]


class Leaks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pins = {}
        cls.files, private = s.collect(REPO, "HEAD", pins=cls.pins)
        cls.secrets = s.secrets_of(private)
        cls.private = private

    def test_clean_snapshot_passes(self):
        self.assertEqual(s.scan(self.files, self.secrets, self.pins), [])

    def test_private_sources_are_really_read(self):
        phrases, ids, four, hashes = self.secrets
        self.assertGreater(len(phrases), 20)
        self.assertGreater(len(ids), 2)
        self.assertGreater(len(four), 500)
        self.assertEqual(len(hashes), len(self.private))

    def refused(self, content, expected, name="x.md"):
        data = content if isinstance(content, bytes) else content.encode()
        problems = s.scan({name: data}, self.secrets)
        self.assertTrue(any(expected in p for p in problems), problems)

    def test_each_private_file_is_refused(self):
        for path, data in self.private.items():
            with self.subTest(path):
                self.refused(data, "private")

    def test_a_single_private_phrase_or_id_is_refused(self):
        phrases, ids, _, _ = self.secrets
        for p in sorted(phrases):
            self.refused(f"// {p}\n", "phrase")
        for i in sorted(ids):
            self.refused(f"// {i}\n", "id(s)")
            self.refused("x", "id(s)", name=f"{i}.json")

    def test_secrets_and_private_links_are_refused(self):
        # Built at run time so this file holds no matching text itself.
        cases = {
            "token": "ghp_" + "a1" * 18,
            "private key": "-----BEGIN RSA " + "PRIVATE KEY-----",
            "email": "someone" + "@" + "mail.com",
            "Slack": "https://team." + "slack.com/x",
            "repository": "mojtabakhalilnejad/" + "ye-lahze/blob/main",
            "URL": "https://" + "internal.test/x",
        }
        for expected, text in cases.items():
            with self.subTest(expected):
                self.refused(text, expected)
        self.refused(b"\x89PNG\r\n\x1a\n\0", "binary")

    def test_allowlist_rejects_wildcards_and_escapes(self):
        bad = [
            "docs/", "a/*.md", "../x", "/etc/passwd", "a <- ../b", "a\na",
            ".git/config", "a/.GIT/x", "a <- .git/x", "a\\b", "c:x", "./a",
            "a//b", "a/./b", ". <- a", "a\tb", "a\na/b", "a/b\na", "A\na",
            "README <- x\nreadme/y <- z",
        ]
        for line in bad:
            with self.subTest(line), self.assertRaises(s.Refused):
                s.read_allowlist(line)
        ok = ".gitignore\n.github/workflows/ci.yml <- x/ci.yml"
        self.assertEqual(len(s.read_allowlist(ok)), 2)

    def test_urls_match_exactly_and_are_not_echoed(self):
        h = "https:" + "//"
        for bad in (
            "pub.dev.internal.test/x",
            "pub.dev@internal.test",
            "pub.dev:8443",
            "pub.dev/secret-path",
            "storage.googleapis.com/dart-archive/../bucket",
            "internal.test/x",
        ):
            with self.subTest(bad):
                problems = s.scan({"x.md": (h + bad).encode()}, self.secrets)
                self.assertTrue(any("URL(s)" in p for p in problems), problems)
                self.assertNotIn("internal.test", str(problems))
                self.assertNotIn(bad, str(problems))

    def test_a_binary_passes_only_with_its_pinned_bytes(self):
        self.assertTrue(self.pins)
        for name in self.pins:
            with self.subTest(name):
                changed = {name: self.files[name] + b"x"}
                problems = s.scan(changed, self.secrets, self.pins)
                self.assertEqual(problems, [f"{name}: differs from the pinned sha256"])
                self.assertTrue(s.scan({name: self.files[name]}, self.secrets))


class Output(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)

    def run_in(self, cwd, *cmd):
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, f"{cmd}\n{r.stdout}\n{r.stderr}")
        return r.stdout

    def test_one_commit_only_allowed_files_and_reproducible(self):
        _, commit, manifest = s.build(REPO, "HEAD", self.dir / "a")
        _, again, _ = s.build(REPO, "HEAD", self.dir / "b")
        self.assertEqual(commit, again)
        a = self.dir / "a"
        self.assertEqual(self.run_in(a, "git", "rev-list", "--all", "--count"), "1\n")
        listed = self.run_in(a, "git", "ls-files").split()
        self.assertEqual(listed, [p for p, _, _ in manifest])
        allow = s.read_allowlist((REPO / s.ALLOWLIST).read_text())
        self.assertEqual(sorted(listed), sorted(allow))
        # No object from the private repository, reachable or not.
        objects = self.run_in(a, "git", "cat-file", "--batch-all-objects", "--batch-check")
        blobs = [l for l in objects.splitlines() if " blob " in l]
        self.assertLessEqual(len(blobs), len(listed))
        self.assertEqual(self.run_in(a, "git", "status", "--porcelain"), "")

    def test_an_update_is_one_child_of_the_published_commit(self):
        _, first, _ = s.build(REPO, "HEAD", self.dir / "a")
        _, second, manifest = s.build(
            REPO, "HEAD", self.dir / "b", parent=(self.dir / "a", first)
        )
        b = self.dir / "b"
        self.assertEqual(self.run_in(b, "git", "rev-parse", "HEAD^"), f"{first}\n")
        self.assertEqual(self.run_in(b, "git", "rev-list", "--count", "HEAD"), "2\n")
        self.assertEqual(
            self.run_in(b, "git", "ls-files").split(), [p for p, _, _ in manifest]
        )

    @unittest.skipUnless(shutil.which("dart"), "dart is not installed")
    def test_snapshot_works_on_its_own(self):
        s.build(REPO, "HEAD", self.dir / "a")
        pkg = self.dir / "a" / "packages" / "stage_contract"
        self.run_in(pkg, "dart", "pub", "get", "--enforce-lockfile")
        self.run_in(pkg, "dart", "format", "--output=none", "--set-exit-if-changed", ".")
        self.run_in(pkg, "dart", "analyze", "--fatal-infos")
        self.assertIn("All tests passed", self.run_in(pkg, "dart", "test"))
        self.run_in(pkg, "dart", "run", "bin/validate.dart", "example")


if __name__ == "__main__":
    unittest.main()
