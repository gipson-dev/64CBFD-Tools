"""Exercise the ring emitter against its linked slot and a native SDK32 build."""
import csv
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests import game_randomized_map_particle_emitter_150ec6b0_native as native
from tools.tests import game_ring_motion_emitter as g
from tools.tests.game_randomized_map_particle_emitter_150ec6b0_native import values

ROOT = Path(__file__).resolve().parents[2]
C = ROOT / 'conker'
SOURCE = 'src/game/ring_motion.c'
NAME = 'func_150EFB80'


PARAMS = ([(i, 4) for i in range(0, 20, 4)] + [(i, 1) for i in range(20, 34)] +
          [(36, 4), (40, 4), (44, 2), (46, 2), (48, 2), (50, 1), (52, 4), (56, 1), (57, 1)])
REQUEST = [(0, 4), (4, 4), (8, 4), (12, 2), (14, 2), (16, 4), (21, 1)]


def vectors(destination):
    rows, steps = [], []

    def array(words):
        return '{' + ','.join(f'0x{g.u32(v):X}u' for v in words) + '}'

    for c in g.cases():
        if c.fcsr or c.phase:
            continue
        memory = g.fixture(c)
        final, calls, observations, _ = g.reference(memory, c)
        start = len(steps)
        for (target, args), obs in zip(calls, observations):
            record = obs[2]
            before = [int.from_bytes(bytes(record[44:48]), 'big'), record[12], record[1]]
            data = [0]*(len(PARAMS)+len(REQUEST))
            if target == g.CREATE:
                data = values(obs[0], PARAMS) + values(obs[1], REQUEST)
            steps.append('{' + hex(target) + ',' + ','.join(map(array, (args or (0,), before, data))) + '}')
        entries = [c.accumulator, c.flags, len(c.float_draws), len(c.integer_draws),
                   c.mode, c.priority, c.context, c.mask, start, len(calls), g.read(final, g.RECORD+44)]
        rows.append('{' + ','.join([*(f'{g.u32(v)}u' for v in entries), array(c.float_draws),
                                     array(c.integer_draws), array(c.position+c.velocity)]) + '}')
    header = f'typedef struct {{ u32 target,args[6],before[3],data[{len(PARAMS)+len(REQUEST)}]; }} Step;\n'
    header += 'typedef struct { u32 acc,flags,nf,ni,mode,priority,context,mask,start,count,finalValue;'
    header += ' u32 floats[6],ints[10],points[6]; } Row;\n'
    header += 'static const Step steps[]={' + ',\n'.join(steps) + '};\n'
    header += 'static const Row rows[]={' + ',\n'.join(rows) + '};\n'
    header += 'static const u32 params[][2]={' + ','.join(map(array, PARAMS)) + '};\n'
    header += 'static const u32 request[][2]={' + ','.join(map(array, REQUEST)) + '};\n'
    (destination/'native-vectors.h').write_text(header)
    return len(rows)


HARNESS = r"""
#include "native-vectors.h"
typedef struct { struct260 header; u8 reserved[4]; RingEmitterState state; } Record;
typedef struct { u8 prefix[64]; vertex position; u8 reserved[0x128-76]; u8 flags; } Source;
typedef char Layout[sizeof(Record)==48 && sizeof(RingEmitterHeader)==28 &&
                    sizeof(RingEmitterParameters)==60 && sizeof(RingEmitterState)==8 ? 1 : -1];
typedef union { u32 word; f32 number; } FloatBits;
static u32 raw(f32 x) { FloatBits f; f.number=x; return f.word; }
static f32 number(u32 x) { FloatBits f; f.word=x; return f.number; }
static Record record;
static Source owner;
static u8 output[8][128];
static const Row *row;
static u32 failed, step, nf, ni, attempts;
f32 D_800A1824=.001f;

static void check(int ok) { if (!ok) failed=1; }

static const Step *next(u32 target) {
    const Step *s;
    if (step>=row->count) { failed=1; return &steps[0]; }
    s=&steps[row->start+step++];
    check(s->target==target && raw(record.state.accumulator)==s->before[0]);
    check(record.header.pad0[12]==s->before[1] && record.header.pad0[1]==s->before[2]);
    return s;
}

f32 func_150ADA68(void) {
    next(0x150ADA68);
    if (!nf && (row->mode&1)) record.state.accumulator=2.25f;
    return number(row->floats[nf++%row->nf]);
}

s32 func_150ADA20(void) {
    next(0x150ADA20);
    ++ni;
    if (row->mode&8) {
        record.header.pad0[12]=ni;
        record.header.pad0[1]=255-ni;
    }
    return (s32)row->ints[(ni-1)%row->ni];
}

void func_15143794(s16 heading, s16 pitch, f32 speed, vertex *velocity) {
    const Step *s=next(0x15143794);
    check((u32)heading==s->args[0] && (u32)pitch==s->args[1] && raw(speed)==s->args[2]);
    velocity->x=number(row->points[3]);
    velocity->y=number(row->points[4]);
    velocity->z=number(row->points[5]);
    if (row->mode&2) {
        owner.flags=0;
        owner.position.x=-17.0f;
        record.header.pad0[1]=19;
    }
}

static u32 field(const u8 *base, const u32 *spec) {
    u32 i,value=0;
    for (i=0;i<spec[1];i++) value|=(u32)base[spec[0]+i]<<(8*i);
    return value;
}

void *func_1515C2F0(u8 *h, u8 *extra, void *packet, s32 arg, u8 priority, s32 context) {
    const Step *s=next(0x1515C2F0);
    u32 i,k=0;
    check(!extra && !arg && priority==s->args[4] && (u32)context==s->args[5]);
    for (i=0;i<sizeof(params)/sizeof(params[0]);i++) check(field(packet,params[i])==s->data[k++]);
    for (i=0;i<sizeof(request)/sizeof(request[0]);i++) check(field(h,request[i])==s->data[k++]);
    if (!attempts && (row->mode&4)) {
        record.state.accumulator=1.25f;
        ((u8 *)packet)[23]=52;
    }
    if (++attempts>8) { failed=1; return 0; }
    return row->mask&(1u<<(attempts-1)) ? output[attempts-1] : 0;
}

static int run(void) {
    u32 i;
    for (i=0;i<sizeof(rows)/sizeof(rows[0]);i++) {
        row=&rows[i];
        step=nf=ni=attempts=0;
        owner.flags=row->flags;
        owner.position.x=number(row->points[0]);
        owner.position.y=number(row->points[1]);
        owner.position.z=number(row->points[2]);
        record.state.source=(u8 *)&owner;
        record.state.accumulator=number(row->acc);
        record.header.unkE=100;
        record.header.pad0[12]=row->priority;
        record.header.pad0[1]=row->context;
        func_150EFB80(&record.header);
        check(step==row->count && raw(record.state.accumulator)==row->finalValue);
        check(record.header.unkE==100 && record.state.source==(u8 *)&owner);
        if (failed) return 1;
    }
    return 0;
}
"""


def execute(source, path, opt, root=ROOT):
    src, exe = path/'emitter.c', path/'emitter'
    body = source[source.rindex('typedef struct {', 0, source.index('} RingEmitterState;')):]
    preamble = '#include <ultra64.h>\n#include "structs.h"\ns32 func_150ADA20(void);\nf32 func_150ADA68(void);\n'
    src.write_text(preamble + body + HARNESS + native.START)
    cmd = native.native_command(opt)+['-fstrict-aliasing','-mstackrealign','-mincoming-stack-boundary=2',str(src),'-o',str(exe)]
    q = subprocess.run(cmd, cwd=root, capture_output=True, text=True)
    assert q.returncode == 0, q.stderr[:1500]
    return subprocess.run([str(exe)], timeout=15).returncode


class RingMotionEmitterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = (C / 'conker.us.bin').read_bytes()
        cls.words = list(struct.unpack_from('>210I', cls.rom, 0x11D030))

    def test_linked(self):
        elf = (C / 'build/conker.us.elf').read_bytes()

        def linked(addr, size):
            start = elf_slot_offset(elf, addr, size)
            return elf[start:start+size]

        symbols = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
        self.assertEqual(symbols[NAME], g.ENTRY)
        self.assertEqual(linked(g.ENTRY, 840), self.rom[0x11D030:0x11D378])
        self.assertEqual(linked(g.POOL, 12), struct.pack('>3f', .001, -1761., .001))
        self.assertEqual(linked(0x8008A4E8+34*4, 4), struct.pack('>I', g.ENTRY))
        self.assertEqual(linked(0x15149264, 180), self.rom[0x176714:0x1767C8])
        data, refs = payload(C / 'build/src/game/generated_11C2B0.c.o', NAME)
        self.assertEqual(len(refs), 17)
        self.assertEqual(bound_blob(data, refs, symbols), self.words)
        with (C / 'retail_word_patches.us.csv').open() as ledger:
            guards = [r for r in csv.DictReader(ledger) if r['function'] == NAME]
        self.assertEqual(guards, [])
        for index, (hi, lo) in enumerate(((151, 152), (153, 154))):
            self.assertEqual(refs[4*hi], [('R_MIPS_HI16', 'D_800A1828')])
            self.assertEqual(refs[4*lo], [('R_MIPS_LO16', 'D_800A1828')])
            self.assertEqual(struct.unpack_from('>H', data, 4*lo+2)[0], 4*index)

    def test_paths(self):
        visited = set()
        for case in g.cases():
            visited.update(g.check(self.words, case).visits)
        missing = [i for i, w in enumerate(self.words) if g.ENTRY+4*i not in visited]
        self.assertEqual(missing, [115, 143, 166])

    def test_native(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            self.assertEqual(vectors(path), 127)
            for opt in ('-O0', '-O2', '-O3'):
                self.assertEqual(execute((C/SOURCE).read_text(), path, opt), 0, opt)
