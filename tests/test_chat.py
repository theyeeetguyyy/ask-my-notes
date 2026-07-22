import unittest

from rag.chat import ChatSession
from rag.chunker import Chunk


class ChatTests(unittest.TestCase):
    def test_memory_keeps_last_n_turns(self):
        s = ChatSession(memory_turns=2)
        for i in range(4):
            s.remember(f"q{i}", f"a{i}")
        msgs = s.history_messages()
        self.assertEqual([m["content"] for m in msgs], ["q2", "a2", "q3", "a3"])
        self.assertEqual(msgs[0]["role"], "user")
        self.assertEqual(msgs[1]["role"], "assistant")

    def test_zero_memory(self):
        s = ChatSession(memory_turns=0)
        s.remember("q", "a")
        self.assertEqual(s.history_messages(), [])

    def test_clear(self):
        s = ChatSession()
        s.remember("q", "a")
        s.last_results = [(1.0, Chunk("a.md", 0, "x"))]
        self.assertEqual(s.run_command("/clear"), "conversation cleared")
        self.assertEqual(s.history_messages(), [])
        self.assertEqual(s.last_results, [])

    def test_sources_lists_headings(self):
        s = ChatSession()
        s.last_results = [(1.0, Chunk("a.md", 0, "x", "Top > Sub"))]
        self.assertEqual(s.run_command("/sources"), "[1] a.md > Top > Sub")

    def test_non_command_returns_none(self):
        self.assertIsNone(ChatSession().run_command("what is git?"))

    def test_unknown_command(self):
        self.assertIn("unknown", ChatSession().run_command("/wat"))


class HistoryCommandTests(unittest.TestCase):
    def test_empty(self):
        self.assertIn("nothing", ChatSession(3).run_command("/history"))

    def test_lists_questions_only(self):
        s = ChatSession(3)
        s.remember("first q", "first a")
        s.remember("second q", "second a")
        out = s.run_command("/history")
        self.assertIn("1. first q", out)
        self.assertIn("2. second q", out)
        self.assertNotIn("first a", out)


if __name__ == "__main__":
    unittest.main()
