"""Exercise the US record-update callback through D_80089CB8[13] and directly."""
import csv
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
from tools.tests.test_game_channel_dispatch import array
from tools.tests.test_game_character_effect_pair import WindowCode, WindowBoundary
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_queued_segment_writer import STACK
from tools.tests.test_game_random_curve_record import START

ROOT = Path(__file__).resolve().parents[2]
C = ROOT / 'conker'
ENTRY, SLOT, DISPATCH = 0x15191520, 0x80089CEC, 0x1513D034
RECORD, STEP = 0x110000, 0x800BE9A4
BOUNDS, HEIGHT, RANDOM = 0x1514672C, 0x15046C80, 0x150ADA20
SPECIAL, SCATTER, SIMPLE = 0x151DBCBC, 0x151D9B8C, 0x151DAB58
COUNTS = {ENTRY: 1, BOUNDS: 1, HEIGHT: 4, RANDOM: 0, SPECIAL: 7, SCATTER: 11, SIMPLE: 7}
OFFSETS = (0x2C, 0x30, 0x34, 0x38, 0x3C, 0x40, 0x44, 0x48, 0x110, 0x114, 0x118,
           0x11C, 0x120, 0x128)
# Width, height, position, endpoint, velocity, acceleration, damping, blend, step.
CASES = (
    (3., 4., 8., 9., 10., 3., 2., -4., 1., 2., 3., -1., .5, 1., 1.),
    (-3., .125, 2., -3., 4., 0., 8., 9., -7., 6., 5., -3., .33, 0., .75),
    (.8, 7., -31., 12., .99, 74., -4., 12., .023, -3., -7., 1.4, 1.2, .48, .62),
    (7., 1., 3., 4., 5., -3., 14., -5., -1., 6., 8., .25, -.5, 1.25, 0.),
    (1., 2., -1., -8., 0., 8., 9., -2., .1, -4., -6., -3., .2, -.5, 2.),
)
# Rejection, miss, state 3, odd RNG (including both ends of the range), even RNG.
PATHS = ((0, 0), (1, 0), (2, 0), (3, 0), (3, 40), (3, 0xFFFFFFFF), (4, 0))


def f(x):
    return floating(bits(x))


def model(case, mode):
    values = list(map(f, case))
    w, h = values[:2]
    vx, vy, vz, acc, damping, blend, step = values[8:]
    factor = f(damping * step)
    dv = f(acc * step)
    speed = [f(vx * factor), f(vy + dv), f(vz * factor)]
    delta = [f(f(f(a + b) * .5) * step) for a, b in zip(speed, (vx, vy, vz))]
    delta[1] = f(f(vy * step) + f(f(dv * step) * .5))
    pos = [f(a + b) for a, b in zip(values[2:5], delta)]
    end = [f(a + f(f(f(b + d) - a) * blend)) for a, b, d in zip(pos, values[5:8], delta)]
    probe = [pos[0], f(values[3] - h), pos[2]]
    scale = f(f(h * w) * f((0., 0., .25, .15, .05)[mode]))
    return tuple(map(bits, (*pos, *end, *speed, *probe, f(pos[1] - h), scale)))


class ImpactGuest(CameraRibbonOracle):
    def __init__(self, body, case, mode, rng, phase, caller):
        memory = {}
        for base, size in ((STACK - 144, 192), (RECORD, 384), (STEP, 4), (0x800A801C, 8), (SLOT, 4)):
            memory.update(dict.fromkeys(range(base, base + size), 0xAD))
        links = {ENTRY + 4*i: word for i, word in enumerate(body)} if caller else {}
        super().__init__(caller or body, memory, phase=phase, entry=DISPATCH if caller else ENTRY,
                         args=(RECORD,), connected=links)
        self.mode, self.rng = mode, rng
        self.expected = model(case, mode)
        self.point = STACK + phase - 128 + 0x54
        self.put(SLOT, ENTRY, 4)
        self.put(STEP, bits(case[-1]), 4)
        self.put(0x800A801C, bits(.15), 4)
        self.put(0x800A8020, bits(.05), 4)
        for off, value in zip(OFFSETS, case):
            self.put(RECORD + off, bits(value), 4)
        for off, value in ((1, 193), (12, 187), (0x5C, 207), (0x70, 13), (0x16C, 203)):
            self.put(RECORD + off, value, 1)
        self.image = bytearray(self.get(RECORD+i, 1) for i in range(384))
        for off, v in zip(OFFSETS[2:11], self.expected):
            struct.pack_into('>I', self.image, off, v)
        if caller:
            self.r[7] = 0
            self.code = WindowCode(self.code, self)
            self.code.ends = (0x1513D070,)
            self.code[0x1513D070] = 0
        self.events.clear()

    def execute(self, word):
        if word & 0xFC00FFFF == 0x1B:  # divu
            dividend, divisor = self.r[word >> 21 & 31], self.r[word >> 16 & 31]
            assert divisor != 0
            self.remainder = dividend % divisor
        elif word & 0xFFFF07FF == 0x10:  # mfhi
            self.r[word >> 11 & 31] = self.remainder
        else:
            super().execute(word)

    def record_call(self, target):
        assert target in COUNTS
        self.calls.append(target)
        if target == ENTRY:
            assert self.r[4] == RECORD

    def hook(self, target):
        args = tuple(self.arguments(COUNTS[target])) if COUNTS[target] else ()
        expected = self.expected
        ret = 0
        if target in (BOUNDS, HEIGHT):
            assert tuple(self.get(self.point + i*4, 4) for i in range(3)) == expected[9:12]
            if target == BOUNDS:
                assert args == (self.point,)
                ret = int(self.mode != 0)
            else:
                assert args == (self.point, 0, expected[12], RECORD + 0x148)
                ret = int(self.mode >= 2)
                if ret:
                    state = 3 if self.mode == 2 else 5
                    self.put(RECORD + 0x148, bits(-13.25), 4)
                    self.put(RECORD + 0x165, state, 1)
                    struct.pack_into('>I', self.image, 0x148, bits(-13.25))
                    self.image[0x165] = state
        elif target == RANDOM:
            ret = self.rng if self.calls.count(RANDOM) == 2 else int(self.mode == 3)
        else:
            assert tuple(self.get(self.point+i*4, 4) for i in range(3)) == (
                expected[9], bits(-13.25), expected[11])
            middle = {SPECIAL: (RECORD + 0x14C, self.point),
                      SCATTER: (RECORD + 0x14C, self.point, 80 + self.rng % 41, 1, 1, 0),
                      SIMPLE: (self.point, 1)}[target]
            assert args == (203, expected[13], 207, *middle, 187, 193), args
        for i in (*range(1, 16), 24, 25):
            self.r[i] = 0xBAAD0000 + i
        self.r[2] = ret
        self.f[:20] = [0xABCD0000+i for i in range(20)]


def check(body, case, mode, rng, phase=0, caller=None):
    vm = ImpactGuest(body, case, mode, rng, phase, caller)
    try:
        vm.run()
    except WindowBoundary:
        assert caller and vm.r[29] == STACK + phase and vm.r[4] == RECORD
        assert vm.r[7] == int(mode != 1) and vm.f[20:] == vm.saved_f
    else:
        assert not caller
    calls = ([ENTRY] if caller else []) + [BOUNDS] + ([HEIGHT] if mode else [])
    assert vm.calls == calls + ([], [], [SPECIAL], [RANDOM, RANDOM, SCATTER], [RANDOM, SIMPLE])[mode]
    assert vm.r[2] == int(mode == 1)
    assert bytes(vm.get(RECORD+i, 1) for i in range(384)) == vm.image
    return vm


class RecordImpactTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = (C/'conker.us.bin').read_bytes()
        cls.elf = (C/'build/conker.us.elf').read_bytes()
        cls.code = list(struct.unpack_from('>215I', cls.rom, 0x1BE9D0))
        cls.caller = list(struct.unpack_from('>15I', cls.rom, 0x16A4E4))
        text = (C/'src/game/generated_1BA1D0.c').read_text()
        start = text.index('typedef struct HeightResult71820 {')
        cls.fragment = text[start:text.index('\n}', text.index('s32 func_15191520(', start))+2]

    def test_no_guards(self):
        with (C/'retail_word_patches.us.csv').open() as ledger:
            self.assertFalse(any(r['function'] == 'func_15191520' for r in csv.DictReader(ledger)))

    def test_linked(self):
        syms = {n: r[1] for _, n, r, _ in symbol_rows(self.elf) if n}
        self.assertEqual(syms['func_15191520'], ENTRY)
        for address, offset, size in ((ENTRY, 0x1BE9D0, 860), (SLOT, 0x22E7AC, 4),
                                      (DISPATCH, 0x16A4E4, 60), (0x800A801C, 0x24CADC, 8)):
            at = elf_slot_offset(self.elf, address, size)
            self.assertEqual(self.elf[at:at+size], self.rom[offset:offset+size])
        self.assertEqual(struct.unpack_from('>I', self.rom, 0x22E7AC)[0], ENTRY)
        self.assertEqual(struct.unpack_from('>ff', self.rom, 0x24CADC), (f(.15), f(.05)))
        obj = C/'build/src/game/generated_1BA1D0.c.o'
        body, refs = payload(obj, 'func_15191520')
        self.assertEqual(len(refs), 13)
        self.assertEqual(bound_blob(body, refs, syms), self.code)

    def test_paths(self):
        visited = set()
        for case in CASES:
            for mode, rng in PATHS:
                for phase in (0, 8):
                    direct = check(self.code, case, mode, rng, phase)
                    check(self.code, case, mode, rng, phase, self.caller)
                    visited.update(direct.visits)
        # The likely branch executes the duplicated load at 158 and goes to 191.
        self.assertEqual(self.code[158], self.code[190])
        self.assertEqual({ENTRY+4*i for i in range(215)} - visited, {ENTRY+4*190})

    def test_native(self):
        rows = [(mode, rng, list(map(bits, case)), model(case, mode))
                for case in CASES for mode, rng in PATHS]
        fixture = '#include <ultra64.h>\n#include "structs.h"\n'
        fixture += 'extern f32 D_800BE9A4; s32 func_150ADA20(void);\n'
        fixture += self.fragment + """
static const struct Row {
    u32 mode, rng, inputs[15], expected[14];
} rows[] = """ + array(rows) + """;
static const int offsets[] = """ + array(OFFSETS) + """;
static const struct Row *row;
static u8 record[384] __attribute__((aligned(8)));
static u8 image[384] __attribute__((aligned(8)));
static int stage, failed;
static struct17 *probe;
f32 D_800BE9A4, D_800A801C=.15f, D_800A8020=.05f;
static u32 word(f32 v) { union {f32 f; u32 u;} x={v}; return x.u; }
static f32 value(u32 v) { union {u32 u; f32 f;} x={v}; return x.f; }
static int pointOK(struct17 *p, int after) {
    return p==probe && word(p->unk0)==row->expected[9] && word(p->unk8)==row->expected[11]
           && word(p->unk4)==(after ? word(-13.25f) : row->expected[10]);
}
s32 func_1514672C(struct17 *p) {
    probe=p;
    if(stage++ || !pointOK(p,0)) failed=1;
    return row->mode!=0;
}
s32 func_15046C80(f32 *p, u16 selector, f32 threshold, HeightResult71820 *hit) {
    if(stage++!=1 || !pointOK((struct17 *)p,0) || selector || word(threshold)!=row->expected[12]
       || (u8 *)hit!=record+0x148) failed=2;
    if(row->mode<2) return 0;
    hit->height=*(f32 *)(image+0x148)=-13.25f;
    hit->state=image[0x165]=row->mode==2 ? 3 : 5;
    return 1;
}
s32 func_150ADA20(void) {
    if(stage==2) { stage++; return row->mode==3; }
    if(stage++!=3 || row->mode!=3) failed=3;
    return (s32)row->rng;
}
static void impact(int mode, int index, u8 type, f32 size, int color, struct17 *p, int a, int b) {
    if(stage++!=index || row->mode!=(u32)mode || type!=203 || word(size)!=row->expected[13]
       || color!=207 || !pointOK(p,1) || a!=187 || b!=193) failed=4;
}
void func_151DBCBC(u8 t, f32 s, s16 c, s16 *v, struct17 *p, u8 a, s32 b) {
    if((u8 *)v!=record+0x14C) failed=5;
    impact(2,2,t,s,c,p,a,b);
}
void func_151D9B8C(u8 t, f32 s, u8 c, s16 *v, struct17 *p, s16 n, u8 x, u8 y, u8 z, u8 a, s32 b) {
    if((u8 *)v!=record+0x14C || n!=(s16)(80+row->rng%41) || x!=1 || y!=1 || z!=0) failed=6;
    impact(3,4,t,s,c,p,a,b);
}
void func_151DAB58(u8 t, f32 s, u8 c, struct17 *p, u8 x, u8 a, u8 b) {
    if(x!=1) failed=7;
    impact(4,3,t,s,c,p,a,b);
}
static int run(void) {
    const int counts[]={1,2,3,5,4};
    for(row=rows;row<rows+sizeof(rows)/sizeof(*rows);row++) {
        stage=failed=0;
        for(int i=0;i<384;i++) record[i]=0xAD;
        for(int i=0;i<14;i++) *(f32 *)(record+offsets[i])=value(row->inputs[i]);
        D_800BE9A4=value(row->inputs[14]);
        record[1]=193; record[12]=187; record[0x5C]=207; record[0x70]=13; record[0x16C]=203;
        for(int i=0;i<384;i++) image[i]=record[i];
        for(int i=0;i<9;i++) *(f32 *)(image+offsets[i+2])=value(row->expected[i]);
        int result=func_15191520(record);
        if(failed) return failed;
        if(stage!=counts[row->mode] || result!=(row->mode==1)) return 8;
        for(int i=0;i<384;i++) if(record[i]!=image[i]) return 9;
    }
    return 0;
}
"""
        with tempfile.TemporaryDirectory() as temp:
            src, exe = Path(temp)/'impact.c', Path(temp)/'impact'
            src.write_text(fixture + START)
            for opt in ('-O0', '-O2'):
                proc = subprocess.run([*native_command(opt), '-mstackrealign', str(src), '-o', str(exe)],
                                      cwd=ROOT, capture_output=True, text=True)
                self.assertEqual(proc.returncode, 0, proc.stderr[:1500])
                self.assertEqual(subprocess.run([str(exe)], timeout=5).returncode, 0, opt)
