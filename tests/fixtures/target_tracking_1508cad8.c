#include <ultra64.h>
static u32 logWords[80], pos, scenario;
static void push(u32 x) {
    if (pos >= 80)
        __builtin_trap();
    logWords[pos++] = x;
}
static u32 bits(f32 x) {
    union {
        f32 f;
        u32 u;
    } v = {x};
    return v.u;
}
u8 D_800CC2D0[0x32c * 4], *D_800BE628;
static u8 player[512], camera[900], pad[4], target[512], track[6400], view[128];
s32 D_800D23B0, D_800BE9AC;
s8 D_800E0BD0, D_800872D8[8];
s32 D_800BE9E4;
f32 D_8009DA6C, D_8009DA70, D_8009DA74, D_8009DA78, D_8009DA7C, D_8009DA80, D_8009DA84, D_8009DA88;
#define sqrtf(x) __builtin_sqrtf(x)
u8 *func_1505EEF4(s32 key) {
    push(1);
    push(key);
    return scenario == 1 ? NULL : target;
}
u16 func_1505A630(f32 x, f32 y, s32 z) {
    push(2);
    push(bits(x));
    push(bits(y));
    push(z);
    return scenario * 4096;
}
f32 func_15144BC8(f32 x) {
    push(3);
    push(bits(x));
    return x < 0 ? x + 360 : x;
}
void func_15048758(f32 *p) {
    push(4);
    push((u8 *)p - player);
    push(bits(*p));
}
f32 sinf(f32 x) {
    push(5);
    push(bits(x));
    return 0.5f;
}
void func_150DA5EC(u8 *p, f32 f) {
    push(6);
    push(p - D_800CC2D0);
    push(bits(f));
}
#include "candidate.h"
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

    f32 *pool[] = {&D_8009DA6C, &D_8009DA70, &D_8009DA74, &D_8009DA78,
                   &D_8009DA7C, &D_8009DA80, &D_8009DA84, &D_8009DA88};
    for (int j = 0; j < 8; j++)
        readBytes(pool[j], 4);
    D_800D23B0 = (s32)track;
    D_800BE628 = view;
    for (scenario = 0; scenario < total; scenario++) {
        s32 a[6];
        readBytes(a, 24);
        u8 *actor = D_800CC2D0 + a[0] * 0x32c;
        readBytes(actor, 0x32c);
        readBytes(player, 512);
        readBytes(camera, 900);
        readBytes(pad, 4);
        readBytes(target, 512);
        readBytes(track, 6400);
        readBytes(view, 128);
        readBytes(&D_800E0BD0, 1);
        readBytes(&D_800BE9AC, 4);
        readBytes(&D_800BE9E4, 4);
        *(u8 **)(actor + 0x31c) = player;
        *(u8 **)(actor + 0x318) = scenario & 4 ? camera : NULL;
        *(u8 **)(camera + 0x36c) = pad;
        pos = 0;
        s32 result = func_1508CAD8(a[0], a[1], a[2], a[3], a[4], a[5]);
        emit(&result, 4);
        emit(actor, 0x318);
        emit(player, 512);
        emit(camera, 0x36c);
        emit(pad, 4);
        emit(track, 6400);
        emit(logWords, pos * 4);
    }
}
__asm__(".global _start\n_start: andl $-16,%esp\ncall run\nmov $1,%eax\nxor %ebx,%ebx\nint $0x80");