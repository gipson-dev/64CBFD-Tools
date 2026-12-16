"""Verify both random dispatch paths against retail, including the shared packet."""
import csv
import hashlib
import re
import shutil
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_animation_timeline_oracle import bits, floating
from tools.tests.test_game_camera_ribbon_renderer_recovery import CameraRibbonOracle
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_queued_segment_writer import STACK
from tools.tests.test_game_random_curve_record import START

ROOT = Path(__file__).resolve().parents[2]


class GameRandomDispatchTests(unittest.TestCase):
    def run_host(self, body):
        source = self.path / (self._testMethodName + ".c")
        binary = source.with_suffix("")
        source.write_text(self.fixture + "static int run(void) {\n" + body + "\nreturn 0;\n}\n" + START)
        for opt in ("-O0", "-O2"):
            args = [*native_command(opt), "-mstackrealign", str(source), "-o", str(binary)]
            result = subprocess.run(args, cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr[:1500])
            self.assertEqual(subprocess.run([str(binary)], timeout=5).returncode, 0, opt)

    @classmethod
    def setUpClass(cls):
        cls.root = ROOT
        source = (cls.root / "conker/src/game/generated_113D60.c").read_text()
        cls.body = re.search(r"void func_150E7290\(u8 index, u8 slot, s32 context\) \{\n.*?\n\}", source, re.S).group(0)
        cls.pair = re.search(r"typedef struct \{ s32 words\[2\]; \} EffectPair113D60;", source).group(0)
        cls.packet = re.search(r"typedef struct RandomPacket113D60 \{.*?\} RandomPacket113D60;", source, re.S).group(0)
        cls.directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.directory.cleanup)
        cls.path = Path(cls.directory.name)
        cls.types = "typedef unsigned char u8; typedef signed char s8; typedef short s16; typedef unsigned short u16; typedef int s32; typedef unsigned int u32; typedef float f32;\n"
        cls.fixture = cls.types + cls.pair + cls.packet + r'''
f32 D_800A1340,D_800A1344,D_800A1348,D_800A134C;
EffectPair113D60 D_80088A5C;
static f32 samples[5],capturedPosition[2],capturedScale;
static u32 words[6];
static s32 captured[11];
static int floats,integers,positionCalls,alternateCalls,soundCalls,eventCalls,packetCalls,error,mutate;
static char trace[32]; static int traceCount;
static RandomPacket113D60 capturedPacket;
static void push(char code) { if(traceCount>=31) error=1; else trace[traceCount++]=code; }
int trace_equals(const char *expected) {
    int i=0;
    while(expected[i]) { if(i>=traceCount || trace[i]!=expected[i]) return 0; i++; }
    return i==traceCount;
}
f32 func_150ADA68(void) {
    int index=floats++;
    push('F');
    if(index>=5) { error=2; return 0; }
    if(mutate && index==1) { D_80088A5C.words[0]=99; D_80088A5C.words[1]=100; }
    return samples[index];
}
s32 func_150ADA20(void) {
    int index=integers++;
    push('I');
    if(index>=6) { error=3; return 0; }
    if(mutate && index==3) D_800A1348=4;
    return (s32)words[index];
}
static void capture(s16 id,u8 flags,s32 duration,s32 opacity,s32 size0,s32 size1,s32 *pair,s32 mode,u8 slot,s32 context) {
    captured[0]=id; captured[1]=flags; captured[2]=duration; captured[3]=opacity;
    captured[4]=size0; captured[5]=size1; captured[6]=pair[0]; captured[7]=pair[1];
    captured[8]=mode; captured[9]=slot; captured[10]=context;
}
s32 func_150E75A0(f32 *position,f32 scale,s16 id,u8 flags,u8 duration,u8 opacity,
                 s16 size0,s16 size1,s32 *pair,s32 mode,u8 slot,s32 context) {
    push('P'); positionCalls++;
    capturedPosition[0]=position[0]; capturedPosition[1]=position[1]; capturedScale=scale;
    capture(id,flags,duration,opacity,size0,size1,pair,mode,slot,context);
    return -1;
}
s32 func_150E76D0(f32 scale,s16 id,u8 flags,u8 duration,s32 opacity,s32 size0,
                 s32 size1,s32 *pair,s32 mode,u8 slot,s32 context) {
    push('A'); alternateCalls++; capturedScale=scale;
    capture(id,flags,duration,opacity,size0,size1,pair,mode,slot,context);
    return 0;
}
u16 func_10010F30(s32 id,u16 volume,u8 arg2,s16 arg3,u8 arg4) {
    push('S'); soundCalls++;
    if(id!=0x360 || volume!=0x7FFF || arg2 || arg3 || arg4) error=4;
    return 0;
}
void func_15164F0C(u8 kind,u8 index,s32 arg2,u8 slot,s32 context) {
    push('E'); eventCalls++;
    if(kind!=1 || index!=0x23 || arg2 || slot!=0xAB || context!=(s32)0x87654321) error=5;
}
s32 func_151D8868(void *input,s32 arg1,s32 arg2,s32 arg3) {
    RandomPacket113D60 *packet=input;
    push('T'); packetCalls++;
    capturedPacket.kind=packet->kind; capturedPacket.duration=packet->duration;
    capturedPacket.count=packet->count; capturedPacket.mode=packet->mode; capturedPacket.index=packet->index;
    if(arg1 || arg2!=255 || arg3) error=6;
    return -1;
}
void initialize(void) {
    int i;
    D_800A1340=0.125f; D_800A1344=0.75f; D_800A1348=D_800A134C=2;
    D_80088A5C.words[0]=4; D_80088A5C.words[1]=5;
    samples[0]=0.0625f; samples[1]=0.5f; samples[2]=0.25f; samples[3]=0.75f; samples[4]=0.5f;
    words[0]=0x80000000; words[1]=1; words[2]=0; words[3]=0xFFFFFFFF;
    words[4]=0x80000001; words[5]=0xFFFFFFFE;
    floats=integers=positionCalls=alternateCalls=soundCalls=eventCalls=packetCalls=error=mutate=traceCount=0;
    for(i=0;i<11;i++) captured[i]=-999;
}
int check_common(int tail) {
    if(error || soundCalls!=1 || eventCalls!=1 || packetCalls!=1) return 1;
    if(captured[0]!=(s16)(words[0]%201+500) || captured[3]!=255 || captured[4]!=64
       || captured[5]!=3 || captured[6]!=4 || captured[7]!=5 || captured[8]!=2
       || captured[9]!=0xAB || captured[10]!=(s32)0x87654321) return 2;
    if(capturedPacket.kind!=1 || capturedPacket.duration!=(s16)(words[tail]%26+25)
       || capturedPacket.count!=(u8)(words[tail+1]%6+3) || capturedPacket.mode!=1
       || capturedPacket.index!=-1) return 3;
    return 0;
}
''' + cls.body + "\n"

    def test_outer_gate_equal_above_and_nan_have_no_submissions(self):
        self.run_host(r'''
int i;
for(i=0;i<3;i++) {
    union { u32 word; f32 value; } nan;
    initialize(); nan.word=0x7FC00000;
    samples[0]=i==0 ? 0.125f : i==1 ? 1 : nan.value;
    func_150E7290(0x23,0xAB,(s32)0x87654321);
    if(error || floats!=1 || integers || positionCalls || alternateCalls || soundCalls || eventCalls || packetCalls) return 1;
    if(!trace_equals("F")) return 2;
}
''')

    def test_positioned_path_all_flags_unsigned_remainders_and_tail(self):
        self.run_host(r'''
int flags;
for(flags=0;flags<4;flags++) {
    initialize(); words[1]=(flags&1) ? 0xFFFFFFFF : 0x80000000;
    words[2]=(flags&2) ? 0x80000001 : 0xFFFFFFFE;
    func_150E7290(0x23,0xAB,(s32)0x87654321);
    if(check_common(4) || positionCalls!=1 || alternateCalls || floats!=5 || integers!=6) return 1;
    if(capturedPosition[0]!=-75 || capturedPosition[1]!=50 || capturedScale!=550) return 2;
    if(captured[1]!=(9 | ((flags&1)?2:0) | ((flags&2)?4:0)) || captured[2]!=(s32)(words[3]%26+100)) return 3;
    if(!trace_equals("FFFFFIIIIPSEIIT")) return 4;
}
''')

    def test_alternate_path_threshold_boundary_and_nan(self):
        self.run_host(r'''
int i;
for(i=0;i<3;i++) {
    union {u32 word;f32 value;} nan;
    initialize(); nan.word=0x7FC00000;
    samples[1]=i==0 ? 0.75f : i==1 ? 1 : nan.value;
    samples[2]=0.5f;
    func_150E7290(0x23,0xAB,(s32)0x87654321);
    if(check_common(2) || positionCalls || alternateCalls!=1 || floats!=3 || integers!=4) return 1;
    if(capturedScale!=400 || captured[1]!=9 || captured[2]!=(u8)(words[1]%26+100)) return 2;
    if(!trace_equals("FFFIIASEIIT")) return 3;
}
''')

    def test_pair_snapshot_and_scale_read_after_rng_callbacks(self):
        self.run_host(r'''
initialize(); mutate=1;
func_150E7290(0x23,0xAB,(s32)0x87654321);
if(check_common(4) || capturedScale!=1100 || D_80088A5C.words[0]!=99) return 1;
if(!trace_equals("FFFFFIIIIPSEIIT")) return 2;
''')

    def test_packet_layout_and_independent_ido_body_fit(self):
        self.run_host(r'''
if(sizeof(RandomPacket113D60)!=8 || __builtin_offsetof(RandomPacket113D60,duration)!=2
   || __builtin_offsetof(RandomPacket113D60,count)!=4 || __builtin_offsetof(RandomPacket113D60,mode)!=5
   || __builtin_offsetof(RandomPacket113D60,index)!=6) return 1;
''')
        compiler = self.root / "ido/ido5.3_recomp/cc"
        if not compiler.is_file():
            self.skipTest("IDO compiler is unavailable")
        for tool in ("mips-linux-gnu-ld", "mips-linux-gnu-objcopy"):
            if shutil.which(tool) is None:
                self.skipTest(tool + " is unavailable")
        original = (self.root / "conker/src/game/generated_113D60.c").read_text()
        prototypes = original[original.index("s32 func_150E75A0("):original.index("f32 func_150484A0(")]
        source, obj = self.path / "dispatch.c", self.path / "dispatch.o"
        source.write_text(self.types+self.pair+self.packet+"\n"+prototypes+
            "extern f32 D_800A1340,D_800A1344,D_800A1348,D_800A134C; extern EffectPair113D60 D_80088A5C;\n"
            "f32 func_150ADA68(void); s32 func_150ADA20(void);\n"+self.body+"\n")
        result = subprocess.run([str(compiler),"-c","-32","-G","0","-Xfullwarn","-Xcpluscomm",
            "-signed","-nostdinc","-non_shared","-Wab,-r4300_mul","-mips2","-o32","-O2","-g3",
            "-o",str(obj),str(source)],capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertEqual(result.stdout+result.stderr,"")
        elf,binary,script=(self.path/("dispatch"+suffix) for suffix in (".elf",".bin",".ld"))
        script.write_text("SECTIONS { .text 0x150E7290 : SUBALIGN(4) { *(.text) } }\n")
        addresses = {name: int(name.split("_")[1],16) for name in
            ("func_150ADA68","func_150ADA20","func_150E75A0","func_150E76D0","func_10010F30",
             "func_15164F0C","func_151D8868","D_800A1340","D_800A1344","D_800A1348","D_800A134C","D_80088A5C")}
        subprocess.run(["mips-linux-gnu-ld","-m","elf32btsmip","-T",str(script),"-e","func_150E7290",
            *("--defsym=%s=0x%X"%(name,address) for name,address in addresses.items()),
            "-o",str(elf),str(obj)],check=True,capture_output=True,text=True)
        subprocess.run(["mips-linux-gnu-objcopy","-O","binary","-j",".text",str(elf),str(binary)],
                       check=True,capture_output=True,text=True)
        data=binary.read_bytes()
        words=struct.unpack(">"+"I"*(len(data)//4),data)
        end=max(i for i,word in enumerate(words) if word==0x03E00008)+2
        self.assertEqual(end,196)
        self.assertEqual(hashlib.sha256(data[:784]).hexdigest(),
                         "ce03f9a1b1893b8a3acf02603dfc56963f08062afb21c98b2ba4bf29eb803907")
        self.assertEqual(words[0],0x27BDFF98)
        callTargets={0x10000000 | ((word&0x3FFFFFF)<<2) for word in words[:end] if word>>26==3}
        self.assertEqual(callTargets,{value for name,value in addresses.items() if name.startswith("func_")})
        self.assertEqual(data[end*4:],bytes(len(data)-end*4))


ENTRY = 0x150E7290
FLOAT, INTEGER, POSITIONED, EDGE = 0x150ADA68, 0x150ADA20, 0x150E75A0, 0x150E76D0
SOUND, EVENT, PACKET = 0x10010F30, 0x15164F0C, 0x151D8868
PAIR, CONSTANTS = 0x80088A5C, 0x800A1340
CASES = [(outer, inner, seed, mutate)
         for outer, inner in ((.125, 0), (.25, 0), (float('nan'), 0), (0, .75),
                              (.0625, .5), (.0625, 1), (0, float('nan')))
         for seed in range(12) for mutate in (False, True)]


def streams(case):
    outer, inner, seed, _ = case
    return ([outer, inner, seed/16, (15-seed)/16, .375],
            [0x80000000 + seed, 0xfffffffe | (seed & 1),
             0x80000000 | ((seed >> 1) & 1), 0xffffffff-seed, 201*seed, 26*seed+5])


def expected(case):
    outer, inner, seed, mutate = case
    floats, words = streams(case)
    if not outer < .125:
        return [(FLOAT,)]
    position = inner < .75
    nf, ni = (5, 4) if position else (3, 2)
    calls = [(FLOAT,)]*nf + [(INTEGER,)]*ni
    scale = (4 if mutate else 2)
    effect_id = words[0] % 201 + 500
    duration = words[ni-1] % 26 + 100
    values = (duration, 255, 64, 3, 4, 5, 2, 0xab, 0x87654321)
    if position:
        flags = 9 | (seed & 3)*2
        calls.append((POSITIONED, bits(floats[2]*300-150), bits(floats[3]*200-100),
                      bits((floats[4]*150+200)*scale), effect_id, flags, *values))
    else:
        calls.append((EDGE, bits((floats[2]*100+150)*scale), effect_id, 9, *values))
    calls.extend([(SOUND, 0x360, 0x7fff, 0, 0, 0), (EVENT, 1, 0x23, 0, 0xab, 0x87654321),
                  (INTEGER,), (INTEGER,),
                  (PACKET, 1, words[ni] % 26+25, words[ni+1] % 6+3, 1, 255, 0, 255, 0)])
    return calls


class DispatchGuest(CameraRibbonOracle):
    def __init__(self, code, case, phase):
        memory = dict.fromkeys(range(STACK-128, STACK+64), 0xad)
        memory.update(enumerate(struct.pack('>II', 4, 5), PAIR))
        memory.update(enumerate(struct.pack('>ffff', .125, .75, 2, 2), CONSTANTS))
        super().__init__(code, memory, phase=phase, entry=ENTRY,
                         args=(0xbeef0023, 0xabcd00ab, 0x87654321))
        self.frame = self.r[29]-104
        self.floats, self.words = streams(case)
        self.mutate = case[-1]
        self.nf = self.ni = 0
        self.events.clear()

    def execute(self, word):
        if word >> 26 == 0 and word & 63 == 27:
            a, b = (self.r[word >> shift & 31] for shift in (21, 16))
            self.remainder = (a & 0xffffffff) % (b & 0xffffffff)
        elif word >> 26 == 0 and word & 63 == 16:
            self.r[word >> 11 & 31] = self.remainder
        else:
            super().execute(word)

    def record_call(self, target):
        assert self.r[29] == self.frame
        if target in (FLOAT, INTEGER):
            args = []
        elif target in (POSITIONED, EDGE):
            if target == POSITIONED:
                pos, *args = self.arguments(12)
                assert pos == self.frame+0x58
                coords = [self.get(pos+i, 4) for i in (0, 4)]
            else:
                args = list(self.arguments(11))
                args[0] = self.f[12]
                coords = []
            pair = args[7]
            assert pair == self.frame+0x60
            args = coords + args[:7] + [self.get(pair, 4), self.get(pair+4, 4)] + args[8:]
        elif target == PACKET:
            p, *tail = self.arguments(4)
            assert p == self.frame+0x50
            args = [self.get(p, 1), self.get(p+2, 2), self.get(p+4, 1),
                    self.get(p+5, 1), self.get(p+6, 1), *tail]
        else:
            assert target in (SOUND, EVENT)
            args = self.arguments(5)
        self.calls.append((target, *args))

    def hook(self, target):
        for i in (*range(1, 16), 24, 25):
            self.r[i] = 0xbabe0000+i
        self.f[:20] = [0xbad00000]*20
        for i in range(4):
            self.put(self.frame+4*i, 0xabad0000+i, 4)
        if target == FLOAT:
            if self.mutate and self.nf == 1:
                self.put(PAIR, 99, 4)
                self.put(PAIR+4, 100, 4)
            self.f[0] = bits(self.floats[self.nf])
            self.nf += 1
        elif target == INTEGER:
            if self.mutate and self.ni == (3 if self.nf == 5 else 1):
                self.put(CONSTANTS+(8 if self.nf == 5 else 12), bits(4), 4)
            self.r[2] = self.words[self.ni]
            self.ni += 1


class DispatchMatchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = (ROOT/'conker/conker.us.bin').read_bytes()
        cls.code = list(struct.unpack_from('>196I', cls.rom, 0x114740))

    def test_paths(self):
        visited = set()
        for case in CASES:
            for phase in (0, 8):
                guest = DispatchGuest(self.code, case, phase)
                want = guest.memory.copy()
                outer, inner, _, mutate = case
                if mutate and outer < .125:
                    want.update(enumerate(struct.pack('>II', 99, 100), PAIR))
                    want.update(enumerate(struct.pack('>f', 4), CONSTANTS+(8 if inner < .75 else 12)))
                guest.run()
                self.assertEqual(guest.calls, expected(case), case)
                def external(memory):
                    return {a:v for a,v in memory.items() if not guest.frame <= a < guest.frame+116}
                self.assertEqual(external(guest.memory), external(want), case)
                visited.update(guest.visits)
        self.assertEqual({ENTRY+4*i for i in range(196)}, visited)

    def test_linked(self):
        c = ROOT/'conker'
        elf = (c/'build/conker.us.elf').read_bytes()
        syms = {n:r[1] for _,n,r,_ in symbol_rows(elf) if n}
        self.assertEqual(syms['func_150E7290'], ENTRY)
        self.assertEqual(struct.unpack_from('>I', self.rom, 0xcfad8)[0],
                         0x0c000000 | ((ENTRY >> 2) & 0x3ffffff))
        for addr, offset, size in ((ENTRY, 0x114740, 784), (0x150A25D4, 0xcfa84, 440)):
            pos = elf_slot_offset(elf, addr, size)
            self.assertEqual(elf[pos:pos+size], self.rom[offset:offset+size])
        data, refs = payload(c/'build/src/game/generated_113D60.c.o', 'func_150E7290')
        self.assertEqual(bound_blob(data, refs, syms), self.code)
        self.assertEqual(len(refs), 29)
        with (c/'retail_word_patches.us.csv').open() as ledger:
            self.assertFalse(any(r['function']=='func_150E7290' for r in csv.DictReader(ledger)))


if __name__ == "__main__":
    unittest.main()
