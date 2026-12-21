#include <ultra64.h>
#include "structs.h"

static unsigned int trace[256][192], *cursor;
static int k, leaf, rng, surface, child;
static u32 actor[128];
static void emit(u32 n) { *cursor++ = n; }
static void scalar(f32 value) {
    union { f32 f; u32 u; } bits;
    bits.f = value;
    emit(bits.u);
}
static void vec(struct17 *v) { scalar(v->unk0); scalar(v->unk4); scalar(v->unk8); }
void *memcpy(void *dest, const void *source, size_t n);
void func_1516972C(u8 *);
s32 func_15145128(struct17 *, struct17 *, f32 *, f32 *);
#include "segment.h"

s32 D_800BE9F0, D_800A4AA0;
#include "constants.h"
void func_1510F800(s32 n) { emit(n); }
u8 *func_1510FD20(s32 x, s32 z) {
    int index = leaf++;
    emit(x); emit(z);
    return k == index ? NULL : (u8 *)(0x30000 + index * 256);
}
f32 func_150ADA68(void) { return ((k + rng++ * 7) % 32) / 32.0f; }
u32 func_150ADA20(void) { return 0xAD00 + k; }
void func_151C9198(u8 **out, struct17 *pos, s16 *tri, struct17 *dir,
                   void *region, u8 blue, u8 extra, u8 alpha, s32 ctx) {
    int i;
    vec(pos); vec(dir); emit(tri[0]); emit((u32)region); emit(blue); emit(extra); emit(alpha); emit(ctx);
    for (i = 0; i < 3; ++i, ++surface)
        out[i] = (k < 66 && ((k - 2) & (1 << surface))) ? NULL : (u8 *)(0x31000 + surface * 256);
}
void func_1516972C(u8 *obj) { emit((u32)obj); }
struct225 *func_1516284C(Header *h, s32 point, s32 r, s32 g, s32 b, u8 a, u8 x,
                         s32 n, u8 y, u8 slot, s32 count) {
    Header2 *p = (Header2 *)point;
    emit(h->unk0); emit(h->unk1); emit(h->unk2); emit(h->unk4);
    emit(p->unk0); emit(p->unk4); emit(p->unk8);
    emit(r); emit(g); emit(b); emit(a); emit(x); emit(n); emit(y); emit(slot); emit(count);
    return k % 5 ? (struct225 *)0x32000 : NULL;
}
void *func_1513D4B8(void *input, s32 table, u8 kind, u8 mode, u8 first, u8 setup,
                    u8 variant, s32 size, u8 channel, s32 count) {
    TraceSegmentDescriptor *v = input;
    emit(table == (s32)&D_800A4AA0); emit(kind); emit(mode); emit(first); emit(setup);
    emit(variant); emit(size); emit(channel); emit(count);
    emit(v->model); emit(v->mode); emit(v->parameter); emit(v->lifetime);
    emit(v->zero08); emit(v->zero0C);
    for (int i = 0; i < 4; i++) emit(v->color[i]);
    scalar(v->zero14); scalar(v->zero18);
    vec(&v->position); vec(&v->endpoint); vec(&v->delta); emit(v->flags);
    emit(v->channel0); emit(v->channel1); emit(v->zero46); emit(v->kind);
    return k % 11 ? actor : NULL;
}
void *memcpy(void *dest, const void *source, size_t n) {
    emit(dest == (void *)(actor + 68)); emit(n);
    for (size_t i = 0; i < n; ++i) ((u8 *)dest)[i] = ((const u8 *)source)[i];
    return dest;
}
s32 func_15145128(struct17 *a, struct17 *b, f32 *len, f32 *inv) {
    vec(a); emit(a == b);
    b->unk0 = 0.25f; b->unk4 = -0.5f; b->unk8 = 0.75f;
    *len = 4; *inv = 0.25f;
    return k % 7 != 0;
}
u8 *func_151C8FCC(u8 *base, struct17 *a, struct17 *b, u8 r, u8 g, u8 blue,
                  s32 region, u8 flag, u8 channel, s32 count) {
    emit(base == (u8 *)actor); vec(a); vec(b);
    emit(r); emit(g); emit(blue); emit(region); emit(flag); emit(channel); emit(count);
    return (u8 *)(0x33000 + child++ * 256);
}
s32 func_151C87AC(u8 *a, u8 b, u8 c, u8 d, s32 e, s32 f, u16 *g) { return 0; }
u16 func_1000FA64(u16 id, s16 x, s16 y, s16 z, s32 a, u16 b, s16 c,
                  s32 callback, void *state, s32 d, s32 e, s32 f) {
    emit(id); emit(x); emit(y); emit(z); emit(a); emit(b); emit(c);
    emit(callback == (s32)func_151C87AC); emit(state == (void *)(actor + 68));
    emit(d); emit(e); emit(f);
    return 0;
}
__attribute__((force_align_arg_pointer)) void _start(void) {
    for (k = 0; k < 256; ++k) {
        struct17 start = {-11.5f, 25.75f, -32.25f}, end = {54.25f, -66.5f, 9.0f};
        TraceTriangle first, second;
        TracePairSource src, owner;
        int i;
        cursor = trace[k];
        leaf = rng = surface = child = 0;
        D_800BE9F0 = k % 3 ? 0x36 : 9;
        src.mode = 4;
        for (i = 0; i < 9; i++) { first.v[i] = i - 4; second.v[i] = 100 + i; }
        u8 *result = func_151C756C(&start, &first, &end, &second, &src, &owner,
            k, 42, 255-k, k&1, 32760, 28, -10, (k>>1)&1, (k>>2)&1, (k>>3)&1,
            (k>>4)&1, (k>>5)&1, (k>>6)&1, 0.75f, 1.25f, k>>7, 201, 3);
        emit(result == (u8 *)actor); emit(src.mode); emit(rng);
        if (result) {
            TraceSegmentState *v = (TraceSegmentState *)(result + 0x110);
            for (i = 0; i < 10; ++i) emit(actor[68+i]);
            emit(v->owner == &owner); emit((u32)v->light);
            for (i = 0; i < 2; i++) emit((u32)v->children[i]);
            for (i = 0; i < 6; i++) emit((u32)v->surfaces[i]);
            scalar(v->elapsed); emit(v->status);
            for (i = 0; i < 18; i++) emit(v->hits[i/9].v[i%9]);
            emit(v->timing0); emit(v->timing1); emit(v->timing2); emit(v->period);
            emit(v->flags); emit(v->source == &src);
            emit((u32)v->leaf[0]); emit((u32)v->leaf[1]); emit(v->variant);
            scalar(v->scaleX); scalar(v->scaleY);
        }
    }
    __asm__ volatile("int $0x80" : : "a"(4), "b"(1), "c"(trace), "d"(sizeof(trace)) : "memory");
    __asm__ volatile("int $0x80" : : "a"(1), "b"(0));
}
