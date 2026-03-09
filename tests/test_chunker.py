import unittest

from rag.chunker import chunk_documents, chunk_text
from rag.loader import Document


class ChunkerTests(unittest.TestCase):
    def test_short_text_is_one_chunk(self):
        self.assertEqual(chunk_text("hello there world"), ["hello there world"])

    def test_empty_text_gives_no_chunks(self):
        self.assertEqual(chunk_text("   \n\n  "), [])

    def test_long_text_is_split_with_overlap(self):
        text = " ".join(f"w{i}" for i in range(300))
        chunks = chunk_text(text, size=100, overlap=20)
        self.assertGreater(len(chunks), 2)
        first, second = chunks[0].split(), chunks[1].split()
        self.assertLessEqual(len(first), 100)
        self.assertEqual(first[-20:], second[:20])

    def test_bad_overlap_rejected(self):
        with self.assertRaises(ValueError):
            chunk_text("a b c", size=10, overlap=10)

    def test_chunk_documents_keeps_source(self):
        docs = [Document("a.md", "one two three")]
        chunks = chunk_documents(docs)
        self.assertEqual(chunks[0].source, "a.md")
        self.assertEqual(chunks[0].id, 0)


if __name__ == "__main__":
    unittest.main()
