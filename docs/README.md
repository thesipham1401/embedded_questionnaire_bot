# Tài liệu ôn tập — Automotive / AUTOSAR / Base Software

Bộ tài liệu song ngữ (thuật ngữ EN / giải thích VN) phục vụ ôn phỏng vấn, trải từ junior → senior.

## Mục lục

| # | Chủ đề | File |
|---|--------|------|
| 01 | AUTOSAR Architecture | [01-autosar-architecture.md](01-autosar-architecture.md) |
| 02 | BSW Modules | [02-bsw-modules.md](02-bsw-modules.md) |
| 03 | Embedded C & Microcontroller | [03-embedded-c.md](03-embedded-c.md) |
| 04 | Functional Safety & Tools | [04-functional-safety-tools.md](04-functional-safety-tools.md) |
| 05 | Code C Exercises | [05-code-c-exercises.md](05-code-c-exercises.md) |

## Lộ trình ôn đề xuất

**Tuần 1 — Nền tảng (junior)**
- Đọc 01 (layered architecture, RTE, SWC, port) + 03 (volatile, pointer, memory sections).
- Luyện bot: `practice --level junior --topic autosar` và `--topic embedded_c`.

**Tuần 2 — BSW & giao tiếp (mid)**
- Đọc 02 (CAN stack, OS, NvM, Dcm/Dem, EcuM/BswM).
- Luyện: `practice --level mid --topic bsw`.

**Tuần 3 — Safety & code (mid → senior)**
- Đọc 04 (ISO 26262, ASIL, MISRA, E2E) + 05 (bài tập code).
- Luyện: `practice --topic safety_tools` và `practice --topic code_c`.

**Tuần 4 — Tổng hợp**
- `mock --count 12` mỗi ngày (phỏng vấn mô phỏng trộn chủ đề).
- `review` để quét lại các câu từng trả lời kém.
- `stats` để theo dõi tiến độ.

## Cách dùng kèm bot

Xem [../README.md](../README.md) để cài đặt và chạy bot luyện phỏng vấn. Tài liệu này là phần "học"; bot là phần "luyện và tự kiểm tra".
