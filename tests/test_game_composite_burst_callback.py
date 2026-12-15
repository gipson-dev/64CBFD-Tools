"""Compare the two randomized submissions against the retail callback at slot 25."""
import csv
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_animation_timeline_oracle import bits, floating
from tools.tests import test_game_random_curve_record as host
from tools.tests.test_game_look_at_match import MatrixGuest

ROOT = Path(__file__).resolve().parents[2]
C = ROOT / 'conker'
FN = 'func_150F85A0'
ENTRY, ACTOR = 0x150F85A0, 0x200000
RANDOM, EFFECT, BURST = 0x150ADA20, 0x151602C0, 0x15152B38
COEFFICIENTS = (0x40447AE1, 0x40C66666, 0xBF781063, 0x3F37CEDA)
# Exclude only the three bytes at 0x59 and the single byte at 0x6B.
FIELDS = [(i, 4) for i in range(0, 0x2C, 4)]
FIELDS += [(i, 2) for i in range(0x2C, 0x34, 2)] + [(0x34, 4), (0x38, 4)]
FIELDS += [(0x3C, 2), (0x3E, 2), (0x40, 2)] + [(i, 1) for i in range(0x42, 0x59)]
FIELDS += [(0x5C, 4), (0x60, 4), (0x64, 2), (0x66, 2), (0x68, 2), (0x6A, 1),
           (0x6C, 4), (0x70, 1), (0x71, 1), (0x72, 1), (0x73, 1)]
TYPES = """
typedef float f32;
typedef unsigned int u32;
typedef int s32;
typedef signed char s8;
typedef unsigned char u8;
typedef short s16;
typedef unsigned short u16;
typedef struct { s8 unk0, unk1; s16 unk2; s8 unk4; u8 pad5; } Header;
typedef struct { s32 unk0, unk4, unk8; } Header2;
typedef struct opaque struct225;
"""


class BurstGuest(MatrixGuest):
    def execute(self, w):
        rs, rt, rd = (w >> 21) & 31, (w >> 16) & 31, (w >> 11) & 31
        if w & 0xFC00003F == 27:  # divu
            self.lo, self.hi = divmod(self.r[rs], self.r[rt])
        elif w & 0xFC00003F == 16:
            self.r[rd] = self.hi
        elif w & 0xFFE0003F == 0x4600000D:
            self.f[(w >> 6) & 31] = int(floating(self.f[rd])) & 0xFFFFFFFF
        else:
            super().execute(w)

    def submit(self, body, site, position, draws):
        self.r[4:7] = [0, ACTOR, 0]
        self.r[31] = site + 8
        saved = self.r[:]
        for i, value in enumerate(position):
            self.put(ACTOR + 0x14 + 4*i, bits(value), 4)
        for i, value in enumerate(COEFFICIENTS):
            self.put(0x800A1C60 + 4*i, value, 4)
        pc = 0
        while pc < len(body):
            w = body[pc]
            if w == 0x03E00008:
                self.execute(body[pc+1])
                assert pc == 169
                break
            if w >> 26 != 3:
                self.execute(w)
                pc += 1
                continue
            self.r[31] = ENTRY + 4*pc + 8
            self.execute(body[pc+1])
            target = 0x10000000 | ((w & 0x3FFFFFF) << 2)
            i = len(self.events)
            assert target == (RANDOM, RANDOM, EFFECT, BURST)[i]
            self.events.append(target)
            a, b, c, d = self.r[4:8]
            sp = self.r[29]
            assert sp == self.STACK - 208
            if target == EFFECT:
                assert (a, b) == (sp+0xBC, sp+0xB0)
                assert [self.get(a+k, n) for k, n in ((0,1),(1,1),(2,2),(4,1))] == [
                    3, 255, draws[0] % 9 + 5, 0]
                assert [c, d] + [self.get(sp+k, 4) for k in range(16, 44, 4)] == [
                    draws[1] % 31 + 90, 255, 255, 255, 255, 0, 0, 255, 1]
                coords = [self.get(b+k, 4) for k in (0, 4, 8)]
            elif target == BURST:
                assert (a, b, c) == (sp+0x3C, 255, 1)
                packet = [self.get(a+k, n) for k, n in FIELDS]
                touched = {j-a for x, size in self.writes for j in range(x, x+size)
                           if a <= j < a + 0x74}
                assert touched == set(range(0x74)) - {0x59, 0x5A, 0x5B, 0x6B}
            for reg in (*range(1, 16), 24, 25):
                self.r[reg] = 0xDEAD0000 + reg
            self.f[:20] = [bits(-999.)]*20
            if i < 2:
                self.r[2] = draws[i]
            pc += 2
        assert len(self.events) == 4 and self.r[16:24] == saved[16:24]
        assert self.r[28:] == saved[28:] and self.f[20:] == self.saved
        assert all(self.STACK-208 <= x and x+n <= self.STACK+12 for x, n in self.writes)
        return coords, packet


class CompositeBurstTests(unittest.TestCase):
    run_host = host.GameRandomCurveRecordTests.run_host

    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.path = Path(tmp.name)
        src = (C/'src/game/generated_124920.c').read_text()
        cls.fragment = TYPES + src[src.index('typedef struct { f32 x, y, z; } CompositeEffectPosition;'):
                                   src.index('void func_150F884C(')]
        rom = (C/'conker.us.bin').read_bytes()
        assert struct.unpack_from('>I', rom, 0x22B1B8)[0] == ENTRY
        assert struct.unpack_from('>4I', rom, 0x246720) == COEFFICIENTS
        cls.gold = struct.unpack_from('>171I', rom, 0x125A50)
        cls.sites = (0x1505BD94, 0x1505C6F4)
        for site in cls.sites:
            assert struct.unpack_from('>I', rom, site-0x15000000+0x2D4B0)[0] == 0x0320F809
        (cls.path/'u.c').write_text(cls.fragment)
        args = '-c -32 -G 0 -Xfullwarn -Xcpluscomm -signed -nostdinc -non_shared -Wab,-r4300_mul'
        args += ' -mips2 -o32 -O2 -g3 -o u.o u.c'
        subprocess.run([str(ROOT/'ido/ido5.3_recomp/cc'), *args.split()], cwd=cls.path, check=True)
        raw, refs = payload(cls.path/'u.o', FN)
        assert len(refs) == 12
        cls.raw = tuple(bound_blob(raw, refs, None))

    def test_owner_and_store_schedule(self):
        data, refs = payload(C/'build/src/game/generated_124920.c.o', FN)
        self.assertEqual(len(refs), 12)
        self.assertEqual(tuple(bound_blob(data, refs, None)), self.gold)
        with (C/'retail_word_patches.us.csv').open(newline='') as f:
            rows = [r for r in csv.DictReader(f) if r['function'] == FN]
        self.assertEqual([int(r['offset'], 0)//4 for r in rows], [14, 15, 17])
        raw = list(self.raw)
        self.assertEqual([raw[k] for k in (17, 14, 15)], [self.gold[k] for k in (14, 15, 17)])
        for r in rows:
            i = int(r['offset'], 0)//4
            self.assertEqual(raw[i], int(r['expected'], 0))
            self.assertEqual((r['expected_relocations'], r['replacement_relocations']), ('-', '-'))
            raw[i] = int(r['replacement'], 0)
        self.assertEqual(tuple(raw), self.gold)

    def test_retail_and_native_submissions(self):
        self.fixture = self.fragment + """
f32 D_800A1C60=0x1.88f5c2p1f, D_800A1C64=0x1.8cccccp2f;
f32 D_800A1C68=-0x1.f020c6p-1f, D_800A1C6C=0x1.6f9db4p-1f;
static u32 actor[8], stage, error;
static const u32 *row;
s32 func_150ADA20(void) {
    if (stage >= 2) { error=1; return 0; }
    return (s32)row[3+stage++];
}
struct225 *func_151602C0(Header *h, Header2 *p, s32 mode, s32 a, s32 b, s32 c,
                        u8 d, u8 e, s32 f, u8 g, s32 i) {
    if (stage++!=2 || h->unk0!=3 || h->unk1!=-1 || (u32)h->unk2!=row[3]%9+5 ||
        h->unk4!=0 || (u32)p->unk0!=row[5] || (u32)p->unk4!=row[6] ||
        (u32)p->unk8!=row[7] || (u32)mode!=row[4]%31+90 ||
        a!=255 || b!=255 || c!=255 || d!=255 || e || f || g!=255 || i!=1) error=2;
    return 0;
}
void func_15152B38(CompositeEffectInput *p, u8 mode, s32 extra) {
    if (stage++!=3 || mode!=255 || extra!=1 || sizeof(*p)!=0x74) error=3;
"""
        for index, (offset, size) in enumerate(FIELDS):
            self.fixture += (f'    if (*(u{size*8} *)((u8 *)p+{offset}) != row[{8+index}]) '
                             f'error={index+4};\n')
        self.fixture += '}\n'
        rows = [f'static const u32 cases[][{8+len(FIELDS)}] = {{']
        for pos in [(0., -50., -0.), (-2.75, -51.25, 8.75), (1.5, 7.625, -12.75),
                    (65535., -10000.25, -65535.), (0.125, -49.875, -0.99)]:
            for a in (0, 8, 9, 0x80000000, 0xFFFFFFFF):
                for b in (0, 30, 31, 0x80000000, 0xFFFFFFFF):
                    coords, packet = BurstGuest([0., 0., 0.]).submit(self.gold, self.sites[0], pos, (a,b))
                    self.assertEqual(BurstGuest([0., 0., 0.]).submit(self.raw, self.sites[1], pos, (a,b)),
                                     (coords, packet))
                    xyz = [bits(pos[0]), bits(floating(bits(pos[1]))+50.), bits(pos[2])]
                    self.assertEqual(coords, [int(floating(x)) & 0xFFFFFFFF for x in xyz])
                    self.assertEqual(packet[:11], [8,12,*xyz,*COEFFICIENTS,bits(15.),bits(30.)])
                    values = [*map(bits, pos), a, b, *coords, *packet]
                    rows.append('{' + ','.join(map(hex, values)) + '},')
        rows.append("""
        };
        for (unsigned i=0; i<sizeof(cases)/sizeof(*cases); i++) {
            row=cases[i];
            stage=error=0;
            for (int j=0; j<3; j++) actor[5+j]=row[j];
            func_150F85A0(0, (u8 *)actor, 0);
            if (error || stage!=4) return error ? error : 255;
            for (int j=0; j<3; j++) if (actor[5+j]!=row[j]) return 254;
        }
        """)
        self.run_host('\n'.join(rows))
