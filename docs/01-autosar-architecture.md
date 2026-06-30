# 01 — AUTOSAR Architecture

> Tài liệu ôn tập song ngữ. Thuật ngữ giữ tiếng Anh (chuẩn ngành), giải thích tiếng Việt.

---

## 1. AUTOSAR là gì? (What is AUTOSAR)

**AUTOSAR** = *AUTomotive Open System ARchitecture* — một chuẩn kiến trúc phần mềm phân lớp + phương pháp luận (methodology) cho ECU ô tô, do liên minh OEM và supplier xây dựng.

Mục tiêu:
- **Decoupling**: tách phần mềm ứng dụng khỏi phần cứng → tái sử dụng (reusability), khả chuyển (portability), thay thế được (exchangeability).
- **Standardization**: chuẩn hoá interface, cấu hình (ARXML) và BSW để module từ nhiều vendor tích hợp được với nhau.

Hai biến thể:
| | **Classic Platform (CP)** | **Adaptive Platform (AP)** |
|---|---|---|
| Đối tượng | ECU nhúng sâu, real-time, safety | High-performance compute (ADAS, infotainment) |
| OS | OSEK/AUTOSAR OS (static) | POSIX (PSE51) |
| Ngôn ngữ | C | C++14 |
| Giao tiếp | Signal-based (CAN/LIN/FlexRay) | Service-oriented (SOME/IP), Ethernet |
| Lập lịch | Static scheduling | Dynamic deployment |
| Đặc trưng | Tính tất định (determinism) | Linh hoạt, OTA |

---

## 2. Layered Architecture (Classic)

Từ trên xuống dưới:

```
┌─────────────────────────────────────────┐
│      Application Layer (SWCs)            │
├─────────────────────────────────────────┤
│   RTE (Runtime Environment)             │  ← hiện thực của VFB
├─────────────────────────────────────────┤
│   Services Layer                        │ ┐
│   ECU Abstraction Layer                 │ ├ BSW (Basic Software)
│   Microcontroller Abstraction (MCAL)    │ ┘
├─────────────────────────────────────────┤
│         Microcontroller (HW)            │
└─────────────────────────────────────────┘
     Complex Device Driver (CDD) ── xuyên suốt từ App xuống HW
```

- **Application Layer**: chứa các Software Component (SWC), độc lập phần cứng.
- **RTE**: middleware, trung gian mọi giao tiếp giữa SWC ↔ SWC và SWC ↔ BSW.
- **BSW** chia 3 lớp con + CDD:
  - **Services Layer**: dịch vụ độc lập ECU (Os, Com, NvM, Dcm, Dem, EcuM, BswM…).
  - **ECU Abstraction Layer**: trừu tượng hoá bố cục phần cứng của ECU (board-dependent).
  - **MCAL**: driver truy cập trực tiếp ngoại vi on-chip (chip-dependent).
  - **CDD (Complex Device Driver)**: được phép xuyên lớp, dùng cho yêu cầu timing cao hoặc HW chưa có driver chuẩn.

---

## 3. Virtual Function Bus (VFB)

- Khái niệm giao tiếp trừu tượng: ở design time nối các port của SWC **mà không cần biết SWC chạy trên ECU nào** (location transparency).
- Khi integrate, VFB được **hiện thực bởi RTE** (giao tiếp nội bộ ECU) và **communication stack** (giao tiếp liên ECU).

---

## 4. Software Component (SWC)

- Đơn vị chức năng nhỏ nhất, tái sử dụng được, chỉ giao tiếp qua **ports**.
- **Atomic SWC**: không thể chia nhỏ thêm, được map nguyên vẹn lên 1 ECU; chứa **runnables**.
- Các loại: Application, Sensor/Actuator, Service, ECU Abstraction, Complex Device Driver, Parameter, **Composition** (gom nhiều SWC).

### Runnable Entity
- Mẩu code nhỏ nhất mà RTE lập lịch chạy.
- Kích hoạt bởi **RTE events**: `TimingEvent` (chu kỳ), `DataReceivedEvent`, `OperationInvokedEvent` (server bị gọi), `ModeSwitchEvent`…
- Được **map lên OS task** lúc cấu hình.
- **Cat1**: không có wait point. **Cat2**: có thể block (wait point).

---

## 5. Ports & Interfaces

- **Port**: điểm kết nối của SWC.
  - **P-Port** (Provide): cung cấp dữ liệu/dịch vụ.
  - **R-Port** (Require): tiêu thụ dữ liệu/dịch vụ.
  - **PR-Port**: vừa provide vừa require.
- **Port Interface** định nghĩa cái gì chảy qua port:
  - **Sender-Receiver (S/R)**: hướng dữ liệu (data element). Bất đồng bộ. *last-is-best* (data) hoặc *queued* (event).
  - **Client-Server (C/S)**: hướng thao tác (operation). Sync (blocking) hoặc async. Trả `Std_ReturnType`.

### Phân loại interface (hay hỏi)
| Loại | Đi qua RTE? | Dùng giữa |
|---|---|---|
| **AUTOSAR Interface** | Có | SWC ↔ SWC (vendor-defined) |
| **Standardized AUTOSAR Interface** | Có | SWC ↔ BSW service (chuẩn hoá) |
| **Standardized Interface** | **Không** | BSW ↔ BSW (C API chuẩn) |

---

## 6. Data Types

- **Application Data Type (ADT)**: ý nghĩa vật lý (vd: speed = km/h, có range + unit).
- **Implementation Data Type (IDT)**: biểu diễn C cụ thể (vd: `uint16`).
- **Data Type Mapping** nối ADT ↔ IDT.
- **Compu-Method**: công thức scaling (linear) chuyển physical ↔ internal value.

---

## 7. Methodology & ARXML

Luồng từ thiết kế hệ thống đến file thực thi ECU:

```
System Design (SWC, interface, ECU, network)
   → System Configuration Description
   → ECU Extract (trích phần dành cho 1 ECU)
   → ECU Configuration (cấu hình BSW)
   → Generate RTE/BSW code
   → Compile & Link → ECU executable
```

- **ARXML** (AUTOSAR XML): định dạng trao đổi, chứa mọi mô tả (SWC, system, ECU config) → cho phép các tool của OEM & supplier tương tác.

---

## 8. Mode Management

- **Mode**: trạng thái vận hành rời rạc (run/sleep, communication state…).
- **Mode Group**, **ModeSwitchEvent**, **Mode Port**: SWC request mode và được thông báo khi mode đổi.
- **Mode Manager** (thường là **BswM** hoặc service SWC) chuyển mode; RTE có thể disable runnable không hợp lệ trong mode hiện tại.

---

## 9. Data Consistency trong RTE

RTE bảo vệ dữ liệu chia sẻ giữa các runnable chạy song song:
- **Exclusive Area**: hiện thực bằng disable interrupt / OS Resource / cooperative scheduling.
- **Implicit communication**: đọc snapshot nhất quán ở đầu runnable, ghi lại ở cuối (coherent copy) → tránh lock.
- **Atomic access** cho dữ liệu nhỏ.

---

## Câu hỏi tự kiểm tra nhanh
1. Kể tên các lớp Classic AUTOSAR từ trên xuống.
2. VFB được hiện thực runtime bởi gì?
3. Phân biệt S/R và C/S.
4. Standardized Interface khác gì AUTOSAR Interface?
5. Runnable được kích hoạt bởi những event nào?
6. ARXML dùng để làm gì?
