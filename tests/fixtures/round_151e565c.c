#include <ultra64.h>
#include "structs.h"

static const int cases[][49] = {
#include "cases.h"
};
static unsigned char trace[sizeof(cases) / sizeof(cases[0]) * 2][64];
static unsigned char *call;
static int k;
s8 D_8008FDC8, D_8008FD8C, D_8008FD90, D_8008FD94, D_8008FD70;
s8 D_800E0BE0[28], D_800E0BB0, D_800E0BE6, D_800E0C20;
s8 D_800E0AA9, D_800E0AAA, D_800E0AB0[16], D_800E0AC0[16], D_80087270[4];
u16 D_800D18A0, D_8008FDC0;
u8 D_800E0AA8, D_800BE618;
s32 D_8008FD78, D_80082FA0;
static s16 settings[48], penalties[16];
#define D_800E0AD0 ((s8 *)penalties)
static s8 race[4 * 132];
s8 *D_8008FDD4 = (s8 *)settings, *D_800872A0 = race;
struct127 D_800CC2D0[4];
static __typeof__(*D_800CC2D0[0].unk31C) stats[4];

s32 func_150859AC(s16 a, s16 b) {
    *call++ = a;
    *call++ = b;
    return (k + a * b) % 11;
}

void func_150432FC(s16 a, s16 b) {
    *call++ = a;
    *call++ = b;
}

#include "candidate.h"

__attribute__((force_align_arg_pointer)) void _start(void) {
    int i, f;
    for (k = 0; k < (int)(sizeof(cases) / sizeof(cases[0])); k++) {
        const int *row = cases[k];
        D_8008FDC8 = row[0];
        D_8008FD8C = D_8008FD90 = row[1];
        D_800E0BB0 = row[2];
        D_8008FDD4[0x42] = row[3];
        D_800E0BE0[3] = row[4];
        D_8008FD78 = row[5];
        D_800E0BE6 = D_800E0BE0[6] = row[6];
        D_800E0BE0[4] = row[7];
        D_800E0BE0[18] = row[8];
        D_800E0AA8 = row[9];
        D_800D18A0 = row[10];
        D_8008FD70 = row[11];
        D_800BE618 = row[12];
        D_8008FD94 = row[13];
        D_8008FDC0 = row[14] * 128;
        D_800E0C20 = row[15];
        D_80082FA0 = row[16];
        D_800E0AA9 = 4;
        D_800E0AAA = 3;
        for (i = 0; i < 16; i++) {
            D_800E0AB0[i] = -1;
            D_800E0AC0[i] = 99;
        }
        for (i = 0; i < 4; i++) {
            const int *p = row + 17 + 8 * i;
            ((u8 *)&D_800CC2D0[i])[0x128] = p[0];
            D_80087270[i] = p[1];
            settings[35 + i] = p[2];
            penalties[i] = p[3];
            D_800CC2D0[i].unk31C = &stats[i];
            stats[i].unk1AA = p[4];
            D_800E0AB0[i] = p[5];
            race[132 * i + 42] = p[6];
            race[132 * i + 41] = p[7];
        }
        for (f = 0; f < 2; f++) {
            unsigned char *out = trace[k * 2 + f];
            call = out + 38;
            out[0] = func_151E565C();
            out[37] = call - (out + 38);
            out[1] = D_800E0C20;
            out[2] = D_800E0AA8;
            out[3] = D_800E0AA9;
            out[4] = D_800E0AAA;
            for (i = 0; i < 16; i++) {
                out[5 + i] = D_800E0AB0[i];
                out[21 + i] = D_800E0AC0[i];
            }
        }
    }
    __asm__ volatile("int $0x80" : : "a"(4), "b"(1), "c"(trace), "d"(sizeof(trace)) : "memory");
    __asm__ volatile("int $0x80" : : "a"(1), "b"(0));
}
