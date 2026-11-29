#include "native_runtime.h"
#include <stddef.h>
#include <ultra64.h>
#include "functions.h"

_Static_assert(sizeof(void *) == 4 && sizeof(struct127) == 812, "SDK32 actor");
_Static_assert(sizeof(struct126) == 0x1AC, "child byte view");
_Static_assert(offsetof(struct127, channel_descriptor) == 0x324, "descriptor");
_Static_assert(offsetof(struct127, health) == 0x1CA, "health");
_Static_assert(offsetof(struct127, unk84) == 0x84, "type");
_Static_assert(offsetof(struct127, xz_velocity) == 0x3C, "velocity");

u8 D_800BE9B4;
u8 D_80097E7C[256];
u8 D_80098050[256];
u16 *D_80084380[256];
static struct { u8 before[48]; struct127 actor; u8 after[32]; } storage;
static u8 descriptor[72];
static struct126 child;
static u16 items[256];
static unsigned service_mode, service_calls;
static void *parts[] = { &storage, descriptor, &child, D_80097E7C,
    D_80098050, D_80084380, items, &D_800BE9B4 };
static const unsigned sizes[] = { sizeof(storage), sizeof(descriptor), sizeof(child),
    sizeof(D_80097E7C), sizeof(D_80098050), sizeof(D_80084380), sizeof(items), 1 };
static const unsigned guest[] = { 0x50000 - 48, 0x60000, 0x70000, 0x80097E7C,
    0x80098050, 0x80084380, 0x72000, 0x800BE9B4 };

void func_1503B840(struct127 *actor) {
    service_calls++;
    if (service_mode == 1) { actor->health = 0; D_800BE9B4 = 1; }
    else if (service_mode == 2) {
        actor->in_water = 0;
        ((u8 *)&child)[0x197] = 1;
    }
}
static void snapshot(u8 *out) {
    unsigned i, offset = 0;
    for (i = 0; i < 8; ++i) { memcpy(out + offset, parts[i], sizes[i]); offset += sizes[i]; }
}
static unsigned translated(unsigned address) {
    unsigned i, offset = 0;
    for (i = 0; i < 8; ++i) {
        if (address >= guest[i] && address - guest[i] < sizes[i]) return offset + address - guest[i];
        offset += sizes[i];
    }
    fprintf(stderr, "unowned native write %08x\n", address); exit(43);
}
static void initialize(const unsigned *v) {
    unsigned i, j;
    struct127 *actor = &storage.actor;
    for (i = 0; i < 8; ++i) for (j = 0; j < sizes[i]; ++j)
        ((u8 *)parts[i])[j] = (j * 29 + v[13] * 11 + 90) & 255;
    memset(D_80097E7C, 0, sizeof(D_80097E7C));
    memset(D_80098050, 0, sizeof(D_80098050));
    for (i = 0; i < 256; ++i) D_80084380[i] = items;
    D_80097E7C[v[0]] = v[2];
    if (v[2]) D_80098050[v[2] - 1] = v[3];
    actor->interaction_state = (s32)v[4]; actor->id = v[0]; actor->unk84.uh = v[1];
    memcpy(&actor->xz_velocity, &v[8], 4);
    actor->health = v[5]; actor->in_water = v[6]; actor->unk2FB = v[9];
    actor->unk31C = &child; ((u8 *)&child)[0x197] = v[7]; D_800BE9B4 = v[10];
    switch (v[12]) {
    case 0: actor->channel_descriptor = descriptor; break;
    case 1: actor->channel_descriptor = (u8 *)&storage + 48 + 0x2CB; break;
    case 2: actor->channel_descriptor = (u8 *)&storage + 48 + 0x19A; break;
    case 3: actor->channel_descriptor = (u8 *)&storage + 48 + 0x54; break;
    case 4: actor->channel_descriptor = (u8 *)&storage + 4; break;
    case 5: actor->channel_descriptor = D_80097E7C + v[0] - 48; break;
    case 6: actor->channel_descriptor = D_80098050 + v[2] - 1 - 48; break;
    case 7: actor->channel_descriptor = (u8 *)&child + 0x167; break;
    default: exit(44);
    }
    if (!v[11]) actor->channel_descriptor = NULL;
    service_mode = v[15]; service_calls = 0;
}
__attribute__((used,externally_visible)) int main(int argc, char **argv) {
    const int modes[] = { FE_TONEAREST, FE_TOWARDZERO, FE_UPWARD, FE_DOWNWARD };
    unsigned mode, row, count, v[16], nw, w[2], i, total = 0;
    u8 *actual, *expected; FILE *file;
    if (argc != 2) return 45;
    for (i = 0; i < 8; ++i) total += sizes[i];
    actual = malloc(total); expected = malloc(total);
    if (!actual || !expected) return 46;
    for (mode = 0; mode < 4; ++mode) {
        if (fesetround(modes[mode])) return 47;
        file = fopen(argv[1], "rb"); if (!file) return 48;
        if (fread(&count, 4, 1, file) != 1) return 49;
        for (row = 0; row < count; ++row) {
            if (fread(v, 4, 16, file) != 16) return 50;
            initialize(v);
            if (fread(items, 2, 256, file) != 256) return 51;
            snapshot(expected);
            if (fread(&nw, 4, 1, file) != 1 || nw > 16) return 52;
            for (i = 0; i < nw; ++i) {
                if (fread(w, 4, 2, file) != 2) return 53;
                expected[translated(w[0])] = w[1];
            }
            feclearexcept(FE_ALL_EXCEPT);
            if (v[14]) func_150627D4(&storage.actor);
            else func_15039CC8(&storage.actor);
            snapshot(actual);
            if (memcmp(actual, expected, total) || service_calls != v[14]) {
                for (i = 0; i < total && actual[i] == expected[i]; ++i) {}
                fprintf(stderr, "native mismatch row=%u rounding=%u byte=%u alias=%u mode=%u\n", row, mode, i, v[12], v[2]);
                return 42;
            }
        }
        if (fgetc(file) != EOF) return 54;
        fclose(file);
    }
    printf("native cases=%u rounding=4 complete-public-bytes=%u\n", count, total);
    free(actual); free(expected); return 0;
}
