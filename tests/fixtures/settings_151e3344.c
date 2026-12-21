#include <ultra64.h>
static u32 trace[1024], used;
static void logWord(u32 x) {
    if (used == 1024)
        __builtin_trap();
    trace[used++] = x;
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

s8 D_800AB64C[68], D_8008FE6C[23], D_8008FE84[23], D_800E0BE0[28], D_800E0A84, D_8008FDE4, D_8008FDE0;
#define D_800E0BE3 D_800E0BE0[3]
s16 D_800E0A82;
s32 D_800BE9E4;
u8 D_8008FE34;
f32 D_8008FE38, D_8008FE3C, D_8008FDE8;
static u8 *strings[128];
u8 **D_800E0BD8 = strings;
static s8 menu[128] __attribute__((aligned(4)));
s8 *D_8008FDD4 = menu;
char D_800AB89C[4], D_800AB8A0[4], D_800AB8A4[4], D_800AB8A8[4], D_800AB8AC[4], D_800AB8B0[4],
    D_800AB8B4[4], D_800AB8B8[4], D_800AB8BC[8];
u8 D_800AB8C4[4], D_800AB8C8[4];
void func_15042E3C(char *p, ...) {
    __builtin_va_list args;
    __builtin_va_start(args, p);
    logWord(0x15042e3c);
    char *formats[] = {D_800AB89C, D_800AB8A0, D_800AB8A4, D_800AB8A8, D_800AB8AC,
                       D_800AB8B0, D_800AB8B4, D_800AB8B8, D_800AB8BC};
    for (int i = 0; i < 9; i++)
        if (p == formats[i]) {
            logWord(0x800ab89c + 4 * i);
            if (i == 3 || i == 5)
                logWord((u32) __builtin_va_arg(args, char *));
            else
                logWord(__builtin_va_arg(args, int));
            if (i == 8)
                logWord((u32) __builtin_va_arg(args, char *));
            __builtin_va_end(args);
            return;
        }
    __builtin_va_end(args);
    logWord((u32)p);
}
void func_1504332C(u8 r, u8 g, u8 b, u8 a) {
    logWord(0x1504332c);
    logWord(r);
    logWord(g);
    logWord(b);
    logWord(a);
}
void func_150432FC(s16 x, s16 y) {
    logWord(0x150432fc);
    logWord(x);
    logWord(y);
}
void func_15042D94(s32 x, s32 y, u8 mode, u8 *p, ...) {
    __builtin_va_list args;
    __builtin_va_start(args, p);
    logWord(0x15042d94);
    logWord(x);
    logWord(y);
    logWord(mode);
    logWord(p == D_800AB8C4 ? 0x800ab8c4 : p == D_800AB8C8 ? 0x800ab8c8 : 0);
    logWord(__builtin_va_arg(args, int));
    __builtin_va_end(args);
}
u16 func_10010F30(s32 a, u16 b, u8 c, s16 d, u8 e) {
    logWord(0x10010f30);
    logWord(a);
    logWord(b);
    logWord(c);
    logWord(d);
    logWord(e);
    return 0;
}
f32 sinf(f32 phase) {
    logWord(0x15047d60);
    logWord(bits(phase));
    return 0.25f;
}
f32 func_150497E0(f32 *points, s32 index, f32 t) {
    logWord(0x150497e0);
    logWord(index);
    logWord(bits(t));
    for (int i = 0; i < 4; i++)
        logWord(bits(points[index + i]));
    return points[index + 1];
}
#include "candidate.h"
void run(void) {
    u32 count, v[13];
    readBytes(&count, 4);
    readBytes(D_800AB64C, 68);
    readBytes(D_8008FE6C, 23);
    readBytes(D_8008FE84, 23);
    for (int i = 0; i < 128; i++)
        strings[i] = (u8 *)(0x110000 + i * 16);
    while (count--) {
        used = 0;
        readBytes(v, 52);
        readBytes(D_800E0BE0, 23);
        D_8008FE34 = v[5];
        *(u16 *)(menu + 32) = v[6];
        D_800BE9E4 = v[7];
        D_800E0A82 = v[8];
        D_800E0A84 = 1;
        D_8008FDE4 = v[9];
        D_8008FDE0 = 0;
        D_8008FE38 = *(f32 *)(v + 10);
        D_8008FE3C = *(f32 *)(v + 11);
        D_8008FDE8 = *(f32 *)(v + 12);
        func_151E3344(v[0], v[1], v[2], v[3], v[4]);
        logWord(D_8008FE34);
        logWord(*(u16 *)(menu + 32));
        logWord(D_800E0A82);
        logWord(D_800E0A84);
        logWord(D_8008FDE4);
        logWord(D_8008FDE0);
        logWord(bits(D_8008FE38));
        logWord(bits(D_8008FE3C));
        logWord(bits(D_8008FDE8));
        emit(trace, used * 4);
        emit(D_800E0BE0, 23);
    }
}
__asm__(".global _start\n_start: andl $-16,%esp\ncall run\nmov $1,%eax\nxor %ebx,%ebx\nint $0x80");
