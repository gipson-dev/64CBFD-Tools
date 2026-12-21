#include "candidate.h"
_Static_assert(sizeof(MenuOrbitCamera) == 0x9a0, "camera stride");
_Static_assert(sizeof(MenuOrbitNode) == 16, "node stride");
_Static_assert(sizeof(MenuOrbitState) == 72, "state size");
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

static MenuOrbitCamera cams[3];
static MenuOrbitState menu;
static MenuOrbitNode nodes[64];
static u32 actor[152], objects[16][64], missing;
s8 *D_8008FDD4 = (s8 *)&menu;
s32 *D_800DBFF0 = (s32 *)cams, D_800BE9E4;
MenuOrbitNode *D_800D2350 = nodes;
MenuOrbitSounds D_800AB908[6], D_800AB920[8];
u8 D_8008FF40[6], D_8008FF88[8], D_8008FFB0[2][6], D_800E0A97, D_800AB570[8];
f32 D_8008FF48[6], D_8008FF90[8], D_8008FF60[6], D_8008FDD0;
s8 D_8008FF78[6], D_8008FF80[6];
f32 D_800ABA64, D_800ABA68, D_800ABA6C, D_800ABA70, D_800ABA74, D_800ABA78,
    D_800ABA7C, D_800ABA80, D_800ABA84, D_800ABA88;
s32 func_15086D48(s32 k) {
  push(0x15086d48);
  push(k);
  return k;
}
s32 func_15086CBC(s32 k, f32 *x, f32 *y, f32 *z) {
  push(0x15086cbc);
  push(k);
  *x = k * k + 3;
  *y = 2 * k - 4;
  *z = 100 - k;
  return 0;
}
void func_1000D96C(s32 a, s32 b, s32 c) {
  push(0x1000d96c);
  push(a);
  push(b);
  push(c);
}
u8 *func_151149AC(u8 k) {
  push(0x151149ac);
  push(k);
  return k % 4 == missing ? 0 : (u8 *)objects[k % 16];
}
f32 sinf(f32 x) {
  union {
    f32 f;
    u32 i;
  } v = {x};
  push(v.i);
  v.i = next();
  return v.f;
}
__asm__(".global _start\n_start: andl $-16,%esp\ncall run\nud2");
void run(void) {
  u32 n = next();
  /*TABLES*/
  while (n--) {
    take(&menu, sizeof(menu));
    u32 player = next();
    D_800BE9E4 = next();
    take(&D_8008FDD0, 4);
    u32 depth = next();
    missing = next();
    D_800E0A97 = 6;
    for (u32 i = 0; i < sizeof(nodes); i++)
      ((u8 *)nodes)[i] = 255;
    for (u32 i = 1; i <= 24; i++) {
      nodes[i].links[0] = i > 16 ? 16 : 0;
      if (depth)
        nodes[i].links[4] = 32;
    }
    for (u32 i = 1; i < depth; i++)
      nodes[31 + i].links[1] = 32 + i;
    for (u32 i = 0; i < sizeof(cams); i++)
      ((u8 *)cams)[i] = 0;
    for (u32 i = 0; i < sizeof(actor); i++)
      ((u8 *)actor)[i] = 0;
    for (u32 i = 0; i < sizeof(objects); i++)
      ((u8 *)objects)[i] = 0;
    cams[player].actor = (u8 *)actor;
    func_151E6C1C(player);
    emit(logbuf, pos * 4);
    pos = 0;
    emit(&menu, 72);
    emit(&D_800E0A97, 1);
    emit(cams + player, 0x3d0);
    emit(actor, sizeof(actor));
    emit(objects, sizeof(objects));
  }
  __asm__ volatile("int $0x80" ::"a"(1), "b"(0) : "memory");
  __builtin_unreachable();
}