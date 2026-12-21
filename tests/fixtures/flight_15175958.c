#include <ultra64.h>
#include "structs.h"
static u32 seed, calls, used, trace[200];
static void logWord(u32 x) {
    if (used >= 200)
        __builtin_trap();
    trace[used++] = x;
}
static void call(u32 x) {
    calls++;
    logWord(x);
}
static u32 bits(f32 x) {
    union {
        f32 f;
        u32 u;
    } v = {x};
    return v.u;
}
static void readBytes(void *p, u32 n) {
    while (n) {
        s32 rc = 3;
        __asm__ volatile("int $0x80" : "+a"(rc) : "b"(0), "c"(p), "d"(n) : "memory");
        if (rc <= 0)
            __builtin_trap();
        p = (u8 *)p + rc;
        n -= rc;
    }
}
static void emit(void *p, u32 n) {
    if (!n)
        return;
    u32 rc = 4;
    __asm__ volatile("int $0x80" : "+a"(rc) : "b"(1), "c"(p), "d"(n) : "memory");
    if (rc != n)
        __builtin_trap();
}
s32 D_800C35B0, D_800BE9E4, D_800BE9F0, D_800D2138, D_800DDF78[10];
u8 D_800C35E8, D_800C35EA, D_800DDF5C[4], D_800DDF60[8], D_800DDF68[16], D_800D9C10[64], D_800D9C50[64];
Gfx *D_800DDE80[50];
f32 D_800D9B20 = 2, D_800D9B1C = 1, D_800D35E0 = 3, D_800D35E4 = 4;
static u8 plane[24];
static u32 mat[2] = {0, 0xaabbccdd};
u8 *D_800DBE3C = plane;
u32 *D_800DBE5C = mat;
s32 func_150ADA20(void) {
    call(0x150ada20);
    return seed * 0x819755abu + 19 * calls;
}
s32 func_150AD960(s32 a, s32 b, s32 c, s32 d) {
    call(0x150ad960);
    logWord(a);
    logWord(b);
    logWord(c);
    logWord(d);
    return (int[]){3, 80, 201}[seed % 3];
}
f32 func_150AD780(f32 x) {
    call(0x150ad780);
    logWord(bits(x));
    return .75f;
}
f32 func_150AD78C(f32 x) {
    call(0x150ad78c);
    logWord(bits(x));
    return .5f;
}
f32 func_150484A0(f32 x, f32 y) {
    call(0x150484a0);
    logWord(bits(x));
    logWord(bits(y));
    return .75f;
}
s32 func_150490A8(struct17 *v) {
    call(0x150490a8);
    logWord(bits(v->unk0));
    logWord(bits(v->unk8));
    return seed % 256;
}
s32 func_1510F8D8(s32 x, s32 y, s32 z, u8 **p) {
    call(0x1510f8d8);
    logWord(x);
    logWord(y);
    logWord(z);
    *p = seed % 3 ? plane + 12 : 0;
    return -29;
}
s32 func_1000F3D0(u16 a) {
    call(0x1000f3d0);
    logWord(a);
    return seed % 2;
}
#define AUDIO_PACKET                                                                                   \
    logWord(a);                                                                                        \
    logWord(b);                                                                                        \
    logWord(c);                                                                                        \
    logWord(d);                                                                                        \
    logWord(e);                                                                                        \
    logWord(x);                                                                                        \
    logWord(y);                                                                                        \
    logWord(z);                                                                                        \
    logWord(l);                                                                                        \
    logWord(h)
void func_1000F91C(u16 a, u16 b, s16 c, u8 d, s32 e, s16 x, s16 y, s16 z, s16 l, s16 h) {
    call(0x1000f91c);
    AUDIO_PACKET;
}
u16 func_10010F88(s32 a, u16 b, s16 c, u8 d, s32 e, s16 x, s16 y, s16 z, s16 l, s16 h) {
    call(0x10010f88);
    AUDIO_PACKET;
    return 0;
}
s32 func_1510AEE0(void *p, f32 x, f32 y, f32 z, f32 a, f32 b, f32 c, f32 d, f32 *e, f32 *f) {
    call(0x1510aee0);
    logWord(p == D_800D9C10 ? 0x800d9c10 : p == D_800D9C50 ? 0x800d9c50 : 0);
    logWord(bits(x));
    logWord(bits(y));
    logWord(bits(z));
    logWord(bits(a));
    logWord(bits(b));
    logWord(bits(c));
    logWord(bits(d));
    logWord((u32)e);
    logWord((u32)f);
    return (seed + calls) % 3 != 0;
}
static void *current;
void func_1516972C(void *p) {
    call(0x1516972c);
    if (p != current)
        __builtin_trap();
    logWord(0x110000);
}
#include "candidate.h"
VertexWave1517725C D_8008D0B0[10];
void run(void) {
    static Particle15175390 rec;
    u32 n;
    current = &rec;
    readBytes(&n, 4);
    for (seed = 0; seed < n; seed++) {
        readBytes(&rec, 248);
        u32 v = rec.variant;
        readBytes(D_800DDE80 + v * 5, 20);
        readBytes(D_800DDF78 + v, 4);
        readBytes(D_800DDF5C, 4);
        readBytes(D_800DDF60, 8);
        readBytes(D_800DDF68, 16);
        readBytes(&D_8008D0B0[v], 40);
        readBytes(&D_800BE9E4, 4);
        readBytes(&D_800BE9F0, 4);
        readBytes(&D_800C35B0, 4);
        readBytes(&D_800D2138, 4);
        readBytes(&D_800C35E8, 1);
        readBytes(&D_800C35EA, 1);
        used = calls = 0;
        func_15175958(&rec);
        emit(&rec, 248);
        emit(D_800DDF60, 8);
        emit(D_800DDF68, 16);
        emit(trace, used * 4);
    }
}
__asm__(".global _start\n_start: andl $-16,%esp\ncall run\nmov $1,%eax\nxor %ebx,%ebx\nint $0x80");
