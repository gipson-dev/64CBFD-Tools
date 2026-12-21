#include <ultra64.h>
static u32 scenario, pos, events[1024];
static void push(u32 x) {
    if (pos >= 1024)
        __builtin_trap();
    events[pos++] = x;
}
static u32 bits(f32 v) {
    union {
        f32 f;
        u32 n;
    } x = {v};
    return x.n;
}
u8 D_800CC2D0[25 * 812] __attribute__((aligned(4))), D_CF2[2], D_800AB62C[24];
static u8 views[384 * 4] __attribute__((aligned(4))), cameras[2464 * 4] __attribute__((aligned(4))),
    players[256 * 4] __attribute__((aligned(4)));
u8 *D_800BE628 = views, *D_800DBFF0 = cameras;
s8 D_8008FD90, D_8008FD8C;
u16 D_800E0BCC;
f32 D_8008FE1C, D_8009DE7C, D_8009DE80, D_8009DE84, D_8009DE88, D_8009DE8C, D_8009DE90;
u32 func_1510D0EC(s32 id, s32 *p, s32 priority, s32 flags) {
    push(1);
    push(id - (s32)D_CF2 + 0xcf2);
    push((u32)p);
    push(priority);
    push(flags);
    return scenario ? 0x80304000 : 0x80000000;
}
s32 func_150859AC(s16 a, s16 b) {
    push(2);
    push(a);
    push(b);
    return (scenario + a + b) % 7 != 0;
}
static const f32 wave[] = {0, 1, 0, -1};
f32 sinf(f32 f) {
    push(3);
    push(bits(f));
    return wave[scenario % 4];
}
f32 cosf(f32 f) {
    push(4);
    push(bits(f));
    return wave[(scenario + 1) % 4];
}
s32 func_15085DA8(f32 f) {
    push(5);
    push(bits(f));
    return (s32)f;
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

static Gfx dl[1536];
void run(void) {
    u32 total;
    readBytes(&total, 4);
    f32 *pool[] = {&D_8009DE7C, &D_8009DE80, &D_8009DE84, &D_8009DE88, &D_8009DE8C, &D_8009DE90};
    for (int i = 0; i < 6; i++)
        readBytes(pool[i], 4);
    for (scenario = 0; scenario < total; scenario++) {
        s32 step, inset;
        s16 coords[36];
        readBytes(&step, 4);
        readBytes(&inset, 4);
        readBytes(D_800CC2D0, sizeof D_800CC2D0);
        readBytes(views, sizeof views);
        readBytes(cameras, sizeof cameras);
        readBytes(players, sizeof players);
        readBytes(coords, sizeof coords);
        readBytes(&D_8008FD90, 1);
        readBytes(&D_8008FD8C, 1);
        readBytes(&D_800E0BCC, 2);
        readBytes(&D_8008FE1C, 4);
        readBytes(D_800AB62C, 24);
        for (int j = 0; j < 4; j++) {
            u8 *actor = D_800CC2D0 + 812 * j;
            *(u8 **)(actor + 792) = scenario % 4 ? cameras + j * 2464 : NULL;
            *(u8 **)(actor + 796) = players + j * 256;
        }
        pos = 0;
        u32 count = (func_15093B58(dl, step, coords, 0x2c30, inset) - dl) * 2;
        emit(&count, 4);
        emit(dl, count * 4);
        emit(events, pos * 4);
    }
}
__asm__(".global _start\n_start: andl $-16,%esp\ncall run\nmov $1,%eax\nxor %ebx,%ebx\nint $0x80");