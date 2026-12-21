#include <ultra64.h>
#include "structs.h"
typedef struct {
    u32 flags, value;
} TextSegmentSource;
typedef struct TextClampRecord TextClampRecord;
extern struct108 *D_800DBFF0;
extern u8 D_800CC4B3[];
void func_1516972C(struct102 *);
void func_1516CC58(TextClampRecord *);
void func_150428D4(u8 *, s32 *, s32 *, s32 *);
u8 *func_1516C878(TextSegmentSource *, s32, s16);
#include "candidate.h"

_Static_assert(sizeof(WindowTick) == 116 && sizeof(WindowScript) == 48, "record layouts");
extern u32 cases[];
__asm__(".section .rodata\n.balign 4\ncases: .incbin \"cases.bin\"\n.text");
u8 arena[0x16000] __attribute__((section(".arena")));
u8 globals[0x40000] __attribute__((section(".globals")));
#define PLACE(label) __asm__(".globl D_" #label "\n.set D_" #label ",0x" #label)
PLACE(800DBFF0);
PLACE(800C35EA);
PLACE(800BE9A0);
PLACE(800BE9A4);
PLACE(800A6D58);
PLACE(800BE710);
PLACE(800D1994);
PLACE(800CC4B3);
static u32 k, pos, out[2048];
static void push(u32 x) { out[pos++] = x; }
static u32 bits(f32 x) {
    union {
        f32 f;
        u32 u;
    } v = {x};
    return v.u;
}

void func_1516972C(struct102 *o) {
    WindowTick *w = (WindowTick *)o;
    push(0x1516972c);
    push((u32)o);
    push(w->request->flags);
    push(w->request->count);
}
void func_1516CC58(TextClampRecord *o) {
    WindowTick *w = (WindowTick *)o;
    push(0x1516cc58);
    push((u32)o);
    push(bits(w->scale));
    push(w->state);
    w->x = 123.5f;
}
void func_150428D4(u8 *t, s32 *w, s32 *h, s32 *extra) {
    push(0x150428d4);
    push((u32)t);
    *w = 117;
    *h = 23;
    *extra = 9;
}
u8 *func_1516C878(TextSegmentSource *s, s32 index, s16 bank) {
    push(0x1516c878);
    push((u32)s);
    push(index);
    push(bank);
    return (u8 *)(0x27000 + index * 16);
}
s32 func_151F2CDC(void) {
    push(0x151f2cdc);
    push(k % 2);
    return k % 2;
}
static void notify(WindowScript *s, s32 page, s32 state) {
    push(0x15001000);
    push((u32)s);
    push(page);
    push(state);
    push(s->flags);
    if (k % 7 == 0)
        s->flags |= 0x100;
}
void run(void) {
    u32 *p = cases, total = *p++;
    for (k = 0; k < total; k++) {
        for (u32 i = 0; i < 0x2000; i++)
            arena[i] = 0;
        while (*p) {
            u8 *dst = (u8 *)*p++;
            u32 size = *p++;
            for (u32 j = 0; j < size; j++)
                dst[j] = ((u8 *)p)[j];
            p += (size + 3) / 4;
        }
        p++;
        pos = 0;
        WindowTick *w = (WindowTick *)arena;
        WindowScript *s = w->request;
        if (s->notify)
            s->notify = notify;
        func_1516AA70(w);
        if (s->notify)
            s->notify = (void (*)(WindowScript *, s32, s32))0x15001000;
        for (u32 i = 0; i < 29; i++)
            push(((u32 *)arena)[i]);
        for (u32 i = 0; i < 12; i++)
            push(((u32 *)s)[i]);
        push(*(u16 *)(arena + 0x26cc));
        push(D_800D1994);
        for (u32 i = 0; i < 4; i++)
            push(D_800CC4B3[i * 812]);
        u32 rc = 4;
        __asm__ volatile("int $0x80" : "+a"(rc) : "b"(1), "c"(out), "d"(pos * 4) : "memory");
        if (rc != pos * 4)
            __builtin_trap();
    }
}
__asm__(".global _start\n_start: andl $-16,%esp\ncall run\nmov $1,%eax\nxor %ebx,%ebx\nint $0x80");
