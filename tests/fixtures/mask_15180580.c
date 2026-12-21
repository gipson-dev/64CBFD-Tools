#include <ultra64.h>
#include "viewport.h"
static OverlayViewport1AC2F0 views[4];
#define OVERLAY_VIEWS_1AC2F0 views
f32 D_800DDDE8[4][2], D_800DDDC8[4];
u8 D_800DDE1C[4], D_800DDE40, D_800C35EA, D_800DDD78[4];
f32 *D_800DDE44, *D_800DDE48, *D_800DDE4C;
s32 D_80090298[] = {3929, 1968, 4417, 4414, 4415, 4416};
__asm__(".globl D_8008D018\n.set D_8008D018,0x8008D018");
u32 func_1510D0EC(s32 id, s32 *p, s32 a, s32 b) {
    if (p || a != 3 || b) __builtin_trap();
    return 0x06000000 + id * 16;
}
#include "overlay.h"

typedef struct {
    f32 dx, dy, amount, percent, x, y;
    int view, mode, frame, override, state;
} Case;
extern Case cases[512];
__asm__(".pushsection .data\n.balign 4\ncases:\n.incbin \"cases.bin\"\n.popsection");
static struct {
    int count, frame;
    f32 dx, dy;
    Gfx packets[130];
} rows[512];

__attribute__((force_align_arg_pointer)) void _start(void) {
    int k;
    for (k = 0; k < 512; k++) {
        Case *c = &cases[k];
        int i = c->view;
        Gfx *start = &rows[k].packets[1];
        views[0].width = 320;
        views[0].height = 240;
        views[i].extentX = i ? 80 : 160;
        views[i].extentY = i ? 60 : 120;
        views[i].right = 2 * views[i].extentX - 1;
        views[i].bottom = 2 * views[i].extentY - 1;
        D_800DDDE8[i][0] = c->dx;
        D_800DDDE8[i][1] = c->dy;
        D_800DDDC8[i] = c->amount;
        D_800DDE44 = &c->percent;
        D_800DDE48 = &c->x;
        D_800DDE4C = &c->y;
        D_800DDE1C[i] = c->mode;
        D_800DDD78[i] = c->frame;
        D_800DDE40 = c->override;
        D_800C35EA = c->state;
        rows[k].count = func_15180580(start, i) - start;
        rows[k].frame = D_800DDD78[i];
        rows[k].dx = D_800DDDE8[i][0];
        rows[k].dy = D_800DDDE8[i][1];
    }
    __asm__ volatile("int $0x80" : : "a"(4), "b"(1), "c"(rows), "d"(sizeof(rows)) : "memory");
    __asm__ volatile("int $0x80" : : "a"(1), "b"(0));
}
