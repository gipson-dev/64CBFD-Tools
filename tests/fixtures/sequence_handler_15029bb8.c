#include <ultra64.h>
#include "types.h"
static u8 primary[0x32C] __attribute__((aligned(4))), secondary[16],
    clip[32] __attribute__((aligned(4))), otherClip[32] __attribute__((aligned(4)));
static SequenceSearchRecord50D80 event, next;
static SequenceSoundState50D80 sound;
static SequenceSoundValues50D80 record;
static u32 logWords[120], pos, config, index;
u8 D_80084110[8][3], D_800C3C8A, D_800C3E78, D_800C35E8[5];
s32 D_800C35B0[5];
u16 D_800C3C8E;
static u32 address(void *p) {
    if (p == primary)
        return 0x110000;
    if (p == secondary)
        return 0x120000;
    if (p == &sound)
        return 0x130000;
    __builtin_trap();
}
static u32 bits(f32 f) {
    union {
        f32 f;
        u32 u;
    } v = {f};
    return v.u;
}
static void push(u32 word) {
    if (pos >= 120)
        __builtin_trap();
    logWords[pos++] = word;
}
s32 func_150238D8(SequenceSoundRecord50D80 *record, s32 *callback, s32 *volume, s32 *pan, s32 *cents,
                  s32 *mix, u16 *id) {
    __builtin_trap();
}
s32 func_15023BB0(u8 *prev, s32 tag, s32 channel, SequenceEvent49D30 **out, s32 check, s32 value,
                  s32 c4, s32 v4, s32 c5, s32 v5, s32 group) {
    if (prev != (u8 *)&event || index >= 3)
        __builtin_trap();
    push(0x15023BB0);
    push(tag);
    push(channel);
    push(check);
    push(value);
    push(c4);
    push(v4);
    push(c5);
    push(v5);
    push(group);
    *out = config & (1 << index) ? (SequenceEvent49D30 *)&next : NULL;
    return ((s32[]){100, 40, 70})[index++];
}
void func_15023DE0(SequenceSearchRecord50D80 **before, SequenceSearchRecord50D80 **after, s32 *bt,
                   s32 *at, s32 channel, s32 tag, s32 check, s32 value, s32 c4, s32 v4, s32 time,
                   s32 slot) {
    if (bt)
        __builtin_trap();
    push(0x15023DE0);
    push(channel);
    push(tag);
    push(check);
    push(value);
    push(c4);
    push(v4);
    push(time);
    push(slot);
    *before = (config & 1) ? &next : NULL;
    *after = NULL;
    *at = 100;
}
void *allocate_memory(s32 a0, s32 a1, s32 a2, s32 a3) {
    push(0x10003c40);
    push(a0);
    push(a1);
    push(a2);
    push(a3);
    return config & 8 ? NULL : &sound;
}
u16 func_1000FA64(u16 a0, s16 a1, s16 a2, s16 a3, s32 a4, u16 a5, s16 a6, s32 a7, void *a8, s32 a9,
                  s32 a10, s32 a11) {
    push(0x1000fa64);
    push(a0);
    push(a1);
    push(a2);
    push(a3);
    push(a4);
    push(a5);
    push(a6);
    push(a7 == (s32)func_150238D8 ? 0x150238D8 : 0);
    push(address(a8));
    push(a9);
    push(a10);
    push(a11);
    return 0;
}
s32 func_1000E134(s32 a0) {
    push(0x1000e134);
    push(a0);
    return config & 16;
}
void func_1000D96C(s32 a0, s32 a1, s32 a2) {
    push(0x1000d96c);
    push(a0);
    push(a1);
    push(a2);
}
s32 func_1000E588(s32 a0, s32 a1, s32 a2) {
    push(0x1000e588);
    push(a0);
    push(a1);
    push(a2);
    return 0;
}
s32 func_1000E46C(s32 a0, s32 a1, s32 a2, s32 a3) {
    push(0x1000e46c);
    push(a0);
    push(a1);
    push(a2);
    push(a3);
    return 0;
}
void func_1000DF68(s32 a0, s32 a1, s32 a2) {
    push(0x1000df68);
    push(a0);
    push(a1);
    push(a2);
}
s32 func_1000E654(s32 a0, s32 a1, s32 a2, s32 a3) {
    push(0x1000e654);
    push(a0);
    push(a1);
    push(a2);
    push(a3);
    return 0;
}
void func_1000DE1C(s32 a0, s32 a1) {
    push(0x1000de1c);
    push(a0);
    push(a1);
}
void func_1505E650(u8 *a0, u16 a1, f32 a2, f32 a3, f32 a4, f32 a5, s32 a6) {
    push(0x1505e650);
    push(address(a0));
    push(a1);
    push(bits(a2));
    push(bits(a3));
    push(bits(a4));
    push(bits(a5));
    push(a6);
    *(u8 **)(a0 + 0x2D0) = otherClip;
}
void func_1517EE40(s32 a0, s32 a1, s32 a2, s32 a3, s8 a4, s32 a5) {
    push(0x1517ee40);
    push(a0);
    push(a1);
    push(a2);
    push(a3);
    push(a4);
    push(a5);
}
void func_1503DE70(u8 *a0, s32 a1, s32 a2) {
    push(0x1503de70);
    push(address(a0));
    push(a1);
    push(a2);
}
void func_15060F28(u8 *a0, s32 a1) {
    push(0x15060f28);
    push(address(a0));
    push(a1);
}
void *func_150F5420(u32 a0, u32 a1, u32 a2, s32 a3) {
    push(0x150f5420);
    push(a0);
    push(a1);
    push(a2);
    push(a3);
    return 0;
}
void func_15178EFC(s32 a0) {
    push(0x15178efc);
    push(a0);
}
void func_151D66F0(s32 a0, s32 a1) {
    push(0x151d66f0);
    push(a0);
    push(a1);
}
void func_1518894C(s32 a0, s32 a1, s32 a2) {
    push(0x1518894c);
    push(address((void *)a0));
    push(a1);
    push(a2);
}
void func_15188810(u8 *a0, s32 a1, s32 a2) {
    push(0x15188810);
    push(address(a0));
    push(a1);
    push(a2);
}
void func_15188AD0(s32 a0) {
    push(0x15188ad0);
    push(address((void *)a0));
}
void func_151557FC(s32 a0, s32 a1, f32 a2) {
    push(0x151557fc);
    push(a0);
    push(a1);
    push(bits(a2));
}
void func_15155F90(void) { push(0x15155f90); }
#include "candidate.h"
extern const u8 cases[];
__asm__(".section .rodata\n.balign 4\ncases: .incbin \"cases.bin\"\n.text");
static const u8 *cursor = cases;
static void readBytes(void *p, u32 n) {
    for (u32 j = 0; j < n; j++)
        ((u8 *)p)[j] = *cursor++;
}
static void emit(void *p, u32 n) {
    u32 rc = 4;
    __asm__ volatile("int $0x80" : "+a"(rc) : "b"(1), "c"(p), "d"(n) : "memory");
    if (rc != n)
        __builtin_trap();
}
void run(void) {
    u32 total;
    readBytes(&total, 4);

    for (int i = 0; i < 24; i++)
        ((u8 *)D_80084110)[i] = i * 9;
    D_800C35B0[2] = 27;
    D_800C35E8[2] = 99;
    D_800C3C8E = 10;
    record.x = 11.75f;
    record.y = -22.25f;
    record.z = 340.875f;
    *(f32 *)(clip + 24) = 45;
    *(f32 *)(otherClip + 24) = 90;
    while (total--) {
        s32 seek, time;
        readBytes(&event, 8);
        readBytes(&next, 8);
        readBytes(&config, 4);
        readBytes(&seek, 4);
        readBytes(&time, 4);
        primary[4] = config & 32 ? 75 : 1;
        *(u16 *)(primary + 0x84) = config & 64 ? event.value : 12;
        *(u8 **)(primary + 0x2d0) = config & 128 ? NULL : clip;
        pos = index = 0;
        D_800C3C8A = 2;
        D_800C3E78 = 3;
        for (int i = 0; i < 16; i++)
            ((u8 *)&sound)[i] = 0xA5;
        s32 rc = func_15029BB8((s32)&event, 3, 56, time, 2, config & 256 ? NULL : primary,
                               config & 512 ? secondary : NULL, (u8 *)&record, 99, seek);
        push(rc);
        push(D_800C3C8A);
        push(D_800C3E78);
        emit(logWords, pos * 4);
        emit(&sound, 16);
    }
}
__asm__(".global _start\n_start: andl $-16,%esp\ncall run\nmov $1,%eax\nxor %ebx,%ebx\nint $0x80");
