#include <ultra64.h>

typedef struct { u8 pad[32]; u16 actions[5]; } TitleInputView;
static TitleInputView menu;
s8 *D_8008FDD4 = (s8 *)&menu;
s8 D_800E0A96;
u8 D_800E0A94, D_800E0A95, D_800E0B94, D_8008FD74;
u32 D_800E9D00;
s32 D_800BE9E4, D_800E0A88;
s8 D_8008FF00, D_8008FF2C, D_8008FF24, D_8008FF28, D_8008FDB0, D_800BE91B;
s8 D_800AB804[] = {4,9,10,9,5,10,5,14,5};
u8 D_8008FF04, D_8008FF08[27], D_8008FF30, D_800BE3DE, D_800AB810[2];
static u8 *strings[80];
u8 **D_800E0B88 = strings;
static u32 rows[1024][512], *cursor, *limit;
static const u32 *v;
static void emit(u32 n) { if (cursor >= limit) __builtin_trap(); *cursor++ = n; }
s32 func_1509CF28(s32 chapter, u32 *last) {
    emit(1); emit(chapter); *last = 0;
    return chapter != (s32)v[18];
}
s32 func_1509D08C(s32 chapter, s32 index, s32 *first, s32 *second) {
    if (second) __builtin_trap();
    emit(2); emit(chapter); emit(index); *first = index;
    return (v[19+chapter] >> index) & 1;
}
void func_1509D054(void) { emit(3); }
void func_1504332C(u8 a, u8 b, u8 c, u8 d) {
    emit(4); emit(a); emit(b); emit(c); emit(d);
}
void func_15042D94(s32 x, s32 y, u8 style, u8 *text, ...) {
    emit(5); emit(x); emit(y); emit(style);
    if (text == D_800AB810) {
        __builtin_va_list args;
        __builtin_va_start(args, text);
        emit(0x800AB810); emit(__builtin_va_arg(args, int));
        __builtin_va_end(args);
    } else emit((u32)text);
}
u16 func_10010F30(s32 id, u16 vol, u8 pan, s16 a, u8 b) {
    emit(6); emit(id); emit(vol); emit(pan); emit(a); emit(b); return 0;
}
void func_151E30C4(void) {}
#include "chapter_151df574_candidate.inc"

extern const u32 cases[1024][28];
__asm__(".pushsection .rodata\n.balign 4\ncases:\n.incbin \"cases.bin\"\n.popsection");
__attribute__((force_align_arg_pointer)) void _start(void) {
    int k, i;
    for (i = 0; i < 80; i++) strings[i] = (u8 *)(0x40000 + i*16);
    for (i = 0; i < 27; i++) D_8008FF08[i] = i*37 + 17;
    for (k = 0; k < 1024; k++) {
        v = cases[k];
        cursor = rows[k];
        limit = cursor + 496;
        D_8008FF00 = v[0];
        D_8008FF2C = v[1];
        D_800E0A94 = v[2];
        D_800E0A95 = v[3];
        D_800E0A96 = v[4];
        D_800BE3DE = v[5];
        D_8008FF24 = v[6];
        D_8008FF28 = v[7];
        D_8008FDB0 = v[8];
        D_800BE91B = v[9];
        D_8008FF30 = v[10];
        D_8008FF04 = v[11];
        D_800E0B94 = v[12];
        D_8008FD74 = v[13];
        D_800E9D00 = v[14];
        D_800BE9E4 = v[15];
        menu.actions[0] = v[16];
        D_800E0A88 = v[17];
        func_151DF574();
        limit = rows[k]+512;
        cursor = rows[k]+496;
        emit((u8)D_8008FF00);
        emit((u8)D_8008FF2C);
        emit((u8)D_800E0A94);
        emit((u8)D_800E0A95);
        emit((u8)D_800E0A96);
        emit((u8)D_800BE3DE);
        emit((u8)D_8008FF24);
        emit((u8)D_8008FF28);
        emit((u8)D_8008FDB0);
        emit((u8)D_800BE91B);
        emit((u8)D_8008FF30);
        emit((u8)D_8008FF04);
        emit((u8)D_800E0B94);
        emit((u8)D_8008FD74);
        emit(D_800E0A88 == (s32)func_151E30C4 ? 0x151E30C4 : D_800E0A88);
    }
    __asm__ volatile("int $0x80" : : "a"(4), "b"(1), "c"(rows), "d"(sizeof(rows)) : "memory");
    __asm__ volatile("int $0x80" : : "a"(1), "b"(0));
}
