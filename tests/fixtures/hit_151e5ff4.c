#include <ultra64.h>
#include "structs.h"

static union {
    struct126 fields;
    u8 bytes[0x1B0];
} controls[6];
struct127 D_800CC2D0[6];
s8 D_8008FD8C, D_8008FD90, D_800E0BB8[16], D_800E0C00[6];
u16 D_8008FDBC;
static s16 stats[80];
s8 *D_8008FDD4 = (s8 *)stats;
static u32 rows[4096][128], *cursor, randomValue;

static void emit(u32 n) { *cursor++ = n; }
s32 func_150ADA20(void) { emit(1); return randomValue; }
void func_15085710(s16 team, s16 field, s32 n) {
    emit(2); emit(team); emit(field); emit(n);
}
s32 func_1000F568(s32 first, u32 count) {
    emit(3); emit(first); emit(count);
    return first + count - 1;
}
void func_10010558(u16 id, struct127 *p, s32 volume, s16 near, u16 far, s32 delay) {
    emit(4); emit(id); emit(p - D_800CC2D0); emit(volume); emit(near); emit(far); emit(delay);
}
void func_10010630(u16 id, struct127 *p, s32 volume, s16 near, u16 far) {
    emit(5); emit(id); emit(p - D_800CC2D0); emit(volume); emit(near); emit(far);
}
#include "hit.h"

extern const u8 cases[4096][18];
__asm__(".pushsection .rodata\ncases:\n.incbin \"cases.bin\"\n.popsection");

__attribute__((force_align_arg_pointer)) void _start(void) {
    int k, i;
    if (sizeof(struct127) != 0x32C) __builtin_trap();
    for (k = 0; k < 4096; k++) {
        const u8 *v = cases[k];
        int player = v[0], target = v[1], source = v[2];
        cursor = rows[k];
        D_8008FD8C = 4;
        D_8008FD90 = v[3];
        D_8008FDBC = v[4] ? 0x200 : 0;
        randomValue = v[5];
        for (i = 0; i < 6; i++) {
            D_800E0C00[i] = (v[6] >> i) & 1;
            D_800CC2D0[i].unk31C = &controls[i].fields;
            D_800CC2D0[i].health = 3;
            controls[i].bytes[0xAF] = 9;
            controls[i].bytes[0x1AC] = 0;
        }
        for (i = 0; i < 16; i++) D_800E0BB8[i] = -1;
        for (i = 0; i < 80; i++) stats[i] = i % 7;
        stats[0x46/2 + player] = 9998 + v[7];
        stats[0x70/2 + target*6] = v[8];
        D_800CC2D0[source].interaction_state = v[9];
        D_800CC2D0[source].unk124 = v[10];
        D_800CC2D0[source].unk278 = v[11];
        D_800CC2D0[player].id = v[12];
        D_800CC2D0[player].health = v[13];
        controls[player].fields.unk78 = 0x23;
        D_800CC2D0[target].id = v[14];
        D_800CC2D0[target].health = v[15];
        controls[target].fields.unk78 = v[16] & 0x3F;
        controls[target].bytes[0x1AC] = !!(v[16] & 64);
        if (v[16] & 128) D_800CC2D0[target].unk31C = NULL;
        func_151E5FF4(&D_800CC2D0[source], &D_800CC2D0[target], v[17]);
        cursor = rows[k]+24;
        for (i = 0; i < 80; i++) emit((u16)stats[i]);
        for (i = 0; i < 16; i++) emit((u8)D_800E0BB8[i]);
        for (i = 0; i < 6; i++) emit(controls[i].bytes[0xAF]);
    }
    __asm__ volatile("int $0x80" : : "a"(4), "b"(1), "c"(rows), "d"(sizeof(rows)) : "memory");
    __asm__ volatile("int $0x80" : : "a"(1), "b"(0));
}
