#include <ultra64.h>

typedef struct {
    u8 pad[12];
    f32 extentX, extentY;
    u8 rest[364];
} TestViewport;

static TestViewport views[4];
static f32 D_800DDDE8[4][2];
#define OVERLAY_VIEWS_1AC2F0 views
#include "overlay.h"

typedef struct {
    f32 ex, ey, dx, dy, gapX, gapY;
    int texture, size, view;
} Case;

extern const Case cases[1024];
__asm__(".pushsection .rodata\n.balign 4\ncases:\n.incbin \"cases.bin\"\n.popsection");
static Gfx rows[1024][14];

__attribute__((force_align_arg_pointer)) void _start(void) {
    int k;
    for (k = 0; k < 1024; k++) {
        const Case *c = &cases[k];
        int i = c->view;
        Gfx *start = &rows[k][1];
        views[i].extentX = c->ex;
        views[i].extentY = c->ey;
        D_800DDDE8[i][0] = c->dx;
        D_800DDDE8[i][1] = c->dy;
        rows[k][0].words.w1 = rows[k][13].words.w0 = 0x12345678;
        if (func_1517FB9C(start, c->size, c->texture, c->gapX, c->gapY, i) != start + 12)
            __builtin_trap();
    }
    __asm__ volatile("int $0x80" : : "a"(4), "b"(1), "c"(rows), "d"(sizeof(rows)) : "memory");
    __asm__ volatile("int $0x80" : : "a"(1), "b"(0));
}
