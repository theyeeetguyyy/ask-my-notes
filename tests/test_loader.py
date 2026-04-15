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


if __name__ == "__main__":
    unittest.main()
