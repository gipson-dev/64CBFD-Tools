/* Exercise the initial ribbon edge across every unsigned phase. */
#include "generated_E1280.c"

static Vtx vertices[16];
static Gfx packets[32];
static u32 eyes[0x9A0 / 4];
u8 *D_800DBFF0 = (u8 *)eyes;
u8 D_80091238[1];
u32 D_800D2C9C;

void func_151D5D60(void *owner, s16 view, s32 size, Vtx **dst, u8 *fresh) {
    *dst = vertices;
}
Gfx *func_15142E24(Gfx *dl, void *p, s32 a, s32 b, s32 c, s32 d,
                   s32 e, u8 f, u8 *g, u8 *h, s32 i) { return dl; }
Gfx *func_15142B7C(Gfx *dl, u32 a, u32 b) { return dl; }
Gfx *func_15142C10(Gfx *dl, s32 a, s32 b, s32 c, s32 d, u8 *e) { return dl; }
Gfx *func_1513F4E4(Gfx *dl, u8 a, u8 *b) { return dl; }
Gfx *func_15142FBC(Gfx *dl, u32 a, u32 b, u8 *c) { return dl; }

int main(void) {
    static ParticleRingRecord150B40E8 points[3];
    static ParticleRingAux150B40E8 profile;
    static ParticleRingOwner150B40E8 owner;
    int i, live;
    owner.records = points;
    owner.aux = &profile;
    owner.capacity = 3;
    owner.count = 2;
    owner.head = 2;
    owner.tail = 0;
    for (live = 0; live < 2; live++) {
        owner.ribbonFlags = live * 2;
        for (i = 0; i < 256; i++) {
            points[live].angle = i;
            points[1 - live].angle = 255 - i;
            vertices[0].v.cn[0] = 0;
            vertices[0].v.tc[0] = vertices[1].v.tc[0] = -1;
            func_150B4710(&owner, packets, 0);
            if (vertices[0].v.tc[0] != (i << 6) || vertices[1].v.tc[0] != (i << 6))
                return 1;
            if (vertices[0].v.tc[1] != 0x43C0 || vertices[1].v.tc[1] != 0x4000)
                return 2;
            if (vertices[0].v.cn[0] != 255)
                return 3;
        }
    }
    return 0;
}

void *memcpy(void *dst, const void *src, unsigned int n) {
    unsigned int i;
    for (i = 0; i < n; i++) ((u8 *)dst)[i] = ((const u8 *)src)[i];
    return dst;
}
float sqrtf(float x) {
    __asm__("fsqrt" : "=t"(x) : "0"(x));
    return x;
}
void _start(void) {
    int status = main();
    __asm__ volatile ("int $0x80" : : "a"(1), "b"(status));
    __builtin_unreachable();
}
