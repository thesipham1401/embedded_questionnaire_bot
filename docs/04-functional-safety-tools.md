# 04 — Functional Safety & Tools

> ISO 26262, ASIL, MISRA, an toàn chức năng và bộ công cụ phát triển AUTOSAR.

---

## 1. ISO 26262

- Chuẩn **functional safety** cho hệ thống điện/điện tử (E/E) trên xe, dẫn xuất từ **IEC 61508**.
- Bao trùm **safety lifecycle**: concept → development → production → operation → decommissioning.
- Gồm: quản lý functional safety, **HARA** (Hazard Analysis & Risk Assessment), xác định **ASIL**, safety requirements, phát triển HW/SW, verification, confirmation measures.
- Giảm rủi ro từ **systematic faults** (lỗi thiết kế, lặp lại được) và **random hardware failures** (lỗi ngẫu nhiên HW).

---

## 2. ASIL (Automotive Safety Integrity Level)

Xác định trong HARA bằng 3 tham số của một hazardous event:
- **Severity** S0–S3 (mức nghiêm trọng tổn thương).
- **Exposure** E0–E4 (xác suất tình huống vận hành).
- **Controllability** C0–C3 (khả năng tài xế kiểm soát).

Kết hợp → **QM** (không yêu cầu safety) hoặc **ASIL A < B < C < D** (D nghiêm ngặt nhất).

### ASIL Decomposition
- Chia 1 requirement ASIL cao thành các phần tử **dư thừa & độc lập** ASIL thấp hơn mà tổ hợp vẫn đạt integrity gốc.
- Ví dụ: ASIL D → **B(D) + B(D)**, hoặc **C(D) + A(D)**; ASIL A → A + QM.
- Ký hiệu giữ ASIL gốc trong ngoặc.
- **Bắt buộc** chứng minh **independence / freedom from interference** (không common-cause failure), nếu không decomposition vô hiệu.

---

## 3. Freedom From Interference (FFI)

Phần tử ASIL thấp/QM không được ảnh hưởng xấu phần tử ASIL cao. 3 loại interference + cơ chế:
| Loại | Cơ chế bảo vệ |
|---|---|
| **Spatial** (memory) | MPU + memory partitioning của OS-application |
| **Temporal** (timing) | Timing protection, watchdog (execution-time, arrival-rate, schedule monitoring) |
| **Communication** (data) | **E2E** protection, CRC, alive/sequence counter |

→ Cho phép **mixed-criticality** software trên cùng 1 ECU.

---

## 4. E2E (End-to-End) Protection

- Bảo vệ dữ liệu safety trao đổi giữa SWC/ECU khỏi lỗi truyền thông: **corruption, loss, repetition, insertion, incorrect addressing, delay, masquerading**.
- E2E library thêm **CRC + alive/sequence counter + data ID**; receiver kiểm tra và báo status (valid/error/repeated/lost).
- Độc lập với bus bên dưới; tích hợp qua **E2E Protection Wrapper / transformer**.

---

## 5. MISRA C

- Bộ guideline cho C nhằm **safety, security, portability** trong embedded.
- Hạn chế construct dễ lỗi / UB / implementation-defined (cast nguy hiểm, recursion, dynamic memory, implicit conversion…).
- Phân loại: **Mandatory / Required / Advisory**; và **Decidable / Undecidable**.
- **Deviation** phải được tài liệu hoá và biện minh.
- Thường bắt buộc cho ISO 26262; kiểm bằng **static analysis** (Polyspace, QAC, Coverity).

---

## 6. Safety Mechanisms

Giải pháp kỹ thuật phát hiện/kiểm soát lỗi để đạt/giữ **safe state**. Ví dụ:
- CPU self-test / **lockstep cores**.
- RAM/ROM test (march test, CRC).
- **Watchdog** (windowed / question-answer).
- Program flow / **logical supervision**.
- ADC plausibility check.
- **E2E** cho communication.
- Redundancy & voting, **MPU**.
- **E-Gas** (monitoring 3 mức).

### Safe state & FTTI
- **Safe state**: chế độ không gây rủi ro bất hợp lý (actuator de-energized, limp-home, controlled shutdown).
- Khi phát hiện lỗi không dung thứ được → phản ứng trong **FTTI** (Fault Tolerant Time Interval) để vào safe state (vd: disable output qua **shutoff path** độc lập).

### Fault → Error → Failure
- **Fault**: nguyên nhân gốc (stuck bit, bug).
- **Error**: sai lệch nội bộ giữa giá trị tính & đúng (fault trở nên active).
- **Failure**: hành vi sai lệch nhìn thấy ở biên phần tử.
- Safety mechanism cố **phát hiện error trước khi thành failure** vi phạm safety goal.

---

## 7. E-Gas / 3-Level Monitoring

| Level | Vai trò |
|---|---|
| **Level 1** | Functional software — điều khiển thực tế |
| **Level 2** | Function monitoring — giám sát độc lập chức năng (vd torque/plausibility) so với giới hạn cho phép |
| **Level 3** | Controller/hardware monitoring — **question-answer** giữa CPU chính và watchdog độc lập, kiểm tra integrity & ALU của CPU, ép safe state (shutoff) nếu dialogue fail |

Các level **độc lập** để bắt cả lỗi chức năng và lỗi phần cứng.

---

## 8. V-model & Verification

- Nhánh trái (top-down): requirements → architecture → unit design → implementation.
- Nhánh phải (bottom-up): unit test → integration test → system/validation test.
- ISO 26262 Part 6: mỗi mức spec có mức test tương ứng + **traceability** (req → design → code → test).

### Structural coverage
| Loại | Ý nghĩa | ASIL khuyến nghị |
|---|---|---|
| **Statement** | mỗi dòng được chạy | A–D |
| **Branch/Decision** | mỗi nhánh true/false | từ B trở lên |
| **MC/DC** | mỗi điều kiện boolean độc lập ảnh hưởng kết quả | **D** |
- Gap phải được biện minh.

---

## 9. Analysis: FMEA & FTA

| | **FMEA** | **FTA** |
|---|---|---|
| Hướng | Inductive, **bottom-up** | Deductive, **top-down** |
| Bắt đầu từ | failure mode của component | top event không mong muốn |
| Logic | causes → effects, **RPN** | effect → causes, **AND/OR gates** |
| Mạnh ở | liệt kê effect | tìm **single point of failure**, common cause, xác suất |

---

## 10. Hardware metrics

- **SPFM** (Single-Point Fault Metric): tỷ lệ failure rate được phủ chống single-point/residual fault.
- **LFM** (Latent-Fault Metric): phủ latent multi-point fault (không phát hiện & không nhận biết).
- **PMHF** (Probabilistic Metric for random Hardware Failures): xác suất trung bình/giờ vi phạm safety goal do HW failure (kiểu FIT).
- Ngưỡng theo ASIL — ví dụ ASIL D: SPFM ≥ 99%, LFM ≥ 90%, PMHF < 10 FIT.

---

## 11. Toolchain phổ biến

| Mục đích | Tool |
|---|---|
| Debugger | **Lauterbach TRACE32** (JTAG/trace, multicore, OS-aware), iSYSTEM winIDEA |
| Bus analysis/sim | **Vector CANoe / CANalyzer** (restbus simulation) |
| Measurement & calibration | **Vector CANape**, **ETAS INCA** (XCP/CCP + A2L) |
| Config / generation | **Vector DaVinci** Developer/Configurator, **EB tresos** Studio, ETAS ISOLAR |
| Static analysis (MISRA) | Polyspace, Coverity, QAC |
| Unit test | Tessy, VectorCAST |
| Requirements/test mgmt | DOORS |

---

## Câu hỏi tự kiểm tra nhanh
1. ASIL xác định từ 3 tham số nào?
2. ASIL D có thể decompose thành những tổ hợp nào? Điều kiện?
3. 3 loại interference & cơ chế FFI?
4. E2E phát hiện những lỗi communication nào?
5. Phân biệt fault / error / failure.
6. 3 level của E-Gas làm gì?
7. ASIL nào yêu cầu MC/DC?
8. SPFM, LFM, PMHF đo cái gì?
