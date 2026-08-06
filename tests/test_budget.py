import unittest

from rag.budget import estimate_tokens, trim_to_budget
from rag.chunker import Chunk


def r(text):
    return (1.0, Chunk("a.md", 0, text))


class BudgetTests(unittest.TestCase):
    def test_estimate(self):
        self.assertEqual(estimate_tokens(""), 0)
        self.assertEqual(estimate_tokens("abcd"), 1)
        self.assertEqual(estimate_tokens("abcde"), 2)

    def test_everything_fits(self):
        results = [r("a" * 40), r("b" * 40)]
        self.assertEqual(trim_to_budget(results, 100), results)

    def test_drops_lowest_ranked(self):
        results = [r("a" * 40), r("b" * 40), r("c" * 40)]
        out = trim_to_budget(results, 25)
        self.assertEqual(out, results[:2])

    def test_first_result_is_cut_not_dropped(self):
        out = trim_to_budget([r("word " * 100)], 10)
        self.assertEqual(len(out), 1)
        self.assertLessEqual(len(out[0][1].text), 10 * 4 + 4)
        self.assertTrue(out[0][1].text.endswith("..."))

    def test_does_not_mutate_input_chunk(self):
        chunk_text = "word " * 100
        results = [r(chunk_text)]
        trim_to_budget(results, 10)
        self.assertEqual(results[0][1].text, chunk_text)

    def test_empty(self):
        self.assertEqual(trim_to_budget([], 100), [])


if __name__ == "__main__":
    unittest.main()
