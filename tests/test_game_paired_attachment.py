"""Compare paired child creation, trace updates and caller ABI with retail."""
import csv
import itertools
import shlex
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests import test_game_random_curve_record as host
from tools.tests.test_game_look_at_match import MatrixGuest
from tools.tests.game_animation_timeline_oracle import bits, signed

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
                                   src.index('\n}', src.index('void *func_150F6DE4('))+2]
        rom = (C/'conker.us.bin').read_bytes()
        cls.gold = struct.unpack_from('>162I', rom, 0x124294)
        assert struct.unpack_from('>I', rom, 0x246670)[0] == 0x44BCE000
        assert struct.unpack_from('>6I', rom, 0x9D2D8+0x2D4B0) == (
            0x0C000000 | ((ENTRY>>2) & 0x3FFFFFF), 0x00402025, 0x00402025,
            0x02002825, 0x0D453B07, 0x2406001B)
        (cls.path/'u.c').write_text(cls.fragment + '\n')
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
        self.assertEqual(self.raw, self.gold)
        with (C/'retail_word_patches.us.csv').open(newline='') as f:
            self.assertFalse(any(r['function'] == FN for r in csv.DictReader(f)))

        target = str(obj.relative_to(C))
        plan = subprocess.check_output(['make', '-Bn', target], cwd=C, text=True)
        cmd, = [shlex.split(line) for line in plan.splitlines()
                if f' -o {target}.compact ' in line]
        raw = self.path/'owner.o'
        subprocess.run([*cmd[:-2], raw, cmd[-1]], cwd=C, check=True)
        code, bindings = payload(raw, FN)
        self.assertEqual(code, data)
        literal = self.path/'literal.bin'
        subprocess.run(['mips-linux-gnu-objcopy', '-O', 'binary', '-j', '.rodata',
                        raw, literal], check=True)
        self.assertEqual(literal.read_bytes()[:4], struct.pack('>f', 1511.0))
        normalized = {i: [(kind, 'D_800A1BB0' if label == '.rodata' else label)
                          for kind, label in rows] for i, rows in bindings.items()}
        self.assertEqual(normalized, refs)

        elf = (C/'build/conker.us.elf').read_bytes()
        offset = elf_slot_offset(elf, ENTRY, 648)
        self.assertEqual(struct.unpack_from('>162I', elf, offset), self.gold)
        caller = elf_slot_offset(elf, 0x1509D2D8, 24)
        rom = (C/'conker.us.bin').read_bytes()
        self.assertEqual(elf[caller:caller+24], rom[0xCA788:0xCA788+24])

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


UPDATE = 0x150F706C
DIRECTION, TRACE, OPACITY, TINT = 0x15145740, 0x15081690, 0x1506196C, 0x1502EA98
MODE, RAY, TARGET = 0x800C35EA, 0x800D9A50, 0x600000
BLUE, RED = 0x400000, 0x500000
POINT = (0x80000000, 0x3F800001, 0x7FC01234)


class TraceGuest(MatrixGuest):
    def execute(self, w):
        op, rs, rt = w >> 26, w >> 21 & 31, w >> 16 & 31
        if op == 10:
            assert w & 65535 == 255
            self.r[rt] = int(signed(self.r[rs]) < 255)
        elif op == 32:
            assert w & 65535 == 0x74
            self.r[rt] = ((self.get(self.r[rs]+116, 1) ^ 128) - 128) & 0xFFFFFFFF
        else:
            super().execute(w)

    def call(self, target):
        self.events.append(target)
        sp = self.STACK - 128
        assert self.r[29] == sp
        args = self.r[4:8] + [self.get(sp+i, 4) for i in range(16, {DIRECTION:20, TRACE:60, OPACITY:16, TINT:28}[target], 4)]
        if target == DIRECTION:
            assert args[:5] == [OWNER, RAY, 0, 0, 0]
            for i, value in enumerate((1000., -2000., 500.)):
                self.put(RAY+4*i, bits(value), 4)
            self.put(OWNER+20, bits(99.), 4)
        elif target == TRACE:
            assert args == [OWNER, bits(2.), bits(43.), bits(-5.), bits(1.), bits(-2.),
                            bits(.5), PARENT+56, bits(5000.), 0, 0, 1, 0xFFFFFFFF, 0, 0]
            self.put(PARENT+56, TARGET, 4)
            self.put(PARENT+145, self.hit, 1)
            for i, value in enumerate(POINT):
                self.put(PARENT+64+4*i, value, 4)
        elif target == OPACITY:
            assert args[:2] == [TARGET, 0]
            self.put(PARENT+56, TARGET+4, 4)
        else:
            assert target == TINT and args[:7] == [TARGET+4, 255, 0, 0, 127, 0, 16]
        for i in (*range(1,16), 24, 25):
            self.r[i] = 0xDEAD0000+i
        self.f[:20] = [0xDEADC0DE]*20
        if target == OPACITY:
            self.r[2] = self.alpha & 0xFFFFFFFF

    def check_trace(self, words, invalid, mode, pair, hit, alpha):
        self.hit, self.alpha = hit, alpha
        self.r[4] = PARENT
        self.put(PARENT+40, OWNER, 4)
        self.put(PARENT+44, 253, 1)
        self.put(PARENT+156, 0xA4, 1)
        self.put(OWNER, int(invalid != 1), 4)
        self.put(OWNER+59, 252 if invalid == 2 else 253, 1)
        self.put(MODE, mode, 1)
        self.put(LITERAL+4, bits(.001), 4)
        self.put(LITERAL+8, bits(5000.), 4)
        for i, x in enumerate((2., -3., -5.)):
            self.put(OWNER+20+4*i, bits(x), 4)
        blue = BLUE if pair & 1 else 0
        red = RED if pair & 2 else 0
        if pair == 7:
            red = BLUE
        self.put(PARENT+48, blue, 4)
        self.put(PARENT+52, red, 4)
        pc = 0
        for _ in range(175):
            self.visits.add(pc)
            w = words[pc]
            op = w >> 26
            if op in (4, 5, 20, 21):
                take = (self.r[w >> 21 & 31] == self.r[w >> 16 & 31]) == (op in (4,20))
                if take or op < 20:
                    self.visits.add(pc+1)
                    self.execute(words[pc+1])
                pc += 1 + (w & 65535) if take else 2
            elif op == 3 or w == 0x03E00008:
                self.visits.add(pc+1)
                if op == 3:
                    self.r[31] = UPDATE+4*(pc+2)
                self.execute(words[pc+1])
                if op != 3:
                    break
                self.call(0x10000000 | ((w & 0x3FFFFFF) << 2))
                pc += 2
            else:
                self.execute(w)
                pc += 1
        else:
            raise AssertionError('trace did not return')
        assert self.r[16:24] == self.before[16:24] and self.r[28:] == self.before[28:]
        assert self.f[20:] == self.saved
        expected, calls = [], []
        if invalid:
            expected.append((PARENT+14, 2, 65535))
        elif mode == 1:
            if blue and red:
                expected.extend([(blue+116,1,3), (red+116,1,3)])
        else:
            calls.extend([DIRECTION, TRACE])
            expected.extend((RAY+4*i,4,bits(x)) for i,x in enumerate((1.,-2.,.5)))
            expected.append((PARENT+156, 1, 0xA5))
            if blue and red:
                if not hit:
                    expected.extend([(red+116,1,3), (blue+116,1,3)])
                else:
                    for child in (red, blue):
                        expected.extend((child+64+i*4,4,x) for i,x in enumerate(POINT))
                    if hit != 1:
                        calls.append(OPACITY)
                    tint = hit != 1 and alpha >= 255
                    if tint:
                        calls.append(TINT)
                    expected.extend([(blue+116,1,3 if tint else 255), (red+116,1,255 if tint else 3)])
        assert calls == self.events
        assert [(p,n) for p,n in self.writes if not self.STACK-128 <= p <= self.STACK-n] == [
            (p,n) for p,n,v in expected], (invalid, mode, pair, hit, alpha, self.writes, expected)
        for (p,n), v in {(p,n):v for p,n,v in expected}.items():
            assert self.get(p,n) == v
        return self.visits


class AttachmentTraceTests(unittest.TestCase):
    run_host = host.GameRandomCurveRecordTests.run_host

    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.path = Path(tmp.name)
        src = (C/'src/game/generated_124260.c').read_text()
        types = src[src.index('typedef struct { f32 x, y, z; } EffectRayVector;'):
                    src.index('extern EffectRayVector D_800A5480;')]
        cls.fragment = TYPES + types + src[src.index('extern u8 D_800C35EA;'):
                                          src.index('\n}', src.index('void func_150F706C('))+2]
        rom = (C/'conker.us.bin').read_bytes()
        cls.gold = struct.unpack_from('>169I', rom, 0x12451C)
        assert struct.unpack_from('>I', rom, 0x22F0B4)[0] == UPDATE
        assert struct.unpack_from('>II', rom, 0x246674) == (bits(.001), bits(5000.))
        (cls.path/'u.c').write_text(cls.fragment + '\n')
        args = '-c -32 -G 0 -Xfullwarn -Xcpluscomm -signed -nostdinc -non_shared -Wab,-r4300_mul'
        args += ' -mips2 -o32 -O2 -g3 -o u.o u.c'
        subprocess.run([str(ROOT/'ido/ido5.3_recomp/cc'), *args.split()], cwd=cls.path, check=True)
        syms = {'func_15145740':DIRECTION, 'func_15081690':TRACE, 'func_1506196C':OPACITY,
                'func_1502EA98':TINT, 'D_800C35EA':MODE, 'D_800D9A50':RAY,
                '.rodata':LITERAL+4, 'D_800A1BB0':LITERAL}
        for obj in (cls.path/'u.o', C/'build/src/game/generated_124260.c.o'):
            data, refs = payload(obj, 'func_150F706C')
            assert len(refs) == 12 and tuple(bound_blob(data, refs, syms)) == cls.gold

    def test_trace_branches_and_child_aliases(self):
        seen = set()
        for case in itertools.product(range(3), (0,1,255), (0,1,2,3,7), (0,1,2,255), (-1,254,255,256)):
            guest = TraceGuest([0., 0., 0.])
            seen.update(guest.check_trace(self.gold, *case))
        # The taken branch executes the copied load at 96 and lands at 104.
        # The other path jumps to the epilogue before the original load.
        self.assertEqual(self.gold[96], self.gold[103])
        self.assertEqual(set(range(len(self.gold))) - seen, {103})

    def test_native_trace(self):
        self.fixture = self.fragment + r"""
u8 D_800C35EA;
EffectRayVector D_800D9A50;
static u32 actor[16], parent[40];
static u8 target[8];
static int hit, alpha, stage, error;
void func_15145740(u8 *o, EffectRayVector *dir, EffectRayVector *b, EffectRayVector *c, f32 f) {
    if (stage++ || o!=(u8 *)actor || dir!=&D_800D9A50 || b || c || f!=0) error=1;
    *dir=(EffectRayVector){1000,-2000,500};
    ((f32 *)actor)[5]=99;
}
void func_15081690(u8 *o, f32 x, f32 y, f32 z, f32 a, f32 b, f32 c, AttachmentTrace *out,
                   f32 length, s32 i, s32 j, s32 k, s32 l, s32 m, s32 n) {
    if (stage++!=1 || o!=(u8 *)actor || x!=2 || y!=43 || z!=-5 || a!=1 || b!=-2 || c!=.5f ||
        out!=(AttachmentTrace *)(parent+14) || length!=5000 || i || j || k!=1 || l!=-1 || m || n) error=2;
    out->target=target;
    out->point=(EffectRayVector){3.25f,-7,9};
    out->hit=hit;
}
s32 func_1506196C(u8 *p, s32 view) {
    if (stage++!=2 || p!=target || view) error=3;
    ((AttachmentTrace *)(parent+14))->target=target+4;
    return alpha;
}
void func_1502EA98(u8 *p, u32 r, u32 g, u32 b, u32 a, s32 x, s32 y) {
    if (stage++!=3 || p!=target+4 || r!=255 || g || b || a!=127 || x || y!=16) error=4;
}
"""
        self.run_host(r"""
        AttachedEffectPayload150F6DE4 *p=(void *)(parent+10);
        if (sizeof(*p)!=120 || (u8 *)&p->trace.hit!=(u8 *)parent+145) return 10;
        for (int invalid=0;invalid<3;invalid++)
        for (int mode=0;mode<3;mode++)
        for (int pair=0;pair<4;pair++)
        for (hit=0;hit<4;hit++)
        for (alpha=254;alpha<257;alpha++) {
            AttachmentChild child[2]={0};
            int valid=!invalid && mode!=1, both=pair==3;
            int query=valid && both && hit>1, tint=query && alpha>=255;
            int move=valid && both && hit;
            stage=0;
            D_800C35EA=mode;
            p->owner=(u8 *)actor;
            p->identity=253;
            actor[0]=invalid!=1;
            p->owner[59]=invalid==2?252:253;
            ((f32 *)actor)[5]=2;
            ((f32 *)actor)[6]=-3;
            ((f32 *)actor)[7]=-5;
            p->state=164;
            ((s16 *)parent)[7]=300;
            for (int i=0;i<2;i++) p->children[i]=(pair&(1<<i))?child+i:NULL;
            func_150F706C((u8 *)parent);
            if (error) return error;
            if (stage!=2*valid+query+tint || p->state!=164+valid) return 11;
            if (((s16 *)parent)[7]!=(invalid?-1:300)) return 12;
            for (int i=0;i<2;i++) {
                int code=invalid || !both ? 0 : move && i==tint ? -1 : 3;
                if (child[i].callback!=code) return 13;
                EffectRayVector v=child[i].position;
                if (v.x!=move*3.25f || v.y!=move*(-7) || v.z!=move*9) return 14;
            }
        }
        """)
