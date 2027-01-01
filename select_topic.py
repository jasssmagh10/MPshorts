from __future__ import annotations

from pathlib import Path

from topic_selection import (
    load_topics_with_categories,
    load_used_ordered,
    pick_next_topic,
    recent_categories,
)

TOPICS_FILE = Path("topics.txt")
USED_FILE = Path("used_topics.txt")
SELECTED_FILE = Path("selected_topic.txt")


def load_topics(path: Path) -> list[str]:
    if not path.exists():
        raise SystemExit(f"{path} is missing")
    topics, _categories = load_topics_with_categories(path)
    if not topics:
        raise SystemExit(f"{path} contains no usable topics")
    return topics


def load_used(path: Path) -> set[str]:
    return set(load_used_ordered(path))


def main() -> None:
    if not TOPICS_FILE.exists():
        raise SystemExit(f"{TOPICS_FILE} is missing")

    topics, categories = load_topics_with_categories(TOPICS_FILE)
    if not topics:
        raise SystemExit(f"{TOPICS_FILE} contains no usable topics")

    used_ordered = load_used_ordered(USED_FILE)
    used = set(used_ordered)
    category_history = recent_categories(used_ordered, categories)

    if set(topics) <= used:
        # Every topic has already been used at least once — start a fresh
        # cycle instead of failing the scheduled run. Category history is
        # kept so rotation also holds across the cycle boundary.
        print("All topics used once; starting a new cycle.")
        used = set()
        USED_FILE.write_text("", encoding="utf-8")

    topic = pick_next_topic(topics, used, categories, category_history)
    if topic is not None:
        SELECTED_FILE.write_text(topic + "\n", encoding="utf-8")
        print(topic)
        return

    raise SystemExit("No topic could be selected — this should not happen")


if __name__ == "__main__":
    main()
