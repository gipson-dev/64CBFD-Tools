#include <ultra64.h>
#include "structs.h"
#define sqrtf __builtin_sqrtf
#include "candidate.h"

_Static_assert(sizeof(QuadFactoryRecordE1AB0) == 256 && sizeof(QuadAimE1D14) == 28 &&
                   sizeof(struct127) == 812,
               "SDK layouts");
extern u32 cases[];
__asm__(".section .rodata\n.balign 4\ncases: .incbin \"cases.bin\"\n.text");
u8 arena[0x16000] __attribute__((section(".arena")));
u8 globals[0x30000] __attribute__((section(".globals")));
#define PLACE(label) __asm__(".globl D_" #label "\n.set D_" #label ",0x" #label)
PLACE(800D9960);
PLACE(800CC2D0);
PLACE(800BE616);
PLACE(800BE9E4);
PLACE(800DBE4C);
PLACE(800DBE3C);
PLACE(800DBE5C);
static u32 k, pos, draws, out[512];
static void push(u32 x) { out[pos++] = x; }
static u32 bits(f32 x) {
    union {
        f32 f;
        u32 u;
    } v = {x};
    return v.u;
}
static void triple(f32 *x) {
    for (int i = 0; i < 3; i++)
        push(bits(x[i]));
}

void func_1516972C(struct102 *a) {
    push(0x1516972c);
    push((u32)a);
}
void func_150A7960(f32 *a, f32 b, f32 c, f32 d, f32 *e, f32 *f, f32 *g) {
    push(0x150a7960);
    push((u32)a);
    push(bits(b));
    push(bits(c));
    push(bits(d));
    push((u32)e);
    push((u32)f);
    push((u32)g);
    *e = b;
    *f = c;
    *g = d;
}
s32 func_151EF610(void) {
    u32 x = (k * 17 + (++draws) * 31) % 127;
    push(0x151ef610);
    push(x);
    return x;
}
f32 func_150AD900(f32 *a, f32 *b) {
    push(0x150ad900);
    push((u32)a);
    triple(b);
    return 2.5f;
}
void func_15049148(struct17 *a, f32 b, struct17 *c) {
    push(0x15049148);
    push((u32)a);
    push(bits(b));
    *c = (struct17){0, 5, 0};
}
void func_15048F58(struct17 *a, struct17 *b, struct17 *c) {
    push(0x15048f58);
    triple(&a->unk0);
    triple(&b->unk0);
    *c = (struct17){-7, 3, 2};
}
void func_150E1AB0(s32 a, f32 b, f32 c, f32 d, f32 e, f32 f, f32 g, f32 h, f32 i, f32 j, f32 l,
                   s16 m, u16 n, s8 o, s16 p, s16 q, void *r, u8 s, u8 t, s32 v, u8 x, u8 y, f32 z,
                   f32 aa, f32 ab, f32 ac, f32 ad, f32 ae) {
    push(0x150e1ab0);
    push(a);
    push(bits(b));
    push(bits(c));
    push(bits(d));
    push(bits(e));
    push(bits(f));
    push(bits(g));
    push(bits(h));
    push(bits(i));
    push(bits(j));
    push(bits(l));
    push(m);
    push(n);
    push(o);
    push(p);
    push(q);
    push((u32)r);
    push(s);
    push(t);
    push(v);
    push(x);
    push(y);
    push(bits(z));
    push(bits(aa));
    push(bits(ab));
    push(bits(ac));
    push(bits(ad));
    push(bits(ae));
}
u16 func_10010F88(s32 a, u16 b, s16 c, u8 d, s32 e, s16 f, s16 g, s16 h, s16 i, s16 j) {
    push(0x10010f88);
    push(a);
    push(b);
    push(c);
    push(d);
    push(e);
    push(f);
    push(g);
    push(h);
    push(i);
    push(j);
    return 0;
}
void func_1505A184(u16 a, f32 b, f32 c, f32 *d, f32 *e, f32 *f) {
    push(0x1505a184);
    push(a);
    push(bits(b));
    push(bits(c));
    push((u32)d);
    push((u32)e);
    push((u32)f);
    *d = 3;
    *e = 4;
    *f = 5;
}
s32 func_150AC9C0(f32 a, f32 b, f32 c, f32 d, f32 e, f32 f, u8 **g, void *h, f32 *i, f32 *j, f32 *l,
                  f32 *m, s32 *n, s32 o, f32 p) {
    push(0x150ac9c0);
    push(bits(a));
    push(bits(b));
    push(bits(c));
    push(bits(d));
    push(bits(e));
    push(bits(f));
    push((u32)h);
    push((u32)m);
    push((u32)n);
    push(o);
    push(bits(p));
    *g = arena + 0x14000 + (k % 32 == 12 ? 48 : 12);
    *i = 5;
    *j = 7;
    *l = -8;
    return k % 32 != 10;
}
u32 func_1510F8CC(u32 a) {
    push(0x1510f8cc);
    push(a);
    return a & 31;
}
f32 func_150484A0(f32 a, f32 b) {
    push(0x150484a0);
    push(bits(a));
    push(bits(b));
    return .25f;
}
f32 func_150AD78C(f32 a) {
    push(0x150ad78c);
    push(bits(a));
    return 0;
}
f32 func_150AD780(f32 a) {
    push(0x150ad780);
    push(bits(a));
    return 1;
}
s32 func_150E1570(struct127 *a, f32 b, f32 c, f32 d, f32 e, f32 f, f32 g, s32 h, s32 i) {
    push(0x150e1570);
    push((u32)a);
    push(bits(b));
    push(bits(c));
    push(bits(d));
    push(bits(e));
    push(bits(f));
    push(bits(g));
    push(h);
    push(i);
    return 0;
}
void func_150E4550(f32 a, f32 b, f32 c, s32 d, u32 e, u8 *f, s32 g) {
    push(0x150e4550);
    push(bits(a));
    push(bits(b));
    push(bits(c));
    push(d);
    push(e);
    push((u32)f);
    push(g);
}
void run(void) {
    u32 *p = cases, total = *p++;
    for (k = 0; k < total; k++) {
        for (u32 i = 0; i < 256; i++)
            arena[i] = 0;
        while (*p) {
            u8 *dst = (u8 *)*p++;
            u32 size = *p++;
            for (u32 j = 0; j < size; j++)
                dst[j] = ((u8 *)p)[j];
            p += (size + 3) / 4;
        }
        p++;
        pos = draws = 0;
        func_150E1D14((QuadFactoryRecordE1AB0 *)arena);
        for (u32 i = 0; i < 64; i++)
            push(((u32 *)arena)[i]);
        u32 rc = 4;
        __asm__ volatile("int $0x80" : "+a"(rc) : "b"(1), "c"(out), "d"(pos * 4) : "memory");
        if (rc != pos * 4)
            __builtin_trap();
    }
}
__asm__(".global _start\n_start: andl $-16,%esp\ncall run\nmov $1,%eax\nxor %ebx,%ebx\nint $0x80");
