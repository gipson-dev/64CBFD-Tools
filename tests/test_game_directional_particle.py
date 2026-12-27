"""Exercise the directional particle descriptor and success-only payload copies."""

import itertools
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests import test_game_random_curve_record as curve
from tools.tests.game_animation_timeline_oracle import TimelineOracle, bits

ROOT = Path(__file__).resolve().parents[2]
ENTRY = 0x151C5F44
FACTOR, RANDOM, SUBMIT, COPY = 0x800AAAF0, 0x150ADA20, 0x15130280, 0x10022EC0
SYMBOLS = {'D_800AAAF0': FACTOR, 'func_150ADA20': RANDOM,
           'func_15130280': SUBMIT, 'memcpy': COPY}
POSITION, DIRECTION, RESULT = 0x100000, 0x110000, 0x120000
VECTORS = (bits(-3.5), 0x80000000, bits(11.25), bits(1), bits(-8), bits(0.25))


class ParticleOracle(TimelineOracle):
    def __init__(self, flags, duration, opaque, success, seed):
        super().__init__({})
        self.seed = seed
        self.result = RESULT if success else 0
        self.draws = [flags & 1, 0xFFFFFFFE | flags >> 1]
        self.r[4:8] = [POSITION, DIRECTION, bits(-2.5), 0x3F736BE3]
        self.base = self.STACK - 0xB0
        self.memory.update({self.base+i: seed for i in range(0xB0)})
        self.memory.update({RESULT+i: 0xDA for i in range(0xC0)})
        for i, val in enumerate((0xABCD01FE, duration, bits(32.5), opaque, 0x132450, 0x18A, 0xFEDCBA98)):
            self.put(self.STACK+16+4*i, val, 4)
        self.put(FACTOR, bits(-1.25), 4)
        for i, x in enumerate(VECTORS):
            self.put((POSITION if i < 3 else DIRECTION)+4*(i % 3), x, 4)
        self.descriptor = None

    def read_bytes(self, address, count):
        return bytes(self.memory[address+i] for i in range(count))

    def hook(self, target):
        self.events.append(target)
        if target == RANDOM:
            result = self.draws.pop(0)
        elif target == SUBMIT:
            args = self.r[4:8] + [self.get(self.base+i, 4) for i in (16, 20)]
            if args != [self.base+64, 1, 0x132450, 16, 0x8A, 0xFEDCBA98]:
                raise AssertionError(args)
            self.descriptor = self.read_bytes(args[0], 112)
            result = self.result
        elif target == COPY:
            dest, source, width = self.r[4:7]
            expected = (RESULT+168, self.base+60, 4) if len(self.events) == 4 else (RESULT+176, self.base+48, 8)
            if (dest, source, width) != expected or not self.result:
                raise AssertionError('unexpected copy')
            self.put(dest, self.get(source, width), width)
            result = dest
        else:
            raise AssertionError(target)
        self.r[1:16] = [0xBAD00000] * 15
        self.r[24:26] = [0xBAD00000] * 2
        self.f[:20] = [0x7FC00000] * 20
        self.r[2] = result

    def scan(self, code):
        pc = 0
        for _ in range(180):
            self.visits.add(pc)
            w = code[pc]
            op, rs, rt = w >> 26, (w >> 21) & 31, (w >> 16) & 31
            if op in (3, 4, 5) or w == 0x03E00008:
                self.visits.add(pc+1)
                if op == 3:
                    self.r[31] = ENTRY + 4*(pc+2)
                take = (self.r[rs] == self.r[rt]) == (op == 4)
                self.execute(code[pc+1])
                if op == 3:
                    self.hook(0x10000000 | ((w & 0x3FFFFFF) << 2))
                    pc += 2
                elif op in (4, 5):
                    pc += 1 + (w & 0xFFFF) if take else 2  # All branches are forward.
                else:
                    if self.r[16:24] != self.before[16:24] or self.r[28:] != self.before[28:]:
                        raise AssertionError('saved register or stack corruption')
                    return self.r[2]
            else:
                self.execute(w)
                pc += 1
        raise AssertionError('unterminated particle constructor')


def packet(flags, duration, opaque, seed):
    out = bytearray([seed] * 112)
    struct.pack_into('>IIHhII', out, 0, 0x200005, 0, 0x5103, 300 if duration == -1 else duration, 0, 0)
    out[20:30] = bytes.fromhex('E2 B2 60 FF 39 0F 00 FE FF 6C')
    struct.pack_into('>hhhfff', out, 30, 20, 12, 1, 1., 32.5, 32.5)
    struct.pack_into('>3I12x3IfI', out, 48, *VECTORS, -2.5, 0x80C206 | flags << 6 | (duration != -1))
    out[96:102] = bytes([8, 6, 29 if opaque & 255 else 10, 255, 255, 0])
    return out


class DirectionalParticleTests(unittest.TestCase):
    run_host = curve.GameRandomCurveRecordTests.run_host

    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory(prefix='direction-particle-')
        cls.addClassCleanup(temp.cleanup)
        cls.path = Path(temp.name)
        source = (ROOT/'conker/src/game/generated_1F2730.c').read_text()
        types = source.index('typedef struct { f32 x, y, z; } Point151C5F44;')
        end = source.index('\n', source.index('void *memcpy(', types))
        start = source.index('void *func_151C5F44(', end)
        cls.body = source[types:end] + '\n' + source[start:source.index('\n}', start)+2] + '\n'
        cls.types = """typedef signed char s8; typedef unsigned char u8; typedef short s16;
typedef int s32; typedef unsigned int u32; typedef float f32;
"""
        cls.rom = (ROOT/'conker/conker.us.bin').read_bytes()[0x1F33F4:0x1F3650]
        cls.gold = struct.unpack('>151I', cls.rom)

    def test_unguarded_ido_and_linked_bytes(self):
        (self.path/'unit.c').write_text(self.types+self.body)
        cc = ROOT/'ido/ido5.3_recomp/cc'
        args = '-c -32 -G 0 -Xfullwarn -Xcpluscomm -signed -nostdinc -non_shared -Wab,-r4300_mul'
        args += ' -mips2 -o32 -O2 -g3 -o unit.o unit.c'
        p = subprocess.run([str(cc), *args.split()], cwd=self.path, capture_output=True, check=True)
        self.assertFalse(p.stdout or p.stderr)
        raw, refs = payload(self.path/'unit.o', 'func_151C5F44')
        self.assertEqual(sorted(refs), [80, 136, 260, 264, 532, 556, 576])
        self.assertEqual(tuple(bound_blob(raw, refs, SYMBOLS)), self.gold)
        self.assertNotIn(',func_151C5F44,', (ROOT/'conker/retail_word_patches.us.csv').read_text())
        elf = (ROOT/'conker/build/conker.us.elf').read_bytes()
        for pc, start, size in ((ENTRY, 0x1F33F4, 604), (0x15154684, 0x181B34, 512)):
            at = elf_slot_offset(elf, pc, size)
            rom = (ROOT/'conker/conker.us.bin').read_bytes()
            self.assertEqual(elf[at:at+size], rom[start:start+size])

    def test_seeded_stack_and_both_copy_paths(self):
        covered = set()
        for flags, duration, opaque, success, seed in itertools.product(
                range(4), (-32768, -1, 0, 32767), (0x100, 0x1FF), (False, True), (0x51, 0xA6)):
            guest = ParticleOracle(flags, duration, opaque, success, seed)
            self.assertEqual(guest.scan(self.gold), RESULT if success else 0)
            self.assertEqual(guest.events, [RANDOM, RANDOM, SUBMIT] + [COPY, COPY]*success)
            self.assertEqual(guest.descriptor, packet(flags, duration, opaque, seed))
            expected = bytearray([0xDA]*192)
            if success:
                expected[168:172] = bytes.fromhex('3F736BE3')
                expected[176:184] = bytes([1, 0, seed, seed]) + struct.pack('>f', -1.25)
            self.assertEqual(guest.read_bytes(RESULT, 192), expected)
            self.assertTrue(all(guest.base <= a and a+n <= guest.STACK+12 for a, n in guest.writes))
            covered.update(guest.visits)
        self.assertEqual(covered, set(range(151)))
        broken = list(self.gold)
        broken[100] ^= 1
        guest = ParticleOracle(3, -1, 1, True, 0x51)
        guest.scan(broken)
        self.assertNotEqual(guest.descriptor, packet(3, -1, 1, 0x51))

    def test_native_factory_and_constructor(self):
        source = (ROOT/'conker/src/game/generated_17CAF0.c').read_text()
        start = source.rindex('#if', 0, source.index('#define TRAIL_INTEGER('))
        macros = source[start:source.index('#endif', start) + len('#endif')] + '\n'
        factory = macros + source[source.rindex('typedef struct {', 0, source.index('} DirectionEffectInput;')):
                         source.index('typedef struct { f32 x, y, z; } EffectVector15154884;')]
        self.fixture = self.types + self.body + r"""
static u8 dst[192] __attribute__((aligned(4)));
static f32 pos[3] = {-3.5f,-0.0f,11.25f};
static s32 fail, stage, error, flags, opaque, duration, copies, draws;
f32 D_800AAAF0 = -1.25f;
s32 func_150ADA20(void) {
    ++stage;
    if(stage>7) error=1;
    if(stage==2) return 7;
    if(stage==4) return 1;
    return stage==6 ? (flags & 1) : stage==7 ? (flags >> 1) : 0;
}
f32 func_150ADA68(void) {
    static const f32 samples[] = {0.25f, 0.5f, 0.75f, 0.125f};
    if(draws >= 4 || stage != (draws < 2 ? 3 : 5)) { error=1; return 0; }
    return samples[draws++];
}
void func_15143794(s16 a,s16 b,f32 radius,f32 *d) {
    if(stage!=3 || draws!=1 || a!=7 || b || radius!=4.0f) error=1;
    d[0]=1; d[1]=-8; d[2]=0.25f;
}
void *func_15130280(void *p,u8 kind,void *request,s32 size,u8 priority,s32 owner) {
    ParticleDefinition151C5F44 *d=p;
    u32 options=0x80C206 | (flags<<6) | (duration!=-1);
    if(stage++!=7 || kind!=1 || (u32)request!=0x132450 || size!=16 || priority!=0x8A ||
       owner!=-33 || d->flags58!=options || d->lifetime!=(duration==-1?300:duration) ||
       d->rgba18[3]!=254 || d->value62!=(opaque?29:10) || d->parameter!=-2.5f ||
       d->scale!=1 || d->extentX!=32.5f || d->extentY!=32.5f ||
       d->position.x!=-3.5f || d->position.y!=0 || d->position.z!=11.25f ||
       d->velocity.x || d->velocity.y || d->velocity.z ||
       d->acceleration.x!=1 || d->acceleration.y!=-8 || d->acceleration.z!=0.25f) error=1;
    return fail ? 0 : dst;
}
void *memcpy(void *to,const void *from,u32 n) {
    u32 i;
    if(fail || stage!=8 || copies>1 || to!=dst+(copies?176:168) || n!=(copies?8:4)) error=1;
    for(i=0;i<n;i++) ((u8 *)to)[i]=((const u8 *)from)[i];
    copies++;
    return to;
}
""" + factory
        self.run_host("""
    DirectionEffectInput input={0};
    s32 i,j;
    s16 durations[4]={-32768,-1,0,32767};
    input.countBase=1; input.providerType=pos; input.radiusBase=3; input.radiusRange=4;
    input.scaleBase=-3.5f; input.scaleRange=2; input.mode=0.9375f; input.selectorBase=253;
    input.selectorRange=1; input.durationRange=1; input.secondAngleRange=15;
    input.timeBase=29.5f; input.timeRange=4; input.requestValue=0x132450;
    for(flags=0;flags<4;flags++) for(opaque=0;opaque<2;opaque++)
    for(fail=0;fail<2;fail++) for(j=0;j<4;j++) {
        duration=input.durationBase=durations[j]; input.opaqueChance=(f32)opaque;
        for(i=0;i<192;i++) dst[i]=0xDA;
        stage=copies=draws=0;
        func_15154684(&input,(u8)0x18A,-33);
        if(error || draws!=4 || stage!=8 || copies!=(fail?0:2)) return 1;
        if(!fail && (*(f32 *)(dst+168)!=input.mode || dst[176]!=1 || dst[177] ||
                     *(f32 *)(dst+180)!=D_800AAAF0)) return 2;
        for(i=0;i<192;i++)
            if((fail || i<168 || (i>=172 && i<176) || i>=184) && dst[i]!=0xDA) return 3;
    }
""")
