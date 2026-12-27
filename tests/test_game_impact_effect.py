"""Impact effects, including the trail selector and the raised hit point."""
import struct
import unittest
from pathlib import Path

from tools.tests.test_game_area_sampler_recovery import AreaOracle
from tools.tests.test_game_queued_segment_writer import STACK

ROOT = Path(__file__).resolve().parents[2]
ENTRY, ACTOR, DIRECTION, POOL = 0x150B06B0, 0x23000, 0x24000, 0x8009F810
ANGLE, SURFACE, HIT, BURST, TRAIL = 0x15143E24, 0x1504715C, 0x151C329C, 0x15152190, 0x15153F18


def case(i):
    return ((0xA6, 0x3E, 0xA6, 0)[i % 4], (0, 255, 128, 37)[i // 4 % 4],
            (0x81726354 + i) & 0xffffffff, (-32768, -65, -64, -1, 63, 64, 191, 32767)[i // 16],
            (i - 64.5, 16.25 - i, i * 1.25))


class ImpactGuest(AreaOracle):
    def execute(self, word):
        if word >> 26 == 0x20:
            address = self.r[word >> 21 & 31] + ((word & 65535) ^ 32768) - 32768
            value = self.get(address & 0xFFFFFFFF, 1)
            self.r[word >> 16 & 31] = ((value ^ 128) - 128) & 0xFFFFFFFF
        else:
            super().execute(word)

    def record_call(self, target):
        self.calls.append(target)

    def hook(self, target):
        actor_type, channel, context, heading, xyz = case(self.index)
        raised = actor_type == 0xA6
        angle = (heading + 192) % 256 - 128
        a, b, c, d = self.r[4:8]

        def read(address, length):
            return bytes(self.memory[address + j] for j in range(length))

        if target == ANGLE:
            assert a == DIRECTION
            self.put(ACTOR + 20, 0, 4)
        elif target == SURFACE:
            assert b == ACTOR
            self.surface = a
            self.put(a, 0x1234ABCD, 4)
        elif target == HIT:
            assert (b, c) == (channel, context)
            assert read(a, 12) == struct.pack('>3f', xyz[0], xyz[1]+50, xyz[2])
        elif target == BURST:
            base = POOL if raised else POOL+8
            assert tuple(self.arguments(8))[1:] == (base, base+4, 1, 0, 0, channel, context)
            config = struct.pack('>II3f4h2f', 10, 10, *xyz, angle-40, 80,
                                 -45 if raised else -21, 26 if raised else 13, 7, 17)
            values = self.pool[16:36] if raised else self.pool[36:56]
            assert read(a, 60) == config + values[:8] + struct.pack('>hh', 25, 25) + values[8:]
        else:
            assert target == TRAIL and (c, d, self.arguments(5)[4]) == (self.surface, channel, context)
            assert self.get(c, 4) == 0x1234ABCD
            assert read(a, 8) == struct.pack('>4h', angle-60, 120, -30, 16)
            assert read(b, 36) == struct.pack('>3f', *xyz) + self.pool[56:]
            selector = self.calls.count(TRAIL)-1
            assert read(b+36, 17) == struct.pack('>8hB', 7, 3, 3, 2, 20, 20, 155, 100, selector)
            assert read(b+56, 12) == struct.pack('>fhhI', 0.5, 16, 15, 0)
            if selector:
                assert (a, b) == self.addresses
            self.addresses = (a, b)
        for reg in (*range(1, 16), 24, 25):
            self.r[reg] = 0xBAD00000 + reg
        self.f[:20] = [0xDEADBEEF]*20
        self.r[2] = heading & 0xFFFFFFFF


def replay(words, pool):
    seen = set()
    for i in range(128):
        kind, channel, context, heading, xyz = case(i)
        memory = dict.fromkeys(range(STACK-384, STACK+128), 0xA5)
        memory.update(enumerate(pool, POOL))
        memory[ACTOR+4] = kind
        memory.update(enumerate(struct.pack('>3f', *xyz), ACTOR+20))
        vm = ImpactGuest(words, memory, (ACTOR, DIRECTION, channel, context),
                         entry=ENTRY, phase=(i % 2)*8)
        vm.pool, vm.index = pool, i
        vm.run()
        seen.update(vm.visits)
        assert vm.calls == [ANGLE, SURFACE] + ([HIT, BURST] if kind == 0xA6 else [BURST, TRAIL, TRAIL])
    return seen


class ImpactTests(unittest.TestCase):
    def test_guest(self):
        rom = (ROOT/'conker/conker.us.bin').read_bytes()
        words = struct.unpack_from('>236I', rom, 0xDDB60)
        self.assertEqual(replay(words, rom[0x2442D0:0x244320]), set(range(ENTRY, ENTRY+944, 4)))

    def test_native(self):
        import subprocess
        import tempfile
        from tools.tests.test_game_projected_packet_draw import native_command
        source = (ROOT / 'conker/src/game/generated_DDB60.c').read_text()
        body = source[:source.index('f32 func_150ADA68(void);')]
        pool = (ROOT/'conker/conker.us.bin').read_bytes()[0x2442E0:0x244320]
        constants = ','.join(x.hex()+'f' for x in struct.unpack('>16f', pool))
        harness = ''.join('const f32 D_8009F8%02X = %s;\n' % (32+4*i, x)
                          for i, x in enumerate(constants.split(',')))
        harness += 'static const f32 expected[16] = {'+constants+'};\n'
        harness += r"""
s32 D_8009F810[1], D_8009F818[1];
f32 D_8009F814[1], D_8009F81C[1];
static union { u8 raw[64]; f32 point[16]; } owner;
static HeightResult71820 *ground;
static int i, bad, step, channel, ctx, special, heading, angle;
static f32 x, y, z;
static void check(int ok) { if (!ok) bad = 1; }
s16 func_15143E24(struct127 *p) {
    check(step++ == 0 && (void *)p == (void *)&heading);
    owner.point[5] = 0;
    return heading;
}
void func_1504715C(HeightResult71820 *r, HeightActor71820 *p) {
    check(step++ == 1 && (void *)p == (void *)&owner);
    ground = r;
    r->value = 73;
}
void func_151C329C(struct17 *p, u8 ch, s32 context) {
    check(special && step++ == 2 && ch == channel && ctx == context);
    check(p->unk0 == x && p->unk4 == y+50 && p->unk8 == z);
}
void func_15152190(BurstConfiguration15152190 *p, s32 *model, f32 *scale,
                    s32 count, f32 f, u8 zero, u8 ch, s32 context) {
    const f32 *v = expected + (special ? 0 : 5);
    check(step++ == (special ? 3 : 2) && ch == channel && ctx == context);
    check(count == 1 && f == 0 && !zero && p->count == 10 && p->countRange == 10);
    check(model == (special ? D_8009F810 : D_8009F818) && scale == (special ? D_8009F814 : D_8009F81C));
    check(p->position.unk0 == x && p->position.unk4 == y && p->position.unk8 == z);
    check(p->angle == angle-40 && p->angleRange == 80 && p->pitch == (special ? -45 : -21));
    check(p->pitchRange == (special ? 26 : 13) && p->speed == 7 && p->speedRange == 17);
    check(p->vertical == v[0] && p->verticalRange == v[1] && p->lifetime == 25 && p->lifetimeRange == 25);
    check(p->scale == v[2] && p->scaleRange == v[3] && p->spread == v[4]);
}
void func_15153F18(void *a, void *b, s32 surface, u32 ch, s32 context) {
    ImpactTrail *p = b;
    s16 *angles = a;
    check(!special && step++ == 3+p->selector && ch == (u32)channel && context == ctx);
    check(surface == (s32)ground && ground->value == 73);
    check(angles[0] == angle-60 && angles[1] == 120 && angles[2] == -30 && angles[3] == 16);
    check(p->point.unk0 == x && p->point.unk4 == y && p->point.unk8 == z);
    check(p->timeBase == expected[10] && p->timeRange == expected[11]);
    check(p->scaleBase == expected[12] && p->scaleRange == expected[13]);
    check(p->radiusBase == expected[14] && p->radiusRange == expected[15]);
    check(p->countBase == 7 && p->countRange == 3 && p->requestSelectorBase == 3 && p->requestSelectorRange == 2);
    check(p->durationBase == 20 && p->durationRange == 20 && p->modeBase == 155 && p->modeRange == 100);
    check(p->chance == 0.5f && p->first == 16 && p->second == 15 && p->request == 0);
}
static int run(void) {
    static const int headings[] = {-32768,-65,-64,-1,63,64,191,32767};
    for (i=0; i<128; i++) {
        heading = headings[i/16];
        angle = ((heading+192)&255)-128;
        channel = (i * 37)&255;
        ctx = 0x61726354+i;
        special = !(i&1);
        owner.raw[4] = special ? 166 : 62;
        owner.point[5] = x = i-64.5f;
        owner.point[6] = y = 16.25f-i;
        owner.point[7] = z = i*1.25f;
        step = 0;
        func_150B06B0(owner.raw,(struct127 *)&heading,channel,ctx);
        if (bad || step != (special ? 4 : 5)) return 42;
    }
    return 0;
}
void _start(void) {
    __asm__ volatile("int $0x80" : : "a"(1), "b"(run()) : "memory");
}
"""
        with tempfile.TemporaryDirectory() as folder:
            exe = Path(folder)/'test'
            def run(code, opt):
                subprocess.run(native_command(opt)+['-x', 'c', '-', '-o', exe],
                               input=code+harness, text=True, check=True, cwd=ROOT)
                return subprocess.run([exe]).returncode
            for opt in ('-O0', '-O2', '-O3'):
                self.assertEqual(run(body, opt), 0)
            for old, new in [('0xA6', '0xA7'), ('50.0f', '49.0f'), ('angle - 40', 'angle - 39'),
                             ('normal.pitch = -21', 'normal.pitch = 21'), ('trail.selector = 1', 'trail.selector = 0'),
                             ('trail.modeRange = 100', 'trail.modeRange = 101')]:
                self.assertIn(old, body)
                self.assertEqual(run(body.replace(old, new), '-O2'), 42)
