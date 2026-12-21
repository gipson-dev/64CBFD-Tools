#include <ultra64.h>
#include "structs.h"

struct127 D_800CC2D0[26];
s32 D_800BE9F0;
u8 D_800C3E78, D_800CC27C;
f32 D_800994E8 = 0.4f, D_800994EC = 0.85f, D_800994F0 = -1.9f, D_800994F4 = 2.2f;
f32 D_800994F8 = 1.3f, D_800994FC = 90000.0f, D_80099500 = 0.7f, D_80099504 = 0.1f, D_80099508 = 0.6f;

static struct127 actor;
static union { struct126 state; u8 data[320]; } state;
static u32 logWords[64], pos;
static void push(u32 x) {
    if (pos >= 64) __builtin_trap();
    logWords[pos++] = x;
}
static u32 bits(f32 x) {
    union { f32 f; u32 u; } data = {x};
    return data.u;
}
static void record(u32 id, void *p) {
    if (p != &actor) __builtin_trap();
    push(id);
}
void func_1513783C(u8 *p, u8 channel, s32 context) {
    record(0x1513783C, p); push(channel); push(context);
}
s32 func_1507CD64(struct127 *p, s32 stateId) {
    record(0x1507CD64, p); push(stateId); return 0;
}
void func_15055C88(struct127 *p) { record(0x15055C88, p); }
void func_15060B70(s32 sound, void *p) { record(0x15060B70, p); push(sound); }
void func_15060A9C(s32 sound, struct127 *p) { record(0x15060A9C, p); push(sound); }
void func_1505E650(struct127 *p, u16 anim, f32 rate, f32 a, f32 b, f32 c, s32 flags) {
    record(0x1505E650, p); push(anim); push(bits(rate)); push(bits(a)); push(bits(b)); push(bits(c)); push(flags);
}
void func_15174690(s32 a, s32 b, s32 c, s32 d, s32 e, s32 f, s32 g, s32 h, s32 i) {
    push(0x15174690); push(a); push(b); push(c); push(d); push(e); push(f); push(g); push(h); push(i);
}

#include "candidate.h"

_Static_assert(sizeof(actor) == 812, "actor stride");
extern const u8 cases[];
__asm__(".section .rodata\n.balign 4\ncases: .incbin \"cases.bin\"\n.text");
static const u8 *cursor = cases;
static void readBytes(void *p, u32 n) {
    for (u32 j = 0; j < n; j++) ((u8 *)p)[j] = *cursor++;
}
static void emit(void *p, u32 n) {
    u32 rc = 4;
    __asm__ volatile("int $0x80" : "+a"(rc) : "b"(1), "c"(p), "d"(n) : "memory");
    if (rc != n) __builtin_trap();
}
void run(void) {
    u32 total;
    readBytes(&total, 4);
    while (total--) {
        f32 floorY;
        readBytes(&actor, sizeof(actor));
        readBytes(state.data, 320);
        readBytes(D_800CC2D0, sizeof(actor));
        readBytes(&D_800BE9F0, 4);
        readBytes(&D_800C3E78, 1);
        readBytes(&D_800CC27C, 1);
        readBytes(&floorY, 4);
        actor.unk31C = &state.state;
        pos = 0;
        func_1505A9AC(&actor, floorY);
        if (actor.unk31C != &state.state) __builtin_trap();
        actor.unk31C = 0;
        emit(&actor, sizeof(actor));
        emit(state.data, 320);
        emit(D_800CC2D0, sizeof(actor));
        emit(logWords, pos * 4);
    }
}
__asm__(".global _start\n_start: andl $-16,%esp\ncall run\nmov $1,%eax\nxor %ebx,%ebx\nint $0x80");
