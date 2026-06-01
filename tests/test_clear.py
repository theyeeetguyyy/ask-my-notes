import os
import tempfile
import unittest

from rag import cache


class ClearCacheTests(unittest.TestCase):
    def test_removes_existing_files_only(self):
        old = os.getcwd()
        with tempfile.TemporaryDirectory() as d:
            os.chdir(d)
            try:
                with open(cache.CACHE_FILE, "w") as f:
                    f.write("{}")
                self.assertEqual(cache.clear_caches(), [cache.CACHE_FILE])
                self.assertFalse(os.path.exists(cache.CACHE_FILE))
                self.assertEqual(cache.clear_caches(), [])
            finally:
                os.chdir(old)


if __name__ == "__main__":
    unittest.main()
