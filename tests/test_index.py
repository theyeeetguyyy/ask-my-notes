import unittest

from rag.chunker import Chunk
from rag.index import Index
from rag.text import set_stopwords, stopword_signature, tokenize


def make_index():
    chunks = [
        Chunk("git.md", 0, "undo a commit with git reset"),
        Chunk("pasta.md", 0, "boil pasta in salted water"),
        Chunk("sleep.md", 0, "sleep eight hours every night"),
    ]
    return Index(chunks)


class TokenizeTests(unittest.TestCase):
    def test_lowercases_and_drops_stopwords(self):
        self.assertEqual(tokenize("The Quick fox"), ["quick", "fox"])


class UnicodeTests(unittest.TestCase):
    def test_accented_words_survive(self):
        self.assertEqual(tokenize("Café crème"), ["café", "crème"])

    def test_cjk_run_is_one_token(self):
        self.assertEqual(tokenize("東京 tower"), ["東京", "tower"])

    def test_underscore_splits(self):
        self.assertEqual(tokenize("snake_case"), ["snake", "case"])


class StopwordTests(unittest.TestCase):
    def tearDown(self):
        set_stopwords()  # back to defaults

    def test_extra_stopwords(self):
        set_stopwords(["quick"])
        self.assertEqual(tokenize("The Quick fox"), ["fox"])

    def test_signature_changes_with_list(self):
        before = stopword_signature()
        set_stopwords(["zzz"])
        self.assertNotEqual(before, stopword_signature())

    def test_stemming_is_applied(self):
        self.assertEqual(tokenize("committing notes"), ["commit", "note"])
        self.assertEqual(tokenize("committing", use_stem=False), ["committing"])


class IndexTests(unittest.TestCase):
    def test_best_match_first(self):
        results = make_index().search("how to undo a commit")
        self.assertEqual(results[0][1].source, "git.md")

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
        self.assertEqual(copy.search("pasta")[0][1].source, "pasta.md")


if __name__ == "__main__":
    unittest.main()
