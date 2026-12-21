#include <ultra64.h>
#include "structs.h"
s32 D_800BE9E4 = 2, D_80082FA4 = 1;
f32 D_800BE9A8 = .5f, D_800A7B5C = .25f;
void func_1516972C(struct102 *);
void func_1513F680(struct171 *, u8, u8, u8, u8);
s32 func_150ADA20(void);
f32 func_150ADA68(void);
f32 func_151423D8(u8);
#include "candidate.h"
_Static_assert(sizeof(EmitterMotion1518) == 88 && sizeof(EmitterSlot1518) == 24 &&
                   sizeof(Emitter1518) == 2472,
               "layout");
extern u32 cases[];
__asm__(".section .rodata\n.balign 4\ncases: .incbin \"cases.bin\"\n.text");
u8 arena[0x12000] __attribute__((section(".arena")));
static u32 *draws, created, k, pos, out[1024];
static void push(u32 x) { out[pos++] = x; }
static void dump(void *p, u32 n) {
    for (u32 i = 0; i < n; i += 4)
        push(*(u32 *)((u8 *)p + i));
}
static u32 bits(f32 x) {
    union {
        f32 f;
        u32 u;
    } v = {x};
    return v.u;
}
static s32 expire(Emitter1518 *e) {
    push(1);
    push((u32)e);
    return 0;
}
static void init(u8 *a, u8 *b, u8 *c, u8 *d, u8 *e, u8 *f, s16 *g) {
    push(2);
    *a = 19;
    *b = 3;
    *c = 255;
    *d = 12;
    *e = 9;
    *f = 200;
    *g = 0x301;
}
EmitterLookup1518 *D_8008D5E0[] = {(void *)0x24000};
s32 (*D_8008D628[])(Emitter1518 *) = {expire, expire};
void (*D_8008D620[])(u8 *, u8 *, u8 *, u8 *, u8 *, u8 *, s16 *) = {init, init};
void func_1518E308(u8 *a) {
    push(0x1518e308);
    push((u32)a);
    for (int i = 36; i < 44; i++)
        a[i] = 0;
    for (int i = 72; i < 2472; i++)
        a[i] = 0;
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
    *e = 7;
    *f = 9;
    *g = 13;
}
void func_15143134(f32 *a, f32 *b, u8 *c) {
    push(0x15143134);
    push((u32)a);
    push((u32)b);
    push((u32)c);
    *(EmitterPoint1518 *)b = (EmitterPoint1518){3, 12, 5};
}
void func_1513F680(struct171 *a, u8 b, u8 c, u8 d, u8 e) {
    push(0x1513f680);
    push((u32)a);
    push(b);
    push(c);
    push(d);
    push(e);
}
s32 func_150ADA20(void) {
    push(0x150ada20);
    push(*draws);
    return *draws++;
}
f32 func_150ADA68(void) {
    push(0x150ada68);
    return .75f;
}
f32 func_151423D8(u8 a) {
    push(0x151423d8);
    push(a);
    return (a - 128) / 128.0f;
}
void *func_1513D524(void *a, u8 b, u8 c, u8 d, u8 e, u8 f, s32 g, u8 h, s32 i) {
    EmitterSpawn1518 *s = a;
    push(0x1513d524);
    push(s->id);
    push(s->flags);
    dump(&s->a, 20);
    dump(&s->scale, 16);
    push(s->alpha);
    push(s->extra);
    push(b);
    push(c);
    push(d);
    push(e);
    push(f);
    push(g);
    push(h);
    push(i);
    return k % 7 ? (void *)(0x31000 + created++ * 512) : 0;
}
void *memcpy(void *a, const void *b, u32 c) {
    push(0x10022ec0);
    push((u32)a);
    push(c);
    for (u32 i = 0; i < c; i++)
        ((u8 *)a)[i] = ((const u8 *)b)[i];
    return a;
}
void run(void) {
    u32 *p = cases, total = *p++;
    for (k = 0; k < total; k++) {
        for (u32 i = 0; i < sizeof(arena); i++)
            arena[i] = 0;
        while (*p) {
            u8 *dst = (u8 *)*p++;
            u32 size = *p++;
            for (u32 j = 0; j < size; j++)
                dst[j] = ((u8 *)p)[j];
            p += (size + 3) / 4;
        }
        p++;
        draws = p + 1;
        p += 1 + *p;
        pos = created = 0;
        func_1518D6E0((Emitter1518 *)arena);
        if (draws != p)
            __builtin_trap();
        dump(arena, 168);
        for (u32 i = 0; i < 8; i++) {
            u8 *c = arena + 0x10000 + i / 4 * 4096 + i % 4 * 512;
            /* Ignore unspecified motion bytes copied from the guest's stack. */
            if (i >= 4)
                for (int j = 40; j < 60; j++)
                    if (j != 44 && j != 45)
                        c[272 + j] = 0;
            dump(c + 28, 4);
            dump(c + 52, 24);
            dump(c + 88, 4);
            dump(c + 272, 88);
        }
        u32 rc = 4;
        __asm__ volatile("int $0x80" : "+a"(rc) : "b"(1), "c"(out), "d"(pos * 4) : "memory");
        if (rc != pos * 4)
            __builtin_trap();
    }
}
__asm__(".global _start\n_start: andl $-16,%esp\ncall run\nmov $1,%eax\nxor %ebx,%ebx\nint $0x80");
