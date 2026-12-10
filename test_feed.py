import unittest
from pathlib import Path

from feed import ChatFeed, Message
from main import parse_time, read_messages


def message(message_id, time, sender="Keshav", text="Where is class?"):
    return Message(message_id, parse_time(time), text=text, sender=sender)


class CollegeChatTests(unittest.TestCase):
    def test_group_chat_example(self):
        feed = ChatFeed()
        output, decisions = [], []
        with Path(__file__).with_name("class_chat.jsonl").open(encoding="utf-8") as source:
            for msg in read_messages(source):
                decision, published = feed.receive(msg)
                decisions.append(decision)
                output.extend(published)
        self.assertEqual(decisions, ["accepted", "accepted", "duplicate", "accepted", "late"])
        self.assertEqual([msg.id for msg in output], ["M1", "M2"])
        self.assertEqual([msg.id for msg in feed.finish()], ["M3"])
        self.assertEqual(feed.status("M0"), "late")

    def test_distinct_ids_at_same_time(self):
        feed = ChatFeed()
        feed.receive(message("B", "10:00:10"))
        feed.receive(message("A", "10:00:10"))
        self.assertEqual(feed.next_message().id, "B")
        self.assertEqual([m.id for m in feed.finish()], ["B", "A"])

    def test_cutoff_and_duplicate_after_publication(self):
        feed = ChatFeed()
        feed.receive(message("A", "10:00:15"))
        self.assertEqual(feed.receive(message("B", "10:00:10")), ("accepted", []))
        decision, ready = feed.receive(message("C", "10:00:16"))
        self.assertEqual([m.id for m in ready], ["B"])
        self.assertEqual(feed.receive(message("B", "12:00:00")), ("duplicate", []))
        self.assertEqual(feed.latest_time, parse_time("10:00:16"))

    def test_invalid_clock(self):
        for invalid in ("10:60:00", "24:00:00", "abc", None):
            with self.subTest(time=invalid), self.assertRaises(ValueError):
                parse_time(invalid)


if __name__ == "__main__":
    unittest.main()
