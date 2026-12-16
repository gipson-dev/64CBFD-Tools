"""Test the four random edge variants and the descriptor passed to the submitter."""
import csv
import re
import shutil
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.tests import test_game_positioned_emitter_descriptor as positioned
from tools.tests import test_game_random_dispatch as dispatch


from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_animation_timeline_oracle import bits
from tools.tests.test_game_queued_segment_writer import STACK

ROOT = Path(__file__).resolve().parents[2]


class GameRandomEdgeEmitterTests(unittest.TestCase):
    run_host = dispatch.GameRandomDispatchTests.run_host

    @classmethod
    def setUpClass(cls):
        positioned.GamePositionedEmitterDescriptorTests.setUpClass()
        cls.addClassCleanup(positioned.GamePositionedEmitterDescriptorTests.doClassCleanups)
        base = positioned.GamePositionedEmitterDescriptorTests
        cls.root, cls.types, cls.layouts = base.root, base.types, base.layouts
        cls.positioned_body = base.body
        cls.directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.directory.cleanup)
        cls.path = Path(cls.directory.name)
        source = (cls.root / 'conker/src/game/generated_113D60.c').read_text()
        cls.body = re.search(r's32 func_150E76D0\([^;{}]+\) \{\n.*?\n\}', source, re.S).group(0)
        cls.tags = re.search(r'typedef struct \{ s32 words\[3\]; \} EffectTags113D60;', source).group(0)
        cls.fixture = base.fixture.replace(base.body, cls.body).replace('captured.kind==4', 'captured.kind==5')
        callbacks = cls.tags + r'''
EffectTags113D60 D_80088A68,D_80088A74;
static u32 randoms[2];
static f32 fraction;
static int integerCalls,floatCalls,changeTables,error;
s32 func_150ADA20(void) {
    int i=integerCalls++;
    if(i>=2) { error=1; return 0; }
    if(changeTables==1 && i==1) {
        D_80088A68.words[0]=D_80088A68.words[1]=D_80088A68.words[2]=0xEE;
        D_80088A74.words[0]=D_80088A74.words[1]=D_80088A74.words[2]=0xDD;
    }
    return (s32)randoms[i];
}
f32 func_150ADA68(void) {
    floatCalls++;
    if(integerCalls!=2 || floatCalls!=1) error=2;
    if(changeTables==2) {
        D_80088A68.words[0]=D_80088A68.words[1]=D_80088A68.words[2]=0xCC;
        D_80088A74.words[0]=D_80088A74.words[1]=D_80088A74.words[2]=0xBB;
    }
    return fraction;
}
'''
        cls.fixture = cls.fixture.replace('u8 D_80088A64;', 'u8 D_80088A64;\n' + callbacks, 1)
        cls.fixture = cls.fixture.replace('calls=mutate=0; result=123;', r'''
calls=mutate=0; result=123;
D_80088A68.words[0]=72; D_80088A68.words[1]=73; D_80088A68.words[2]=74;
D_80088A74.words[0]=69; D_80088A74.words[1]=70; D_80088A74.words[2]=71;
randoms[0]=randoms[1]=0; fraction=0.25f;
integerCalls=floatCalls=changeTables=error=0;
''')

    def test_four_variants_unsigned_selection_and_positions(self):
        self.run_host(r'''
static u32 selectors[]={0,1,2,0x80000000,0xFFFFFFFE,0xFFFFFFFF};
static f32 fractions[]={0,0.25f,0.5f,0.75f,1,-1,2};
int v,j,k;
for(v=0;v<4;v++) for(j=0;j<6;j++) for(k=0;k<7;k++) {
    f32 x,y;
    initialize(); randoms[0]=0xFFFFFFFCu|v; randoms[1]=selectors[j]; fraction=fractions[k];
    if(func_150E76D0(2.5f,-123,0xFF,0xAB,(u8)0x156,(s16)0x18001,(s16)0xFFFF,pair,-7,0xCD,(s32)0x87654321)!=123) return 1;
    if(error || integerCalls!=2 || floatCalls!=1 || calls!=1 || !constants_match()) return 2;
    x=v<2 ? (v==0 ? 142.5f : -142.5f) : fractions[k]*260-130;
    y=v<2 ? fractions[k]*160-80 : (v==2 ? 107.5f : -107.5f);
    if(captured.position.x!=x || captured.position.y!=y || captured.scale[0]!=2.5f || captured.scale[1]!=2.5f) return 3;
    if(captured.tag!=(u8)((v<2?72:69)+selectors[j]%3) || captured.flags!=(0xF9|(v==0?2:v==2?4:0))) return 4;
    if(captured.id!=-123 || captured.duration!=0xAB || captured.opacity!=0x56
       || captured.size0!=(s16)0x8001 || captured.size1!=-1 || capturedPair!=pair) return 5;
    if(args[0] || args[1]!=-7 || args[2] || args[3]!=0xCD || args[4]!=(s32)0x87654321) return 6;
}
''')

    def test_snapshot_before_rng_and_tag_before_float_callback(self):
        self.run_host(r'''
int v,m;
for(v=0;v<4;v++) for(m=1;m<=2;m++) {
    initialize(); randoms[0]=v; randoms[1]=2; changeTables=m;
    func_150E76D0(3,500,9,100,255,64,3,pair,2,7,8);
    if(error || captured.tag!=(v<2?74:71) || captured.scale[0]!=3 || captured.scale[1]!=3) return 1;
    if(integerCalls!=2 || floatCalls!=1 || calls!=1) return 2;
}
''')

    def test_return_handles_narrowing_and_null_pair(self):
        self.run_host(r'''
static s32 results[]={0,1,-1,(s32)0x80000000};
static s32 values[]={0,-1,255,256,32767,32768,65535,65536};
int i,j;
for(i=0;i<4;i++) for(j=0;j<8;j++) {
    initialize(); result=results[i]; randoms[0]=1;
    if(func_150E76D0(-0.5f,(s16)values[j],(u8)values[j],(u8)values[j],values[j],values[j],values[j],0,0,0,0)!=result) return 1;
    if(captured.id!=(s16)values[j] || captured.flags!=((u8)values[j]&0xF9)
       || captured.duration!=(u8)values[j] || captured.opacity!=(u8)values[j]
       || captured.size0!=(s16)values[j] || captured.size1!=(s16)values[j]
       || capturedPair || !constants_match() || calls!=1) return 2;
}
''')

    def test_dispatcher_both_paths_use_actual_helpers(self):
        case = dispatch.GameRandomDispatchTests
        case.setUpClass()
        try:
            test = case('test_positioned_path_all_flags_unsigned_remainders_and_tail')
            fixture = re.sub(r's32 func_150E76D0\([^;{}]+\) \{.*?\n\}', self.body,
                             test.fixture, count=1, flags=re.S)
            self.assertNotEqual(fixture, test.fixture)
            fixture = re.sub(r's32 func_150E75A0\([^;{}]+\) \{.*?\n\}', self.positioned_body,
                             fixture, count=1, flags=re.S)
            self.assertIn(self.positioned_body, fixture)
            declarations = (self.tags + '\nextern EffectTags113D60 D_80088A68,D_80088A74; extern u8 D_80088A64;\n'
                            's32 func_1515548C(void *,s32,s32 *,s32,s32,u8,s32);\n')
            submit = r'''
EffectTags113D60 D_80088A68={{72,73,74}},D_80088A74={{69,70,71}};
u8 D_80088A64;
static u8 capturedTag;
s32 func_1515548C(void *data,s32 arg1,s32 *choices,s32 mode,s32 arg4,u8 slot,s32 context) {
    EmitterDescriptor113D60 *d=data;
    if(d->kind==4) { push('P'); positionCalls++; }
    else { push('A'); alternateCalls++; }
    capturedScale=d->scale[0]; capturedTag=d->tag;
    capturedPosition[0]=d->position.x; capturedPosition[1]=d->position.y;
    if(arg1 || arg4 || (d->kind!=4 && d->kind!=5) || d->scale[1]!=capturedScale) error=7;
    capture(d->id,(u8)d->flags,d->duration,d->opacity,d->size0,d->size1,choices,mode,slot,context);
    return -1;
}
'''
            test.fixture = test.types + self.layouts + '\n' + declarations + fixture[len(test.types):] + submit
            test.run_host(r'''
int v;
for(v=0;v<4;v++) {
    initialize(); samples[1]=0.875f; words[2]=v; words[3]=2;
    func_150E7290(0x23,0xAB,(s32)0x87654321);
    if(check_common(4) || alternateCalls!=1 || positionCalls || integers!=6 || floats!=4) return 1;
    if(capturedScale!=350 || captured[1]!=(9|(v==0?2:v==2?4:0)) || captured[2]!=(s32)(words[1]%26+100)) return 2;
    if(!trace_equals("FFFIIIIFASEIIT")) return 3;
    if(capturedTag!=(v<2?74:71)) return 4;
}
initialize(); D_80088A64=0xA7;
func_150E7290(0x23,0xAB,(s32)0x87654321);
if(check_common(4) || positionCalls!=1 || alternateCalls || captured[1]!=(9|2|0x40)) return 5;
if(capturedScale!=550 || capturedTag!=0xA7 || !trace_equals("FFFFFIIIIPSEIIT")) return 6;
''')
        finally:
            case.doClassCleanups()

    def test_independent_ido_body_and_call_targets(self):
        compiler = self.root / 'ido/ido5.3_recomp/cc'
        if not compiler.is_file():
            self.skipTest('IDO is unavailable')
        for tool in ('mips-linux-gnu-ld', 'mips-linux-gnu-objcopy'):
            if shutil.which(tool) is None:
                self.skipTest(tool + ' is unavailable')
        source, obj = self.path / 'edge.c', self.path / 'edge.o'
        source.write_text(self.types + self.layouts + self.tags + '\n'
            'extern EffectTags113D60 D_80088A68,D_80088A74; s32 func_150ADA20(void); f32 func_150ADA68(void);\n'
            's32 func_1515548C(void *,s32,s32 *,s32,s32,u8,s32);\n' + self.body + '\n')
        result = subprocess.run([str(compiler), '-c', '-32', '-G', '0', '-Xfullwarn',
            '-Xcpluscomm', '-signed', '-nostdinc', '-non_shared', '-Wab,-r4300_mul',
            '-mips2', '-o32', '-O2', '-g3', '-o', str(obj), str(source)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout + result.stderr, '')
        elf, binary, script = (self.path / ('edge' + suffix) for suffix in ('.elf', '.bin', '.ld'))
        script.write_text('SECTIONS { .text 0x150E76D0 : SUBALIGN(4) { *(.text) } }\n')
        subprocess.run(['mips-linux-gnu-ld', '-m', 'elf32btsmip', '-T', str(script), '-e', 'func_150E76D0',
            '--defsym=D_80088A68=0x80088A68', '--defsym=D_80088A74=0x80088A74',
            '--defsym=func_150ADA20=0x150ADA20', '--defsym=func_150ADA68=0x150ADA68',
            '--defsym=func_1515548C=0x1515548C', '-o', str(elf), str(obj)], check=True, capture_output=True)
        subprocess.run(['mips-linux-gnu-objcopy', '-O', 'binary', '-j', '.text', str(elf), str(binary)],
                       check=True, capture_output=True)
        words = list(struct.unpack('>' + 'I' * (binary.stat().st_size // 4), binary.read_bytes()))
        end = max(i for i, word in enumerate(words) if word == 0x03E00008) + 2
        self.assertEqual(end, 176)
        self.assertEqual(words[:end], raw_schedule(retail_words()))
        targets = [0x10000000 | ((word & 0x3FFFFFF) << 2) for word in words[:end] if word >> 26 == 3]
        self.assertEqual(targets.count(0x150ADA20), 3)
        self.assertEqual(targets.count(0x150ADA68), 2)
        self.assertEqual(targets.count(0x1515548C), 1)
        self.assertEqual(len(targets), 6)


ENTRY, SUBMIT = 0x150E76D0, 0x1515548C
INTEGER, FLOAT = 0x150ADA20, 0x150ADA68
TAGS = 0x80088A68
CASES = [(v, r, f, mutate) for v in range(4)
         for r in (0, 1, 2, 0x80000000, 0xfffffffe, 0xffffffff)
         for f in (-.25, .375, 1.) for mutate in (False, True)]


def retail_words():
    return list(struct.unpack_from('>177I', (ROOT/'conker/conker.us.bin').read_bytes(), 0x114b80))


def raw_schedule(retail):
    """Undo the retail copy of the shared slot load in the variant 1 exit."""
    assert retail[114:117] == [0xe7a60054, 0x10000030, 0x93b800d7]
    assert retail[116] == retail[163]
    raw = retail[:114] + [0x1000002f, retail[114]] + retail[117:]
    for i in (62, 65, 67, 101, 108):
        raw[i] -= 1
    return raw


class EdgeGuest(dispatch.DispatchGuest):
    def __init__(self, code, case, phase):
        variant, selector, self.fraction, mutate = case
        memory = dict.fromkeys(range(STACK-208, STACK+80), 0xad)
        memory.update(enumerate(struct.pack('>6I', 72, 73, 74, 69, 70, 71), TAGS))
        args = (0xdeadbeef, 0xbabe8001, 0xcafe00ff, 0x123400ab)
        dispatch.CameraRibbonOracle.__init__(self, code, memory, phase=phase, entry=ENTRY, args=args)
        self.frame = self.r[29]-176
        self.pair = 0x80123458 if phase else 0
        self.scale = -2.5 if phase else 3.5
        self.f[12] = bits(self.scale)
        self.result = 0x80000001 if phase else 0
        for i, value in enumerate((0x156, 0x18002, 0x2ffff, self.pair, 0xfffffff9, 0xabcde0cd, 0x87654321)):
            self.put(self.r[29]+16+i*4, value, 4)
        self.draws = iter((0xfffffffc | variant, selector))
        self.mutate = mutate
        self.events.clear()

    def record_call(self, target):
        assert self.r[29] == self.frame
        self.calls.append(target)
        if target == SUBMIT:
            self.args = tuple(self.arguments(7))
            p = self.frame+0x54
            self.descriptor = bytes(self.memory[p+i] for i in range(0x58))

    def hook(self, target):
        for i in (*range(1, 16), 24, 25):
            self.r[i] = 0xbabe0000+i
        self.f[:20] = [0xbad00000]*20
        for i in range(4):
            self.put(self.frame+4*i, 0xabad0000+i, 4)
        if target == INTEGER:
            self.r[2] = next(self.draws)
            if self.mutate and len(self.calls) == 2:
                for i in range(6):
                    self.put(TAGS+i*4, 0xee, 4)
        elif target == FLOAT:
            self.f[0] = bits(self.fraction)
        else:
            assert target == SUBMIT
            self.r[2] = self.result


class EdgeMatchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.code = retail_words()

    def test_paths(self):
        visited = set()
        for case in CASES:
            v, selector, fraction, mutate = case
            for phase in (0, 8):
                g = EdgeGuest(self.code, case, phase)
                expected = g.memory.copy()
                if mutate:
                    expected.update(enumerate(struct.pack('>6I', *([0xee]*6)), TAGS))
                g.run()
                visited.update(g.visits)
                self.assertEqual(g.calls, [INTEGER, INTEGER, FLOAT, SUBMIT], case)
                self.assertEqual(g.r[2], g.result)
                self.assertEqual(g.args, (g.frame+0x54, 0, g.pair, 0xfffffff9, 0, 0xcd, 0x87654321))
                x = (145-g.scale, g.scale-145, fraction*260-130, fraction*260-130)[v]
                y = (fraction*160-80, fraction*160-80, 110-g.scale, g.scale-110)[v]
                tag = (72 if v < 2 else 69) + selector % 3
                flags = 0xf9 | (2, 0, 4, 0)[v]
                descriptor = bytearray([0xad]*0x58)
                struct.pack_into('>4fB', descriptor, 0, x, y, g.scale, g.scale, tag)
                struct.pack_into('>4H', descriptor, 0x12, 0x8001, flags, 0x8002, 0xffff)
                descriptor[0x1a:0x24] = bytes((5, 255, 230, 190, 0xab, 255, 255, 255, 255, 0x56))
                struct.pack_into('>7I2B', descriptor, 0x24, 1, 0, 0, 7, 60, 128, 32, 0, 10)
                self.assertEqual(g.descriptor, descriptor, case)

                def external(memory):
                    return {a: b for a, b in memory.items() if not g.frame <= a < g.frame+192}
                self.assertEqual(external(g.memory), external(expected))
        # The selector is masked to two bits, so switch defaults cannot execute.
        # Branch-likely delay slots also bypass two duplicate constant loads.
        shift = 177-len(self.code)
        unreachable = {67, 68, 101, 102, 110, 148-shift, 149-shift, 158-shift}
        self.assertEqual({i for i in range(len(self.code)) if ENTRY+4*i not in visited}, unreachable)

    def test_linked(self):
        c = ROOT/'conker'
        rom = (c/'conker.us.bin').read_bytes()
        elf = (c/'build/conker.us.elf').read_bytes()
        syms = {n:r[1] for _,n,r,_ in symbol_rows(elf) if n}
        self.assertEqual(syms['func_150E76D0'], ENTRY)
        for addr, offset, size in ((ENTRY, 0x114b80, 708), (0x150E7290, 0x114740, 784)):
            pos = elf_slot_offset(elf, addr, size)
            self.assertEqual(elf[pos:pos+size], rom[offset:offset+size])
        data, refs = payload(c/'build/src/game/generated_113D60.c.o', 'func_150E76D0')
        self.assertEqual(bound_blob(data, refs, syms), self.code)
        self.assertEqual(len(refs), 10)
        with (c/'retail_word_patches.us.csv').open() as ledger:
            rows = [r for r in csv.DictReader(ledger) if r['function'] == 'func_150E76D0']
        self.assertEqual([int(r['offset'], 0)//4 for r in rows], [62, 65, 67, 101, 108, 114, 115])
        self.assertEqual([int(r['insert_after'], 0) for r in rows if r['insert_after']], [self.code[163]])

    def test_raw_schedule(self):
        self.code = raw_schedule(self.code)
        self.test_paths()


if __name__ == '__main__':
    unittest.main()
