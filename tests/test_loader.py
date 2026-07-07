import os
import tempfile
import unittest

from rag.loader import is_ignored, load_documents


def write(root, rel, text):
    path = os.path.join(root, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


class IgnoreTests(unittest.TestCase):
    def test_name_pattern(self):
        self.assertTrue(is_ignored("a/b/todo.tmp.md", ["*.tmp.md"]))

    def test_directory_pattern(self):
        self.assertTrue(is_ignored("drafts/x.md", ["drafts/"]))
        self.assertTrue(is_ignored("a/drafts/x.md", ["drafts/"]))
        self.assertFalse(is_ignored("mydrafts/x.md", ["drafts/"]))

    def test_no_patterns(self):
        self.assertFalse(is_ignored("x.md", []))


class LoadTests(unittest.TestCase):
    def test_askignore_is_applied(self):
        with tempfile.TemporaryDirectory() as d:
            write(d, "keep.md", "keep me")
            write(d, "drafts/skip.md", "skip me")
            write(d, ".askignore", "# private\ndrafts/\n")
            paths = [doc.path for doc in load_documents(d)]
            self.assertEqual(paths, ["keep.md"])

    def test_html_and_empty_files(self):
        with tempfile.TemporaryDirectory() as d:
            write(d, "a.html", "<h1>Hi</h1><p>there</p>")
            write(d, "empty.md", "  \n")
            docs = load_documents(d)
            self.assertEqual([x.path for x in docs], ["a.html"])
            self.assertIn("# Hi", docs[0].text)


class EdgeCaseTests(unittest.TestCase):
    def test_huge_file_skipped(self):
        from unittest import mock
        from rag import loader
        with tempfile.TemporaryDirectory() as d:
            write(d, "big.md", "word " * 100)
            write(d, "small.md", "hello")
            with mock.patch.object(loader, "MAX_FILE_BYTES", 50):
                with self.assertLogs("rag.loader", level="WARNING"):
                    docs = load_documents(d)
        self.assertEqual([x.path for x in docs], ["small.md"])

    def test_whitespace_only_note_skipped(self):
        with tempfile.TemporaryDirectory() as d:
            write(d, "blank.md", "  " + chr(10)*2 + " " + chr(9) + chr(10))
            self.assertEqual(load_documents(d), [])

    def test_bad_utf8_does_not_crash(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "x.txt"), "wb") as f:
                f.write(bytes([0x63,0x61,0x66,0xe9]) + b" notes")
            self.assertEqual(len(load_documents(d)), 1)


if __name__ == "__main__":
    unittest.main()
