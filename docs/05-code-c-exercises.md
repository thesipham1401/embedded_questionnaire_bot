# 05 — Code C Exercises

> Bài tập code C hay gặp trong vòng technical/coding của phỏng vấn embedded. Mỗi bài: đề → lời giải → điểm cần lưu ý.

---

## 1. Macro kiểm tra một bit

```c
#define IS_BIT_SET(val, pos)  (((val) & (1u << (pos))) != 0u)
```
- `1u` unsigned tránh signed-shift UB.
- **Ngoặc mọi tham số** để tránh lỗi precedence.
- So với `0u` → trả boolean sạch.

---

## 2. Đảo ngược các bit của `uint8_t`

```c
uint8_t reverse_bits(uint8_t v) {
    uint8_t r = 0u;
    for (uint8_t i = 0u; i < 8u; ++i) {
        r = (uint8_t)((r << 1) | (v & 1u));
        v >>= 1;
    }
    return r;
}
```
- Cast về `uint8_t` để dập warning integer-promotion (MISRA).

---

## 3. Swap không dùng biến tạm

```c
void swap(int *a, int *b) {
    if (a != b) {          // chống aliasing
        *a ^= *b; *b ^= *a; *a ^= *b;
    }
}
```
- XOR swap **hỏng (về 0)** nếu `a == b` → phải guard.
- Thực tế biến tạm rõ ràng hơn, nhanh như nhau — interviewer thường muốn bạn nói ra điều này.

---

## 4. Đếm số bit set (`uint32_t`)

```c
uint8_t count_set_bits(uint32_t v) {
    uint8_t count = 0u;
    while (v != 0u) {
        v &= (v - 1u);   // xoá bit thấp nhất đang set
        ++count;
    }
    return count;
}
```
- `v &= (v-1)`: thuật toán **Kernighan**, lặp đúng bằng số bit set.

---

## 5. Ring buffer SPSC (single-producer single-consumer)

```c
#define N 16u   // power of two
typedef struct { volatile uint8_t head, tail; uint8_t buf[N]; } Ring;

bool ring_push(Ring *r, uint8_t x) {
    uint8_t next = (uint8_t)((r->head + 1u) & (N - 1u));
    if (next == r->tail) return false;  // full
    r->buf[r->head] = x;
    r->head = next;                     // publish SAU khi ghi data
    return true;
}
bool ring_pop(Ring *r, uint8_t *x) {
    if (r->tail == r->head) return false; // empty
    *x = r->buf[r->tail];
    r->tail = (uint8_t)((r->tail + 1u) & (N - 1u));
    return true;
}
```
- 1 producer (vd ISR) sửa `head`, 1 consumer sửa `tail` → **lock-free** nếu cập nhật index **sau** data và index atomic (volatile, 1 byte).
- Kích thước **power-of-two** → mask thay vì modulo.

---

## 6. Macro số phần tử mảng

```c
#define ARRAY_SIZE(a)  (sizeof(a) / sizeof((a)[0]))
```
- Chỉ đúng với **mảng thật** trong scope. Truyền **pointer** (mảng đã decay khi qua tham số hàm) → sai **âm thầm** (thường ra 1–2).
- C11: thêm static assert / `__builtin_types_compatible_p` để chặn pointer.

---

## 7. Bug: trả pointer tới buffer cục bộ

```c
char *make_msg(void) {
    char buf[32];      // BUG: local, hết lifetime khi return
    sprintf(buf, "hi");
    return buf;        // dangling pointer -> UB
}
```
**Fix** (ưu tiên trong embedded): caller cấp buffer.
```c
void make_msg(char *out, size_t n) { snprintf(out, n, "hi"); }
```
- Hoặc static buffer (**không reentrant**), hoặc cấp phát động (caller free) — nêu rõ ràng buộc.

---

## 8. Copy chuỗi an toàn (tránh tràn như `strcpy`)

```c
size_t safe_copy(char *dst, size_t dst_size, const char *src) {
    size_t i = 0u;
    if ((dst == NULL) || (src == NULL) || (dst_size == 0u)) return 0u;
    while ((i < (dst_size - 1u)) && (src[i] != '\0')) {
        dst[i] = src[i]; ++i;
    }
    dst[i] = '\0';   // LUÔN null-terminate
    return i;
}
```
- Validate pointer + size, không ghi quá `dst_size-1`, **luôn** terminate (`strncpy` có thể **không** terminate).

---

## 9. Khai báo function pointer

```c
int (*fp)(int, int);     // pointer to function(int,int)->int
```
```c
int add(int a, int b) { return a + b; }
int (*fp)(int, int) = add;
int r = fp(2, 3);        // 5
```
- Dùng cho callback, vector table, **state machine** (mảng function pointer index theo state/command).
- `int *fp(int,int)` (thiếu ngoặc trong) = **hàm trả `int*`** — khác hẳn.

---

## 10. Bẫy `signed char`

```c
char c = 200;            // signed char: 200 không vừa [-128,127]
if (c > 100) printf("big");
```
- `c` wrap thành **-56** (implementation-defined) → điều kiện **false**, không in gì.
- Bài học: signedness của `char` là implementation-defined → dùng `uint8_t` cho 0–255.

---

## 11. Static assert không cần C11

```c
#define STATIC_ASSERT(cond, name) \
    typedef char static_assert_##name[(cond) ? 1 : -1]

STATIC_ASSERT(sizeof(uint32_t) == 4, u32_size);
```
- Nếu `cond` false → array size = -1 → **lỗi biên dịch** ngay tại dòng đó. Hay dùng trong BSW header để chốt giả định (sizeof, struct layout, config).

---

## 12. Debounce digital input (tick 10 ms)

```c
#define STABLE_COUNT 3u
bool debounce(bool raw, uint8_t *cnt, bool *state) {
    if (raw == *state) {
        *cnt = 0u;                 // đã ổn định
    } else if (++(*cnt) >= STABLE_COUNT) {
        *state = raw; *cnt = 0u;
        return true;               // phát hiện edge
    }
    return false;
}
```
- Output chỉ đổi sau khi input giữ mức mới **N mẫu liên tiếp** (30 ms) → loại bounce/noise. Tương tự counter-based debouncing trong **Dem**.

---

## Mẹo trả lời coding interview
1. **Hỏi rõ ràng buộc** trước khi code (kích thước, kiểu, reentrancy, ISR?).
2. Viết **đúng trước, tối ưu sau**; nêu độ phức tạp.
3. Chủ động nhắc **edge case**: NULL, overflow, aliasing, off-by-one, signedness.
4. Liên hệ **MISRA / safety** khi hợp lý — ghi điểm với phỏng vấn automotive.
