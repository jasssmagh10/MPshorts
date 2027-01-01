import unittest
from pathlib import Path
from unittest.mock import patch

import generate_script


class TopicSelectionTests(unittest.TestCase):
    def test_pick_next_topic_chooses_randomly_from_unused_topics(self):
        topics = ["used topic", "fresh topic one", "fresh topic two"]
        with patch.object(
            generate_script.random, "choice", return_value="fresh topic two"
        ) as choice:
            picked = generate_script.pick_next_topic(topics, {"used topic"})

        self.assertEqual(picked, "fresh topic two")
        choice.assert_called_once_with(["fresh topic one", "fresh topic two"])

    def test_pick_next_topic_returns_none_when_all_topics_are_used(self):
        self.assertIsNone(generate_script.pick_next_topic(["a", "b"], {"a", "b"}))

    def test_topic_pool_has_180_unique_topics(self):
        topics = [
            line.strip()
            for line in Path("topics.txt").read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        self.assertEqual(len(topics), 180)
        self.assertEqual(len(topics), len(set(topics)))


if __name__ == "__main__":
    unittest.main()
