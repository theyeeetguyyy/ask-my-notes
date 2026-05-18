import json
import unittest

from rag.sse import iter_events, iter_text_deltas


def lines(text):
    return [part.encode("utf-8") + b"\n" for part in text.split("\n")]


def delta(text):
    payload = {"type": "content_block_delta", "index": 0,
               "delta": {"type": "text_delta", "text": text}}
    return f"event: content_block_delta\ndata: {json.dumps(payload)}\n"


class EventParserTests(unittest.TestCase):
    def test_basic_event(self):
        got = list(iter_events(lines("event: ping\ndata: {}\n")))
        self.assertEqual(got, [("ping", "{}")])

    def test_comments_and_multiline_data(self):
        stream = ": keep-alive\ndata: one\ndata: two\n\n"
        self.assertEqual(list(iter_events(lines(stream))), [("message", "one\ntwo")])

    def test_crlf_and_missing_final_blank_line(self):
        raw = [b"event: a\r\n", b"data: x\r\n"]
        self.assertEqual(list(iter_events(raw)), [("a", "x")])

    def test_blank_lines_without_data_are_skipped(self):
        self.assertEqual(list(iter_events(lines("\n\nevent: x\n\n"))), [])


class TextDeltaTests(unittest.TestCase):
    def test_collects_text(self):
        stream = (
            "event: message_start\ndata: {\"type\": \"message_start\"}\n\n"
            + delta("Hel") + "\n" + delta("lo") + "\n"
            + "event: message_stop\ndata: {\"type\": \"message_stop\"}\n\n"
        )
        self.assertEqual("".join(iter_text_deltas(lines(stream))), "Hello")

    def test_error_event_raises(self):
        stream = 'event: error\ndata: {"error": {"message": "overloaded"}}\n\n'
        with self.assertRaises(ValueError):
            list(iter_text_deltas(lines(stream)))

    def test_ignores_garbage_data(self):
        stream = "event: content_block_delta\ndata: not json\n\n" + delta("ok") + "\n"
        self.assertEqual(list(iter_text_deltas(lines(stream))), ["ok"])


if __name__ == "__main__":
    unittest.main()
