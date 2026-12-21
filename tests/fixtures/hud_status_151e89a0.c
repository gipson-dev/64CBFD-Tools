#include <ultra64.h>
#include "structs.h"

struct127 D_800CC2D0[26];
s32 D_80082FA0, D_800BE9AC;
s8 D_8008FD8C, D_800E0BB0;
u16 D_8008FDBC, D_8008FDC0, D_800E0BCC;
u8 D_8009006C[4], D_80090070[4], D_800ABA90[4][4];
extern u8 D_D10, D_D14, D_D16;
extern Gfx D_80090028;
__asm__(".set D_D10,0xd10\n.set D_D14,0xd14\n.set D_D16,0xd16\n.set D_80090028,0x80090028");

static Gfx list[512];
static struct126 owners[4];
static u32 scores[4], fail, change, out[2048], pos;

static void push(u32 word) {
    if (pos >= 2048) __builtin_trap();
    out[pos++] = word;
}
static u32 cursor(Gfx *p) { return 0x130000 + (u32)((u8 *)p - (u8 *)list); }
s32 func_15086D48(s32 id) {
    push(0x15086D48); push(id); return 0x112200;
}
s32 func_15086CBC(s32 id, f32 *x, f32 *y, f32 *z) {
    push(0x15086CBC); push(id); push(0); push(1); push(2);
    *x = 0; *y = 5; *z = 0; return 0;
}
u32 func_1510D0EC(s32 id, s32 *arg, s32 fmt, s32 zero) {
    push(0x1510D0EC); push(id); push((u32)arg); push(fmt); push(zero);
    D_8008FDC0 ^= change;
    if (fail & (id == 0xD14 ? 1 : id >= 0xD16 ? 2 : 4)) return 0x80000000;
    return 0x80100000u + id * 16;
}
s32 func_150859AC(s16 slot, s16 field) {
    push(0x150859AC); push(slot); push(field);
    D_8008FDC0 ^= change;
    return scores[slot];
}
Gfx *func_151E86E4(Gfx *p, s32 x, s32 y, s32 r, s32 b, s32 tile,
                   s32 s, s32 t, s32 dx, s32 dy) {
    push(0x151E86E4); push(cursor(p)); push(x); push(y); push(r); push(b);
    push(tile); push(s); push(t); push(dx); push(dy);
    D_8008FDC0 ^= change;
    return p + 3;
}
Gfx *func_151E966C(Gfx *p, s32 y, s32 selected, s8 load, u8 refresh) {
    push(0x151E966C); push(cursor(p)); push(y); push(selected); push(load); push(refresh);
    return p + 2;
}
Gfx *func_151E9D18(Gfx *p, s32 y, s32 mode) {
    push(0x151E9D18); push(cursor(p)); push(y); push(mode);
    return p + 2;
}

#include "candidate.h"

extern const u32 cases[];
__asm__(".section .rodata\n.balign 4\ncases: .incbin \"cases.bin\"\n.text");
void run(void) {
    const u32 *p = cases;
    u32 total = *p++;
    for (u32 i = 0; i < 4; i++) D_8009006C[i] = *p++;
    for (u32 i = 0; i < 4; i++) D_80090070[i] = *p++;
    for (u32 i = 0; i < 16; i++) D_800ABA90[i/4][i%4] = *p++;
    while (total--) {
        D_8008FDBC = 0x8123;
        D_800E0BCC = 0xFACE;
        D_8008FDC0 = *p++;
        D_800E0BB0 = *p++;
        D_8008FD8C = *p++;
        D_800BE9AC = *p++;
        D_80082FA0 = *p++;
        s32 alpha = *p++;
        fail = *p++;
        change = *p++;
        for (u32 i = 0; i < 4; i++) scores[i] = *p++;
        for (int i = 0; i < D_8008FD8C; i++) {
            struct127 *actor = &D_800CC2D0[i];
            actor->unk31C = &owners[i];
            actor->unk13C = *p++;
            ((u8 *)&owners[i])[0x128] = *p++;
            ((u8 *)actor)[0x128] = *p++;
            actor->unk2E4 = *p++;
            ((u8 *)&owners[i])[0x75] = *p++;
            actor->x_position = (s32)*p++;
            actor->z_position = (s32)*p++;
        }
        for (u32 i = 0; i < 512; i++) list[i].words.w0 = list[i].words.w1 = 0x55555555;
        pos = 0;
        Gfx *end = func_151E89A0(list, 0, alpha);
        push(cursor(end)); push(D_8008FDBC); push(D_8008FDC0); push(D_800E0BCC);
        for (u32 i = 0; i < 512; i++) {
            push(list[i].words.w0); push(list[i].words.w1);
        }
        u32 left = pos * 4;
        u8 *data = (u8 *)out;
        while (left) {
            s32 rc = 4;
            __asm__ volatile("int $0x80" : "+a"(rc) : "b"(1), "c"(data), "d"(left) : "memory");
            if (rc <= 0) __builtin_trap();
            left -= rc;
            data += rc;
        }
    }
}
__asm__(".global _start\n_start: andl $-16,%esp\ncall run\nmov $1,%eax\nxor %ebx,%ebx\nint $0x80");
