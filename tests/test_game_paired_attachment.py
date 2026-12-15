"""Compare paired child creation, payload retention and caller ABI with retail."""
import csv
import struct
import subprocess
import tempfile
import unittest
from collections import Counter
from pathlib import Path

from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests import test_game_random_curve_record as host
from tools.tests.test_game_look_at_match import MatrixGuest

ROOT = Path(__file__).resolve().parents[2]
C = ROOT / 'conker'
FN = 'func_150F6DE4'
ENTRY, OWNER, PARENT = 0x150F6DE4, 0x200000, 0x300000
ALLOC, COPY, CHILD = 0x15149130, 0x10022EC0, 0x15130280
LITERAL, VECTOR = 0x800A1BB0, 0x800A5480
TYPES = """
typedef float f32;
typedef unsigned int u32;
typedef int s32;
typedef signed char s8;
typedef unsigned char u8;
typedef short s16;
#define NULL 0
"""
# Native comparisons read whole fields in host order. The three retained bytes
# are checked separately against the initial stack seed in the guest.
FIELDS = [(0,4),(4,4),(8,2),(10,2),(12,4),(16,4)]
FIELDS += [(i,1) for i in range(20,30)] + [(i,2) for i in range(30,36,2)]
FIELDS += [(i,4) for i in range(36,96,4)] + [(i,1) for i in range(96,103)]
FIELDS += [(104,2),(108,4)]


class PairGuest(MatrixGuest):
    def execute(self, w):
        if w >> 26 == 10:
            self.r[(w >> 16) & 31] = int(self.r[(w >> 21) & 31] < 2)
            assert w & 65535 == 2
        else:
            super().execute(w)

    def run_pair(self, words, seed, fail, children):
        self.r[4] = OWNER
        self.r[31] = 0x1509D2E0
        saved = self.r[:]
        sp = self.STACK - 304
        for i in range(304):
            self.put(sp+i, seed+i, 1)
        self.put(OWNER+0x3B, seed, 1)
        self.put(LITERAL, 0x44BCE000, 4)
        for i, data in enumerate((0x3FC00000, 0xC0100000, 0x80000000)):
            self.put(VECTOR+4*i, data, 4)
        self.put(PARENT+12, 0xFE, 1)
        self.put(PARENT+1, 0x80, 1)
        desc = []
        pc = 0
        for _ in range(190):
            w = words[pc]
            self.visits.add(pc)
            if w >> 26 in (4, 5):
                taken = (self.r[w >> 21 & 31] == self.r[w >> 16 & 31]) == (w >> 26 == 4)
                self.visits.add(pc+1)
                self.execute(words[pc+1])
                pc += 1 + ((w & 65535) ^ 32768) - 32768 if taken else 2
                continue
            if w == 0x03E00008:
                self.visits.add(pc+1)
                self.execute(words[pc+1])
                break
            if w >> 26 != 3:
                self.execute(w)
                pc += 1
                continue
            target = 0x10000000 | ((w & 0x3FFFFFF) << 2)
            self.r[31] = ENTRY+pc*4+8
            self.visits.add(pc+1)
            self.execute(words[pc+1])
            self.events.append(target)
            assert self.r[29] == sp
            args = self.r[4:8] + [self.get(sp+k, 4) for k in range(16, 36, 4)]
            if target == ALLOC:
                assert args == [300, 0xFFFFFFFF, 67, 0xFFFFFFFF, 0, 55, 120, 255, 1]
                result = 0 if fail else PARENT
            elif target == COPY:
                assert args[:3] == [PARENT+40, sp+184, 120]
                expected = bytearray((seed+184+i) & 255 for i in range(120))
                expected[:5] = struct.pack('>IB', OWNER, seed)
                expected[8:16] = bytes(8)
                expected[116] = 0
                assert bytes(self.get(sp+184+j, 1) for j in range(120)) == expected
                for i, byte in enumerate(expected):
                    self.put(PARENT+40+i, byte, 1)
                result = PARENT+40
            else:
                assert target == CHILD
                index = len(desc)
                assert args[:6] == [sp+60, 1, 0, 0, 254-index, 128+index]
                if index:
                    assert self.get(PARENT+48, 4) == children[0]
                desc.append([self.get(sp+60+k,n) for k,n in FIELDS])
                for k in (0x67,0x6A,0x6B):
                    assert self.get(sp+60+k,1) == (seed+60+k) & 255
                self.put(PARENT+12, 253, 1)
                self.put(PARENT+1, 129, 1)
                self.put(sp+60+0x14, 37, 1)
                result = children[index]
            for j in (*range(1,16),24,25):
                self.r[j] = 0xDEAD0000+j
            self.f[:20] = [0xDEADC0DE]*20
            self.r[2] = result
            pc += 2
        else:
            raise AssertionError('callback did not return')
        assert self.r[16:24] == saved[16:24] and self.r[28:] == saved[28:]
        assert self.f[20:] == self.saved and self.r[2] == (0 if fail else PARENT)
        assert self.events == ([ALLOC] if fail else [ALLOC,COPY,CHILD,CHILD])
        assert all(sp <= x and x+n <= self.STACK or x in (PARENT+48,PARENT+52)
                   for x,n in self.writes)
        if not fail:
            expected[8:16] = struct.pack('>II', *children)
            assert bytes(self.get(PARENT+40+i,1) for i in range(120)) == expected
        return desc


class PairedAttachmentTests(unittest.TestCase):
    run_host = host.GameRandomCurveRecordTests.run_host

    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.path = Path(tmp.name)
        src = (C/'src/game/generated_124260.c').read_text()
        cls.fragment = TYPES + src[src.index('typedef struct { f32 x, y, z; } EffectRayVector;'):
                                   src.index('s32 func_150F706C(')]
        rom = (C/'conker.us.bin').read_bytes()
        cls.gold = struct.unpack_from('>162I', rom, 0x124294)
        assert struct.unpack_from('>I', rom, 0x246670)[0] == 0x44BCE000
        assert struct.unpack_from('>6I', rom, 0x9D2D8+0x2D4B0) == (
            0x0C000000 | ((ENTRY>>2) & 0x3FFFFFF), 0x00402025, 0x00402025,
            0x02002825, 0x0D453B07, 0x2406001B)
        (cls.path/'u.c').write_text(cls.fragment)
        args = '-c -32 -G 0 -Xfullwarn -Xcpluscomm -signed -nostdinc -non_shared -Wab,-r4300_mul'
        args += ' -mips2 -o32 -O2 -g3 -o u.o u.c'
        subprocess.run([str(ROOT/'ido/ido5.3_recomp/cc'), *args.split()], cwd=cls.path, check=True)
        cls.syms = {'func_15149130':ALLOC, 'memcpy':COPY, 'func_15130280':CHILD,
                    '.rodata':LITERAL, 'D_800A1BB0':LITERAL, 'D_800A5480':VECTOR}
        cls.raw = tuple(bound_blob(*payload(cls.path/'u.o', FN), cls.syms))

    def test_schedule_and_padded_owner(self):
        obj = C/'build/src/game/generated_124260.c.o'
        data, refs = payload(obj, FN)
        self.assertEqual(len(refs), 8)
        self.assertEqual(tuple(bound_blob(data, refs, self.syms)), self.gold)
        self.assertEqual(Counter(self.raw), Counter(self.gold))
        with (C/'retail_word_patches.us.csv').open(newline='') as f:
            rows = [r for r in csv.DictReader(f) if r['function'] == FN]
        diff = [i for i,(x,y) in enumerate(zip(self.raw,self.gold)) if x != y]
        self.assertEqual(len(diff), 89)
        self.assertEqual([int(r['offset'],0)//4 for r in rows], diff)
        self.assertTrue(all(39 <= i < 132 for i in diff))
        self.assertTrue(all(not r['insert_after'] and r['omit']=='false' for r in rows))

    def test_pair_and_parent_failures(self):
        seen = set()
        for seed in (0, 1, 127, 128, 254, 255):
            for fail in (False, True):
                for first in (0, 0x400000):
                    for second in (0, 0x500000):
                        args = seed, fail, (first,second)
                        vm = PairGuest([0., 0., 0.])
                        oracle = vm.run_pair(self.gold, *args)
                        seen.update(vm.visits)
                        self.assertEqual(PairGuest([0.,0.,0.]).run_pair(self.raw,*args), oracle)
                        if not fail:
                            descriptors = oracle
        self.assertEqual(seen,set(range(162)))
        self.assertEqual(sum(n for _,n in FIELDS),109)
        self.fixture = self.fragment + """
typedef unsigned short u16;
EffectRayVector D_800A5480={1.5f,-2.25f,-0.0f};
static u8 actor[64], retained[120];
static u32 parent[40], children[2], stage, error, fail;
void *func_15149130(s16 a,s8 b,s8 c,s8 d,u8 e,u8 f,s32 g,u8 h,s32 i) {
    if (stage++ || a!=300 || b!=-1 || c!=67 || d!=-1 || e || f!=55 ||
        g!=120 || h!=255 || i!=1) error=1;
    return fail ? NULL : parent;
}
void *memcpy(void *dest, const void *src, u32 n) {
    if (stage++!=1 || dest!=parent+10 || n!=120) { error=2; return dest; }
    const AttachedEffectPayload150F6DE4 *p=src;
    if (p->owner!=actor || p->identity!=actor[59] || p->children[0] ||
        p->children[1] || p->state) error=3;
    for (u32 j=0;j<n;j++) ((u8 *)dest)[j]=retained[j]=((const u8 *)src)[j];
    return dest;
}
void *func_15130280(void *p,u8 a,void *b,s32 c,u8 d,s32 e) {
    if (stage<2 || stage>3) { error=4; return NULL; }
    u32 i=stage++-2;
    if (a!=1 || b || c || d!=254-i || (u32)e!=128+i) error=5;
    if (i && parent[12]!=children[0]) error=6;
    static const u32 expected[][64]={
"""
        self.fixture += ''.join('{' + ','.join(map(hex,values)) + '},\n' for values in descriptors)
        self.fixture += '};\n'
        for index,(offset,size) in enumerate(FIELDS):
            self.fixture += (f'    if (*(u{size*8} *)((u8 *)p+{offset}) != expected[i][{index}]) '
                             f'error={index+10};\n')
        self.fixture += """
    ((u8 *)parent)[12]=253;
    ((u8 *)parent)[1]=129;
    ((u8 *)p)[0x14]=37;
    return (void *)children[i];
}
"""
        self.run_host("""
        if (sizeof(AttachedEffectPayload150F6DE4)!=120 ||
            sizeof(AttachedEffectDescriptor150F6DE4)!=112) return 70;
        for (u32 j=0;j<256;j+=17) for (u32 flags=0;flags<8;flags++) {
            stage=error=0; fail=flags&1;
            actor[59]=(u8)j;
            for (int k=0;k<40;k++) parent[k]=0xa5a5a5a5;
            ((u8 *)parent)[12]=254;
            ((u8 *)parent)[1]=128;
            children[0]=(flags&2)?0x400000:0;
            children[1]=(flags&4)?0x500000:0;
            if (func_150F6DE4(actor)!=(fail?NULL:parent)) return 71;
            if (error) return error;
            if (stage!=(fail?1:4)) return 72;
            if (fail) continue;
            if (parent[12]!=children[0] || parent[13]!=children[1]) return 73;
            for (int k=0;k<120;k++)
                if ((k<8 || k>=16) && ((u8 *)(parent+10))[k]!=retained[k]) return 74;
        }
        """)
