#include <ultra64.h>
#include <stdarg.h>
typedef void struct131;
typedef void BoundsRecord;
u16 D_800BE2A0, D_800BE2A2, D_800BE2A4;
s32 D_800DBEF0, *D_800DBEF8;
s8 *D_800DBEFC;
struct131 *D_800DBEF4;
u8 D_800DBF00, D_800DBF88;
void func_15004AAC(BoundsRecord *, s32);
s32 func_15004BF0(s32);
u32 func_1502B7F0(void **, u32, ...);
#include "candidate.h"
_Static_assert(sizeof(LoadedSceneRecord) == 160 && sizeof(ScenePlacement) == 68 &&
                   sizeof(SceneGeometry) == 40,
               "layout");
SceneModelInfo D_800A26C0[114];
SceneAction D_80088C90[67];
ResidentModel residents[114], *D_800B0E50 = residents;
s32 D_800DBF98, *D_800DBF94, *D_800DBED0[4];
Mtx *D_800DBEE0, *D_800DBEE4;
__asm__(".data\n.align 4\ncases: .incbin \"cases.bin\"\n.text");
extern u32 cases[];
u8 arena[0x50000] __attribute__((section(".arena")));
static u32 out[2048], pos, events, cursor, numassets, n, m, k;
static void push(u32 v) {
    if (pos >= 2048)
        __builtin_trap();
    out[pos++] = v;
}
static void event(u32 pc) {
    events++;
    push(pc);
}
static SceneGeometry *geometry(u32 a, u32 num) {
    SceneGeometry *g = (SceneGeometry *)a;
    u32 size = (num % 4) * 16;
    g->commands = (s8 *)(a + 40 + size);
    g->end = a + 40 + size + 24;
    g->material = num + 321;
    for (u32 i = 0; i < size; i++)
        ((u8 *)(g + 1))[i] = i + num;
    return g;
}
u32 func_1502B7F0(void **p, u32 depth, ...) {
    va_list ap;
    va_start(ap, depth);
    event(0x1502b7f0);
    push(depth);
    push(va_arg(ap, int));
    push(va_arg(ap, int));
    push(depth == 3 ? va_arg(ap, int) : 0);
    va_end(ap);
    *p = (void *)(depth == 2 ? 0x20000 : 0x22000);
    return 68 * (depth == 2 ? n : m);
}
s32 allocate_memory(s32 a, s32 b, s32 c, s32 e) {
    event(0x10003c40);
    push(a);
    push(b);
    push(c);
    push(e);
    if (k % 16 == 1)
        return 0;
    u32 result = cursor;
    cursor += ((a + 15) / 16 + 1) * 16;
    if (cursor > 0x70000)
        __builtin_trap();
    return result;
}
void *func_1502B6BC(s32 *p, s32 b, s32 *c, s32 e, ...) {
    va_list ap;
    va_start(ap, e);
    event(0x1502b6bc);
    push(b);
    push((u32)c);
    push(e);
    push(va_arg(ap, int));
    int g = va_arg(ap, int);
    push(g);
    va_end(ap);
    *p = 128;
    return geometry(0x30000 + 256 * numassets++, g);
}
s32 func_15004BF0(s32 a) {
    event(0x15004bf0);
    push(a);
    return 100 + events;
}
void func_15004AAC(BoundsRecord *a, s32 b) {
    event(0x15004aac);
    push((u32)a);
    push(b);
}
void func_15004CE0(s8 *a, s32 b) {
    event(0x15004ce0);
    push((u32)a);
    push(b);
}
s32 func_1510CE60(void *a, s32 b, s32 c, s32 e, s32 *p) {
    event(0x1510ce60);
    push((u32)a);
    push(b);
    push(c);
    push(e);
    push((u32)p);
    return 0;
}
void run(void) {
    u32 *p = cases, total = *p++;
    for (u32 i = 0; i < 67; i++)
        D_80088C90[i] =
            (SceneAction){i == 0 || i == 22 ? 0 : 0x15040000 + i * 4, 0x15050000 + i * 4, i + 260};
    for (k = 0; k < total; k++) {
        for (u32 j = 0; j < sizeof(arena); j++)
            arena[j] = 0;
        pos = 1;
        events = numassets = 0;
        cursor = 0x60000;
        n = *p++;
        m = *p++;
        for (u32 j = 0; j < n + m; j++) {
            u32 *dst = (u32 *)(j < n ? 0x20000 + j * 68 : 0x22000 + (j - n) * 68);
            for (int t = 0; t < 17; t++)
                dst[t] = *p++;
        }
        for (u32 j = 0; j < 4; j++) {
            u32 i = j == 3 ? 113 : j;
            residents[i].geometry = geometry(0x40000 + i * 256, i);
            D_800A26C0[i] = (SceneModelInfo){31, 45, -2, 33, 1500, 94, 8 + i % 2, 1030};
            D_800DBED0[j] = (s32 *)0x99999999;
        }
        D_800DBEE0 = D_800DBEE4 = (Mtx *)0x99999999;
        D_800DBEF8 = D_800DBF94 = (s32 *)0x99999999;
        D_800DBEFC = (s8 *)0x99999999;
        D_800BE2A0 = D_800BE2A2 = D_800BE2A4 = 0x1212;
        func_150039E0(k % 32, 1);
        for (int j = 0; j < 4; j++)
            push((u32)D_800DBED0[j]);
        push((u32)D_800DBEE0);
        push((u32)D_800DBEE4);
        push(D_800DBEF0);
        push((u32)D_800DBEF4);
        push((u32)D_800DBEF8);
        push((u32)D_800DBEFC);
        push(D_800DBF00);
        push(D_800DBF88);
        push((u32)D_800DBF94);
        push(D_800DBF98);
        push(D_800BE2A0);
        push(D_800BE2A2);
        push(D_800BE2A4);
        for (u32 j = 0x60000; j < cursor; j += 4)
            push(*(u32 *)j);
        out[0] = pos;
        u32 rc = 4;
        __asm__ volatile("int $0x80" : "+a"(rc) : "b"(1), "c"(out), "d"(pos * 4) : "memory");
        if (rc != pos * 4)
            __builtin_trap();
    }
}
__asm__(".global _start\n_start: andl $-16,%esp\ncall run\nmov $1,%eax\nxor %ebx,%ebx\nint $0x80");
