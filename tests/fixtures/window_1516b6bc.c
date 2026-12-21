#include "candidate.h"
_Static_assert(sizeof(TextWindow) == 0x74, "window size");
_Static_assert(sizeof(WindowSprite) == 20, "sprite size");
static TextWindow w;
static TextRequest r;
static Gfx list[64];
Gfx *D_800BE9C8[] = {list};
u8 D_800E0BDC, D_800D2DA8, D_800D2DA9, D_800D2DAA, D_800BE9C0;
s32 D_800BEBA4;
TextMetrics D_8009055C, D_8009056C, D_8009057C, D_8009058C, D_8009059C;
u16 D_80090562, D_80090564;
u32 D_800A4AC8[52], D_800A4B90 = 0x22340, D_800A4B94 = 0x8000;
f32 D_800A6D5C = 2355.199951171875f;
f32 D_800A6D60 = 4259.83984375f;
f32 D_800A6D64 = 3.1415927410125732f;
f32 D_800A6D68 = 1.149999976158142f;
f32 D_800A6D6C = 3.1415927410125732f;
f32 D_800A6D70 = 1.0399999618530273f;
f32 D_800A6D74 = 3.1415927410125732f;
f32 D_800A6D78 = 1.5707963705062866f;
f32 D_800A6D7C = 4.71238899230957f;
f32 D_800A6D80 = 1.5707963705062866f;
f32 D_800A6D84 = 0.30000001192092896f;
f32 D_800A6D88 = 0.30000001192092896f;
f32 D_800A6D8C = 1.5707963705062866f;
f32 D_800A6D90 = 1.5707963705062866f;
f32 D_800A6D94 = 3.1415927410125732f;
f32 D_800A6D98 = 1.5707963705062866f;
f32 D_800A6D9C = 4.71238899230957f;
f32 D_800A6DA0 = 2355.199951171875f;
f32 D_800A6DA4 = 4259.83984375f;
f32 D_800A6DA8 = 1.5707963705062866f;
f32 D_800A6DAC = 1.5707963705062866f;
f32 D_800A6DB0 = 1.5707963705062866f;
f32 D_800A6DB4 = 2355.199951171875f;
f32 D_800A6DB8 = 4259.83984375f;
extern const u8 cases[];
__asm__(".pushsection .rodata\n.balign 4\ncases: .incbin "
        "\"cases.bin\"\n.popsection");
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

static u32 bits(f32 x) {
  union {
    f32 f;
    u32 u;
  } v = {x};
  return v.u;
}
static f32 trig(f32 x) {
  f32 y;
  if (next() != bits(x))
    __builtin_trap();
  take(&y, 4);
  return y;
}
f32 cosf(f32 x) { return trig(x); }
f32 sinf(f32 x) { return trig(x); }
static void color(void) {
  push(D_800D2DA8 << 16 | D_800D2DA9 << 8 | D_800D2DAA);
}
static void packet(WindowSprite *p) {
  push((u16)p->extentX);
  push((u16)p->extentY);
  push(p->alpha);
  push(p->flipFlags);
  color();
}
static u32 asset(void *p) {
  if (p == &D_8009055C)
    return 0x8009055C;
  if (p == &D_8009056C)
    return 0x8009056C;
  if (p == &D_8009057C)
    return 0x8009057C;
  if (p == &D_8009058C)
    return 0x8009058C;
  if (p == &D_8009059C)
    return 0x8009059C;
  __builtin_trap();
}
s32 func_15094F70(s32 dl, void *icon, s32 frame, u8 *buffer, s32 a, s32 b,
                  s32 c, s32 d, s32 e) {
  WindowSprite *p = (WindowSprite *)buffer;
  push(1);
  push((Gfx *)dl - list);
  push(asset(icon));
  push(frame);
  packet(p);
  push(a);
  push(b);
  push(c);
  push(d);
  push(e);
  p->descriptor = icon;
  return dl + 8;
}
Gfx *func_15095A48(Gfx *dl, WindowSprite *p, f32 x, f32 y) {
  push(2);
  push(dl - list);
  packet(p);
  push(asset(p->descriptor));
  push(bits(x));
  push(bits(y));
  return dl + 2;
}
Gfx *func_1516C934(Gfx *dl, TextDrawWindow *window, u8 red, u8 green, u8 blue,
                   u8 alpha) {
  if ((void *)window != (void *)&w)
    __builtin_trap();
  push(3);
  push(dl - list);
  push(red);
  push(green);
  push(blue);
  push(alpha);
  color();
  return dl + 3;
}
__asm__(".global _start\n_start: andl $-16,%esp\ncall run\nud2");
void run(void) {
  u32 n = next();
  D_80090562 = D_8009055C.width = next();
  D_80090564 = D_8009055C.height = next();
  D_8009057C.width = next();
  D_8009057C.height = next();
  D_800A4AC8[50] = next();
  D_800A4AC8[51] = next();
  while (n--) {
    pos = 0;
    for (u32 j = 0; j < sizeof(list); j++)
      ((u8 *)list)[j] = 0;
    r.source.flags = next();
    r.rgb[0] = 13;
    r.rgb[1] = 181;
    r.rgb[2] = 230;
    w.request = &r;
    w.initialized = next();
    D_800E0BDC = next();
    w.state = next();
    take(&w.angle, 4);
    D_800BEBA4 = next();
    take(&w.scale, 4);
    take(&w.width, 16);
    take(&w.textAlpha, 4);
    take(&w.x, 4);
    take(&w.pointerX, 4);
    w.panelX = w.panelY = 0;
    D_800D2DA8 = 19;
    D_800D2DA9 = 21;
    D_800D2DAA = 24;
    Gfx *end = func_1516B6BC(list, &w, 0xabc);
    push(end - list);
    push(bits(w.panelX));
    push(bits(w.panelY));
    push(bits(w.pointerX));
    color();
    emit(logbuf, pos * 4);
    emit(list, sizeof(list));
  }
  __asm__ volatile("int $0x80" ::"a"(1), "b"(0) : "memory");
  __builtin_unreachable();
}