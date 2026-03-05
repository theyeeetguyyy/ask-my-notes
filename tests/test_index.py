import unittest

from rag.index import Index
from rag.text import tokenize


def make_index():
    chunks = [
        {"source": "git.md", "id": 0, "text": "undo a commit with git reset"},
        {"source": "pasta.md", "id": 0, "text": "boil pasta in salted water"},
        {"source": "sleep.md", "id": 0, "text": "sleep eight hours every night"},
    ]
    return Index(chunks)


class TokenizeTests(unittest.TestCase):
    def test_lowercases_and_drops_stopwords(self):
        self.assertEqual(tokenize("The Quick fox"), ["quick", "fox"])


class IndexTests(unittest.TestCase):
    def test_best_match_first(self):
        results = make_index().search("how to undo a commit")
        self.assertEqual(results[0][1]["source"], "git.md")

    def test_unknown_terms_give_no_results(self):
        self.assertEqual(make_index().search("zebra"), [])

    def test_blank_query_gives_no_results(self):
        self.assertEqual(make_index().search("   "), [])

    def test_k_limits_results(self):
        results = make_index().search("pasta sleep commit", k=2)
        self.assertEqual(len(results), 2)

    def test_roundtrip_through_dict(self):
        index = make_index()
        copy = Index.from_dict(index.to_dict())
        self.assertEqual(copy.search("pasta")[0][1]["source"], "pasta.md")


if __name__ == "__main__":
    unittest.main()
