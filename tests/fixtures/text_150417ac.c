#include "candidate.h"
_Static_assert(sizeof(TextView6E770) == 384, "view");
_Static_assert(sizeof(TextIcon6E770) == 20, "packet");
static BlockInfo42DC0 glyphs[256];
BlockInfo42DC0 *D_80085994[] = {glyphs};
f32 D_800380A0 = 1.0f, D_800380A4 = 1.25f;
static TextView6E770 view;
TextView6E770 *D_800BE628 = &view;
s32 D_80082FA4, D_800BE9E4 = 2, D_800BEBA4;
u8 D_800BE9C0, D_800D2DAB;
static Gfx list[1024];
Gfx *D_800BE9C8[] = {list};
u16 D_800CBD4E;
u8 D_800CBD50, D_800CBD57, D_800CBD58[4], D_800CBD5C, D_800CBD5D, D_800CBD5E;
u8 *D_80085990[] = {(u8 *)0x80400000};
u32 D_800A4AC8[52] = {[50] = 0x12340, [51] = 0x8000}, D_800D2CA0;
u8 D_80085930, D_80085931, D_80085932, D_80085933[93];
f32 D_80098AFC, D_80098B00, D_80098B04, D_80098B08, D_80098B0C;
extern const u8 cases[];
__asm__(".section .rodata\n.balign 4\ncases: .incbin \"cases.bin\"\n.text");
static const u8 *cursor = cases;
static void take(void *p, u32 n) {
  for (u32 j = 0; j < n; j++)
    ((u8 *)p)[j] = *cursor++;
}
static u32 next(void) {
  u32 v;
  take(&v, 4);
  return v;
}
static void emit(void *p, u32 n) {
  while (n) {
    s32 rc = 4;
    __asm__ volatile("int $0x80"
                     : "+a"(rc)
                     : "b"(1), "c"(p), "d"(n)
                     : "memory");
    if (rc <= 0)
      __builtin_trap();
    n -= rc;
    p = (u8 *)p + rc;
  }
}
static u32 logbuf[1024], pos;
static void push(u32 v) {
  if (pos >= 1024)
    __builtin_trap();
  logbuf[pos++] = v;
}
static u32 bits(f32 f) {
  union {
    f32 f;
    u32 v;
  } a = {f};
  return a.v;
}
f32 cosf(f32 angle) {
  if (next() != bits(angle))
    __builtin_trap();
  f32 value;
  take(&value, 4);
  return value;
}
static void packet(TextIcon6E770 *p) {
  push((u16)p->extentX);
  push((u16)p->extentY);
  push(p->alpha);
}
s32 func_15094F70(s32 dl, void *icon, s32 frame, u8 *ptr, s32 a, s32 b, s32 c,
                  s32 d, s32 e) {
  TextIcon6E770 *p = (TextIcon6E770 *)ptr;
  push(1);
  push((u32)dl - (u32)list);
  push((u32)icon);
  push(frame);
  packet(p);
  push(p->flipFlags);
  push(a);
  push(b);
  push(c);
  push(d);
  push(e);
  return dl + 8;
}
Gfx *func_15095A48(Gfx *dl, TextIcon6E770 *p, f32 x, f32 y) {
  push(2);
  push((u32)dl - (u32)list);
  packet(p);
  push(bits(x));
  push(bits(y));
  return dl + 2;
}
void run(void) {
  u32 count = next();
  take(&D_80085930, 1);
  take(&D_80085931, 1);
  take(&D_80085932, 1);
  take(D_80085933, 93);
  take(&D_80098AFC, 4);
  take(&D_80098B00, 4);
  take(&D_80098B04, 4);
  take(&D_80098B08, 4);
  take(&D_80098B0C, 4);
  for (int i = 0; i < 256; i++)
    glyphs[i] = (BlockInfo42DC0){5 + i % 13, 8 + i % 6, i % 4, i % 5};
  view.left = view.top = -8;
  view.right = 320;
  view.bottom = 240;
  while (count--) {
    f32 x, y, sx, sy;
    take(&x, 4);
    take(&y, 4);
    take(&view.scaleX, 4);
    take(&view.scaleY, 4);
    take(&sx, 4);
    take(&sy, 4);
    D_800BEBA4 = next();
    D_800CBD4E = next();
    D_800D2CA0 = next();
    u8 alpha = next();
    s32 length = next();
    u8 text[32];
    take(text, 32);
    D_800CBD50 = 0;
    D_800CBD57 = 1;
    for (int i = 0; i < 4; i++)
      D_800CBD58[i] = 2 + i;
    D_800CBD5C = 6;
    D_800CBD5D = 7;
    D_800CBD5E = 8;
    D_800D2DAB = 0;
    for (int i = 0; i < 1024; i++)
      list[i].words.w0 = list[i].words.w1 = 0;
    pos = 0;
    Gfx *out = func_150417AC(list, x, y, length < 0 ? NULL : text, 33, 66, 99,
                             alpha, sx, sy, length < 0 ? 4 : length);
    push((u32)out - (u32)list);
    push(D_800CBD50);
    push(D_800CBD57);
    for (int i = 0; i < 4; i++)
      push(D_800CBD58[i]);
    push(D_800CBD5C);
    push(D_800CBD5D);
    push(D_800CBD5E);
    push(D_800D2DAB);
    emit(logbuf, 4 * pos);
    emit(list, sizeof(list));
  }
}
__asm__(".global _start\n_start: andl $-16,%esp\ncall run\nmov $1,%eax\nxor "
        "%ebx,%ebx\nint $0x80");
