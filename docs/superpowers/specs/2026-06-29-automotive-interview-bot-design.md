# Automotive / AUTOSAR / BSW Interview Prep — Design Spec

Date: 2026-06-29
Approach: **Hướng A** — live-evaluation CLI bot + bilingual docs + question bank.

## Goal
Tài liệu ôn tập song ngữ (EN thuật ngữ / VN giải thích) + bot CLI Python dùng Claude API
để luyện phỏng vấn lĩnh vực Automotive / AUTOSAR / Base Software. Bao quát 3 trình độ
(junior / mid / senior).

## Topics
1. AUTOSAR Architecture (layered arch, RTE, BSW/ASW, MCAL, VFB, methodology, ARXML)
2. BSW Modules (Com stack CAN/LIN/Eth, Dcm/Dem UDS, NvM/MemStack, Os, EcuM/BswM, Wdg)
3. Embedded C & Microcontroller (pointers, memory, interrupt, registers, RTOS basics)
4. Functional Safety & Tools (ISO 26262, ASIL, MISRA C, Trace32, Vector/EB, diagnostics)
5. Code C exercises (bài tập code + lời giải)

## Directory layout
```
docs/        01..05 topic markdown (song ngữ) + README lộ trình
questions/   autosar/bsw/embedded_c/safety_tools/code_c .json
bot/         interview_bot.py, evaluator.py, question_bank.py, progress.py
.progress.json  (auto)
requirements.txt
README.md
```

## Question JSON schema
```json
{
  "id": "autosar-012",
  "topic": "autosar",
  "level": "junior|mid|senior",
  "question_en": "...",
  "question_vi": "...",
  "model_answer": "...",
  "keywords": ["..."],
  "followups": ["..."]
}
```

## Bot modes
- practice — chọn topic + level, luyện từng câu.
- mock — trộn ~10 câu, có follow-up, báo cáo điểm cuối.
- review — hỏi lại câu điểm thấp từ .progress.json.
- generate — Claude sinh câu hỏi mới theo topic (bổ sung).

## Evaluation flow
User gõ đáp án -> evaluator gửi {question, model_answer, keywords, user_answer} tới Claude API
-> trả JSON {score 0-10, feedback_vi, missing_points[], followup_question} -> in + lưu progress.

## Tech
- Python 3, lib `anthropic`. Model mặc định `claude-sonnet-4-6` (đổi được).
- API key: env `ANTHROPIC_API_KEY`. Không có key -> chế độ self-study (hiện đáp án mẫu, không chấm).
- Seed content: ~15-25 câu/topic, tổng ~80-100 câu, trải 3 level.

## Non-goals
Không web UI, không TTS/STT, không DB ngoài file JSON.
