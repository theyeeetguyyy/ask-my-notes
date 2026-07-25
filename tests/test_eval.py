import os
import tempfile
import unittest

from rag.bm25 import BM25Index
from rag.chunker import Chunk
from rag.eval import first_rank, format_table, load_questions, score


def make_index():
    return BM25Index([
        Chunk("git.md", 0, "undo a commit with git reset"),
        Chunk("pasta.md", 0, "boil pasta in salted water"),
        Chunk("sleep.md", 0, "sleep eight hours every night"),
    ])


class ScoreTests(unittest.TestCase):
    def test_first_rank(self):
        results = make_index().search("pasta water", k=3)
        self.assertEqual(first_rank(results, "pasta.md"), 1)
        self.assertEqual(first_rank(results, "nope.md"), 0)

    def test_perfect_score(self):
        qs = [{"question": "undo commit", "source": "git.md"},
              {"question": "boil pasta", "source": "pasta.md"}]
        out = score(make_index(), qs, ks=(1, 2))
        self.assertEqual(out["hit@1"], 1.0)
        self.assertEqual(out["mrr"], 1.0)

    def test_miss_counts_zero(self):
        qs = [{"question": "undo commit", "source": "sleep.md"}]
        out = score(make_index(), qs, ks=(1,))
        self.assertEqual(out, {"hit@1": 0.0, "mrr": 0.0})

    def test_no_questions(self):
        self.assertEqual(score(make_index(), [], ks=(1,))["mrr"], 0.0)


class LoadTests(unittest.TestCase):
    def test_skips_blank_lines(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "q.jsonl")
            with open(path, "w", encoding="utf-8") as f:
                f.write('{"question": "a", "source": "x.md"}\n\n')
            self.assertEqual(len(load_questions(path)), 1)

    def test_bad_line_reports_line_number(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "q.jsonl")
            with open(path, "w", encoding="utf-8") as f:
                f.write('{"question": "a", "source": "x.md"}\n{"question": "b"}\n')
            with self.assertRaisesRegex(ValueError, ":2:"):
                load_questions(path)

    def test_shipped_questions_parse(self):
        self.assertGreater(len(load_questions()), 10)


class SampleNotesTests(unittest.TestCase):
    """Guards against a tokenizer or ranking change quietly hurting retrieval."""

    def test_bm25_finds_expected_note_in_top_3(self):
        from rag.chunker import chunk_documents
        from rag.loader import load_documents
        index = BM25Index(chunk_documents(load_documents("notes")))
        out = score(index, load_questions(), ks=(3,))
        self.assertGreaterEqual(out["hit@3"], 0.9)

    def test_hard_set_still_reaches_top_5(self):
        from rag.chunker import chunk_documents
        from rag.eval import HARD_FILE
        from rag.loader import load_documents
        index = BM25Index(chunk_documents(load_documents("notes")))
        out = score(index, load_questions(HARD_FILE), ks=(5,))
        self.assertGreaterEqual(out["hit@5"], 0.8)


class TableTests(unittest.TestCase):
    def test_columns(self):
        text = format_table({"bm25": {"hit@1": 0.5, "mrr": 0.75}})
        self.assertIn("hit@1", text)
        self.assertIn("0.750", text)


if __name__ == "__main__":
    unittest.main()
