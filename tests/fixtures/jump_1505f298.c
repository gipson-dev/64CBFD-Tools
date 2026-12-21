#include "candidate.h"
_Static_assert(sizeof(struct127) == 0x32c, "actor size");
_Static_assert(sizeof(struct126) == 0x1ac, "motion state size");
u8 D_800BE616, D_800BE9A0, D_800CC27C, D_800CBFA8[0x330];
s32 D_800CC288, D_800BE9F0;
f32 D_80099634 = 3.299999952316284f;
f32 D_80099638 = 1.2000000476837158f;
f32 D_8009963C = 1.2000000476837158f;
f32 D_80099640 = 1.2000000476837158f;
f32 D_80099644 = 0.8999999761581421f;
f32 D_80099648 = 0.20000000298023224f;
f32 D_8009964C = 2.200000047683716f;
f32 D_80099650 = 0.800000011920929f;
f32 D_80099654 = 1.399999976158142f;
f32 D_80099658 = 0.699999988079071f;
f32 D_8009965C = 0.550000011920929f;
f32 D_80099660 = 1.0800000429153442f;
f32 D_80099664 = 1.399999976158142f;
f32 D_80099668 = 3.799999952316284f;
f32 D_8009966C = 1.2999999523162842f;
f32 D_80099670 = 3.200000047683716f;
f32 D_80099674 = 0.6000000238418579f;
f32 D_80099678 = -10000.0f;
f32 D_8009967C = 0.30000001192092896f;
f32 D_80099680 = 0.6000000238418579f;
f32 D_80099684 = 0.10000000149011612f;
f32 D_80099688 = 6.199999809265137f;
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

static struct127 player;
static struct126 motion;
static OSContPad input;
static u32 mode;
static u32 bits(f32 x) {
  union {
    f32 f;
    u32 u;
  } v = {x};
  return v.u;
}
static u32 check(void *p) {
  if (p != &player)
    __builtin_trap();
  return 0x80200000;
}
static void record(void) {
  if (player.unk31C != &motion)
    __builtin_trap();
  emit(logbuf, pos * 4);
  pos = 0;
  emit(&player, 0x31c);
  emit((u8 *)&player + 0x320, 12);
  emit(&motion, sizeof(motion));
}
void func_15052408(struct127 *a) {
  push(0x15052408);
  push(check(a));
  record();
  if (mode & 4)
    a->in_water = 0;
}
void func_1506045C(struct127 *a, u32 buttons, u32 flags, f32 h, s32 secondary) {
  push(0x1506045C);
  push(check(a));
  push(buttons);
  push(flags);
  push(bits(h));
  push(secondary);
  record();
  if (mode & 2)
    motion.unk95 = 1;
}
void func_1505E650(struct127 *a, u16 id, f32 rate, f32 blend, f32 offset, f32 x,
                   s32 flags) {
  push(0x1505E650);
  push(check(a));
  push(id);
  push(bits(rate));
  push(bits(blend));
  push(bits(offset));
  push(bits(x));
  push(flags);
  record();
}
void func_1506160C(struct127 *a, u8 cmd, u8 first, u8 second, u8 slot) {
  push(0x1506160C);
  push(check(a));
  push(cmd);
  push(first);
  push(second);
  push(slot);
  record();
  if (mode & 8)
    motion.pad17[0] = 1;
}
s32 func_1506E46C(s32 a, s32 addr, s32 flag) {
  push(0x1506e46c);
  push(check((void *)a));
  push(*(s32 *)addr);
  push(flag);
  record();
  *(s32 *)addr = 0x781;
  return mode & 1;
}
void func_15060A30(s32 sound, struct127 *a) {
  push(0x15060a30);
  push(sound);
  push(check(a));
  record();
}
struct127 *func_15052F58(s32 slot, s32 id) {
  push(0x15052f58);
  push(slot);
  push(id);
  record();
  return 0;
}
void func_151AE264(struct127 *a) {
  push(0x151ae264);
  push(check(a));
  record();
}
void func_100109D0(struct127 *a) {
  push(0x100109d0);
  push(check(a));
  record();
}
u16 func_1000FA64(u16 id, s16 x, s16 y, s16 z, s32 v, u16 f, s16 g,
                  s32 callback, void *actor, s32 table, s32 j, s32 k) {
  push(0x1000fa64);
  push(id);
  push(x);
  push(y);
  push(z);
  push(v);
  push(f);
  push(g);
  push(callback);
  push(check(actor));
  push(table);
  push(j);
  push(k);
  record();
  return 0;
}
void func_151C6EA0(void *a, u8 slot, s32 arg) {
  push(0x151c6ea0);
  push(check(a));
  push(slot);
  push(arg);
  record();
}
void func_1506AF74(void) {
  push(0x1506af74);
  record();
}
__asm__(".global _start\n_start: andl $-16,%esp\ncall run\nud2");
void run(void) {
  u32 n = next();
  while (n--) {
    take(&player, sizeof(player));
    take(&motion, sizeof(motion));
    player.unk31C = &motion;
    input.button = next();
    input.stick_y = next();
    D_800CC288 = next();
    D_800BE9F0 = next();
    D_800BE616 = next();
    D_800BE9A0 = next();
    D_800CC27C = next();
    D_800CBFA8[0x32c] = next();
    mode = next();
    func_1505F298(&player, &input);
    record();
  }
  __asm__ volatile("int $0x80" ::"a"(1), "b"(0) : "memory");
  __builtin_unreachable();
}