import unittest

from rag.chunker import Chunk
from rag.prompt import SYSTEM, build_user_prompt


class PromptTests(unittest.TestCase):
    def test_passages_are_numbered_from_one(self):
        results = [(1.0, Chunk("a.md", 0, "alpha text")),
                   (0.5, Chunk("b.md", 3, "beta text"))]
        prompt = build_user_prompt("what?", results)
        self.assertIn("[1] (source: a.md)\nalpha text", prompt)
        self.assertIn("[2] (source: b.md)\nbeta text", prompt)
        self.assertTrue(prompt.endswith("Question: what?"))

    def test_heading_shown_in_label(self):
        results = [(1.0, Chunk("a.md", 0, "x", "Intro > Setup"))]
        self.assertIn("(source: a.md > Intro > Setup)", build_user_prompt("q", results))

    def test_system_prompt_asks_for_citations(self):
        self.assertIn("[1]", SYSTEM)


if __name__ == "__main__":
    unittest.main()
