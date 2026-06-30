# 03 — Embedded C & Microcontroller

> Kiến thức C nhúng và vi điều khiển hay bị hỏi sâu trong phỏng vấn automotive.

---

## 1. Qualifiers: const / volatile

- **`volatile`**: giá trị có thể đổi ngoài luồng chương trình → compiler **không cache vào register**, đọc lại từ memory mỗi lần, không tối ưu xoá bỏ access.
  - Bắt buộc cho: **hardware register** (memory-mapped), biến chia sẻ với **ISR**, biến đổi bởi thread/core khác.
  - **Không** đảm bảo atomicity hay ordering — chỉ chống compiler tối ưu.
- **`const`**: code không sửa qua tên này (read-only; có thể nằm ở flash).
- **`const volatile`**: code không ghi nhưng tự đổi → status register chỉ-đọc của ngoại vi.

---

## 2. Bit manipulation

```c
reg |=  (1u << n);   // set bit n
reg &= ~(1u << n);   // clear bit n
reg ^=  (1u << n);   // toggle bit n
if (reg & (1u << n)) // test bit n

// Field nhiều bit:
reg = (reg & ~(MASK << pos)) | ((val & MASK) << pos);
```
- Dùng `1u` (unsigned) tránh UB của signed shift.
- Register phải `volatile`.

---

## 3. Pointers

- **`const int *p`** — pointer to const: không sửa `*p`, đổi `p` được.
- **`int * const p`** — const pointer: `p` cố định, sửa `*p` được.
- **`const int * const p`** — cả hai cố định.
- Đọc **phải sang trái**: `const` gắn vào thứ bên trái nó.

### Function pointer
```c
int (*fp)(int, int) = &add;   // pointer to function(int,int)->int
int r = fp(2, 3);
```
- Dùng cho: **callback**, **interrupt vector table**, **state machine / dispatch table** (mảng function pointer).
- `int *fp(int,int)` (thiếu ngoặc trong) là **hàm trả về `int*`** — khác hoàn toàn.

---

## 4. Memory: stack / heap / sections

| Section | Nội dung | Vị trí runtime |
|---|---|---|
| `.text` | code + hằng read-only | Flash (XIP) |
| `.data` | biến global/static **đã khởi tạo** | giá trị ở Flash, **copy sang RAM** lúc startup |
| `.bss` | biến global/static **chưa/khởi tạo 0** | RAM, **zero** lúc startup (không tốn flash) |
| stack | call frame (local, return addr) | RAM, LIFO, tự động |
| heap | malloc/free | RAM, động |

- **Heap bị tránh trong safety-critical**: fragmentation, non-deterministic, leak/double-free, khó chứng minh worst-case → dùng **static / pool allocation** (yêu cầu của MISRA/ISO 26262).

### Startup sequence (trước `main`)
1. Reset vector → startup code.
2. Set **stack pointer**.
3. (Có thể) config clock/watchdog.
4. **Copy `.data`** từ flash → RAM.
5. **Zero `.bss`**.
6. Chạy C++ static constructors / init arrays.
7. Set vector table → gọi `main()`.
- **Linker script** định nghĩa địa chỉ section (flash vs RAM).

---

## 5. Interrupt & ISR

- Interrupt: sự kiện HW bất đồng bộ, preempt luồng thường, chạy ISR qua vector table.
- **Trong ISR nên**: ngắn, tất định, **clear interrupt flag**, làm tối thiểu (đọc/buffer data, set flag), **defer** việc nặng cho task.
- **Tránh**: block/delay, dynamic alloc, vòng lặp dài, hàm non-reentrant, FP (nếu không lưu), `printf`.
- Chia sẻ dữ liệu với main: dùng `volatile` + bảo vệ access nhiều byte (atomic/critical section).

### Reentrant
- Hàm có thể bị ngắt và gọi lại trước khi lần đầu xong mà không hỏng.
- Cách đạt: **không dùng static/global mutable**, dùng local/param, không trả pointer tới static buffer, không gọi hàm non-reentrant, bảo vệ shared resource bằng critical section.
- Pure function (chỉ thao tác trên tham số) ⇒ tự nhiên reentrant.

---

## 6. Undefined Behavior (UB)

Compiler không bị ràng buộc → có thể tối ưu bất ngờ. Ví dụ embedded:
- **Signed integer overflow**.
- Shift ≥ độ rộng kiểu, hoặc shift âm.
- Dereference NULL/dangling pointer.
- Đọc biến chưa khởi tạo.
- Truy cập ngoài mảng.
- Vi phạm **strict aliasing** (type punning qua pointer không tương thích).
- **Data race**.
- Dùng giá trị sau khi hết lifetime.

→ MISRA C tồn tại phần lớn để **tránh UB**.

---

## 7. Structure padding / alignment

- Compiler chèn **padding** để mỗi member **naturally aligned** → `sizeof(struct)` > tổng member; layout khác nhau giữa compiler/arch.
- Quan trọng cho: footprint, map struct lên register/communication frame, serialization.
- Kiểm soát: sắp member **lớn → nhỏ**, `#pragma pack` / `__attribute__((packed))` (đổi lại có thể bị **unaligned access** penalty/fault).

---

## 8. static & linkage

- **File scope**: `static` cho **internal linkage** — chỉ thấy trong translation unit đó → encapsulation, tránh trùng tên.
- **Function scope**: `static` local **bền** qua các lần gọi (ở `.data/.bss`), giữ giá trị, nhưng scope vẫn local.

---

## 9. Endianness

- **Big-endian**: byte trọng số cao trước. **Little-endian**: byte thấp trước.
- Hai ECU khác endianness trao đổi multi-byte mà copy thô → sai.
- Giải pháp: định nghĩa **network byte order** + convert; pack/unpack từng byte; để **AUTOSAR Com** xử lý endianness per signal.
- **Bit-field trong struct** phụ thuộc endianness/compiler → **không** dùng cho wire format.

---

## 10. Memory barrier

- `volatile` chỉ chặn **compiler** reorder/xoá access của biến đó; **không** order so với memory khác, không chặn **CPU** reorder/buffer write.
- Hệ weak memory ordering, DMA, multicore → cần **hardware barrier** (DMB/DSB/ISB trên ARM) hoặc compiler barrier để đảm bảo ordering & visibility (vd: ghi xong buffer mới set cờ "ready" cho core khác đọc).

---

## Câu hỏi tự kiểm tra nhanh
1. Khi nào bắt buộc `volatile`? Nó có làm access atomic không?
2. `const int *p` vs `int * const p`?
3. `.data` và `.bss` khác nhau, nằm đâu lúc runtime?
4. Trong ISR nên/không nên làm gì?
5. Kể 4 ví dụ UB trong embedded.
6. Vì sao heap bị tránh trong code safety-critical?
7. `volatile` có đủ để đồng bộ giữa 2 core không?
