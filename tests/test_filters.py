import unittest

from rag.chunker import Chunk
from rag.filters import filter_by_tags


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


if __name__ == "__main__":
    unittest.main()
