import os
import tempfile
import unittest

from rag.config import load_config, resolve


class ConfigTests(unittest.TestCase):
    def test_missing_file_gives_empty(self):
        self.assertEqual(load_config("does-not-exist.toml"), {})

    def test_reads_toml(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "ask.toml")
            with open(path, "w", encoding="utf-8") as f:
                f.write('notes = ["a", "b"]\nretriever = "hybrid"\nk = 6\n')
            cfg = load_config(path)
        self.assertEqual(cfg["notes"], ["a", "b"])
        self.assertEqual(cfg["k"], 6)

    def test_defaults(self):
        s = resolve({}, env={})
        self.assertEqual(s["notes"], ["notes"])
        self.assertEqual(s["k"], 4)
        self.assertIsNone(s["retriever"])

    def test_string_notes_becomes_list(self):
        self.assertEqual(resolve({"notes": "docs"}, env={})["notes"], ["docs"])

    def test_env_overrides_file(self):
        env = {"ASK_NOTES": os.pathsep.join(["x", "y"]), "ASK_RETRIEVER": "tfidf", "ASK_K": "9"}
        s = resolve({"notes": "docs", "retriever": "bm25", "k": 2}, env=env)
        self.assertEqual(s["notes"], ["x", "y"])
        self.assertEqual(s["retriever"], "tfidf")
        self.assertEqual(s["k"], 9)

    def test_tilde_is_expanded(self):
        s = resolve({"notes": "~/stuff"}, env={})
        self.assertNotIn("~", s["notes"][0])

    def test_bad_k_in_env_is_ignored(self):
        self.assertEqual(resolve({"k": 5}, env={"ASK_K": "many"})["k"], 5)


class BadValueTests(unittest.TestCase):
    def test_zero_k_falls_back(self):
        self.assertEqual(resolve({"k": 0}, env={})["k"], 4)

    def test_string_k_falls_back(self):
        self.assertEqual(resolve({"k": "many"}, env={})["k"], 4)


if __name__ == "__main__":
    unittest.main()
