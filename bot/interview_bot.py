#!/usr/bin/env python3
"""Interview practice bot for Automotive / AUTOSAR / Base Software.

Usage examples:
    python bot/interview_bot.py practice --topic autosar --level mid
    python bot/interview_bot.py mock --count 10
    python bot/interview_bot.py review
    python bot/interview_bot.py generate --topic bsw --level senior
    python bot/interview_bot.py stats

Set ANTHROPIC_API_KEY to enable live grading and follow-up questions. Without a
key the bot runs in self-study mode: it shows the reference answer so you can
self-assess.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

# Windows consoles often default to cp1252, which cannot render Vietnamese or
# the ANSI/box characters used below. Force UTF-8 on stdout/stderr if possible.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8")  # Python 3.7+
    except (AttributeError, ValueError):
        pass

# Allow running as `python bot/interview_bot.py` from the project root.
sys.path.insert(0, str(Path(__file__).resolve().parent))

from evaluator import Evaluator  # noqa: E402
from progress import Progress  # noqa: E402
from question_bank import (  # noqa: E402
    LEVELS,
    TOPIC_LABELS,
    QuestionBank,
)

ROOT = Path(__file__).resolve().parent.parent
QUESTIONS_DIR = ROOT / "questions"
PROGRESS_FILE = ROOT / ".progress.json"

# ----------------------------------------------------------------------
# Tiny ANSI helpers (no external deps).
# ----------------------------------------------------------------------
BOLD = "\033[1m"
DIM = "\033[2m"
GREEN = "\033[32m"
YELLOW = "\033[33m"
RED = "\033[31m"
CYAN = "\033[36m"
RESET = "\033[0m"


def c(text: str, color: str) -> str:
    return f"{color}{text}{RESET}"


def hr() -> None:
    print(c("-" * 64, DIM))


def score_color(score: float) -> str:
    if score >= 8:
        return GREEN
    if score >= 6:
        return YELLOW
    return RED


# ----------------------------------------------------------------------
# Core interaction: ask one question, grade it, record it.
# ----------------------------------------------------------------------
def read_multiline(prompt: str) -> str:
    """Read an answer; a single '.' on its own line (or EOF) ends input."""
    print(prompt)
    print(c("(gõ câu trả lời; kết thúc bằng một dòng chỉ có dấu '.' )", DIM))
    lines: list[str] = []
    while True:
        try:
            line = input()
        except EOFError:
            break
        if line.strip() == ".":
            break
        lines.append(line)
    return "\n".join(lines).strip()


def ask_one(question: dict, evaluator: Evaluator, progress: Progress) -> float | None:
    """Present a single question. Returns the score, or None if skipped."""
    hr()
    topic = TOPIC_LABELS.get(question.get("topic"), question.get("topic", "?"))
    print(c(f"[{topic} · {question.get('level', '?')}]", CYAN))
    print(c(f"EN: {question.get('question_en', '')}", BOLD))
    if question.get("question_vi"):
        print(f"VI: {question['question_vi']}")
    print()

    answer = read_multiline(c("Câu trả lời của bạn:", YELLOW))

    if answer.lower() in ("skip", "s", ""):
        print(c("\n>> Bỏ qua. Đáp án mẫu:", DIM))
        print(question.get("model_answer", "(chưa có)"))
        return None

    if not evaluator.available:
        # Self-study mode: just reveal the model answer.
        print(c("\n>> Đáp án mẫu (self-study, chưa chấm tự động):", DIM))
        print(question.get("model_answer", "(chưa có)"))
        if question.get("keywords"):
            print(c("Từ khoá cần có: ", DIM) + ", ".join(question["keywords"]))
        return None

    print(c("\nĐang chấm điểm...", DIM))
    try:
        result = evaluator.evaluate(question, answer)
    except Exception as exc:  # noqa: BLE001
        print(c(f"Lỗi khi gọi API: {exc}", RED))
        print(c("Đáp án mẫu:", DIM))
        print(question.get("model_answer", "(chưa có)"))
        return None

    score = result["score"]
    print()
    print(c(f"Điểm: {score:.1f}/10", score_color(score) + BOLD))
    print(c("Nhận xét: ", BOLD) + result["feedback_vi"])
    if result["missing_points"]:
        print(c("Điểm còn thiếu:", BOLD))
        for p in result["missing_points"]:
            print(f"  • {p}")
    print(c("\nĐáp án mẫu:", DIM))
    print(question.get("model_answer", "(chưa có)"))

    if result.get("followup_question"):
        print(c("\nCâu hỏi follow-up:", CYAN) + " " + result["followup_question"])

    progress.record(
        question.get("id", "?"),
        question.get("topic", "?"),
        question.get("level", "?"),
        score,
    )
    return score


# ----------------------------------------------------------------------
# Modes
# ----------------------------------------------------------------------
def run_session(questions: list[dict], evaluator: Evaluator, progress: Progress) -> None:
    if not questions:
        print(c("Không có câu hỏi nào khớp tiêu chí.", RED))
        return
    scores: list[float] = []
    for i, q in enumerate(questions, 1):
        print(c(f"\n=== Câu {i}/{len(questions)} ===", BOLD))
        s = ask_one(q, evaluator, progress)
        if s is not None:
            scores.append(s)
        if i < len(questions):
            cont = input(c("\n[Enter] tiếp tục, 'q' để dừng: ", DIM)).strip().lower()
            if cont == "q":
                break
    hr()
    if scores:
        avg = sum(scores) / len(scores)
        print(c(f"Kết thúc. Điểm trung bình: {avg:.1f}/10 trên {len(scores)} câu.",
                score_color(avg) + BOLD))
    else:
        print(c("Kết thúc buổi luyện.", BOLD))


def mode_practice(args, bank, evaluator, progress):
    topics = [args.topic] if args.topic else None
    levels = [args.level] if args.level else None
    qs = bank.sample(args.count, topics=topics, levels=levels)
    run_session(qs, evaluator, progress)


def mode_mock(args, bank, evaluator, progress):
    print(c("== MOCK INTERVIEW ==", BOLD))
    print("Trộn nhiều chủ đề, mô phỏng buổi phỏng vấn thật.\n")
    qs = bank.sample(args.count)
    run_session(qs, evaluator, progress)


def mode_review(args, bank, evaluator, progress):
    weak_ids = progress.weak_question_ids(threshold=args.threshold)
    if not weak_ids:
        print(c("Chưa có câu nào điểm thấp để ôn lại. Hãy luyện thêm trước!", GREEN))
        return
    qs = [bank.by_id(qid) for qid in weak_ids]
    qs = [q for q in qs if q]  # drop ids no longer in the bank
    print(c(f"Ôn lại {len(qs)} câu từng trả lời dưới {args.threshold} điểm.", YELLOW))
    run_session(qs, evaluator, progress)


def mode_generate(args, bank, evaluator, progress):
    if not evaluator.available:
        print(c("Chế độ generate cần ANTHROPIC_API_KEY.", RED))
        return
    label = TOPIC_LABELS.get(args.topic, args.topic)
    print(c(f"Sinh {args.count} câu hỏi mới về {label} ({args.level})...", DIM))
    qs = []
    for _ in range(args.count):
        q = evaluator.generate_question(label, args.level)
        if q:
            qs.append(q)
    run_session(qs, evaluator, progress)


def mode_stats(args, bank, evaluator, progress):
    s = progress.summary()
    hr()
    print(c("THỐNG KÊ TIẾN ĐỘ", BOLD))
    print(f"Tổng lượt trả lời: {s['total_attempts']}")
    print(f"Điểm trung bình:   {s['average_score']}/10")
    if s["by_topic"]:
        print(c("Theo chủ đề:", BOLD))
        for topic, avg in sorted(s["by_topic"].items()):
            label = TOPIC_LABELS.get(topic, topic)
            print(f"  {label:<32} {avg}/10")
    print(c(f"\nNgân hàng câu hỏi: {bank.count()} câu.", DIM))
    if not evaluator.available:
        print(c("API: chưa cấu hình (self-study mode).", DIM))
    else:
        print(c(f"API: sẵn sàng (model {evaluator.model}).", DIM))


# ----------------------------------------------------------------------
# CLI
# ----------------------------------------------------------------------
def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Bot luyện phỏng vấn Automotive / AUTOSAR / Base Software.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    p.add_argument("--model", default=None, help="Override model (mặc định claude-sonnet-4-6)")
    sub = p.add_subparsers(dest="command", required=True)

    sp = sub.add_parser("practice", help="Luyện theo chủ đề / trình độ")
    sp.add_argument("--topic", choices=list(TOPIC_LABELS), help="Chủ đề")
    sp.add_argument("--level", choices=list(LEVELS), help="Trình độ")
    sp.add_argument("--count", type=int, default=5)
    sp.set_defaults(func=mode_practice)

    sm = sub.add_parser("mock", help="Phỏng vấn mô phỏng (trộn chủ đề)")
    sm.add_argument("--count", type=int, default=10)
    sm.set_defaults(func=mode_mock)

    sr = sub.add_parser("review", help="Ôn lại câu điểm thấp")
    sr.add_argument("--threshold", type=float, default=6.0)
    sr.set_defaults(func=mode_review)

    sg = sub.add_parser("generate", help="Sinh câu hỏi mới bằng Claude")
    sg.add_argument("--topic", choices=list(TOPIC_LABELS), required=True)
    sg.add_argument("--level", choices=list(LEVELS), default="mid")
    sg.add_argument("--count", type=int, default=3)
    sg.set_defaults(func=mode_generate)

    ss = sub.add_parser("stats", help="Xem tiến độ")
    ss.set_defaults(func=mode_stats)

    return p


def main() -> None:
    args = build_parser().parse_args()
    bank = QuestionBank(QUESTIONS_DIR)
    evaluator = Evaluator(model=args.model) if args.model else Evaluator()
    progress = Progress(PROGRESS_FILE)

    if not evaluator.available and args.command not in ("stats", "generate"):
        print(c("ℹ  Chưa có ANTHROPIC_API_KEY → chạy self-study mode "
                "(hiện đáp án mẫu, không chấm tự động).\n", DIM))

    args.func(args, bank, evaluator, progress)


if __name__ == "__main__":
    main()
