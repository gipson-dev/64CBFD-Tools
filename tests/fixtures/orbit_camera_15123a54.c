#include <ultra64.h>
#include "structs.h"

static struct108 camera;
static struct127 actor, other;
static u16 buttons;
static u32 scenario, trace, logWords[160], pos;
static void push(u32 x) {
    if (pos >= 160)
        __builtin_trap();
    logWords[pos++] = x;
}
static u32 bits(f32 f) {
    union {
        f32 f;
        u32 u;
    } v = {f};
    return v.u;
}
static u32 off(void *p) { return (u8 *)p - (u8 *)&camera; }

u8 D_800C3671, D_800BE616, D_800BEA0C;
s32 D_800BEA08;
f32 D_800A34DC, D_800A34E0, D_800A34E4, D_800A34E8, D_800A34EC, D_800A34F0, D_800A34F4, D_800A34F8;
f32 D_800895B0, D_800DC000;
#define sqrtf(x) __builtin_sqrtf(x)
#define fabsf(x) __builtin_fabsf(x)
f32 sinf(f32 f) {
    push(1);
    push(bits(f));
    return 0.0f;
}
f32 cosf(f32 f) {
    push(2);
    push(bits(f));
    return 1.0f;
}
s32 func_150ADA20(void) {
    push(3);
    return scenario & 1;
}
void func_15124B18(struct108 *p) {
    push(4);
    push(off(p));
}
static void smooth(f32 *p, f32 target, f32 *v, f32 strength, f32 damping, f32 delta) {
    push(off(p));
    push(bits(target));
    push(off(v));
    push(bits(strength));
    push(bits(damping));
    push(bits(delta));
    if (!(scenario & 2))
        *p = target;
}
void func_150495B0(f32 *p, f32 t, f32 *v, f32 s, f32 d, f32 dt) {
    push(5);
    smooth(p, t, v, s, d, dt);
}
void func_15049688(f32 *p, f32 t, f32 *v, f32 s, f32 d, f32 dt) {
    push(6);
    smooth(p, t, v, s, d, dt);
}
s32 func_150AC9C0(f32 x, f32 y, f32 z, f32 dx, f32 dy, f32 dz, s32 flag, s16 *tri, f32 *hx, f32 *hy,
                  f32 *hz, f32 *dist, s32 f1, s32 f2, f32 limit) {
    push(7);
    push(bits(x));
    push(bits(y));
    push(bits(z));
    push(bits(dx));
    push(bits(dy));
    push(bits(dz));
    push(flag);
    push(f1);
    push(f2);
    push(bits(limit));
    for (int i = 0; i < 9; i++)
        tri[i] = i - 4;
    *hx = trace && (scenario & 4) ? 4 : 0;
    *hy = 0;
    *hz = 12;
    *dist = scenario & 8 ? 36 : 100;
    return !(scenario & (16 << trace++));
}
static void vec(struct17 *v) {
    push(bits(v->unk0));
    push(bits(v->unk4));
    push(bits(v->unk8));
}
void func_15048F90(struct17 *a, struct17 *b, struct17 *c) {
    push(8);
    vec(a);
    vec(b);
    *c = *b;
}
void func_150AD8B0(struct17 *a, struct17 *b, struct17 *c) {
    push(9);
    vec(a);
    vec(b);
    *c = *a;
}
void func_1504917C(struct17 *a, struct17 *b) {
    push(10);
    vec(a);
    *b = *a;
}
f32 func_150AD900(f32 *a, f32 *b) {
    push(11);
    push(bits(*a));
    push(bits(*b));
    return scenario & 64 ? 0 : 1;
}

#include "candidate.h"
_Static_assert(sizeof(camera) == 0x9A0, "camera stride");
extern const u8 cases[];
__asm__(".section .rodata\n.balign 4\ncases: .incbin \"cases.bin\"\n.text");
static const u8 *cursor = cases;
static void readBytes(void *p, u32 n) {
    for (u32 j = 0; j < n; j++)
        ((u8 *)p)[j] = *cursor++;
}
static void emit(void *p, u32 n) {
    u32 rc = 4;
    __asm__ volatile("int $0x80" : "+a"(rc) : "b"(1), "c"(p), "d"(n) : "memory");
    if (rc != n)
        __builtin_trap();
}
void run(void) {
    u32 total;
    readBytes(&total, 4);

    f32 *pool[] = {&D_800A34DC, &D_800A34E0, &D_800A34E4, &D_800A34E8,
                   &D_800A34EC, &D_800A34F0, &D_800A34F4, &D_800A34F8};
    for (int i = 0; i < 8; i++)
        readBytes(pool[i], 4);
    while (total--) {
        readBytes(&camera, sizeof camera);
        readBytes(&buttons, 2);
        readBytes((u8 *)&actor + 0x40, 4);
        readBytes((u8 *)&actor + 0x102, 1);
        readBytes((u8 *)&other + 0x95, 1);
        readBytes(&D_800C3671, 1);
        readBytes(&D_800BE616, 1);
        readBytes(&D_800BEA0C, 1);
        readBytes(&D_800BEA08, 4);
        readBytes(&D_800895B0, 4);
        readBytes(&D_800DC000, 4);
        readBytes(&scenario, 4);
        camera.unk36C = &buttons;
        camera.unk3D0 = &actor;
        camera.unk3D4 = &other;
        pos = trace = 0;
        func_15123A54(&camera);
        camera.unk36C = 0;
        camera.unk3D0 = 0;
        camera.unk3D4 = 0;
        emit(&camera, sizeof camera);
        emit(&buttons, 2);
        emit(logWords, pos * 4);
    }
}
__asm__(".global _start\n_start: andl $-16,%esp\ncall run\nmov $1,%eax\nxor %ebx,%ebx\nint $0x80");
