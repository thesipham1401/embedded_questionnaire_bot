"""Load and filter the interview question bank.

Each topic lives in its own JSON file under ``questions/``. A question is a dict
with the schema documented in docs/superpowers/specs. This module hides the file
layout behind a small API so the rest of the bot only deals with question dicts.
"""

from __future__ import annotations

import json
import random
from pathlib import Path
from typing import Iterable

LEVELS = ("junior", "mid", "senior")

# Maps the topic key (used in the CLI and JSON) to its file name.
TOPIC_FILES = {
    "autosar": "autosar.json",
    "bsw": "bsw.json",
    "embedded_c": "embedded_c.json",
    "safety_tools": "safety_tools.json",
    "code_c": "code_c.json",
}

TOPIC_LABELS = {
    "autosar": "AUTOSAR Architecture",
    "bsw": "BSW Modules",
    "embedded_c": "Embedded C & Microcontroller",
    "safety_tools": "Functional Safety & Tools",
    "code_c": "Code C Exercises",
}


class QuestionBank:
    """In-memory view of every question, loaded once from the JSON files."""

    def __init__(self, questions_dir: Path):
        self.questions_dir = Path(questions_dir)
        self._questions: list[dict] = []
        self._load()

    def _load(self) -> None:
        for topic, filename in TOPIC_FILES.items():
            path = self.questions_dir / filename
            if not path.exists():
                continue
            data = json.loads(path.read_text(encoding="utf-8"))
            for q in data:
                # Trust the file's topic but fall back to the file's key.
                q.setdefault("topic", topic)
                self._questions.append(q)

    # -- queries ---------------------------------------------------------

    def all(self) -> list[dict]:
        return list(self._questions)

    def by_id(self, qid: str) -> dict | None:
        return next((q for q in self._questions if q.get("id") == qid), None)

    def filter(
        self,
        topics: Iterable[str] | None = None,
        levels: Iterable[str] | None = None,
    ) -> list[dict]:
        topics = set(topics) if topics else None
        levels = set(levels) if levels else None
        result = []
        for q in self._questions:
            if topics and q.get("topic") not in topics:
                continue
            if levels and q.get("level") not in levels:
                continue
            result.append(q)
        return result

    def sample(
        self,
        n: int,
        topics: Iterable[str] | None = None,
        levels: Iterable[str] | None = None,
    ) -> list[dict]:
        pool = self.filter(topics, levels)
        random.shuffle(pool)
        return pool[:n]

    def topics_present(self) -> list[str]:
        return sorted({q.get("topic") for q in self._questions if q.get("topic")})

    def count(self) -> int:
        return len(self._questions)
