import tempfile
import unittest
from collections import Counter
from pathlib import Path
from unittest.mock import patch

import generate_script
import select_topic
import topic_selection


class TopicSelectionTests(unittest.TestCase):
    def test_parse_topic_line_supports_category_prefix_and_plain_topics(self):
        self.assertEqual(
            topic_selection.parse_topic_line("[space] Venus spins backwards"),
            ("Venus spins backwards", "space"),
        )
        self.assertEqual(
            topic_selection.parse_topic_line("A plain topic"),
            ("A plain topic", "general"),
        )

    def test_pick_next_topic_chooses_randomly_from_unused_topics(self):
        topics = ["used topic", "fresh topic one", "fresh topic two"]
        with patch.object(
            topic_selection.random, "choice", return_value="fresh topic two"
        ) as choice:
            picked = generate_script.pick_next_topic(topics, {"used topic"})

        self.assertEqual(picked, "fresh topic two")
        choice.assert_called_once_with(["fresh topic one", "fresh topic two"])

    def test_rotation_avoids_last_two_categories(self):
        topics = ["space one", "animals one", "history one", "earth one"]
        categories = {
            "space one": "space",
            "animals one": "animals",
            "history one": "history",
            "earth one": "earth",
        }
        for _ in range(50):
            picked = topic_selection.pick_next_topic(
                topics,
                used=set(),
                categories=categories,
                recent_category_history=["space", "animals"],
            )
            self.assertIn(picked, {"history one", "earth one"})

    def test_rotation_prefers_category_with_lowest_used_share(self):
        topics = [
            "small used",
            "small fresh",
            "large used",
            "large fresh one",
            "large fresh two",
            "large fresh three",
        ]
        categories = {
            "small used": "small",
            "small fresh": "small",
            "large used": "large",
            "large fresh one": "large",
            "large fresh two": "large",
            "large fresh three": "large",
        }
        # Small category is 1/2 used; large is 1/4 used, so the next pick
        # must come from the large category.
        for _ in range(50):
            picked = topic_selection.pick_next_topic(
                topics,
                used={"small used", "large used"},
                categories=categories,
                recent_category_history=[],
            )
            self.assertTrue(picked.startswith("large fresh"))

    def test_pick_next_topic_returns_none_when_all_topics_are_used(self):
        self.assertIsNone(generate_script.pick_next_topic(["a", "b"], {"a", "b"}))

    def test_topic_pool_has_180_unique_categorised_topics(self):
        topics, categories = topic_selection.load_topics_with_categories(
            Path("topics.txt")
        )
        self.assertEqual(len(topics), 180)
        self.assertEqual(len(topics), len(set(topics)))
        self.assertNotIn("general", categories.values())
        self.assertEqual(
            Counter(categories.values()),
            Counter(
                {
                    "animals": 32,
                    "history": 31,
                    "food_plants": 30,
                    "space": 28,
                    "earth": 26,
                    "inventions_science": 20,
                    "human_body": 13,
                }
            ),
        )

    def test_select_topic_writes_plain_topic_without_category_prefix(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            topics_file = root / "topics.txt"
            used_file = root / "used_topics.txt"
            selected_file = root / "selected_topic.txt"
            topics_file.write_text(
                "[space] Space topic\n[animals] Animal topic\n[history] History topic\n",
                encoding="utf-8",
            )
            used_file.write_text("Space topic\nAnimal topic\n", encoding="utf-8")

            with patch.object(select_topic, "TOPICS_FILE", topics_file), patch.object(
                select_topic, "USED_FILE", used_file
            ), patch.object(select_topic, "SELECTED_FILE", selected_file):
                select_topic.main()

            self.assertEqual(
                selected_file.read_text(encoding="utf-8"), "History topic\n"
            )


if __name__ == "__main__":
    unittest.main()
