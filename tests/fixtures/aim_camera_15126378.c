#include <ultra64.h>
#include "structs.h"
typedef f32 CameraFlagFloat14FF90;
typedef s16 CameraFlagShort14FF90;
typedef struct {
    u8 pad[0x114];
    s16 height;
} ActorPositionMetadata14FF90;
struct127 D_800CC2D0[26];
static struct127 actor, other;
static struct108 camera;
static u16 controls[2];
static u32 views[384];
s32 D_800BE628;
u8 D_800BE616;
struct {
    u8 bytes[4];
} D_800DBFF4;
static u32 logWords[160], pos;
static void push(u32 x) {
    if (pos >= 160)
        __builtin_trap();
    logWords[pos++] = x;
}
static u32 bits(f32 f) {
    union {
        f32 f;
        u32 v;
    } u = {f};
    return u.v;
}
static u32 ptr(void *p) {
    u32 x = (u32)p;
    if (x - (u32)&camera < sizeof camera)
        return 0x80200000 + x - (u32)&camera;
    if (x - (u32)&other < sizeof other)
        return 0x80202000 + x - (u32)&other;
    if (p == &actor)
        return 0x80201000;
    if (p == D_800CC2D0)
        return 0x800CC2D0;
    __builtin_trap();
}
f32 sinf(f32 f) {
    push(1);
    push(bits(f));
    return .5f;
}
f32 cosf(f32 f) {
    push(2);
    push(bits(f));
    return -.75f;
}
void func_15048758(f32 *f) {
    push(3);
    push(bits(*f));
    *f += 2.0f;
}
s32 func_151239CC(struct108 *p, s32 n) {
    push(4);
    push(ptr(p));
    push(n);
    return 0;
}
void func_151C9BA0(struct108 *p, s32 n) {
    push(5);
    push(ptr(p));
    push(n);
}
void func_1512623C(struct127 *p, ActorPositionMetadata14FF90 *m, s32 n, f32 *x, f32 *y, f32 *z, s32 b) {
    push(6);
    push(ptr(p));
    push(ptr(m));
    push(n);
    push(ptr(x));
    push(ptr(y));
    push(ptr(z));
    push(b);
    *x = 5;
    *y = -10;
    *z = 123;
}
void func_1510B32C(s32 n, f32 a, f32 b, f32 c) {
    push(7);
    push(n);
    push(bits(a));
    push(bits(b));
    push(bits(c));
}
void func_150627D4(struct127 *p) {
    push(8);
    push(ptr(p));
}
void func_15127520(void) {}
void func_151277B0(void) {}
u16 func_1000FA64(u16 id, s16 a, s16 b, s16 c, s32 d, u16 e, s16 f, s32 cb, void *p, s32 g, s32 h, s32 i) {
    push(9);
    push(id);
    push(a);
    push(b);
    push(c);
    push(d);
    push(e);
    push(f);
    if (cb == (s32)func_15127520)
        push(0x15127520);
    else if (cb == (s32)func_151277B0)
        push(0x151277B0);
    else
        __builtin_trap();
    push(ptr(p));
    push(g);
    push(h);
    push(i);
    return 0;
}
void func_15127EB8(struct108 *p) {
    push(10);
    push(ptr(p));
}
void func_15049688(f32 *p, f32 f, f32 *v, f32 a, f32 b, f32 c) {
    push(11);
    push(ptr(p));
    push(bits(f));
    push(ptr(v));
    push(bits(a));
    push(bits(b));
    push(bits(c));
    *p = f;
    *v = .125f;
}
void func_15048F90(void *a, void *b, void *c) {
    push(12);
    push(ptr(a));
    push(ptr(b));
    push(ptr(c));
}
void func_1510B128(s32 n, f32 a, f32 b, f32 c, f32 d) {
    push(13);
    push(n);
    push(bits(a));
    push(bits(b));
    push(bits(c));
    push(bits(d));
}
#include "candidate.h"
_Static_assert(sizeof(struct127) == 812, "actor stride");
_Static_assert(__builtin_offsetof(AimState14FF90, cancel) == 0x1ac, "aim state");
_Static_assert(sizeof(AimView14FF90) == 384, "view stride");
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
    u32 count;
    readBytes(&count, 4);
    D_800BE628 = (s32)views;
    while (count--) {
        readBytes(&camera, 0x900);
        readBytes(&actor, 812);
        readBytes(&other, 812);
        readBytes(D_800CC2D0, 812);
        readBytes(controls, 4);
        AimView14FF90 *view = &((AimView14FF90 *)views)[camera.unk23D];
        readBytes(&view->width, 8);
        view->factor = 0;
        u8 *gate = &D_800DBFF4.bytes[camera.unk23D];
        *gate = 0;
        camera.unk36C = controls;
        camera.unk3D0 = &actor;
        camera.unk3D4 = &other;
        pos = 0;
        s32 value = func_15126378(&camera);
        camera.unk36C = 0;
        camera.unk3D0 = 0;
        camera.unk3D4 = 0;
        emit(&value, 4);
        emit(logWords, 4 * pos);
        emit(&camera, 0x900);
        emit(&actor, 812);
        emit(&other, 812);
        emit(D_800CC2D0, 812);
        emit(controls, 4);
        emit(&view->factor, 4);
        emit(gate, 1);
    }
}
__asm__(".global _start\n_start: andl $-16,%esp\ncall run\nmov $1,%eax\nxor %ebx,%ebx\nint $0x80");
