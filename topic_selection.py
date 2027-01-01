from __future__ import annotations

import random
import re
from collections import Counter
from pathlib import Path

DEFAULT_CATEGORY = "general"
_CATEGORY_PREFIX = re.compile(r"^\[([A-Za-z0-9_-]+)\]\s+(.+)$")


def parse_topic_line(line: str) -> tuple[str, str]:
    """Return ``(topic, category)`` for one topics.txt line.

    Categorised lines look like ``[space] Venus spins backwards``. Plain
    lines remain valid and are treated as the ``general`` category, so old
    topic lists keep working.
    """
    text = line.strip()
    match = _CATEGORY_PREFIX.match(text)
    if not match:
        return text, DEFAULT_CATEGORY
    category = match.group(1).strip().lower().replace("-", "_")
    return match.group(2).strip(), category


def load_topics_with_categories(path: Path) -> tuple[list[str], dict[str, str]]:
    topics: list[str] = []
    categories: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.strip().startswith("#"):
            continue
        topic, category = parse_topic_line(line)
        if not topic or topic in categories:
            continue
        topics.append(topic)
        categories[topic] = category
    return topics, categories


def load_used_ordered(path: Path) -> list[str]:
    if not path.exists():
        return []
    return [
        line.strip()
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def recent_categories(
    used_ordered: list[str], categories: dict[str, str]
) -> list[str]:
    return [categories[topic] for topic in used_ordered if topic in categories]


def pick_next_topic(
    topics: list[str],
    used: set[str],
    categories: dict[str, str] | None = None,
    recent_category_history: list[str] | None = None,
) -> str | None:
    """Pick a random unused topic with category rotation.

    Rotation rules:
    - never repeat either of the last two categories when another category
      is available;
    - prefer categories with the smallest used share of their pool, so the
      feed stays balanced without exhausting small categories early;
    - choose randomly among the topics in the preferred categories.
    """
    candidates = [topic for topic in topics if topic not in used]
    if not candidates:
        return None
    if not categories:
        return random.choice(candidates)

    def category_of(topic: str) -> str:
        return categories.get(topic, DEFAULT_CATEGORY)

    excluded = set((recent_category_history or [])[-2:])
    rotated = [topic for topic in candidates if category_of(topic) not in excluded]
    if rotated:
        candidates = rotated

    totals = Counter(category_of(topic) for topic in topics)
    used_counts = Counter(
        category_of(topic) for topic in used if topic in categories
    )
    lowest_used_share = min(
        used_counts[category_of(topic)] / totals[category_of(topic)]
        for topic in candidates
    )
    preferred = [
        topic
        for topic in candidates
        if used_counts[category_of(topic)] / totals[category_of(topic)]
        == lowest_used_share
    ]
    return random.choice(preferred)
