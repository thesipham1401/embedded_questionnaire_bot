"""Persist practice history to a JSON file at the project root.

We keep one record per attempt so ``review`` mode can resurface weak questions
and the user can see how scores trend over time.
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path


class Progress:
    """Append-only log of attempts, plus a few derived queries."""

    def __init__(self, path: Path):
        self.path = Path(path)
        self.attempts: list[dict] = []
        if self.path.exists():
            try:
                self.attempts = json.loads(self.path.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                self.attempts = []

    def record(self, question_id: str, topic: str, level: str, score: float) -> None:
        self.attempts.append(
            {
                "question_id": question_id,
                "topic": topic,
                "level": level,
                "score": score,
                "timestamp": datetime.now().isoformat(timespec="seconds"),
            }
        )
        self._save()

    def _save(self) -> None:
        self.path.write_text(
            json.dumps(self.attempts, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    # -- queries ---------------------------------------------------------

    def latest_score_by_question(self) -> dict[str, float]:
        """Most recent score for each question id."""
        latest: dict[str, float] = {}
        for a in self.attempts:  # attempts are in chronological order
            latest[a["question_id"]] = a["score"]
        return latest

    def weak_question_ids(self, threshold: float = 6.0) -> list[str]:
        """Question ids whose most recent score is below ``threshold``."""
        return [
            qid
            for qid, score in self.latest_score_by_question().items()
            if score < threshold
        ]

    def summary(self) -> dict:
        if not self.attempts:
            return {"total_attempts": 0, "average_score": 0.0, "by_topic": {}}
        by_topic: dict[str, list[float]] = {}
        for a in self.attempts:
            by_topic.setdefault(a["topic"], []).append(a["score"])
        avg = sum(a["score"] for a in self.attempts) / len(self.attempts)
        return {
            "total_attempts": len(self.attempts),
            "average_score": round(avg, 2),
            "by_topic": {
                t: round(sum(s) / len(s), 2) for t, s in by_topic.items()
            },
        }
