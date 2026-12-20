/* Controlled camera and allocator for the 32-bit native billboard replay. */
static union { u32 words[128]; u8 bytes[512]; } actor;
static u8 cameras[4 * 0x180] __attribute__((aligned(4)));
static u8 attachment[64], trace[768 * 200];
static Vtx mesh[8];
static f32 eye[3];
static int n, group, scenario, fresh, indexOut;
s32 D_800BE628;
u8 D_800BE9C0;
f32 D_800A51F8 = 0.0001f, D_800A51FC = 0.002f;
const BillboardDepth D_80089630[] = {
    {6, 0}, {5, 131072}, {4, 196608}, {3, 229376},
    {2, 245760}, {1, 253952}, {0, 258048}, {0, 260096}
};

static void byte(u8 x) { trace[indexOut++] = x; }
static void half(u16 x) { byte(x >> 8); byte(x); }
static void word(u32 x) { half(x >> 16); half(x); }

static s32 gate(u8 *a, s16 view) {
    if (a != actor.bytes || view != group % 4) __builtin_trap();
    byte(4 + a[0x169]);
    return scenario != 0;
}

BillboardGate D_80089F90[] = { gate, gate, gate };

void *memcpy(void *dst, const void *src, unsigned size) {
    byte(3);
    for (unsigned i = 0; i < size; i++) ((u8 *)dst)[i] = ((const u8 *)src)[i];
    return dst;
}

f32 sqrtf(f32 x) {
    f32 y;
    asm("sqrtss %1,%0" : "=x"(y) : "x"(x));
    return y;
}
f32 fabsf(f32 x) { return x < 0 ? -x : x; }

s32 func_15144CEC(struct17 *pos, f32 *xy, f32 *z, f32 *w, f32 *inv, u8 view) {
    if ((u8 *)pos != actor.bytes + 0x34 || view != group % 4) __builtin_trap();
    byte(0);
    xy[0] = scenario == 3 ? -1 : scenario == 4 ? 321 : scenario == 16 ? 0 : scenario == 17 ? 320 : 180.75f;
    xy[1] = scenario == 5 ? -1 : scenario == 6 ? 241 : scenario == 16 ? 0 : scenario == 17 ? 240 : 96.5f;
    *z = scenario == 12 ? 30.0f / 32 : scenario == 13 ? 31.0f / 32 : 1;
    *w = 0;
    *inv = 0.5f;
    return scenario != 2;
}

f32 *func_15144B34(s32 view) {
    if (view != group % 4) __builtin_trap();
    byte(1);
    return eye;
}

void func_151D5D60(void *slots, s16 view, s32 size, Vtx **out, u8 *created) {
    if (slots != actor.bytes + 0x100 || view != group % 4 || size != 64) __builtin_trap();
    byte(2);
    *out = scenario == 7 ? NULL : mesh + 4 * D_800BE9C0;
    *created = fresh;
}

void _start(void) {
    D_800BE628 = (s32)cameras;
    for (n = 0; n < 768; n++) {
        group = n < 512 ? n / 32 : (n % 128) / 8;
        int view = group % 4;
        u8 *a = actor.bytes;
        u8 *cam = cameras + view * 0x180;
        BillboardData *data = (BillboardData *)(a + 0x110);
        scenario = n < 512 ? n % 32 : 32 + (n - 512) / 128 * 8 + n % 8;
        fresh = group / 8;
        D_800BE9C0 = (group / 4) % 2;
        for (int i = 0; i < 512; i++) a[i] = 0;
        for (int i = 0; i < 128; i++) ((u8 *)mesh)[i] = 0xAB;
        for (int i = 0; i < 64; i++) { attachment[i] = 0xCD; a[0xC0 + i] = i; }
        ((Vtx **)(a + 0x100))[view] = mesh;
        data->selector = scenario == 0 ? n % 3 : (n + group) % 4 - 1;
        a[0x2B] = n * 13;
        *(u32 *)(a + 0x58) = (scenario == 1 ? 0 : 2) | (scenario >= 16 ? 4 : 0)
            | (scenario >= 12 ? 16 : 0) | (scenario == 15 || scenario == 22 || scenario == 39 ? 0x10000 : 0);
        f32 *pos = (f32 *)(a + 0x34);
        pos[0] = 4; pos[1] = 5; pos[2] = 6;
        pos[3] = scenario == 8 || scenario >= 16 ? 4 : 7;
        pos[4] = scenario == 8 || scenario >= 16 ? 5 : 6;
        pos[5] = scenario == 8 ? 6 : scenario >= 16 ? 506 : 10;
        eye[0] = scenario == 9 ? 4 : 24;
        eye[1] = scenario == 9 ? 45 : 16;
        eye[2] = scenario == 9 ? 6 : scenario == 10 || scenario == 15 || scenario == 22 ? -100 : 100 + n;
        data->width = 15; data->height = 20; data->farWidth = 6; data->farHeight = 7;
        data->offset = 0.1f; data->farOffset = 0.02f; data->alpha = 1; data->farAlpha = 0.4f;
        data->falloff = scenario == 11 ? 1 : 0.0005f;
        if (scenario >= 40) {
            static const f32 direction[8][3] = {
                {-3, 0, -4}, {-1, 0, 0}, {0, 1, 0}, {0, -1, 0},
                {0, 0, -1}, {3, -4, 0}, {0, 0, 0}, {0, 0, -1}
            };
            *(u32 *)(a + 0x58) &= ~4u;
            pos[0] = -8; pos[1] = 16; pos[2] = -32;
            for (int j = 0; j < 3; j++) pos[3 + j] = pos[j] + direction[scenario - 40][j];
            eye[0] = -48;
            eye[1] = scenario == 42 ? 96 : -64;
            eye[2] = scenario >= 46 ? 40 : -104;
        } else if (scenario >= 32) {
            static const f32 edges[8][3] = {
                {0, 5, 0.0001f}, {0, 5, 0.000101f}, {0.0001f, 5, 0.0001f},
                {0.000101f, 5, 0.0001f}, {0, 0, 64}, {0, 0, 63}, {1, 0, 0}, {1, 0, 0}
            };
            for (int j = 0; j < 5; ++j) pos[j] = 0;
            pos[5] = 500;
            for (int j = 0; j < 3; ++j) eye[j] = edges[scenario - 32][j];
            if (scenario == 36 || scenario == 37) data->falloff = 1.0f / 64;
        }
        data->attachment = scenario % 3 ? attachment : NULL;
        data->scale = 1.25f;
        data->depth[view] = scenario == 12 || scenario == 13 ? 0 : n * 373;
        data->visibility[view] = 128;
        *(f32 *)(cam + 0x28) = 240;
        *(f32 *)(cam + 0x30) = 320;
        *(s16 *)(cam + 0x44 + D_800BE9C0 * 16) = 2;
        Vtx *result = func_151408A4(a, view);
        word(result ? 0x16000 + ((u8 *)result - (u8 *)mesh) : 0);
        for (int j = 0x40; j <= 0x48; j += 4) word(*(u32 *)(a + j));
        word(*(u32 *)(a + 0x58));
        byte(a[0x5C]); byte(attachment[48]);
        for (int j = 0; j < 4; j++) word(data->screenX[j]);
        for (int j = 0; j < 4; j++) word(data->screenY[j]);
        for (int j = 0; j < 4; j++) byte(data->visibility[j]);
        for (int j = 0; j < 8; j++) {
            if (result && j / 4 == D_800BE9C0) {
                for (int k = 0; k < 3; k++) half(mesh[j].v.ob[k]);
                half(mesh[j].v.flag);
            } else {
                for (int k = 0; k < 8; k++) byte(((u8 *)&mesh[j])[k]);
            }
            for (int k = 8; k < 16; k++) byte(((u8 *)&mesh[j])[k]);
        }
    }
    int written;
    asm volatile("int $0x80" : "=a"(written) : "a"(4), "b"(1), "c"(trace), "d"(indexOut) : "memory");
    asm volatile("int $0x80" :: "a"(1), "b"(written != indexOut));
    __builtin_unreachable();
}
