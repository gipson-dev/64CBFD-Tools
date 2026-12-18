"""Mode 1 point generation, from the original command stream to all 64,000 bytes."""

import csv
import math
import random
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests import test_game_random_curve_record as curve
from tools.tests.game_animation_timeline_oracle import TimelineOracle, bits, floating, signed
from tools.tests.game_owner_pool import normalized_pools

ROOT = Path(__file__).resolve().parents[2]
NAME = 'func_15111858'
ENTRY, PTR, POOL = 0x15111858, 0x800DBE80, 0x800A2F24
ALLOC, RANDOM, SINE, COSINE = 0x10003C40, 0x150ADA20, 0x150AD78C, 0x150AD780
BUFFER = 0x100000
SYMBOLS = {'allocate_memory': ALLOC, 'D_800DBE80': PTR, '.rodata': POOL,
           'func_150ADA20': RANDOM, 'func_150AD78C': SINE, 'func_150AD780': COSINE}
CONSTANTS = bytes.fromhex('3c23d70a 393702d3 3c8efa35')
COUNT = 8000


def single(value):
    return floating(bits(value))


def vectors():
    # Supply the same bounded helper results to C and MIPS. Include exact poles,
    # both sides of zero latitude and unsigned inputs beyond INT_MAX.
    rng = random.Random(ENTRY)
    scale, azimuth, radians = struct.unpack('>fff', CONSTANTS)
    events, records = [], []
    for i in range(COUNT):
        a, b, c, d = [rng.getrandbits(32) for _ in range(4)]
        if i < 8:
            a = (0, 35999, 36000, 9000, 18000, 27000, 0x80000000, 0xFFFFFFFF)[i]
            b = (0, 792099, 792100, 792101, 1584399, 1584400, 0x80000000, 0xFFFFFFFF)[i]
            c, d = (0, 190, 191, 192)[i % 4], (4, 5, 6, 0xFFFFFFFF)[i % 4]
        angle = single((a % 36000) * azimuth)
        sample = single(((b % 1584400) - 792100) * scale)
        displacement = single(89 - single(math.sqrt(abs(sample))))
        signed_angle = displacement if sample >= 0 else 0.0 - displacement  # +0 at the lower endpoint
        latitude = single(signed_angle * radians)
        vertical = (1., -1., 0., -0.5)[i] if i < 4 else single(math.sin(latitude))
        sx, cz = single(math.sin(angle)), single(math.cos(angle))
        y = int(256 * vertical)
        radius = single(math.sqrt(65536 - y*y))
        x, z = int(single(sx * radius)), int(single(cz * radius))
        records.append((bits(x) >> 16, bits(y) >> 16, bits(z) >> 16, d % 5, c % 191 + 64))
        events.extend([(RANDOM, 0, a), (RANDOM, 0, b), (SINE, bits(latitude), bits(vertical)),
                       (SINE, bits(angle), bits(sx)), (COSINE, bits(angle), bits(cz)),
                       (RANDOM, 0, c), (RANDOM, 0, d)])
    return events, records


class PointOracle(TimelineOracle):
    def __init__(self, events):
        super().__init__({})
        self.events = events
        self.next_event = 0
        self.published = False
        self.f = [0x41300000 + i for i in range(32)]
        self.saved = self.f[20:]
        for i, byte in enumerate(CONSTANTS):
            self.memory[POOL+i] = byte

    def execute(self, word):
        op, rs, rt = word >> 26, word >> 21 & 31, word >> 16 & 31
        rd, fd, fn = word >> 11 & 31, word >> 6 & 31, word & 63
        if op == 0 and fn == 27:
            self.hi = self.r[rs] % self.r[rt]
        elif op == 0 and fn == 16:
            self.r[rd] = self.hi
        elif op in (53, 61):
            address = self.r[rs] + (signed(word << 16 & 0xFFFFFFFF) >> 16)
            for j in range(2):
                if op == 61:
                    self.put(address+4*j, self.f[rt+j], 4)
                else:
                    self.f[rt+j] = self.get(address+4*j, 4)
        elif op == 17 and rs == 20 and fn == 32:
            self.f[fd] = bits(signed(self.f[rd]))
        elif op == 17 and rs == 16 and fn in (4, 7, 13):
            value = floating(self.f[rd])
            if fn == 13:
                self.f[fd] = int(value) & 0xFFFFFFFF
            elif fn == 7:
                self.f[fd] = bits(-value)
            else:
                self.f[fd] = bits(math.sqrt(value))
        else:
            super().execute(word)

    def helper(self, target):
        if target == ALLOC:
            if self.published or self.r[4:8] != [64000, 1, 0, 0]:
                raise AssertionError('allocation')
            self.published = True
            result = BUFFER
        else:
            if self.get(PTR, 4) != BUFFER:
                raise AssertionError('point buffer must be published before sampling')
            kind, argument, result = self.events[self.next_event]
            if target != kind or (kind != RANDOM and self.f[12] != argument):
                raise AssertionError((self.next_event, target, argument, self.f[12]))
            self.next_event += 1
        self.r[1:16] = [0xBAD00000] * 15
        self.r[24:26] = [0xBAD00000] * 2
        self.f[:20] = [0x7FC00000] * 20
        if target in (RANDOM, ALLOC):
            self.r[2] = result
        else:
            self.f[0] = result

    def scan(self, words):
        pc = 0
        for _ in range(1700000):
            self.visits.add(pc)
            w = words[pc]
            op, rs, rt = w >> 26, w >> 21 & 31, w >> 16 & 31
            if op in (1, 4, 5) or (op == 17 and rs == 8):
                if op == 1 and rt == 1:
                    taken = signed(self.r[rs]) >= 0
                elif op == 17:
                    taken = self.condition == bool(rt & 1)
                elif op in (4, 5):
                    taken = (self.r[rs] == self.r[rt]) == (op == 4)
                else:
                    raise AssertionError(w)
                if taken or op != 17 or not rt & 2:
                    self.visits.add(pc+1)
                    self.execute(words[pc+1])
                pc += 1 + (signed(w << 16 & 0xFFFFFFFF) >> 16) if taken else 2
            elif op == 3:
                self.r[31] = ENTRY + 4*(pc+2)
                self.visits.add(pc+1)
                self.execute(words[pc+1])
                self.helper(0x10000000 | ((w & 0x3FFFFFF) << 2))
                pc += 2
            elif w == 0x03E00008:
                self.visits.add(pc+1)
                self.execute(words[pc+1])
                if self.r[16:24] != self.before[16:24] or self.r[28:] != self.before[28:]:
                    raise AssertionError('saved registers')
                if self.f[20:] != self.saved or self.next_event != len(self.events):
                    raise AssertionError('saved floats or event count')
                return bytes(self.memory[BUFFER+i] for i in range(COUNT*8))
            else:
                self.execute(w)
                pc += 1
        raise AssertionError('loop did not terminate')


class ModePointTests(unittest.TestCase):
    run_host = curve.GameRandomCurveRecordTests.run_host

    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory(prefix='mode-points-')
        cls.addClassCleanup(tmp.cleanup)
        cls.path = Path(tmp.name)
        source = (ROOT/'conker/src/game/generated_13D350.c').read_text()
        cls.source = source
        cls.body = source[source.index('s32 allocate_memory('):source.index('#undef POINT_HIGH_16')] + '#undef POINT_HIGH_16\n'
        cls.types = """typedef unsigned char u8; typedef unsigned short u16;
typedef int s32; typedef unsigned int u32; typedef float f32;
extern void *D_800DBE80;
"""
        cls.events, cls.records = vectors()
        cls.rom = (ROOT/'conker/conker.us.bin').read_bytes()[0x13ED08:0x13EFA4]
        cls.gold = list(struct.unpack('>167I', cls.rom))
        (cls.path/'unit.c').write_text(cls.types + 'f32 sqrtf(f32);\n#pragma intrinsic (sqrtf)\n' + cls.body)
        cc = ROOT/'ido/ido5.3_recomp/cc'
        args = '-c -32 -G 0 -Xfullwarn -Xcpluscomm -signed -nostdinc -non_shared -Wab,-r4300_mul'
        args += ' -mips2 -o32 -O2 -g3 -o unit.o unit.c'
        proc = subprocess.run([str(cc), *args.split()], cwd=cls.path, capture_output=True, check=True)
        if proc.stdout or proc.stderr:
            raise AssertionError(proc.stdout + proc.stderr)
        cls.data, cls.refs = payload(cls.path/'unit.o', NAME)
        cls.raw = bound_blob(cls.data, cls.refs, SYMBOLS)

    def test_compiler_guards_and_constant_pool(self):
        self.assertIn('void func_15111858(void);', self.source)
        self.assertEqual(normalized_pools(self.path/'unit.o')['.rodata'], (CONSTANTS + bytes(4), ()))
        self.assertEqual(len(self.refs), 16)
        self.assertEqual(len(self.raw), 167)
        with (ROOT/'conker/retail_word_patches.us.csv').open(newline='') as f:
            rows = [r for r in csv.DictReader(f) if r['function'] == NAME]
        changes = [22, 24, 26, 140, 141, 142, 143, 144, 145, 146]
        self.assertEqual([i for i, w in enumerate(self.raw) if w != self.gold[i]], changes)
        pool_loads = [28, 35, 83]
        self.assertEqual([int(r['offset'], 0) // 4 for r in rows], changes + pool_loads)
        patched = bytearray(self.data)
        for row in rows[:len(changes)]:
            at = int(row['offset'], 0)
            self.assertEqual(row['filename'], 'generated_13D350')
            self.assertEqual(struct.unpack_from('>I', patched, at)[0], int(row['expected'], 0))
            reloc = ':'.join(self.refs[at][0]) if at in self.refs else '-'
            self.assertEqual((row['expected_relocations'], row['replacement_relocations']), (reloc, reloc))
            self.assertEqual((row['insert_after'], row['omit']), ('', 'false'))
            struct.pack_into('>I', patched, at, int(row['replacement'], 0))
        self.assertEqual(bound_blob(patched, self.refs, SYMBOLS), self.gold)
        # The shared object places 66 switch entries and six floats before
        # these constants. Retail also reserves one intervening float.
        base = 0x800A2E00
        prefix = (66 + 6) * 4
        self.assertEqual(base + prefix + 4, POOL)
        for row in rows[len(changes):]:
            at = int(row['offset'], 0)
            word = struct.unpack_from('>I', patched, at)[0] + prefix
            self.assertEqual(row['filename'], 'generated_13D350')
            self.assertEqual(':'.join(self.refs[at][0]), 'R_MIPS_LO16:.rodata')
            for key in ('expected_relocations', 'replacement_relocations'):
                self.assertEqual(row[key], 'R_MIPS_LO16:.rodata')
            self.assertEqual((row['insert_after'], row['omit']), ('', 'false'))
            self.assertEqual(int(row['expected'], 0), word)
            self.assertEqual(int(row['replacement'], 0), word + 4)
            struct.pack_into('>I', patched, at, word + 4)
        self.assertEqual(bound_blob(patched, self.refs, {**SYMBOLS, '.rodata': base}), self.gold)
        elf = (ROOT/'conker/build/conker.us.elf').read_bytes()
        for address, expected in ((ENTRY, self.rom), (POOL, CONSTANTS)):
            at = elf_slot_offset(elf, address, len(expected))
            self.assertEqual(elf[at:at+len(expected)], expected)

    def test_retail_and_raw_full_scan(self):
        expected = b''.join(struct.pack('>HHHBB', *row) for row in self.records)
        writes = [(PTR, 4)] + [(BUFFER + 8*i + offset, width) for i in range(COUNT)
                               for offset, width in ((2, 2), (0, 2), (4, 2), (7, 1), (6, 1))]
        for code in (self.raw, self.gold):
            oracle = PointOracle(self.events)
            self.assertEqual(oracle.scan(code), expected)
            self.assertEqual([(a, s) for a, s in oracle.writes if not oracle.STACK-152 <= a < oracle.STACK],
                             writes)
            # The divu checks have constant nonzero divisors. The unsigned
            # remainder of the first sample always fits a signed word.
            # Both paths skip the duplicate negation after the unconditional branch.
            missing = set(range(167)) - oracle.visits
            self.assertEqual(missing, {i for i, w in enumerate(code) if w == 0x0007000D} | {54, 55, 56, 76})
        wrong = self.gold[:]
        wrong[132] ^= 1
        self.assertNotEqual(PointOracle(self.events).scan(wrong), expected)

    def test_native_mode_transition_and_byte_order(self):
        data = b''.join(struct.pack('<III', *row) for row in self.events)
        data += b''.join(struct.pack('<HHHBB', *row) for row in self.records)
        binary = self.path/'inputs.bin'
        binary.write_bytes(data)
        start = self.source.index('void func_1511172C(s32 mode) {')
        caller = self.source[start:self.source.index('\n}', start)+2]
        self.fixture = self.types + r"""
static f32 sqrtf(f32 v) { f32 r; __asm__("sqrtss %1,%0":"=x"(r):"x"(v)); return r; }
""" + self.body + r"""
struct PointFixture { u16 x,y,z; u8 kind,brightness; };
struct TestInput { u32 trace[56000][3]; struct PointFixture expected[8000]; };
extern const struct TestInput input;
__asm__(".pushsection .rodata\n.balign 4\ninput:\n.incbin \"INPUT_FILE\"\n.popsection");
static u32 actual[16002], pos, error, phase;
static u8 state[16], token;
void *D_800DBE80 = &token;
u8 *D_800B0DF0 = state, D_80038080;
s32 *D_800891BC[256];
static u32 next(u32 kind,u32 arg) {
    if (pos>=56000 || input.trace[pos][0]!=kind || input.trace[pos][1]!=arg ||
        D_800DBE80!=actual+1 || phase!=2) { error=1; return 0; }
    return input.trace[pos++][2];
}
void func_10004074(void *p) {
    if (phase || p!=&token || state[8]!=1) error=1;
    phase=1;
}
s32 allocate_memory(s32 n,s32 a,s32 b,s32 c) {
    if (n!=64000 || a!=1 || b || c || phase!=1) error=1;
    phase=2;
    return (s32)(actual+1);
}
s32 func_150ADA20(void) { return (s32)next(0x150ADA20,0); }
static f32 trig(u32 fn,f32 x) {
    union { u32 u; f32 f; } v;
    v.f=x; v.u=next(fn,v.u); return v.f;
}
f32 func_150AD78C(f32 x) { return trig(0x150AD78C,x); }
f32 func_150AD780(f32 x) { return trig(0x150AD780,x); }
void func_1510D694(s32 id) { error=1; }
void func_1502B7F0(void **p,s32 a,s32 b,s32 c) { error=1; }
""".replace('INPUT_FILE', str(binary)) + caller + '\n'
        self.run_host("""
    u32 i;
    actual[0]=actual[16001]=0xDEADBEEF;
    func_1511172C(1);
    if (error || phase!=2 || pos!=56000 || state[8]!=1) return 1;
    if (actual[0]!=0xDEADBEEF || actual[16001]!=0xDEADBEEF) return 2;
    for (i=0;i<64000;i++) {
        if (((u8 *)(actual+1))[i]!=((const u8 *)input.expected)[i]) return 3;
    }
""")
