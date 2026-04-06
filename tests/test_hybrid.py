import unittest

from rag.chunker import Chunk
from rag.hybrid import HybridIndex, reciprocal_rank_fusion


class FusionTests(unittest.TestCase):
    def test_agreement_wins(self):
        fused = reciprocal_rank_fusion([[0, 1, 2], [1, 0, 3]])
        self.assertGreater(fused[0], fused[2])
        self.assertGreater(fused[1], fused[3])

    def test_single_ranking(self):
        fused = reciprocal_rank_fusion([[5, 6]])
        self.assertGreater(fused[5], fused[6])

    def test_empty(self):
        self.assertEqual(reciprocal_rank_fusion([]), {})


class HybridTests(unittest.TestCase):
    def setUp(self):
        self.index = HybridIndex([
            Chunk("git.md", 0, "undo a commit with git reset"),
            Chunk("pasta.md", 0, "boil pasta in salted water"),
            Chunk("sleep.md", 0, "sleep eight hours every night"),
        ])

    def test_finds_best(self):
        self.assertEqual(self.index.search("undo commit")[0][1].source, "git.md")

    def test_no_matches(self):
        self.assertEqual(self.index.search("zebra"), [])

    def test_roundtrip(self):
        copy = HybridIndex.from_dict(self.index.to_dict())
        self.assertEqual(copy.search("pasta")[0][1].source, "pasta.md")


if __name__ == "__main__":
    unittest.main()
