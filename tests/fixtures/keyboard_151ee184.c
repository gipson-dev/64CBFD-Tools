#include <ultra64.h>
#include "variables.h"

typedef struct { u32 *commands, *allocation; s32 textures; } MenuResource151EDF4C;
static MenuResource151EDF4C keys[30], *D_80090138;
static u8 *D_800E0C7C, *strings[200], **D_800E0BD8 = strings;
static s8 D_800E0C80, D_800E0C81, D_800E0C82, D_800E0C83, D_800E0C84;
static u8 D_800E0A95;
static s32 D_800BE9AC;
static u16 menu[20];
static s8 *D_8008FDD4 = (s8 *)menu;
static Mtx D_800E0C38;
u16 D_800BE748[4];
s32 D_800E9D00;
struct127 D_800CC2D0[26], *D_800D154C;
u8 D_800C3E78, D_800ABAD4[2];
f32 D_800ABB04 = -530, D_800ABB08 = 20000;

typedef struct {
    u32 buttons, held, col, row, depth, length, repeats, flags, frame, width, enabled, actor;
    u8 text[64], codes[19][32];
} Case;
extern Case cases[512];
__asm__(".pushsection .data\n.balign 4\ncases:\n.incbin \"cases.bin\"\n.popsection");
static Case *c;
static u32 results[512][232], *out;
static Mtx matrices[2];
static Gfx packets[98];
static int events;
static void event(u32 x) {
    if (events >= 22) __builtin_trap();
    out[events++] = x;
}
void *allocate_memory(s32 n, s32 a, s32 b, s32 d) {
    if (n != 128 || a != 4 || b != 2 || d) __builtin_trap();
    return matrices;
}
u16 func_10010F30(s32 id, u16 volume, u8 pan, s16 a, u8 b) {
    event(id); event(volume);
    return 0;
}
void func_1001263C(s32 id, s32 volume, s32 pan) { event(id); }
s32 func_150ADA20(void) { return c->frame; }
struct127 *func_15083E90(s32 id) { return c->actor ? D_800CC2D0+3 : NULL; }
s32 func_1507BB28(s32 a, s32 id) { event(id); return 0x1234; }
void func_15043E68(Mtx *m, f32 a, f32 b, f32 d, f32 e, f32 f, f32 g) {
    if (m != matrices || a != -30 || b != -10 || d || e != -115 || f != 10 || g != -530)
        __builtin_trap();
}
void func_150A7D00(volatile s16 *m, f32 a, f32 b, f32 z) { event((s32)z); }
void guPerspective(Mtx *m, u16 *n, f32 fovy, f32 aspect, f32 near, f32 far, f32 scale) {
    if (m != &D_800E0C38 || fovy != 50 || aspect != 60.6f || near != 53 || far != 20000 || scale != 1)
        __builtin_trap();
    *n = 77;
}
void func_1504332C(u8 r, u8 g, u8 b, u8 a) { event(((u32)r<<24)|(g<<16)|(b<<8)|a); }
void func_150428D4(u8 *p, s32 *w, s32 *h, s32 *o) { *w = c->width; *h = *o = 0; }
void func_15042D94(s32 x, s32 y, u8 mode, u8 *p, ...) {
    if (y != 180 || mode != 128) __builtin_trap();
    event(x); event(p == D_800ABAD4);
}
#include "keyboard.h"

__attribute__((force_align_arg_pointer)) void _start(void) {
    int i, k;
    for (i = 0; i < 30; i++) keys[i].commands = (u32 *)(0x6000000+i*16);
    strings[165] = (u8 *)"BAD";
    for (k = 0; k < 512; k++) {
        struct127 *actor = &D_800CC2D0[3];
        c = cases+k;
        out = results[k];
        events = 8;
        for (i = 0; i < 19; i++) strings[144+i] = c->codes[i];
        D_80090138 = c->enabled ? keys : NULL;
        D_800E0C7C = c->text;
        menu[16] = c->buttons;
        D_800BE748[0] = c->held;
        D_800E0C80 = c->col;
        D_800E0C81 = c->row;
        D_800E0C82 = c->depth;
        D_800E0C83 = c->length;
        D_800E0C84 = c->repeats;
        D_800E9D00 = c->flags;
        D_800BE9AC = c->frame;
        D_800E0A95 = c->frame & 255;
        D_800C3E78 = 0;
        D_800D154C = NULL;
        actor->unk21C = 1;
        actor->unk218 = NULL;
        actor->unk232 = 0;
        packets[97].words.w0 = 123;
        out[0] = func_151EE184(packets) - packets;
        if (packets[97].words.w0 != 123) __builtin_trap();
        out[1] = ((u32)(u8)D_800E0C80<<24)|((u8)D_800E0C81<<16)|((u8)D_800E0C82<<8)|(u8)D_800E0C83;
        out[2] = (u8)D_800E0C84;
        out[3] = D_800E9D00;
        out[4] = D_800C3E78;
        out[5] = (actor->unk232<<16)|actor->unk21C;
        out[6] = (u32)actor->unk218;
        out[7] = D_800D154C == actor;
        for (i = 0; i < 64; i++) ((u8 *)(out+22))[i] = c->text[i];
        for (i = 0; i < (int)out[0]; i++) {
            u32 value = packets[i].words.w1;
            if (value == (u32)&D_800E0C38) value = 0x800E0C38;
            if (value == (u32)matrices) value = 0x30000;
            if (value == (u32)(matrices+1)) value = 0x30040;
            out[38+i*2] = packets[i].words.w0;
            out[39+i*2] = value;
        }
    }
    __asm__ volatile("int $0x80" : : "a"(4), "b"(1), "c"(results), "d"(sizeof(results)) : "memory");
    __asm__ volatile("int $0x80" : : "a"(1), "b"(0));
}
