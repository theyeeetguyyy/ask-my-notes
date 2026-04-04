import unittest

from rag.bm25 import BM25Index
from rag.chunker import Chunk
from rag.retrievers import build_retriever


def make_index():
    return BM25Index([
        Chunk("git.md", 0, "undo a commit with git reset"),
        Chunk("pasta.md", 0, "boil pasta in salted water for ten minutes"),
        Chunk("sleep.md", 0, "sleep eight hours every night"),
    ])


class BM25Tests(unittest.TestCase):
    def test_best_match_first(self):
        results = make_index().search("undo commit")
        self.assertEqual(results[0][1].source, "git.md")

    def test_no_overlap_no_results(self):
        self.assertEqual(make_index().search("zebra"), [])

    def test_blank_and_stopword_only_queries(self):
        self.assertEqual(make_index().search("  "), [])
        self.assertEqual(make_index().search("the and of"), [])

    def test_rarer_term_scores_higher(self):
        index = BM25Index([
            Chunk("a.md", 0, "water water water"),
            Chunk("b.md", 0, "water kettle"),
            Chunk("c.md", 0, "water pipes"),
        ])
        results = index.search("kettle water")
        self.assertEqual(results[0][1].source, "b.md")

    def test_roundtrip(self):
        copy = BM25Index.from_dict(make_index().to_dict())
        self.assertEqual(copy.search("pasta")[0][1].source, "pasta.md")

    def test_empty_index(self):
        self.assertEqual(BM25Index([]).search("anything"), [])


class FactoryTests(unittest.TestCase):
    def test_unknown_name(self):
        with self.assertRaises(ValueError):
            build_retriever("nope", [])


if __name__ == "__main__":
    unittest.main()
