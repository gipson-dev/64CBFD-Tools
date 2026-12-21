#include <ultra64.h>
#include "structs.h"
extern u8 D_800BE9C0;
#include "candidate.h"

_Static_assert(sizeof(RingUpdate150C8A68) == 0x54 &&
                   __builtin_offsetof(RingDraw150C8DB8, lookup) == 0x360,
               "ring layout");
extern u32 cases[];
__asm__(".section .rodata\n.balign 4\ncases: .incbin \"cases.bin\"\n.text");
u8 arena[0x20000] __attribute__((section(".arena")));
u8 globals[0x50000] __attribute__((section(".globals")));
#define PLACE(label) __asm__(".globl D_" #label "\n.set D_" #label ",0x" #label)
PLACE(80088820);
PLACE(80090E84);
PLACE(800A4AC8);
PLACE(800BE9C0);

static u32 k, pos, out[8192];
static void push(u32 x) { out[pos++] = x; }
static u32 bits(f32 x) {
    union {
        f32 f;
        u32 u;
    } v = {x};
    return v.u;
}

static void head(u32 pc, Gfx *g) {
    push(pc);
    push((u32)g);
}
static void dirty(u8 *d) {
    push(*d);
    *d = 0;
}
Gfx *func_15142B7C(Gfx *g, u32 a, u32 b) {
    head(0x15142b7c, g);
    push(a);
    push(b);
    return g + 1;
}
Gfx *func_15142C10(Gfx *g, s32 a, s32 b, s32 c, s32 d, u8 *p) {
    head(0x15142c10, g);
    push(a);
    push(b);
    push(c);
    push(d);
    dirty(p);
    return g + 1;
}
Gfx *func_15142CF0(Gfx *g, s32 a, s32 b, s32 c, s32 d, s32 e, s32 f, u8 *p) {
    head(0x15142cf0, g);
    push(a);
    push(b);
    push(c);
    push(d);
    push(e);
    push(f);
    dirty(p);
    return g + 1;
}
Gfx *func_1513F4E4(Gfx *g, u8 a, u8 *p) {
    head(0x1513f4e4, g);
    push(a);
    dirty(p);
    return g + 1;
}
Gfx *func_15142FBC(Gfx *g, u32 a, u32 b, u8 *p) {
    head(0x15142fbc, g);
    push(a);
    push(b);
    dirty(p);
    return g + 1;
}
u32 func_1510D0EC(s32 a, s32 *p, s32 b, s32 c) {
    push(0x1510d0ec);
    push(a);
    push(b);
    push(c);
    *p = 2048;
    return 0x43000;
}
void func_150CCD90(f32 z, f32 *r, f32 *g, f32 *b) {
    push(0x150ccd90);
    push(bits(z));
    *r = 5.75f;
    *g = 120.25f;
    *b = 254;
}
void run(void) {
    u32 *p = cases, total = *p++;
    for (k = 0; k < total; k++) {
        for (u32 i = 0; i < 0x20000; i++)
            arena[i] = 0;
        while (*p) {
            u8 *dst = (u8 *)*p++;
            u32 size = *p++;
            for (u32 j = 0; j < size; j++)
                dst[j] = ((u8 *)p)[j];
            p += (size + 3) / 4;
        }
        p++;
        pos = 0;
        for (u32 i = 0; i < 8192; i++)
            arena[0x10000 + i] = 0xaa;
        for (u32 i = 0; i < 16384; i++)
            arena[0x18000 + i] = 0x5a;
        Gfx *end = func_150C8DB8((Gfx *)(arena + 0x10000), (RingDraw150C8DB8 *)(arena + 0x4000),
                                 arena + 0x1000);
        push((u32)end);
        for (u32 i = 0; i < 2048; i++)
            push(((u32 *)(arena + 0x10000))[i]);
        for (u32 i = 0; i < 4096; i++)
            push(((u32 *)(arena + 0x18000))[i]);
        u32 rc = 4;
        __asm__ volatile("int $0x80" : "+a"(rc) : "b"(1), "c"(out), "d"(pos * 4) : "memory");
        if (rc != pos * 4)
            __builtin_trap();
    }
}
__asm__(".global _start\n_start: andl $-16,%esp\ncall run\nmov $1,%eax\nxor %ebx,%ebx\nint $0x80");
