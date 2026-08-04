import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from unittest import mock

import ask


def run(*argv):
    out, err = io.StringIO(), io.StringIO()
    code = 0
    with mock.patch.object(sys, "argv", ["ask.py", *argv]), \
            mock.patch.dict(os.environ, {"ANTHROPIC_API_KEY": ""}), \
            contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            ask.main()
        except SystemExit as e:
            code = e.code if isinstance(e.code, int) else 1
            if isinstance(e.code, str):
                err.write(e.code)
    return code, out.getvalue(), err.getvalue()


class CliTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.old = os.getcwd()
        os.chdir(self.tmp.name)
        os.mkdir("notes")
        with open("notes/pasta.md", "w", encoding="utf-8") as f:
            f.write("# Pasta\n\nBoil pasta in salted water.")
        with open("notes/git.md", "w", encoding="utf-8") as f:
            f.write("# Git\n\nUndo a commit with git reset.")

    def tearDown(self):
        os.chdir(self.old)
        self.tmp.cleanup()

    def test_search_json(self):
        code, out, _ = run("--json", "search", "salted water")
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)[0]["source"], "pasta.md")

    def test_tag_filter(self):
        with open("notes/tagged.md", "w", encoding="utf-8") as f:
            f.write("---\ntags: [kitchen]\n---\n# Soup\n\nBoil water for the soup.")
        _, out, _ = run("--tag", "kitchen", "--json", "search", "boil water")
        sources = [r["source"] for r in json.loads(out)]
        self.assertEqual(sources, ["tagged.md"])

    def test_since_filter_drops_old_notes(self):
        old = os.path.getmtime("notes/pasta.md") - 10 * 86400
        os.utime("notes/pasta.md", (old, old))
        _, out, _ = run("--since", "2d", "--json", "search", "pasta water commit")
        sources = {r["source"] for r in json.loads(out)}
        self.assertNotIn("pasta.md", sources)

    def test_bad_since(self):
        code, _, err = run("--since", "yesterday-ish", "search", "x")
        self.assertNotEqual(code, 0)

    def test_tags_command(self):
        _, out, _ = run("tags")
        self.assertIn("no tags found", out)
        with open("notes/tagged.md", "w", encoding="utf-8") as f:
            f.write("---\ntags: kitchen, quick\n---\nsoup")
        _, out, _ = run("--json", "tags")
        self.assertEqual(json.loads(out), {"kitchen": 1, "quick": 1})

    def test_diverse_still_returns_results(self):
        code, out, _ = run("--diverse", "--json", "search", "pasta water commit")
        self.assertEqual(code, 0)
        self.assertGreaterEqual(len(json.loads(out)), 1)

    def test_bad_mmr_lambda(self):
        code, _, _ = run("--diverse", "--mmr-lambda", "3", "search", "x")
        self.assertNotEqual(code, 0)

    def test_search_no_match(self):
        _, out, _ = run("search", "zzzzqqqq")
        self.assertIn("no matches", out)

    def test_ask_without_key_shows_passages(self):
        _, out, _ = run("ask", "how to undo a commit")
        self.assertIn("ANTHROPIC_API_KEY not set", out)
        self.assertIn("git.md", out)

    def test_stats_json(self):
        _, out, _ = run("--json", "stats")
        self.assertEqual(json.loads(out)["files"], 2)

    def test_second_run_uses_chunk_cache(self):
        run("search", "pasta")
        self.assertTrue(os.path.exists(".chunk_cache.json"))
        self.assertTrue(os.path.exists(".index_cache.json"))

    def test_clear_cache(self):
        run("search", "pasta")
        _, out, _ = run("clear-cache")
        self.assertIn("removed .index_cache.json", out)
        self.assertFalse(os.path.exists(".index_cache.json"))

    def test_missing_folder(self):
        code, _, err = run("--notes", "nowhere", "search", "x")
        self.assertNotEqual(code, 0)
        self.assertIn("does not exist", err)

    def test_bad_k(self):
        code, _, _ = run("search", "x", "-k", "0")
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
