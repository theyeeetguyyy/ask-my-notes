import json
import os
import tempfile
import unittest
from unittest import mock

from rag.fsutil import write_json_atomic


class AtomicWriteTests(unittest.TestCase):
    def test_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "x.json")
            write_json_atomic(path, {"a": 1})
            with open(path, encoding="utf-8") as f:
                self.assertEqual(json.load(f), {"a": 1})
            self.assertEqual(os.listdir(d), ["x.json"])

    def test_failure_keeps_old_file_and_cleans_up(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "x.json")
            write_json_atomic(path, {"a": 1})
            with mock.patch("rag.fsutil.json.dump", side_effect=RuntimeError("boom")):
                with self.assertRaises(RuntimeError):
                    write_json_atomic(path, {"a": 2})
            with open(path, encoding="utf-8") as f:
                self.assertEqual(json.load(f), {"a": 1})
            self.assertEqual(os.listdir(d), ["x.json"])


if __name__ == "__main__":
    unittest.main()
