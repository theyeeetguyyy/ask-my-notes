import unittest

from rag.stemmer import stem


class StemmerTests(unittest.TestCase):
    def test_plurals(self):
        self.assertEqual(stem("notes"), "note")
        self.assertEqual(stem("branches"), "branch")
        self.assertEqual(stem("retries"), "retry")

    def test_ing_and_ed_forms_meet(self):
        self.assertEqual(stem("committing"), stem("committed"))
        self.assertEqual(stem("committed"), stem("commit"))

    def test_short_and_odd_words_untouched(self):
        self.assertEqual(stem("is"), "is")
        self.assertEqual(stem("404"), "404")
        self.assertEqual(stem("bus"), "bus")

    def test_not_mangled(self):
        for w in ("status", "class", "analysis"):
            self.assertEqual(stem(w), w)


if __name__ == "__main__":
    unittest.main()
