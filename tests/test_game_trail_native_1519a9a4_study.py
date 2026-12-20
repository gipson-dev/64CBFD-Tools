"""Replay the trail update against the big-endian fixtures from test_z_dispatch."""
import hashlib
from pathlib import Path
import subprocess
import tempfile
import unittest

from tools.tests.test_game_trail_update_1519a9a4_study import CONKER, FIXTURE_SHA256, OUT, trail_source


PRELUDE = r'''
#include <ultra64.h>
#include <string.h>

typedef struct { f32 x, y, z; } KinematicVector;
typedef struct {
    KinematicVector position, velocity;
    f32 width, length;
    u8 opacity, reserved21[3];
    f32 textureU;
} RingPoint15199A10;

f32 D_800BE9A4 = 0.5f;
s32 func_150ADA20(void);
f32 func_150ADA68(void);
'''

HARNESS = r'''
_Static_assert(sizeof(TrailProfile1519A9A4) == 340, "profile");
_Static_assert(sizeof(TrailRequest1519A9A4) == 76, "request");
_Static_assert(sizeof(TrailMotion1519A9A4) == 44, "motion");
_Static_assert(sizeof(RingPoint15199A10) == 40, "point");

asm(".pushsection .rodata\n.balign 4\ntrail_start:\n.incbin \"FIXTURE_PATH\"\ntrail_end:\n.popsection");
extern const u8 trail_start[], trail_end[];
static const u8 *stream;
static u32 i, serial, children;
static u8 actor[160] __attribute__((aligned(4)));
static u8 child[320] __attribute__((aligned(4)));
static f32 origin[8] = {0,0,0,0,0,13,16,-23};
static TrailProfile1519A9A4 profile;
static RingPoint15199A10 points[15];
u8 D_800A4AA0[1];
f32 D_800A8AE8=16383.0f, D_800A8AEC=24.222888946533203f, D_800A8AF0=3.4404585361480713f;

static __attribute__((noreturn)) void finish(int status) {
    asm volatile("int $0x80"::"a"(1),"b"(status));
    __builtin_unreachable();
}

static void copy(u8 *dst, const u8 *src, int n) {
    for (int j=0; j<n; j++) dst[j]=src[j];
}

static u32 word(void) {
    if (stream+4>trail_end) finish(10);
    u32 value=*(const u32 *)stream;
    stream+=4;
    return value;
}
static void expect(u32 value) { if (word()!=value) finish(11); }
static void check_float(f32 v) { expect(*(u32 *)&v); }
static f32 result(void) { u32 v=word(); return *(f32 *)&v; }

/* Mixed-width records are swapped field by field. Padding stays byte-addressed. */
static void swap32(u8 *p, int start, int end) {
    for (int k=start;k<end;k+=4) *(u32 *)(p+k)=__builtin_bswap32(*(u32 *)(p+k));
}
static void swap16(u8 *p, int k) { *(u16 *)(p+k)=__builtin_bswap16(*(u16 *)(p+k)); }
static void swap_state(void) {
    swap16(actor,30);
    swap32(actor,16,28);
    u8 *p=(u8 *)&profile;
    swap32(p,40,48); swap32(p,60,72); swap32(p,76,84);
    swap16(p,84); swap16(p,86);
    swap32(p,88,128); swap16(p,128); swap16(p,130);
    swap32(p,132,136); swap32(p,140,144);
    swap32(p,308,312); swap32(p,320,336);
    for (int k=0;k<actor[37];k++) {
        p=(u8 *)&points[k];
        swap32(p,0,32); swap32(p,36,40);
    }
}
static void compare(const u8 *p,int n) {
    if (stream+n>trail_end) finish(10);
    for (int k=0;k<n;k++) if (*stream++ != p[k]) finish(12);
}

s32 func_150AC9C0(f32 x,f32 y,f32 z,f32 dx,f32 dy,f32 dz,s32 a,void *b,
                  f32 *hx,f32 *hy,f32 *hz,f32 *distance,s32 *c,s32 d,f32 e) {
    expect(0x150AC9C0);
    check_float(x);check_float(y);check_float(z);
    check_float(dx);check_float(dy);check_float(dz);
    if (a || b || c || d || e) finish(13);
    *hx=*hy=*hz=*distance=14.0f+i%16;
    return i%3!=0;
}
f32 func_15143E64(KinematicVector *v) {
    expect(0x15143E64);
    check_float(v->x);check_float(v->y);check_float(v->z);
    return result();
}
f32 func_15144528(f32 v,f32 hi,f32 lo) {
    expect(0x15144528);
    check_float(v);check_float(hi);check_float(lo);
    return result();
}
static u32 random_word(void) { return (i+5)*1664525u+(++serial)*1013904223u; }
s32 func_150ADA20(void) { expect(0x150ADA20); return random_word(); }
f32 func_150ADA68(void) { expect(0x150ADA68); return (random_word() & 1023)/1024.0f; }
void func_15143794(s16 a,s16 b,f32 width,KinematicVector *v) {
    expect(0x15143794);
    expect(a);expect(b);check_float(width);
    v->x=width;v->y=a*0.25f;v->z=(b&127)*0.5f;
}
void *func_1513D2F0(void *data,s32 table,u8 a,u8 b,u8 c,u8 d,u8 e,s32 f,s32 g,s32 h,u8 j,s32 k) {
    expect(0x1513D2F0);
    if (table!=(s32)D_800A4AA0 || a!=31 || b!=34) finish(14);
    expect(c);expect(d);expect(e);expect(f);expect(g);expect(h);expect(j);expect(k);
    u8 request[76] __attribute__((aligned(4)));
    copy(request,data,76);
    swap16(request,2);swap16(request,4);
    request[6]=request[7]=0;
    swap32(request,8,16);swap32(request,20,68);swap32(request,72,76);
    compare(request,76);
    return (i+(++children))%3 ? child : NULL;
}
void *memcpy(void *dst,const void *src,unsigned int n) {
    expect(0x10022EC0);
    if (dst!=child+272 || n!=44) finish(15);
    copy(dst,src,n);
    swap32(dst,0,40);swap16(dst,40);swap16(dst,42);
    compare(dst,n);
    swap32(dst,0,40);swap16(dst,40);swap16(dst,42);
    return dst;
}
static void callback(u8 *p) {
    if (p!=actor) finish(16);
    if (i%4==0) profile.flags=2;
}
static void cb0(u8 *p) { expect(0x1519C948); callback(p); }
static void cb1(u8 *p) { expect(0x1519C970); callback(p); }
static void cb2(u8 *p) { expect(0x1519C998); callback(p); }
void (*D_8008F8A8[])(u8 *)={cb0,cb1,cb2};
void func_1508B20C(f32 x,f32 y,f32 z,f32 r) {
    expect(0x1508B20C);
    check_float(x);check_float(y);check_float(z);check_float(r);
}

__attribute__((force_align_arg_pointer)) void _start(void) {
    stream=trail_start;
    for (i=0;i<512;i++) {
        serial=children=0;
        if (stream+500>trail_end) finish(10);
        copy(actor,stream,160);stream+=160;
        copy((u8 *)&profile,stream,340);stream+=340;
        int n=actor[37]*40;
        if (n>sizeof(points) || stream+n>trail_end) finish(10);
        copy((u8 *)points,stream,n);stream+=n;
        swap_state();
        *(RingPoint15199A10 **)(actor+148)=points;
        *(TrailProfile1519A9A4 **)(actor+152)=&profile;
        profile.source=(u8 *)origin;
        if (func_1519A9A4(actor)!=1 || profile.source!=(u8 *)origin ||
            *(RingPoint15199A10 **)(actor+148)!=points ||
            *(TrailProfile1519A9A4 **)(actor+152)!=&profile) finish(17);
        *(u32 *)(actor+148)=__builtin_bswap32(0x14000);
        *(u32 *)(actor+152)=__builtin_bswap32(0x13000);
        profile.source=(u8 *)__builtin_bswap32(0x15000);
        swap_state();
        compare(actor,160);compare((u8 *)&profile,340);compare((u8 *)points,n);
    }
    finish(stream==trail_end ? 0 : 18);
}
'''


class TrailNativeStudy(unittest.TestCase):
    def test_native(self):
        candidate = trail_source((CONKER / 'src/game/generated_1C2C60.c').read_text())
        path = OUT / 'trail-fixtures.bin'
        self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), FIXTURE_SHA256)
        fixture = path.relative_to(CONKER).as_posix()
        with tempfile.TemporaryDirectory() as td:
            exe = Path(td) / 'trail'

            def run(source, opt):
                code = PRELUDE + source + HARNESS.replace('FIXTURE_PATH', fixture)
                subprocess.run(['gcc', '-m32', '-D_LANGUAGE_C', '-D_FINALROM', '-DF3DEX_GBI_2',
                                '-D_MIPS_SZLONG=32', '-nostdinc', '-Iinclude', '-Iinclude/2.0L',
                                '-Iinclude/2.0L/PR', '-Iinclude/libc', '-msse2', '-mfpmath=sse',
                                '-ffp-contract=off', '-fno-strict-aliasing', '-ffreestanding', '-nostdlib',
                                '-fno-stack-protector', '-no-pie', '-static', '-O' + str(opt),
                                '-x', 'c', '-', '-o', str(exe)], input=code.encode(), cwd=CONKER, check=True)
                return subprocess.run([str(exe)], timeout=10).returncode

            for opt in (0, 2, 3):
                self.assertEqual(run(candidate, opt), 0, opt)
            for old, new in [('48.0f', '49.0f'), ('delta.x * fraction', 'delta.y * fraction'),
                             ('profile->scroll *', 'profile->repeat *'), ('? 19 : 20', '? 20 : 19'),
                             ('motion.gravity =', 'motion.gravity = 1.0f +'),
                             ('owner[12], owner[1]', 'owner[1], owner[12]')]:
                self.assertEqual(candidate.count(old), 1)
                self.assertIn(run(candidate.replace(old, new), 2), (11, 12, 13, 14, 15, 16, 17), old)
