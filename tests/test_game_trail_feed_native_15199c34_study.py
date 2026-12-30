"""Replay the trail feed against the big-endian fixtures from test_z_dispatch."""
import hashlib
from pathlib import Path
import subprocess
import tempfile
import unittest

from tools.tests.test_game_trail_feed_15199c34_study import CONKER, FIXTURE_SHA256, OUT, feed_source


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
extern s32 D_800BE9E4;
typedef KinematicVector struct17;
typedef struct { f32 axis[3]; } EffectPoint15196438;
typedef struct {
    EffectPoint15196438 point;
    s16 lifetime;
    u16 flags;
    s32 kind;
    s8 field14;
    u8 count, gap16[2];
    s32 gap18;
} EffectRequest15196438;
typedef struct {
    s32 field00, field04, flags, field0C, field10, field14, field18;
    u8 field1C, field1D, reserved1E[2];
} ChildRender15198D88;
void func_15145EA4(struct17 **, struct17 **, u8 *, s32);
void func_1519BE1C(KinematicVector *, KinematicVector *, f32, f32);
u8 *func_15147DA0(void *, void *, s32, s32, s32, s32, s32, s32, s32,
                  s32, s32, void *, s32, u8, s32);
s32 func_150ADA20(void);
f32 func_150ADA68(void);
'''

HARNESS = r'''
_Static_assert(sizeof(TrailFeed15199C34)==340 && sizeof(RingPoint15199A10)==40, "ring");
_Static_assert(sizeof(TrailSprite15199C34)==112 && sizeof(BurstMotion15199C34)==32, "packet");
asm(".pushsection .rodata\n.balign 4\nfeed_start:\n.incbin \"FIXTURE_PATH\"\nfeed_end:\n.popsection");
extern const u8 feed_start[], feed_end[];
static const u8 *stream;
static u32 serial, i;
static u8 owner[160] __attribute__((aligned(4))), actor[800] __attribute__((aligned(4)));
static u8 player[600], counter[430] __attribute__((aligned(4))), matrix[256];
static RingPoint15199A10 points[15];
static TrailFeed15199C34 profile;
s32 D_800BE9E4;
f32 D_800A8AE0, D_800A8AE4;

static __attribute__((noreturn)) void finish(int status) {
    asm volatile("int $0x80"::"a"(1),"b"(status));
    __builtin_unreachable();
}
static void take(void *dst, u32 n) {
    u8 *p = dst;
    if (stream+n>feed_end) finish(99);
    while(n--) *p++=*stream++;
}
static void check(const void *src, u32 n, int code) {
    const u8 *p = src;
    if (stream+n>feed_end) finish(99);
    while(n--) if (*p++!=*stream++) finish(code);
}
static void call(u32 pc) { check(&pc,4,10); }
static u32 randomWord(void) { return 1664525u*i + (++serial)*1013904223u; }
s32 func_150ADA20(void) { call(0x150ADA20); return randomWord(); }
f32 func_150ADA68(void) { call(0x150ADA68); return (randomWord() & 1023)/1024.0f; }
void func_15145EA4(struct17 **in, struct17 **out, u8 *m, s32 n) {
    call(0x15145EA4);
    if (m!=matrix+128 || n!=4) finish(11);
    for(int j=0;j<4;j++) {
        check(in[j],12,11);
        out[j]->x=in[j]->x+12;
        out[j]->y=in[j]->y-6;
        out[j]->z=in[j]->z+3;
    }
}
void func_15145740(u8 *a,KinematicVector *v,KinematicVector *s,KinematicVector *p,f32 r) {
    call(0x15145740);
    if (a!=actor || p || r!=0) finish(11);
    *v=(KinematicVector){0.5f,0.25f,-0.75f};
    *s=(KinematicVector){-0.5f,0,0.5f};
}
void func_1519BE1C(KinematicVector *p,KinematicVector *v,f32 gravity,f32 elapsed) {
    call(0x1519BE1C);
    u32 offset=(u32)p-(u32)points;
    if(offset>=sizeof(points) || v!=p+1) finish(12);
    check(&offset,4,12); check(p,40,12); check(&gravity,4,12); check(&elapsed,4,12);
    /* The Python integration stub rounds once when writing the six floats. */
    double y = v->y + (double)gravity * elapsed;
    p->x += (double)v->x * elapsed;
    p->y += y * elapsed;
    p->z += (double)v->z * elapsed;
    v->y = y;
}
s32 func_15146078(KinematicVector *p,KinematicVector *s,KinematicVector *u) {
    call(0x15146078); check(p,12,13);
    *p=(KinematicVector){0.25f,-0.5f,1};
    *s=(KinematicVector){1,0.125f,0};
    *u=(KinematicVector){0,1,0.375f};
    return *stream++;
}
void func_15143874(s16 angle,f32 radius,f32 *u,f32 *v) {
    s32 value=angle;
    call(0x15143874); check(&value,4,13); check(&radius,4,13);
    *u=radius*0.5f; *v=radius*-0.25f;
}
u8 *func_15147DA0(void *request,void *motion,s32 bytes,s32 active,s32 a,s32 b,s32 c,s32 d,
                  s32 e,s32 f,s32 g,void *render,s32 extra,u8 channel,s32 context) {
    call(0x15147DA0);
    if (bytes || active!=1 || a || b || c || d || e || f || g || extra || channel!=7 || context!=9) finish(14);
    check(request,22,14); check(motion,32,14); check(render,30,14);
    return 0;
}
void *func_15130280(void *packet,u8 mode,void *extra,s32 n,u8 channel,s32 context) {
    call(0x15130280);
    if(mode!=1 || extra || n || channel!=7 || context!=9) finish(15);
    check(packet,28,15); check((u8 *)packet+29,63,15); check((u8 *)packet+96,6,15);
    return 0;
}
u8 *func_151D8868(u8 *event,s32 n,u8 channel,s32 context) {
    call(0x151D8868);
    if(n || channel!=7 || context!=9) finish(16);
    check(event,1,16); check(event+2,5,16);
    return 0;
}
__attribute__((force_align_arg_pointer)) void _start(void) {
    stream=feed_start;
    take(&D_800A8AE0,4); take(&D_800A8AE4,4);
    for(i=0;i<512;i++) {
        serial=0;
        D_800BE9E4=*stream++;
        D_800BE9A4=D_800BE9E4*0.5f;
        int valid=*stream++;
        take(owner,160); take(&profile,340);
        u32 n=owner[37]*40;
        if(n>sizeof(points)) finish(99);
        take(points,n); take(actor,800);
        *(void **)(owner+148)=points;
        *(void **)(owner+152)=&profile;
        profile.source=actor;
        if (*(u32 *)(actor+468)) *(void **)(actor+468)=matrix;
        if (*(u32 *)(actor+792)) *(void **)(actor+792)=player;
        if (*(u32 *)(actor+796)) *(void **)(actor+796)=counter;
        player[573]=i%4;
        *(s16 *)(counter+426)=17;
        if(func_15199C34(owner)!=valid || profile.source!=actor || *(void **)(owner+148)!=points ||
           *(void **)(owner+152)!=&profile) finish(17);
        *(u32 *)(owner+148)=0x14000;
        *(u32 *)(owner+152)=0x13000;
        profile.source=(u8 *)0x15000;
        check(owner,160,18); check(&profile,340,19); check(points,n,20); check(counter+426,2,21);
    }
    finish(stream==feed_end ? 0 : 99);
}
'''


class FeedNativeStudy(unittest.TestCase):
    def test_native(self):
        candidate = feed_source((CONKER / 'src/game/generated_1C2C60.c').read_text())
        path = OUT / 'feed.bin'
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
            for old, new in [('33.0f', '32.0f'), ('feed->growth * elapsedOrSpeed', 'feed->growth * step'),
                             ('motion.kind = 10', 'motion.kind = 11'), ('packet.palette = 40', 'packet.palette = 41'),
                             ('event.type = 1', 'event.type = 2'), ('feed->timer > 60', 'feed->timer > 61')]:
                self.assertEqual(candidate.count(old), 1)
                self.assertIn(run(candidate.replace(old, new), 2), range(10, 22), old)
