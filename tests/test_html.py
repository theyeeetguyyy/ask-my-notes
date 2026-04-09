import unittest

from rag.htmltext import html_to_text


class HtmlTests(unittest.TestCase):
    def test_headings_become_markdown(self):
        out = html_to_text("<h1>Top</h1><h2>Sub</h2><p>text</p>")
        self.assertIn("# Top", out)
        self.assertIn("## Sub", out)

    def test_scripts_and_styles_dropped(self):
        out = html_to_text("<style>a{}</style><p>hi</p><script>alert(1)</script>")
        self.assertEqual(out, "hi")

    def test_entities_decoded(self):
        self.assertEqual(html_to_text("<p>a &amp; b</p>"), "a & b")

    def test_list_items_on_own_lines(self):
        out = html_to_text("<ul><li>one</li><li>two</li></ul>")
        self.assertEqual(out.split("\n"), ["- one", "- two"])

    def test_broken_html_does_not_crash(self):
        self.assertIn("text", html_to_text("<p>text<b>bold"))

    def test_empty(self):
        self.assertEqual(html_to_text(""), "")


if __name__ == "__main__":
    unittest.main()
