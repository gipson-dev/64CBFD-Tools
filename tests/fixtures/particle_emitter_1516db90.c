#include <ultra64.h>
#include "structs.h"
#define sqrtf __builtin_sqrtf
#include "candidate.h"

_Static_assert(sizeof(ParticleEmitter1516) == 76 && sizeof(ParticleAnchor1516) == 14 &&
                   sizeof(struct127) == 812,
               "record layouts");
extern u32 cases[];
__asm__(".section .rodata\n.balign 4\ncases: .incbin \"cases.bin\"\n.text");
u8 arena[0x16000] __attribute__((section(".arena")));
u8 globals[0x40000] __attribute__((section(".globals")));
#define PLACE(label) __asm__(".globl D_" #label "\n.set D_" #label ",0x" #label)
PLACE(800A6E30);
PLACE(800CC2D0);

PLACE(800BE9E4);

static u32 k, pos, draws, out[2048];
static void push(u32 x) { out[pos++] = x; }
static u32 bits(f32 x) {
    union {
        f32 f;
        u32 u;
    } v = {x};
    return v.u;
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
    *e = b;
    *f = c;
    *g = d;
}
s32 func_150ADA20(void) {
    u32 v = k * 19173 + (++draws) * 713537;
    push(0x150ada20);
    push(v);
    return v;
}
f32 func_150489B0(u8 a) {
    push(0x150489b0);
    push(a);
    return 0.5f;
}
f32 func_15048A40(u8 a) {
    push(0x15048a40);
    push(a);
    return -0.75f;
}
void func_15170034(s32 flags, f32 *x, f32 *y, f32 *z) {
    push(0x15170034);
    push(flags);
    *x = -0.5f;
    *y = 0.25f;
    *z = 0.75f;
}
void func_1516D4E8(s16 a0, s16 a1, s16 a2, u8 a3, u8 a4, u8 a5, u8 a6, u8 a7, u8 a8, u8 a9, u8 a10,
                   u8 a11, u8 a12, u8 a13, u8 a14, u8 a15, u8 a16, u8 a17, u8 a18, u8 a19, u8 a20,
                   u8 a21, u8 a22, s16 a23, s16 a24, u8 a25, s16 a26, s32 a27, s32 a28, u8 a29,
                   s32 a30) {
    push(0x1516d4e8);
    push(a0);
    push(a1);
    push(a2);
    push(a3);
    push(a4);
    push(a5);
    push(a6);
    push(a7);
    push(a8);
    push(a9);
    push(a10);
    push(a11);
    push(a12);
    push(a13);
    push(a14);
    push(a15);
    push(a16);
    push(a17);
    push(a18);
    push(a19);
    push(a20);
    push(a21);
    push(a22);
    push(a23);
    push(a24);
    push(a25);
    push(a26);
    push(a27);
    push(a28);
    push(a29);
    push(a30);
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
        func_1516DB90((ParticleEmitter1516 *)arena);
        for (u32 i = 0; i < 19; i++)
            push(((u32 *)arena)[i]);
        u32 rc = 4;
        __asm__ volatile("int $0x80" : "+a"(rc) : "b"(1), "c"(out), "d"(pos * 4) : "memory");
        if (rc != pos * 4)
            __builtin_trap();
    }
}
__asm__(".global _start\n_start: andl $-16,%esp\ncall run\nmov $1,%eax\nxor %ebx,%ebx\nint $0x80");
