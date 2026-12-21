#include <ultra64.h>
#include "pause_state.h"
static s8 menu[64];
s8 *D_8008FDD4 = menu;
OSContPad D_800BE918[4];
u16 D_800BE930[4];
OSIoMesg D_800388E0;
OSMesgQueue gMessageQueue[3];
u8 D_800AB7D4[8], D_800AB7DC[4], D_800AB7E0[4], D_800AB7E4[4], D_800AB7F8[4], D_800AB7FC[4];
char D_800AB7E8[4], D_800AB7EC[4], D_800AB7F0[4], D_800AB7F4[4];
s8 D_80087270[4];
extern const u32 cases[1024][64];
__asm__(".pushsection .rodata\n.balign 4\ncases:\n.incbin \"cases.bin\"\n.popsection");
static const u32 *c;
static u32 rows[1024][128], *out;
static int cursor;
static void event(u32 x) {
    if (cursor >= 128) __builtin_trap();
    out[cursor++] = x;
}
void func_151DDBA0(void) {}
void func_151E2834(void) {}
s32 func_151DDB94(s32 x) { return ~x; }
s32 func_1517EFDC(void) { event(1); return c[62]; }
void func_15007718(s32 x) { event(2); event(x); }
s32 func_150ADA20(void) { event(3); return 0x1234567; }
u16 func_10010F30(s32 id, u16 volume, u8 pan, s16 a, u8 b) {
    event(4); event(id); event(volume); event(pan); event(a); event(b);
    return 0;
}
void func_1504332C(u8 r, u8 g, u8 b, u8 a) {
    event(5); event(r); event(g); event(b); event(a);
}
void func_150432FC(s16 x, s16 y) { event(6); event(x); event(y); }
void func_15042E3C(char *fmt, ...) {
    __builtin_va_list ap;
    event(7);
    event(fmt == D_800AB7E8 ? 0xB7E8 : fmt == D_800AB7EC ? 0xB7EC :
          fmt == D_800AB7F0 ? 0xB7F0 : 0xB7F4);
    __builtin_va_start(ap, fmt);
    event(__builtin_va_arg(ap, int));
    __builtin_va_end(ap);
}
void func_15042D94(s32 x, s32 y, u8 mode, u8 *fmt, ...) {
    __builtin_va_list ap;
    event(8); event(x); event(y); event(mode);
    event(fmt == D_800AB7D4 ? 0xB7D4 : fmt == D_800AB7DC ? 0xB7DC :
          fmt == D_800AB7E0 ? 0xB7E0 : fmt == D_800AB7E4 ? 0xB7E4 :
          fmt == D_800AB7F8 ? 0xB7F8 : 0xB7FC);
    __builtin_va_start(ap, fmt);
    event(__builtin_va_arg(ap, int));
    if (fmt == D_800AB7D4) event(__builtin_va_arg(ap, int));
    __builtin_va_end(ap);
}
void osWritebackDCache(void *p, s32 n) { event(9); event(n); }
void osInvalDCache(void *p, s32 n) { event(10); event(n); }
s32 osRecvMesg(OSMesgQueue *q, OSMesg *m, s32 f) {
    if (q != gMessageQueue || m || f != OS_MESG_BLOCK) __builtin_trap();
    event(11);
    return 0;
}
s32 osPiStartDma(OSIoMesg *io, s32 pri, s32 dir, u32 addr, void *p, u32 n, OSMesgQueue *q) {
    if (io != &D_800388E0 || pri || dir != OS_READ || q != gMessageQueue) __builtin_trap();
    event(12); event(addr); event(n);
    if (n == 16) {
        if ((u32)p & 15) __builtin_trap();
        ((u32 *)p)[0] = 0x6E5F923A + c[63];
        ((u32 *)p)[1] = 0xFB0BE5F6;
    } else {
        /* Record the fallback transfer without touching the destination. */
        event((u32)p);
    }
    return 0;
}
#include "pause.h"

__attribute__((force_align_arg_pointer)) void _start(void) {
    int k, i;
    for (k = 0; k < 1024; k++) {
        c = cases[k];
        out = rows[k];
        cursor = 48;
        for (i = 0; i < 4; i++) {
            D_800BE930[i] = c[48+i];
            D_800BE918[i].stick_x = c[52+i];
            D_800BE918[i].stick_y = c[56+i];
        }
        D_80087270[0] = 1;
        menu[63] = 0;
        load_state(c);
        func_151DDC20();
        if (D_800E0A88 == (s32)func_151DDBA0) D_800E0A88 = 0x151DDBA0;
        if (D_800E0A88 == (s32)func_151E2834) D_800E0A88 = 0x151E2834;
        save_state(out);
        out[46] = D_80087270[0];
        out[47] = menu[63];
    }
    __asm__ volatile("int $0x80" : : "a"(4), "b"(1), "c"(rows), "d"(sizeof(rows)) : "memory");
    __asm__ volatile("int $0x80" : : "a"(1), "b"(0));
}
