import os
import tempfile
import unittest

from rag import answers


class AnswerCacheTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.dir.name, "a.json")

    def tearDown(self):
        self.dir.cleanup()

    def test_key_depends_on_all_parts(self):
        base = answers.answer_key("q", "ctx", "m1")
        self.assertNotEqual(base, answers.answer_key("q2", "ctx", "m1"))
        self.assertNotEqual(base, answers.answer_key("q", "ctx2", "m1"))
        self.assertNotEqual(base, answers.answer_key("q", "ctx", "m2"))
        self.assertEqual(base, answers.answer_key("q", "ctx", "m1"))

    def test_roundtrip(self):
        self.assertIsNone(answers.get_answer("k", self.path))
        answers.put_answer("k", "hello", self.path)
        self.assertEqual(answers.get_answer("k", self.path), "hello")

    def test_corrupt_file_is_ignored(self):
        with open(self.path, "w") as f:
            f.write("{not json")
        self.assertIsNone(answers.get_answer("k", self.path))
        answers.put_answer("k", "v", self.path)
        self.assertEqual(answers.get_answer("k", self.path), "v")

    def test_oldest_entries_dropped(self):
        for i in range(answers.MAX_ENTRIES + 5):
            answers.put_answer(f"k{i}", "v", self.path)
        self.assertIsNone(answers.get_answer("k0", self.path))
        self.assertEqual(answers.get_answer(f"k{answers.MAX_ENTRIES + 4}", self.path), "v")


if __name__ == "__main__":
    unittest.main()
