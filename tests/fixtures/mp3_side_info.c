/* Match the guest's MSB-first reads and serialize decoder words in guest order. */
static s32 decoderWords[0x4000 / 4];
static u8 trace[384 * 1100];
static int scenario, written;

static void word(u32 v) {
    trace[written++] = v >> 24;
    trace[written++] = v >> 16;
    trace[written++] = v >> 8;
    trace[written++] = v;
}

static s32 readSideInfo(s32 handle, void *out, s32 size, s32 seek) {
    u8 *bytes = out;
    int j;
    int pattern = scenario / 16 % 6;
    if (handle != 123 || seek != -1 ||
        bytes != (u8 *)decoderWords + 0x2024 + decoderWords[0x2068 / 4])
        __builtin_trap();
    if (!pattern) size--;
    for (j = 0; j < size; j++)
        bytes[j] = pattern == 1 ? 0 : pattern == 2 ? 255 : j * 73 + 17 * scenario;
    return size;
}

s32 func_151F8960(void *src, void *cursor, s32 count) {
    u8 *bytes = src;
    int j, bit;
    u32 result = 0;
    trace[written++] = count;
    for (j = 0; j < count; j++) {
        bit = (*(s32 *)cursor)++;
        result = (result << 1) | ((bytes[bit / 8] >> (7 - bit % 8)) & 1);
    }
    return result;
}

__attribute__((force_align_arg_pointer)) void _start(void) {
    int j;
    for (scenario = 0; scenario < 384; scenario++) {
        for (j = 0; j < 0x4000 / 4; j++) decoderWords[j] = 0xA5A5A5A5;
        decoderWords[0] = 123;
        decoderWords[1] = (s32)readSideInfo;
        decoderWords[6] = 64;
        decoderWords[0x2068 / 4] = 4 + 2 * ((scenario >> 3) & 1);
        decoderWords[0x2064 / 4] = decoderWords[0x2068 / 4] * 8;
        decoderWords[0x3BA4 / 4] = scenario & 1;
        decoderWords[0x3BB0 / 4] = 1 + scenario / 2 % 14;
        decoderWords[0x3BB4 / 4] = (scenario / 16) % 3;
        decoderWords[0x3BB8 / 4] = (scenario / 32) & 1;
        decoderWords[0x3BC0 / 4] = (scenario >> 1) & 3;
        word(func_151F6FD0(decoderWords));
        word(decoderWords[6]);
        for (j = 0x2064; j < 0x2070; j += 4) word(decoderWords[j / 4]);
        for (j = 0x3BF4; j < 0x3F94; j += 4) word(decoderWords[j / 4]);
    }
    __asm__ volatile("int $0x80" : : "a"(4), "b"(1), "c"(trace), "d"(written) : "memory");
    __asm__ volatile("int $0x80" : : "a"(1), "b"(0));
}
