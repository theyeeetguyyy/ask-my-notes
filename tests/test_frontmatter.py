import unittest

from rag.frontmatter import split_frontmatter


class FrontmatterTests(unittest.TestCase):
    def test_no_header(self):
        meta, body = split_frontmatter("# Title\n\ntext")
        self.assertEqual(meta, {})
        self.assertEqual(body, "# Title\n\ntext")

    def test_simple_keys(self):
        meta, body = split_frontmatter("---\ntitle: My note\nauthor: me\n---\nhello")
        self.assertEqual(meta, {"title": "My note", "author": "me"})
        self.assertEqual(body, "hello")

    def test_inline_list_and_quotes(self):
        meta, _ = split_frontmatter('---\ntags: [git, "dev ops"]\ntitle: \'Q\'\n---\nx')
        self.assertEqual(meta["tags"], ["git", "dev ops"])
        self.assertEqual(meta["title"], "Q")

    def test_block_list(self):
        meta, _ = split_frontmatter("---\ntags:\n  - a\n  - b\n---\nx")
        self.assertEqual(meta["tags"], ["a", "b"])

    def test_unclosed_header_is_just_text(self):
        text = "---\ntitle: x\nno end"
        self.assertEqual(split_frontmatter(text), ({}, text))

    def test_crlf_and_comments(self):
        meta, body = split_frontmatter("---\r\n# note\r\ntitle: T\r\n---\r\nbody")
        self.assertEqual(meta, {"title": "T"})
        self.assertEqual(body, "body")

    def test_horizontal_rule_not_in_first_line(self):
        text = "intro\n---\nkey: v\n---\n"
        self.assertEqual(split_frontmatter(text)[0], {})


if __name__ == "__main__":
    unittest.main()
