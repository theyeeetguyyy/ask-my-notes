import unittest

from rag.citations import cited_numbers, invalid_citations


class CitationTests(unittest.TestCase):
    def test_order_and_dedupe(self):
        self.assertEqual(cited_numbers("a [2][1] b [2]"), [2, 1])

    def test_no_citations(self):
        self.assertEqual(cited_numbers("nothing here"), [])
        self.assertEqual(invalid_citations("nothing here", 3), [])

    def test_out_of_range(self):
        self.assertEqual(invalid_citations("see [1] and [5]", 3), [5])

    def test_zero_is_invalid(self):
        self.assertEqual(invalid_citations("odd [0]", 3), [0])

    def test_ignores_non_numeric_brackets(self):
        self.assertEqual(cited_numbers("list[i] and [a]"), [])


if __name__ == "__main__":
    unittest.main()
