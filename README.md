# Automotive / AUTOSAR / Base Software — Bộ ôn phỏng vấn

Tài liệu ôn tập song ngữ **+** một con bot CLI luyện phỏng vấn dùng **Claude API** để
chấm câu trả lời và hỏi follow-up như người phỏng vấn thật.

```
.
├── docs/          # Tài liệu ôn tập (song ngữ EN-VN) — bắt đầu từ docs/README.md
├── questions/     # Ngân hàng câu hỏi (JSON), 5 chủ đề
├── bot/           # Bot CLI Python
└── .progress.json # Lịch sử luyện tập (tự sinh)
```

## Chủ đề & số câu

| Chủ đề | Key | Số câu |
|---|---|---|
| AUTOSAR Architecture | `autosar` | 17 |
| BSW Modules | `bsw` | 18 |
| Embedded C & Microcontroller | `embedded_c` | 15 |
| Functional Safety & Tools | `safety_tools` | 15 |
| Code C Exercises | `code_c` | 12 |

Mỗi câu có: bản EN + VN, đáp án mẫu, keywords, và câu follow-up — trải đều 3 trình độ
(`junior` / `mid` / `senior`).

## Cài đặt

Yêu cầu **Python 3.9+**.

```powershell
# (tuỳ chọn) tạo virtualenv
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# Cài thư viện cho chế độ chấm điểm tự động
pip install -r requirements.txt
```

> Không cài gì vẫn chạy được **self-study mode**: bot hiện câu hỏi + đáp án mẫu để bạn tự đối chiếu.

## Bật chấm điểm tự động (Claude API)

Đặt API key vào biến môi trường:

```powershell
$env:ANTHROPIC_API_KEY = "sk-ant-..."     # PowerShell (phiên hiện tại)
```
```bash
export ANTHROPIC_API_KEY="sk-ant-..."      # bash
```

Khi có key, bot gửi câu trả lời của bạn tới Claude và nhận về: **điểm 0–10**, nhận xét
tiếng Việt, các điểm còn thiếu, và một câu **follow-up**.

## Chạy bot

```powershell
# Luyện theo chủ đề + trình độ (mặc định 5 câu)
python bot/interview_bot.py practice --topic autosar --level mid

# Luyện 1 chủ đề, mọi trình độ
python bot/interview_bot.py practice --topic embedded_c --count 8

# Phỏng vấn mô phỏng, trộn chủ đề
python bot/interview_bot.py mock --count 10

# Ôn lại các câu từng trả lời dưới 6 điểm
python bot/interview_bot.py review

# Sinh câu hỏi MỚI bằng Claude (cần API key)
python bot/interview_bot.py generate --topic bsw --level senior --count 3

# Xem thống kê tiến độ
python bot/interview_bot.py stats

# Đổi model (mặc định claude-sonnet-4-6)
python bot/interview_bot.py --model claude-opus-4-8 mock
```

### Mẹo dùng trong buổi luyện
- Gõ câu trả lời, kết thúc bằng **một dòng chỉ có dấu `.`**.
- Gõ `skip` (hoặc để trống) để bỏ qua và xem đáp án mẫu.
- Giữa các câu, Enter để tiếp, `q` để dừng và xem điểm trung bình.

## Mở rộng ngân hàng câu hỏi

Thêm câu vào file JSON tương ứng trong `questions/` theo schema:

```json
{
  "id": "autosar-018",
  "topic": "autosar",
  "level": "mid",
  "question_en": "...",
  "question_vi": "...",
  "model_answer": "...",
  "keywords": ["..."],
  "followups": ["..."]
}
```

Hoặc tạo file chủ đề mới và đăng ký trong `bot/question_bank.py` (`TOPIC_FILES`, `TOPIC_LABELS`).
