#include <ultra64.h>
#include "structs.h"
static u32 scenario, pos, events[16000];
static u8 state[128] __attribute__((aligned(4))), records[1024] __attribute__((aligned(4)));
u8 D_800CC2D0[25 * 812] __attribute__((aligned(4)));
s32 D_800BE9E4;
f32 D_800BE9A4;
s32 func_150ADA20(void);
f32 func_150ADA68(void);
#include "candidate.h"
OwnerEffectVector150F802C D_800A5480 = {1, -2, 3};
static void logWord(u32 v) {
    if (pos >= 16000)
        __builtin_trap();
    events[pos++] = v;
}
static u32 bits(f32 v) {
    union {
        f32 f;
        u32 n;
    } x = {v};
    return x.n;
}
static void packet(void *p, const char *layout) {
    u8 *q = p;
    for (; *layout; layout++) {
        switch (*layout) {
        case 'I':
            logWord(*(u32 *)q);
            q += 4;
            break;
        case 'H':
            logWord(*(u16 *)q);
            q += 2;
            break;
        case 'B':
            logWord(*q++);
            break;
        default:
            q++;
        }
    }
}
s32 func_150ADA20(void) {
    logWord(1);
    return (scenario + pos) * 2654435761U;
}
f32 func_150ADA68(void) {
    logWord(2);
    return ((scenario + pos) % 4) * 0.25f;
}
u16 func_10010F88(s32 a, u16 b, s16 c, u8 d, s32 e, s16 f, s16 g, s16 h, s16 i, s16 j) {
    logWord(3);
    logWord(a);
    logWord(b);
    logWord(c);
    logWord(d);
    logWord(e);
    logWord(f);
    logWord(g);
    logWord(h);
    logWord(i);
    logWord(j);
    return 0;
}
void func_15164F0C(u8 a, u8 b, s32 c, u8 d, s32 e) {
    logWord(4);
    logWord(a);
    logWord(b);
    logWord(c);
    logWord(d);
    logWord(e);
}
s32 func_151D8868(void *p, s32 b, s32 c, s32 d) {
    logWord(5);
    logWord(b);
    logWord(c);
    logWord(d);
    packet(p, "BxHBBB");
    return 0;
}
void func_15143874(s16 a, f32 b, f32 *c, f32 *d) {
    logWord(6);
    logWord(a);
    logWord(bits(b));
    *c = 12;
    *d = -24;
}
void func_151C329C(f32 *p, s32 a, s32 b) {
    logWord(7);
    logWord(a);
    logWord(b);
    packet(p, "III");
}
void func_15143794(s16 a, s16 b, f32 c, f32 *d) {
    logWord(8);
    logWord(a);
    logWord(b);
    logWord(bits(c));
    d[0] = 7;
    d[1] = 8;
    d[2] = 9;
}
void *func_1513264C(u8 *p, s32 b, s32 c, ExtendedState15F680 *d, s32 e, u8 f, s32 g) {
    logWord(9);
    logWord(b);
    logWord(c);
    logWord((u32)d);
    logWord(e);
    logWord(f);
    logWord(g);
    packet(p, "IIIIIIIIIIIIIIIIIIIIIHHBxxxIBBBBBBBBBxBxIBxHHxxI");
    return NULL;
}
void *func_15130280(void *p, u8 b, void *c, s32 d, u8 e, s32 f) {
    logWord(10);
    logWord(b);
    logWord((u32)c);
    logWord(d);
    logWord(e);
    logWord(f);
    packet(p, "IIHHIIBBBBBBBBxBHHHIIIIIIIIIIIIIIIBBBBBBBxHxxI");
    return NULL;
}
void *func_151DB5D0(u8 a, const struct17 *b, const struct17 *c, f32 d, f32 e, f32 f, f32 g, s16 h, u8 i,
                    s16 j, s16 k, u8 l, u8 m, s32 n) {
    logWord(11);
    logWord(a);
    logWord(bits(d));
    logWord(bits(e));
    logWord(bits(f));
    logWord(bits(g));
    logWord(h);
    logWord(i);
    logWord(j);
    logWord(k);
    logWord(l);
    logWord(m);
    logWord(n);
    packet((void *)b, "III");
    packet((void *)c, "III");
    return NULL;
}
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
    for (scenario = 0; scenario < total; scenario++) {
        readBytes(state, 128);
        readBytes(records, 1024);
        readBytes(D_800CC2D0, sizeof D_800CC2D0);
        readBytes(&D_800BE9E4, 4);
        readBytes(&D_800BE9A4, 4);
        for (int j = 0; j < 8; j++)
            *(u8 **)(state + 52 + j * 4) = records + j * 128;
        pos = 0;
        func_150F892C((struct260 *)state);
        for (int j = 0; j < 8; j++)
            *(u32 *)(state + 52 + j * 4) = 0x120000 + j * 128;
        emit(state, 128);
        emit(records, 1024);
        emit(events, pos * 4);
    }
}
__asm__(".global _start\n_start: andl $-16,%esp\ncall run\nmov $1,%eax\nxor %ebx,%ebx\nint $0x80");