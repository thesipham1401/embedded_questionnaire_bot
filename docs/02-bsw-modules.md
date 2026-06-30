# 02 — BSW Modules (Basic Software)

> Các module BSW hay được hỏi trong phỏng vấn AUTOSAR, kèm vị trí trong stack.

---

## 1. Tổng quan Services Layer

| Nhóm | Module tiêu biểu |
|---|---|
| **System Services** | Os, EcuM, BswM, ComM, WdgM, Det (Development Error Tracer), Time service |
| **Memory Services** | NvM |
| **Communication Services** | Com, PduR, CanIf/CanSm/CanNm, IpduM, Dcm, Dem |
| **Crypto/Off-board** | Csm, Crypto stack |

---

## 2. Communication Stack (CAN)

Từ dưới lên:

```
CAN Driver (MCAL)         ← điều khiển CAN controller HW
   → CanIf (CAN Interface) ← trừu tượng HW, map HW object ↔ PDU
   → PduR (PDU Router)     ← định tuyến I-PDU
   → Com                   ← pack/unpack signal ↔ PDU
   → RTE → SWC
```

Nhánh phụ trên CanIf:
- **CanNm / CanSm**: network management & state manager.
- **CanTp**: transport protocol cho diagnostics (UDS).

### Signal vs PDU vs Frame
- **Signal**: mẩu thông tin nhỏ nhất của ứng dụng (vd: vehicle speed). Com xử lý.
- **PDU = SDU (payload) + PCI (protocol control info)**.
  - I-PDU (interaction) → N-PDU (network/transport) → L-PDU → **Frame** trên bus (vd CAN frame: ID + 8/64 byte).

### PduR (PDU Router)
- Định tuyến I-PDU giữa interface (CanIf/LinIf/FrIf/EthIf) và lớp trên (Com, Dcm qua CanTp, IpduM).
- **Static routing** theo cấu hình; có thể **gateway** PDU từ bus này sang bus khác (không qua Com).

### CanTp / ISO-TP (ISO 15765-2)
Segment hoá thông điệp lớn hơn 1 frame:
- **Single Frame (SF)**, **First Frame (FF)** (kèm tổng độ dài), **Consecutive Frame (CF)** (có sequence number), **Flow Control (FC)** (receiver báo Block Size **BS** và **STmin** — separation time).
- Bắt buộc cho UDS over CAN (request/response thường > 8 byte).

---

## 3. AUTOSAR OS

- Dựa trên **OSEK/VDX**: static config, priority-based, real-time.
- Objects: **Task** (basic/extended), **ISR** (Cat1/Cat2), **Resource** (priority ceiling), **Event**, **Alarm**, **Counter**, **Schedule Table**, **Spinlock** (multicore).
- **Conformance class**: BCC1, BCC2 (basic, không event); ECC1, ECC2 (extended, có WaitEvent).
- **Scalability class SC1–SC4**: thêm memory protection, timing protection, multicore.

### Task states
```
        activate            start
suspended ──────▶ ready ──────────▶ running
   ▲                ▲                  │
   │ terminate      │ preempt          │ WaitEvent (extended only)
   └────────────────┴──────────────────▼
                                     waiting
```
- **Basic task**: không block trên event; states suspended/ready/running; có thể **share stack**.
- **Extended task**: gọi `WaitEvent` → vào trạng thái **waiting**; cần **stack riêng**.

### Priority Inversion → Priority Ceiling Protocol
- Mỗi Resource có **ceiling priority** = priority cao nhất của task dùng nó.
- `GetResource` nâng priority task lên ceiling → chặn preempt → **bounded blocking**, tránh deadlock.
- `ReleaseResource` khôi phục priority.

### Multicore
- Mỗi core 1 OS instance riêng, chung cấu hình.
- **IOC** (Inter-OS-Application Communication): trao đổi dữ liệu cross-core (RTE sinh ra).
- **Spinlock**: mutual exclusion giữa các core (busy-wait), khác Resource (chỉ intra-core).

---

## 4. Memory Stack

```
NvM (NVRAM Manager)
   → MemIf (Memory Abstraction Interface)
   → Fee (Flash EEPROM Emulation)  /  Ea (EEPROM Abstraction)
   → Fls (Flash Driver)            /  Eep (EEPROM Driver)   [MCAL]
   → Physical memory
```

### NvM
- Quản lý **NVRAM blocks**, mỗi block có RAM mirror, ROM default, administrative block.
- **Block management type**: **Native** (1 bản), **Redundant** (2 bản, tin cậy hơn), **Dataset** (mảng instance).
- Xử lý read/write/restore, **CRC**, write priority.

### Fee (vì sao cần?)
- Flash nội: erase theo sector lớn, số lần erase hữu hạn, **không** ghi đè byte như EEPROM.
- Fee mô phỏng EEPROM trên Fls: ghi dữ liệu mới vào vị trí flash trống (không in-place), theo dõi bản hợp lệ mới nhất, **garbage collection / sector swap** để thu hồi và **wear leveling**.

---

## 5. Diagnostics (Dcm & Dem)

### Dcm (Diagnostic Communication Manager)
- Hiện thực **UDS** (ISO 14229) — giao thức request/response của tester.
- Quản lý **session** (default/extended/programming), **security access**, communication control.
- Dispatch request theo **SID** xuống application hoặc Dem.
- Nhận qua PduR/CanTp (ISO 15765) hoặc DoIP; tuân thủ timing **P2/P2***.

### Dem (Diagnostic Event Manager)
- Quản lý vòng đời **diagnostic event** và **DTC** (Diagnostic Trouble Code).
- Monitor báo status (passed/failed) → Dem **debounce** (counter- hoặc time-based) để qualify lỗi.
- Set **status byte** (testFailed, confirmedDTC… theo ISO 14229), lưu **freeze frame / snapshot**, quản lý **operation cycle**, **aging/healing**, **event memory** (primary/secondary).
- Dcm đọc thông tin DTC từ Dem cho tester.

---

## 6. ECU State & Mode Management

### EcuM (ECU State Manager)
- States: **STARTUP** (init MCU + driver cơ bản, start OS) → **RUN** → **SLEEP** → **SHUTDOWN/OFF**, xử lý **WAKEUP**.
- Init BSW đúng thứ tự, validate wakeup source.
- **Flexible EcuM**: giao phần lớn arbitration cho BswM.

### BswM (Basic Software Mode Manager)
- Bộ **arbitrator** trung tâm, hoạt động theo **rule** (logical expression → action list).
- Đánh giá mode request từ EcuM/ComM/Dcm/app → thực thi action (bật/tắt communication, control PDU group, trigger NvM write, request sleep).

### ComM (Communication Manager)
- Quản lý theo channel 3 mode:
  - **No Communication** (Tx/Rx off)
  - **Silent Communication** (Rx on, Tx off — listen only)
  - **Full Communication** (cả hai on)
- Gom request của user, phối hợp Nm + CanSm/LinSm để giữ channel awake khi còn user cần → cho phép bus sleep/wakeup đúng.

---

## 7. Watchdog Stack

```
Wdg (MCAL driver)  → điều khiển watchdog HW
   → WdgIf          → trừu tượng nhiều Wdg driver
   → WdgM (Watchdog Manager, Services Layer)
```

**WdgM** giám sát chương trình qua **Supervised Entity** với:
- **Alive Supervision**: tần suất checkpoint.
- **Deadline Supervision**: thời gian giữa 2 checkpoint.
- **Logical Supervision**: đúng thứ tự thực thi (control flow graph).

Nếu supervision fail → WdgM ngừng trigger watchdog HW (gây reset) hoặc reaction cấu hình.

---

## Câu hỏi tự kiểm tra nhanh
1. Thứ tự CAN stack từ driver lên RTE?
2. Signal, PDU, frame khác nhau ra sao?
3. Basic task vs extended task?
4. Priority Ceiling Protocol ngăn priority inversion thế nào?
5. Vì sao cần Fee thay vì ghi thẳng flash?
6. Dcm và Dem mỗi cái lo việc gì?
7. Ba kiểu supervision của WdgM?
