import os
import tempfile
import unittest

from rag.chunkcache import chunks_for


def write(folder, name, text, mtime=None):
    path = os.path.join(folder, name)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    if mtime:
        os.utime(path, (mtime, mtime))


class ChunkCacheTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.notes = os.path.join(self.tmp.name, "notes")
        os.mkdir(self.notes)
        self.cache = os.path.join(self.tmp.name, "cc.json")

    def tearDown(self):
        self.tmp.cleanup()

    def test_first_run_chunks_everything(self):
        write(self.notes, "a.md", "# A\n\nalpha")
        write(self.notes, "b.md", "# B\n\nbeta")
        chunks, reused, rechunked = chunks_for([self.notes], self.cache)
        self.assertEqual((reused, rechunked), (0, 2))
        self.assertEqual(len(chunks), 2)

    def test_second_run_reuses(self):
        write(self.notes, "a.md", "# A\n\nalpha")
        chunks_for([self.notes], self.cache)
        _, reused, rechunked = chunks_for([self.notes], self.cache)
        self.assertEqual((reused, rechunked), (1, 0))

    def test_only_changed_file_is_rechunked(self):
        write(self.notes, "a.md", "# A\n\nalpha", mtime=1_700_000_000)
        write(self.notes, "b.md", "# B\n\nbeta", mtime=1_700_000_000)
        chunks_for([self.notes], self.cache)
        write(self.notes, "b.md", "# B\n\nbeta gamma", mtime=1_700_000_100)
        chunks, reused, rechunked = chunks_for([self.notes], self.cache)
        self.assertEqual((reused, rechunked), (1, 1))
        self.assertIn("gamma", " ".join(c.text for c in chunks))

    def test_deleted_file_disappears(self):
        write(self.notes, "a.md", "alpha")
        write(self.notes, "b.md", "beta")
        chunks_for([self.notes], self.cache)
        os.remove(os.path.join(self.notes, "b.md"))
        chunks, _, _ = chunks_for([self.notes], self.cache)
        self.assertEqual({c.source for c in chunks}, {"a.md"})

    def test_corrupt_cache_is_ignored(self):
        write(self.notes, "a.md", "alpha")
        with open(self.cache, "w") as f:
            f.write("{not json")
        chunks, reused, _ = chunks_for([self.notes], self.cache)
        self.assertEqual((len(chunks), reused), (1, 0))

    def test_changed_chunk_params_invalidate(self):
        from rag import chunkcache
        write(self.notes, "a.md", "alpha")
        chunks_for([self.notes], self.cache)
        entries = chunkcache.read_entries(self.cache, params=(50, 10))
        self.assertEqual(entries, {})


if __name__ == "__main__":
    unittest.main()
