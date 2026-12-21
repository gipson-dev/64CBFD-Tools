#include "functions.h"
s32 D_800CC250, D_800D1580;
u8 D_800BE9A0, D_800CC27C, D_800C3E78, D_800BE616, D_800CBFA8[2436];
f32 D_800BE9A8, D_800990C0[8], D_800990E0[8], D_80099304, D_80099308, D_8009930C, D_80099310,
    D_80099314, D_80099318, D_8009931C, D_80099320, D_80099324, D_80099328, D_8009932C;
#define sqrtf __builtin_sqrtf
#define fabsf __builtin_fabsf
void func_1510F820(void *, void *, f32 *, f32 *, f32 *, f32 *, f32 *);
void func_1505A250(f32, f32, f32, f32 *, f32 *);
#include "candidate.h"
static struct127 actor __attribute__((section(".actor")));
static struct126 state __attribute__((section(".movement")));
_Static_assert(sizeof(actor) == 812 && sizeof(state) == 428, "SDK layouts");
extern u32 cases[];
__asm__(".section .rodata\n.balign 4\ncases: .incbin \"cases.bin\"\n.text");
static u32 out[512], pos;
static void push(u32 x) { out[pos++] = x; }
static u32 bits(f32 v) {
    union {
        f32 f;
        u32 u;
    } x = {v};
    return x.u;
}
void func_1510F820(void *a, void *b, f32 *c, f32 *d, f32 *e, f32 *f, f32 *g) {
    push(0x1510f820);
    push((u32)a);
    push((u32)b);
    *c = -2;
    *d = 3.5f;
    *f = 2;
    *g = 8;
}
void func_15087EF0(s32 a, u8 *b) {
    push(0x15087ef0);
    push(a);
    push((u32)b);
}
u16 func_1505A630(f32 a, f32 b, s32 c) {
    push(0x1505a630);
    push(bits(a));
    push(bits(b));
    push(c);
    return D_800CC250 * 4096;
}
void func_1505E650(struct127 *a, u16 b, f32 c, f32 d, f32 e, f32 f, s32 g) {
    push(0x1505e650);
    push((u32)a);
    push(b);
    push(bits(c));
    push(bits(d));
    push(bits(e));
    push(bits(f));
    push(g);
}
void func_1505A250(f32 a, f32 b, f32 c, f32 *d, f32 *e) {
    push(0x1505a250);
    push(bits(a));
    push(bits(b));
    push(bits(c));
    push((u32)d);
    push((u32)e);
    *d = -7.5f;
    *e = 8.25f;
}
f32 func_1505210C(struct127 *a, f32 b, f32 c, f32 *d, f32 e) {
    push(0x1505210c);
    push((u32)a);
    push(bits(b));
    push(bits(c));
    push(bits(e));
    *d = -7.25f;
    return 13.5f;
}
void func_1506E8D8(void) { push(0x1506e8d8); }
void run(void) {
    u32 *p = cases, total = *p++;
    f32 *constants[] = {&D_80099304, &D_80099308, &D_8009930C, &D_80099310,
                        &D_80099314, &D_80099318, &D_8009931C, &D_80099320,
                        &D_80099324, &D_80099328, &D_8009932C};
    for (int i = 0; i < 11; i++)
        *constants[i] = *(f32 *)p++;
    for (int i = 0; i < 8; i++)
        D_800990C0[i] = *(f32 *)p++;
    for (int i = 0; i < 8; i++)
        D_800990E0[i] = *(f32 *)p++;
    for (u32 k = 0; k < total; k++) {
        pos = 0;
        for (int i = 0; i < 203; i++)
            ((u32 *)&actor)[i] = *p++;
        for (int i = 0; i < 107; i++)
            ((u32 *)&state)[i] = *p++;
        f32 x = *(f32 *)p++, z = *(f32 *)p++;
        u16 angle = *p++;
        D_800CC27C = *p++;
        D_800CBFA8[812] = *p++;
        D_800CBFA8[1624] = *p++;
        D_800CC250 = k;
        D_800D1580 = 0;
        D_800BE616 = k % 7 == 0;
        D_800BE9A0 = D_800C3E78 = 2;
        D_800BE9A8 = .5f;
        func_15051558(&actor, x, z, angle);
        for (int i = 0; i < 203; i++)
            push(((u32 *)&actor)[i]);
        for (int i = 0; i < 107; i++)
            push(((u32 *)&state)[i]);
        push(D_800CC27C);
        push(D_800D1580);
        u32 rc = 4;
        __asm__ volatile("int $0x80" : "+a"(rc) : "b"(1), "c"(out), "d"(pos * 4) : "memory");
        if (rc != pos * 4)
            __builtin_trap();
    }
}
__asm__(".global _start\n_start: andl $-16,%esp\ncall run\nmov $1,%eax\nxor %ebx,%ebx\nint $0x80");
