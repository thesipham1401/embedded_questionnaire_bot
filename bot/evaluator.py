"""Grade a user's answer with the Claude API, or fall back to self-study.

The evaluator is the only place that talks to the Anthropic API. If the
``anthropic`` package or an API key is missing, ``available`` is False and the
caller should run in self-study mode (show the model answer, no auto-grading).
"""

from __future__ import annotations

import json
import os
import re

DEFAULT_MODEL = "claude-sonnet-4-6"

SYSTEM_PROMPT = (
    "You are a senior automotive embedded-software interviewer specialising in "
    "AUTOSAR, Base Software (BSW), MCAL, embedded C and ISO 26262 functional "
    "safety. You evaluate a candidate's spoken-style answer against a reference "
    "answer. Be fair but rigorous, like a real technical interview at a Tier-1 "
    "supplier. Reward correct concepts even if wording differs; penalise wrong "
    "or missing key points. Write feedback in Vietnamese, keep technical terms "
    "in English. Respond with ONLY a JSON object, no markdown fence, with keys: "
    "score (number 0-10), feedback_vi (string), missing_points (array of "
    "strings), followup_question (string, a natural follow-up an interviewer "
    "would ask next)."
)


class Evaluator:
    def __init__(self, model: str = DEFAULT_MODEL):
        self.model = model
        self._client = None
        self.available = False
        self._init_client()

    def _init_client(self) -> None:
        api_key = os.environ.get("ANTHROPIC_API_KEY")
        if not api_key:
            return
        try:
            import anthropic  # noqa: F401
        except ImportError:
            return
        try:
            self._client = anthropic.Anthropic(api_key=api_key)
            self.available = True
        except Exception:
            self.available = False

    def evaluate(self, question: dict, user_answer: str) -> dict:
        """Return a grading dict. Raises RuntimeError if API is unavailable."""
        if not self.available:
            raise RuntimeError("Claude API not available")

        user_content = (
            f"QUESTION (EN): {question.get('question_en', '')}\n"
            f"QUESTION (VI): {question.get('question_vi', '')}\n"
            f"REFERENCE ANSWER: {question.get('model_answer', '')}\n"
            f"KEY POINTS / KEYWORDS: {', '.join(question.get('keywords', []))}\n"
            f"LEVEL: {question.get('level', '')}\n\n"
            f"CANDIDATE ANSWER:\n{user_answer}\n\n"
            "Grade the candidate answer now."
        )

        message = self._client.messages.create(
            model=self.model,
            max_tokens=1024,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_content}],
        )
        text = "".join(
            block.text for block in message.content if block.type == "text"
        )
        return self._parse(text)

    @staticmethod
    def _parse(text: str) -> dict:
        """Extract the JSON object from the model's reply, tolerantly."""
        text = text.strip()
        # Strip an accidental ```json ... ``` fence if present.
        fence = re.search(r"```(?:json)?\s*(\{.*\})\s*```", text, re.DOTALL)
        if fence:
            text = fence.group(1)
        else:
            brace = re.search(r"\{.*\}", text, re.DOTALL)
            if brace:
                text = brace.group(0)
        try:
            data = json.loads(text)
        except json.JSONDecodeError:
            return {
                "score": 0.0,
                "feedback_vi": "Không phân tích được phản hồi từ mô hình.",
                "missing_points": [],
                "followup_question": "",
            }
        data.setdefault("score", 0.0)
        data.setdefault("feedback_vi", "")
        data.setdefault("missing_points", [])
        data.setdefault("followup_question", "")
        try:
            data["score"] = float(data["score"])
        except (TypeError, ValueError):
            data["score"] = 0.0
        return data

    def generate_question(self, topic_label: str, level: str) -> dict | None:
        """Ask Claude to invent a fresh question for ``generate`` mode."""
        if not self.available:
            return None
        prompt = (
            f"Create ONE new technical interview question for an automotive "
            f"embedded-software role. Topic: {topic_label}. Difficulty: {level}. "
            "Respond with ONLY a JSON object with keys: question_en, question_vi "
            "(Vietnamese translation), model_answer (concise reference answer in "
            "English), keywords (array), followups (array of 1-2 strings)."
        )
        message = self._client.messages.create(
            model=self.model,
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}],
        )
        text = "".join(
            block.text for block in message.content if block.type == "text"
        )
        data = self._parse(text)
        if not data.get("question_en"):
            return None
        return {
            "id": f"gen-{level}",
            "topic": "generated",
            "level": level,
            "question_en": data.get("question_en", ""),
            "question_vi": data.get("question_vi", ""),
            "model_answer": data.get("model_answer", ""),
            "keywords": data.get("keywords", []),
            "followups": data.get("followups", []),
        }
