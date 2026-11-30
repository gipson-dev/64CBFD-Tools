#include "types.h"
#include "native_runtime.h"
#include "cases.h"

f32 D_80096654, D_80096658, D_8009665C, D_80096660, D_80096664;
f32 D_80096668, D_8009666C, D_80096670, D_80096674, D_80096678;
static f32 *globals[] = {&D_80096654, &D_80096658, &D_8009665C,
    &D_80096660, &D_80096664, &D_80096668, &D_8009666C, &D_80096670,
    &D_80096674, &D_80096678};
extern void *map_region32(u32, u32);
extern s32 call_target(struct16 *);
static const TestCase *current;
static u8 *record;
static u32 calls;

_Static_assert(sizeof(void *) == 4 && sizeof(long) == 4, "SDK32 ABI");
_Static_assert(sizeof(RadialEffectPacket15013DE8) == 72, "packet size");
_Static_assert(__builtin_offsetof(RadialEffectPacket15013DE8, code0) == 0x20, "codes");
_Static_assert(__builtin_offsetof(RadialEffectPacket15013DE8, secondColor) == 0x2C, "color");
_Static_assert(__builtin_offsetof(RadialEffectPacket15013DE8, value44) == 0x44, "tail");

static f32 from_bits(u32 bits) { f32 out; memcpy(&out, &bits, 4); return out; }
static u32 to_bits(f32 value) { u32 out; memcpy(&out, &value, 4); return out; }

s32 func_150ADA20(void) {
    u32 i;
    if (calls++ != 0) exit(42);
    if (current->mutation & 1) {
        for (i = 0; i < 10; i++) {
            *globals[i] = (i & 1 ? -1.0f : 1.0f) * (i + 2) / 16.0f;
        }
        for (i = 0; i < 5; i++) *(u16 *)(record + 2 * i) = 0x8000 + i;
        *(u32 *)(record + 0x18) = *(u32 *)(record + 0x18) ? 0 : 0x80000000u;
        record[0x16] ^= 0x80;
    }
    return (s32)current->random;
}

static void canonical_field(u8 *out, const u8 *in, u32 offset, u32 size) {
    u32 i;
    for (i = 0; i < size; i++) out[offset + i] = in[offset + size - i - 1];
}

void *func_15149550(RadialEffectPacket15013DE8 *packet, u8 kind, u8 enabled,
                    u8 mode, u8 mask, s32 final) {
    u32 i;
    u8 out[72];
    const u8 *raw = (const u8 *)packet;
    static const u32 words[] = {0, 4, 8, 0xC, 0x10, 0x14, 0x18, 0x1C,
        0x30, 0x38, 0x3C, 0x40, 0x44};
    static const u32 halves[] = {0x20, 0x22, 0x24, 0x2A};
    if (calls++ != 1 || !packet || kind != 10 || enabled != 1 ||
        mode != current->mode || mask != 255 || final != 1) exit(42);
    memcpy(out, raw, 72);
    for (i = 0; i < sizeof(words)/sizeof(words[0]); i++) canonical_field(out, raw, words[i], 4);
    for (i = 0; i < sizeof(halves)/sizeof(halves[0]); i++) canonical_field(out, raw, halves[i], 2);
    for (i = 0; i < 72; i++) {
        if (i >= 0x35 && i <= 0x37) continue;
        if (out[i] != current->packet[i]) exit(42);
    }
    if (current->mutation & 2) {
        record[0x16] ^= 0x5A;
        *(u32 *)(record + 0x18) = 0x87654321u;
        D_80096654 = -1.0f;
    }
    return (void *)0x87654321u;
}

__attribute__((used, externally_visible)) int main(void) {
    u32 row, i;
    record = map_region32(0x30000, 0x1000);
    if ((u32)record != 0x30000) return 43;
    fesetround(FE_TONEAREST);
    for (row = 0; row < sizeof(cases)/sizeof(cases[0]); row++) {
        current = &cases[row]; calls = 0;
        memcpy(record, current->recordIn, 64);
        for (i = 0; i < 10; i++) *globals[i] = from_bits(current->constantsIn[i]);
        if (call_target((struct16 *)record) != 1 || calls != 2) return 42;
        if (memcmp(record, current->recordOut, 64)) return 42;
        for (i = 0; i < 10; i++) if (to_bits(*globals[i]) != current->constantsOut[i]) return 42;
    }
    printf("cases=%u initialized_packet_bytes=69 record_bytes=64 globals=10\n", row);
    return 0;
}
