#include <ultra64.h>
#include "structs.h"
#include "effect.h"

struct127 D_800CC2D0[4];
s32 D_800A4AA0;
f32 D_800A2250 = 1;
f32 D_800A2254 = 2;
f32 D_800A2258 = 3;
f32 D_800A225C = 4;
f32 D_800A2260 = 5;
f32 D_800A2264 = 6;
f32 D_800A2268 = 7;
f32 D_800A226C = 8;
f32 D_800A2270 = 9;
f32 D_800A2274 = 10;
f32 D_800A2278 = 11;
f32 D_800A227C = 12;
f32 D_800A2280 = 13;
f32 D_800A2284 = 14;
static u32 pool[6][256], camera[256], k, slot, bits, draws;
static u32 buffer[1024], used;

static void put(u32 n) { buffer[used++] = n; }
static void record(const void *ptr, u32 size) {
    const u8 *p = ptr;
    u8 *dest = (u8 *)&buffer[used];
    for (u32 i = 0; i < size; ++i) dest[i] = p[i];
    used += (size+3)/4;
}
static void *alloc(void) {
    u32 i = slot++;
    return k & (1u << i) ? NULL : pool[i];
}
static u32 id(void *p) {
    return p ? 0x50000 + (u32)p - (u32)pool : 0;
}
void *memcpy(void *to, const void *from, u32 n) {
    put(0x10022EC0); put(id(to)); put(n);
    record(from, n);
    for (u32 i=0; i<n; ++i) ((u8 *)to)[i] = ((const u8 *)from)[i];
    return to;
}
u16 func_10010F30(s32 a,u16 b,u8 c,s16 d,u8 e) {
    put(0x10010F30); put(a); put(b); put(c); put(d); put(e);
    return 0xACED;
}
f32 func_150ADA68(void) { put(0x150ADA68); return ++draws * 0.125f; }
s32 func_150ADA20(void) { put(0x150ADA20); return k >> (bits++ + 1); }
void *func_1513D4B8(void *p,s32 t,u8 a,u8 b,u8 c,u8 d,u8 e,s32 f,u8 g,s32 h) {
    put(0x1513D4B8); put(t == (s32)&D_800A4AA0 ? 0x800A4AA0 : 0);
    put(a); put(b); put(c); put(d); put(e); put(f); put(g); put(h);
    record(p,88);
    return alloc();
}
struct225 *func_151602C0(Header *p,Header2 *q,s32 a,s32 b,s32 c,s32 d,u8 e,u8 f,s32 g,u8 h,s32 i) {
    put(0x151602C0); put(a); put(b); put(c); put(d); put(e); put(f); put(g); put(h); put(i);
    record(p,5); record(q,12);
    return alloc();
}
void *func_15130374(void *p,u8 a,s32 b,u8 c,s32 d) {
    put(0x15130374); put(a); put(b); put(c); put(d);
    record(p,112);
    return alloc();
}
u8 *func_151407D0(void *p,s32 a,u8 *q,u8 b,u8 c,u8 d,u8 e,s8 f,u8 g,s32 h) {
    put(0x151407D0); put(a); put(b); put(c); put(d); put(e); put(f); put(g); put(h);
    record(p,92); record(q,88);
    return alloc();
}

void run(void) {
    struct17 a = {1,2,-3}, b = {-4,5,6};
    for (k=0; k<256; ++k) {
        struct127 *actor = &D_800CC2D0[(k>>3)&3];
        actor->unique_id = k;
        actor->camera = (k&64) ? (void *)camera : NULL;
        ((u8 *)camera)[0x23D] = 7;
        used = slot = bits = draws = 0;
        put((u32)actor); put((u32)pool);
        void *ret = (void *)func_15100600(actor,(f32 *)&a,(f32 *)&b,k,k&128 ? 123 : -1,
                                          k,254,15,1.25f,-2,3,4,k&4,17,0xABCDE);
        put(id(ret));
        if (ret) {
            ColoredState *live = (void *)((u8 *)ret + 0x110);
            put(id(live->particle)); put(id(live->child)); put(id(live->light));
            put(id(live->source)); put(id(live->glow));
        }
        __asm__ volatile("int $0x80" : : "a"(4),"b"(1),"c"(buffer),"d"(used*4) : "memory");
    }
}
__asm__(".global _start\n_start: andl $-16,%esp\ncall run\nmov $1,%eax\nxor %ebx,%ebx\nint $0x80");
