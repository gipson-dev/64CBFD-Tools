#include <ultra64.h>
#include "ride.h"
#include "constants.h"

RideActor D_800CC2D0[2];
u8 D_800C3E78, D_800C35EA, D_800CC4B4;
u32 D_800CC268;
static RideActor actor;
static u8 control[2][0x120], link[7];
static int k;
static u32 *cursor;
static struct {
    u32 calls[64];
    RideActor state[3];
    u8 flags[4];
} trace[512];
static void emit(u32 n) { *cursor++ = n; }
static void scalar(f32 f) {
    union { f32 f; u32 n; } v;
    v.f = f;
    emit(v.n);
}
static void action(int id, RideActor *p) {
    if (p != &actor) __builtin_trap();
    emit(id);
}
f32 fabsf(f32 value) { return __builtin_fabsf(value); }
u8 *func_15033E84(RideActor *p) {
    action(1, p);
    return k % 5 ? link : NULL;
}
void func_1505C7D8(RideActor *p, u8 i) { action(2, p); emit(i); }
void func_1505A3A8(f32 x, RideActor *p, f32 y, f32 z, u8 n) {
    action(3, p); scalar(x); scalar(y); scalar(z); emit(n);
}
void func_15059140(RideActor *p) { action(4, p); p->speed = -12.0f; }
s32 func_15052F9C(RideActor *p, f32 x, s32 b, s32 c, s32 d, s32 e, s32 f, s32 g, s32 h, s32 i) {
    action(5, p); scalar(x); emit(b); emit(c); emit(d); emit(e); emit(f); emit(g); emit(h); emit(i);
    return k % 2;
}
void func_1505327C(RideActor *p, f32 x, f32 y, s32 a, s32 b) {
    action(6, p); scalar(x); scalar(y); emit(a); emit(b); emit(p->player);
}
void func_15058EA4(RideActor *p, f32 a, f32 b, f32 c, f32 d, f32 e, f32 f) {
    action(7, p); scalar(a); scalar(b); scalar(c); scalar(d); scalar(e); scalar(f);
}
void func_1506B100(s32 a, f32 x, f32 y) { emit(8); emit(a); scalar(x); scalar(y); }
void func_100109D0(RideActor *p) { action(9, p); }
void func_10010FFC(s32 a, s32 b, s32 c, s32 d, s32 e, RideActor *p) {
    action(10, p); emit(a); emit(b); emit(c); emit(d); emit(e);
}
s32 func_100107F8(RideActor *p) { action(11, p); return k % 2; }
void func_10010154(s32 a, RideActor *p, s32 c, s32 d, s32 e) {
    action(12, p); emit(a); emit(c); emit(d); emit(e);
}
void func_1001091C(RideActor *p, s32 n) { action(13, p); emit(n); }
void func_15052490(RideActor *p, u16 yaw, f32 x, f32 y) {
    action(14, p); emit(yaw); scalar(x); scalar(y);
}
void func_150535F4(RideActor *p) { action(15, p); }

static void copy(void *to, const u8 *from) {
    int i;
    for (i = 0; i < 0x32C; i++) ((u8 *)to)[i] = from[i];
}
extern const u8 cases[512][2448];
__asm__(".pushsection .rodata\ncases:\n.incbin \"cases.bin\"\n.popsection");
__attribute__((force_align_arg_pointer)) void _start(void) {
    int i;
    if (sizeof(actor) != 0x32C) __builtin_trap();
    for (k = 0; k < 512; k++) {
        const u8 *args = cases[k] + 3 * 0x32C;
        cursor = trace[k].calls;
        copy(&actor, cases[k]);
        for (i = 0; i < 2; i++) {
            copy(&D_800CC2D0[i], cases[k] + (i+1)*0x32C);
            D_800CC2D0[i].control = control[i];
            control[i][0x4E] = args[i*4];
            control[i][0x4F] = args[i*4+1];
            control[i][0x78] = args[i*4+2];
            control[i][0x11A] = args[i*4+3];
        }
        D_800C3E78 = args[8]; D_800C35EA = args[9]; D_800CC268 = args[10];
        link[6] = args[11]; D_800CC4B4 = 0;
        func_150D7928(&actor);
        copy(&trace[k].state[0], (u8 *)&actor);
        for (i = 0; i < 2; i++) {
            D_800CC2D0[i].control = NULL;
            copy(&trace[k].state[i+1], (u8 *)&D_800CC2D0[i]);
            trace[k].flags[i] = control[i][0x4E];
        }
        trace[k].flags[2] = D_800CC4B4;
    }
    __asm__ volatile("int $0x80" : : "a"(4), "b"(1), "c"(trace), "d"(sizeof(trace)) : "memory");
    __asm__ volatile("int $0x80" : : "a"(1), "b"(0));
}
