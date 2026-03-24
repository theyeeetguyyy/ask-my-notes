import unittest

from rag.chunker import chunk_documents
from rag.loader import Document
from rag.sections import split_sections


class SectionTests(unittest.TestCase):
    def test_heading_path_is_nested(self):
        text = "# A\nintro\n## B\nbody b\n## C\nbody c\n"
        paths = [p for p, _ in split_sections(text)]
        self.assertEqual(paths, ["A", "A > B", "A > C"])

    def test_text_before_first_heading(self):
        sections = split_sections("loose line\n# Title\nbody")
        self.assertEqual(sections[0][0], "")

    def test_empty_sections_dropped(self):
        sections = split_sections("# A\n## B\ntext")
        self.assertEqual([p for p, _ in sections], ["A > B"])

    def test_hash_inside_code_fence_is_not_a_heading(self):
        text = "# Shell\n```\n# a comment\nls\n```\n"
        self.assertEqual(len(split_sections(text)), 1)

    def test_chunks_carry_heading(self):
        docs = [Document("n.md", "# Top\n## Sub\nsome words here")]
        chunks = chunk_documents(docs)
        self.assertEqual(chunks[0].heading, "Top > Sub")

    def test_txt_files_have_no_heading(self):
        docs = [Document("n.txt", "# not a heading\nwords")]
        self.assertEqual(chunk_documents(docs)[0].heading, "")


if __name__ == "__main__":
    unittest.main()
