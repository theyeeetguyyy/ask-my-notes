import unittest

from rag.chunker import Chunk
from rag.mmr import jaccard, mmr_rerank


def r(score, text, source="a.md"):
    return (score, Chunk(source, 0, text))


class MMRTests(unittest.TestCase):
    def test_jaccard(self):
        self.assertEqual(jaccard({"a", "b"}, {"b", "c"}), 1 / 3)
        self.assertEqual(jaccard(set(), {"a"}), 0.0)

    def test_empty(self):
        self.assertEqual(mmr_rerank([], 3), [])

    def test_lambda_one_keeps_order(self):
        results = [r(3, "git reset soft"), r(2, "git reset hard"), r(1, "pasta water")]
        self.assertEqual(mmr_rerank(results, 3, lam=1.0), results)

    def test_near_duplicate_is_pushed_down(self):
        results = [
            r(1.0, "docker prune removes unused images and containers"),
            r(0.95, "docker prune removes unused images and containers volumes"),
            r(0.6, "ssh keygen creates a key pair"),
        ]
        out = mmr_rerank(results, 2, lam=0.5)
        self.assertEqual(out[0], results[0])
        self.assertEqual(out[1], results[2])

    def test_k_larger_than_results(self):
        results = [r(1, "x y"), r(0.5, "z")]
        self.assertEqual(len(mmr_rerank(results, 10)), 2)


if __name__ == "__main__":
    unittest.main()
