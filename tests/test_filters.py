import unittest

from rag.chunker import Chunk
from rag.filters import filter_by_tags, filter_since, parse_since


def r(source, tags):
    return (1.0, Chunk(source, 0, "text", "", tags))


class TagFilterTests(unittest.TestCase):
    def setUp(self):
        self.results = [r("a.md", ["git"]), r("b.md", ["food", "quick"]), r("c.md", [])]

    def test_no_tags_keeps_everything(self):
        self.assertEqual(filter_by_tags(self.results, []), self.results)

    def test_matches_any_tag(self):
        out = filter_by_tags(self.results, ["git", "quick"])
        self.assertEqual([c.source for _, c in out], ["a.md", "b.md"])

    def test_case_and_hash_are_ignored(self):
        out = filter_by_tags(self.results, ["#FOOD"])
        self.assertEqual([c.source for _, c in out], ["b.md"])


class SinceTests(unittest.TestCase):
    def test_relative_units(self):
        self.assertEqual(parse_since("2d", now=1000000), 1000000 - 2 * 86400)
        self.assertEqual(parse_since("12H", now=1000000), 1000000 - 12 * 3600)
        self.assertEqual(parse_since("1w", now=1000000), 1000000 - 7 * 86400)

    def test_date(self):
        self.assertLess(parse_since("2024-03-01"), parse_since("2024-03-02"))

    def test_garbage(self):
        with self.assertRaises(ValueError):
            parse_since("last tuesday")

    def test_filter_uses_mtime(self):
        results = [r("old.md", []), r("new.md", []), r("gone.md", [])]
        out = filter_since(results, 100, {"old.md": 50, "new.md": 150})
        self.assertEqual([c.source for _, c in out], ["new.md"])


if __name__ == "__main__":
    unittest.main()
