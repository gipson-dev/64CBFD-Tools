/* Controlled helper responses for the type 0x27 effect. */
static SlotEffect150E3020 effect;
static u32 tracked[8];
static vertex point;
static u8 trace[512 * 2048];
static int n, i, group, calls, attempts;
s32 D_800BE9E4;
f32 D_800BE9A4;
f32 D_800A1034 = 526, D_800A1038 = 1228, D_800A103C = 0.001f;
f32 D_800A1040 = 1.0f / 190.0f, D_800A1044 = 0.001f;
f32 D_800A1048 = 1093, D_800A104C = 1548;

static void byte(u8 value) { trace[n++] = value; }
static void word(u32 value) {
    byte(value >> 24); byte(value >> 16); byte(value >> 8); byte(value);
}
static void real(f32 value) { word(*(u32 *)&value); }
static void vec(vertex *p) { real(p->x); real(p->y); real(p->z); }
static void record(int id) { byte(id); calls++; }
static void snapshot(void) {
    vec((vertex *)&effect.header.x);
    vec((vertex *)effect.target);
    word(effect.context ? 0x11000 : 0);
    word(effect.timer);
    real(effect.field4C);
    real(effect.field50);
    real(effect.field54);
    word(effect.selector);
}

f32 sqrtf(f32 x) {
    __asm__("sqrtss %1,%0" : "=x"(x) : "x"(x));
    return x;
}
void func_150E3514(u8 *actor) { record(0); snapshot(); }
f32 func_150ADA68(void) {
    f32 value = ((i * 31 + calls * 7) % 64) / 64.0f;
    record(1);
    return value;
}
s32 func_150ADA20(void) {
    u32 value = i * 0x1234567u + calls * 0x3456789u;
    record(2);
    return value;
}
void func_15143874(s16 angle, f32 radius, f32 *dx, f32 *dz) {
    record(3); word(angle); real(radius);
    *dx = -7.5f;
    *dz = 12.25f;
}
s32 func_15046C80(vertex *p, u16 mask, f32 y, f32 *height) {
    int j;
    record(4); vec(p); word(mask); real(y);
    if (group & 1) {
        *height = 18.5f;
        for (j = 0; j < 18; j++) effect.reserved58[j] = j;
    }
    return group & 1;
}
s32 func_15145128(vertex *in, vertex *out, f32 *distance, f32 *inverse) {
    int ok = (group >> 1) & 1;
    record(5); vec(in);
    *distance = ok ? 128 : 0;
    *inverse = ok ? 1.0f / 128 : 0;
    *out = (vertex){0.5f, -0.25f, 0.125f};
    return ok;
}
void *func_151C229C(void *start, vertex *b, void *c, vertex *d, u8 e, void *data,
                    f32 speed, f32 inv, f32 a, f32 size, f32 base, u8 shade,
                    s32 g, u8 h, u8 j, u8 k, u8 l, u8 m, u8 o, s8 mode,
                    s32 kind, f32 phase, u8 alpha, s8 index, s32 extra, u8 tag, s32 type) {
    SlotEmission *p = data;
    int q;
    record(6); vec(start); word((u32)b); word((u32)c); word((u32)d); word(e);
    word(p->flags); real(p->distance);
    vec(&p->destination); vec(&p->previous); vec(&p->origin); vec(&p->start); vec(&p->direction);
    for (q = 0; q < 18; q++) byte(((u8 *)&p->surface)[q]);
    byte(p->index >> 8); byte(p->index);
    byte(p->state); byte(p->enabled); byte(p->reserved);
    word(p->owner); word(p->context);
    real(speed); real(inv); real(a); real(size); real(base); word(shade);
    word(g); word(h); word(j); word(k); word(l); word(m); word(o); word(mode);
    word(kind); real(phase); word(alpha); word(index); word(extra); word(tag); word(type);
    return attempts++ || (group & 4) ? &effect : NULL;
}
void func_15103254(s16 id, u8 shade, f32 scale, vertex *pos, u8 alpha, u8 tag, s32 type) {
    record(7); word(id); word(shade); real(scale); vec(pos); word(alpha); word(tag); word(type);
}

__attribute__((force_align_arg_pointer)) void _start(void) {
    for (i = 0; i < 512; i++) {
        int j, scenario = i % 16;
        group = i / 16;
        attempts = calls = 0;
        for (j = 0; j < (int)sizeof(effect); j++) ((u8 *)&effect)[j] = 0;
        effect.header.type = 0x27;
        effect.header.pad1[0] = 0x91;
        effect.header.pad1[11] = 37;
        *(vertex *)&effect.header.x = (vertex){1, 2, 3};
        point = scenario == 4 || scenario == 7 ? (vertex){1, 2, 3} :
            scenario == 2 || scenario == 5 || scenario == 9 ? (vertex){4, 6, 3} :
            (vertex){80, -60, 100};
        *(vertex *)effect.target = point;
        *(vertex *)effect.soundPosition = (vertex){44, -25, 15};
        effect.step = 5;
        tracked[0] = scenario != 1;
        *(vertex *)(tracked + 5) = point;
        if ((scenario >= 1 && scenario <= 4) || scenario == 12) effect.context = (s32)tracked;
        effect.kind = 26;
        effect.timer = scenario == 8 ? 1 : scenario == 9 ? 3 : scenario == 10 ? -2 : 0;
        effect.field4C = ((f32[]){0, 1, 2.75f, 4})[group / 8];
        effect.field50 = scenario % 4;
        effect.field54 = -10000;
        for (j = 0; j < 18; j++) effect.reserved58[j] = j + 18;
        effect.field6C = 0x12345678;
        effect.field71 = group % 5;
        effect.field74 = 0x12340;
        if (scenario == 6 || scenario == 7 || scenario == 12) effect.field78 = (s32)&point;
        effect.selector = scenario == 11 ? 0 : scenario == 12 ? -1 :
            scenario == 13 ? 1 : scenario == 14 ? 99 : -99;
        D_800BE9E4 = 1 + group % 3;
        D_800BE9A4 = ((f32[]){0, 0.5f, 1, 2})[group % 4];
        func_150E3738((struct102 *)&effect);
        snapshot();
    }
    __asm__ volatile("int $0x80" : : "a"(4), "b"(1), "c"(trace), "d"(n) : "memory");
    __asm__ volatile("int $0x80" : : "a"(1), "b"(0));
}
