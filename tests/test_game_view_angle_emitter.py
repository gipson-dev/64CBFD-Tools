"""Exercise the view-angle emitter against its linked slot and a native SDK32 build."""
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
from tools.tests import game_view_angle_emitter as g
from tools.tests.game_randomized_map_particle_emitter_150ec6b0_native import values

FIELDS = ([(i, 4) for i in range(0, 20, 4)] +
          [(i, 2) for i in range(20, 28, 2)] +
          [(i, 4) for i in range(28, 48, 4)] +
          [(48, 1), (50, 2), (52, 2)] + [(i, 4) for i in range(56, 76, 4)])

ROOT = Path(__file__).resolve().parents[2]
C = ROOT / 'conker'
SOURCE = 'src/game/generated_FA360.c'
NAME = 'func_150CD7F8'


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
            args = list(args) + [0]*(6-len(args))
            if target == g.EMIT:
                args[0] = 1
            if target == g.ANGLE:
                args[2:4] = [1, 1]
            record = obs[2]
            before = [int.from_bytes(bytes(record[40:44]), 'big'), record[12], record[1], obs[3]]
            data = values(obs[0], FIELDS) if target == g.EMIT else [0]*len(FIELDS)
            steps.append('{' + hex(target) + ',' + ','.join(map(array, (args, before, data))) + '}')
        entries = [c.accumulator, c.timestep, len(c.float_draws), len(c.integer_draws),
                   c.heading, c.mode, c.priority, c.context, c.player, c.multiplier, start,
                   len(calls), g.read(final, g.RECORD+40)]
        rows.append('{' + ','.join([*(f'{v}u' for v in entries), array(c.float_draws),
                                     array(c.integer_draws), array(c.bases)]) + '}')
    header = f'typedef struct {{ u32 target,args[6],before[4],data[{len(FIELDS)}]; }} Step;\n'
    header += 'typedef struct { u32 value,step,nf,ni,heading,mode,priority,context,player,multiplier,start,count,finalValue;'
    header += ' u32 floats[5],ints[11],bases[5]; } Row;\n'
    header += 'static const Step steps[]={' + ',\n'.join(steps) + '};\n'
    header += 'static const Row rows[]={' + ',\n'.join(rows) + '};\n'
    header += 'static const u32 fields[][2]={' + ','.join(map(array, FIELDS)) + '};\n'
    (destination/'native-vectors.h').write_text(header)
    return len(rows)


HARNESS = r"""
#include "native-vectors.h"
typedef struct { u8 header[40]; f32 state[2]; } Record;
typedef char Layout[sizeof(Record)==48 && sizeof(EffectView)==0x9A0 &&
                    sizeof(ColorEffectInput)==76 && sizeof(EffectAngles)==20 ? 1 : -1];
typedef union { u32 word; f32 number; } FloatBits;
static u32 raw(f32 x) { FloatBits f; f.number=x; return f.word; }
static f32 number(u32 x) { FloatBits f; f.word=x; return f.number; }
static Record record;
static const Row *row;
static u32 failed, step, nf, ni, angles;
static EffectView views[4];
EffectView *D_800DBFF0=views;
s32 D_80082FA4;
EffectAngles D_80088874;
f32 D_800BE9A4, D_800A0754, D_800A0758, D_800A075C;

static void check(int ok) { if (!ok) failed=1; }
static const Step *next(u32 target) {
    const Step *s;
    if (step>=row->count) { failed=1; return &steps[0]; }
    s=&steps[row->start+step++];
    check(s->target==target && raw(record.state[0])==s->before[0]);
    check(record.header[12]==s->before[1] && record.header[1]==s->before[2]);
    check((u32)D_80082FA4==s->before[3]);
    return s;
}

f32 fabsf(f32 x) { return x<0 ? -x : x; }
s32 func_150ADA20(void) {
    next(0x150ADA20);
    if (row->mode&1) D_80088874.angle[0]=1.5f;
    return (s32)row->ints[ni++%row->ni];
}
f32 func_150ADA68(void) {
    next(0x150ADA68);
    ++nf;
    if (row->mode&2) D_80082FA4=(row->player+nf)%4;
    return number(row->floats[(nf-1)%row->nf]);
}
void func_1514373C(f32 angle, f32 radius, f32 *x, f32 *z) {
    const Step *s=next(0x1514373C);
    check(raw(angle)==s->args[0] && raw(radius)==s->args[1] && x!=z);
    *x=-radius;
    *z=radius;
    ++angles;
    if (row->mode&4) {
        record.header[12]=(u8)(row->priority+angles);
        record.header[1]=(u8)(row->context^angles);
    }
}

static u32 field(const void *ptr, u32 offset, u32 size) {
    const u8 *p=(const u8 *)ptr+offset;
    u32 i, value=0;
    for (i=0;i<size;i++) value|=(u32)p[i]<<(8*i);
    return value;
}

void func_15152874(ColorEffectInput *ptr, u8 mode, s32 context) {
    const Step *s=next(0x15152874);
    u32 i;
    check(mode==s->args[1] && (u32)context==s->args[2]);
    for (i=0;i<sizeof(fields)/sizeof(fields[0]);i++)
        check(field(ptr,fields[i][0],fields[i][1])==s->data[i]);
    if (row->mode&8) ptr->secondBase=-31;
    if (row->mode&16) record.state[0]=.5f;
}

static int run(void) {
    u32 i,j;
    D_800A0754=number(0x3da3d70a);
    D_800A0758=number(0x3f7e02fb);
    D_800A075C=number(0xc121e1b0);
    for (i=0;i<sizeof(rows)/sizeof(rows[0]);i++) {
        row=&rows[i];
        step=nf=ni=angles=0;
        for (j=0;j<5;j++) D_80088874.angle[j]=number(row->bases[j]);
        for (j=0;j<4;j++) views[j].heading=j==row->player ? number(row->heading) : 155.f;
        D_80082FA4=row->player;
        record.state[0]=number(row->value);
        record.state[1]=number(row->multiplier);
        record.header[12]=row->priority;
        record.header[1]=row->context;
        D_800BE9A4=number(row->step);
        func_150CD7F8((u8 *)&record);
        check(step==row->count && raw(record.state[0])==row->finalValue);
        if (failed) return 1;
    }
    return 0;
}
"""


def execute(source, path, opt, root=ROOT):
    src, exe = path/'emitter.c', path/'emitter'
    body = source[source.index('extern f32 D_800A0754,'):source.index('void func_150CDB6C(')]
    position = next(line for line in source.splitlines() if line == 'typedef vertex EffectPosition;')
    src.write_text('#include <ultra64.h>\n#include "structs.h"\n' + position + '\nextern f32 D_800BE9A4;\nf32 func_150ADA68(void);\n' + body + HARNESS + native.START)
    cmd = native.native_command(opt)+['-fstrict-aliasing','-mstackrealign','-mincoming-stack-boundary=2',str(src),'-o',str(exe)]
    q = subprocess.run(cmd, cwd=root, capture_output=True, text=True)
    assert q.returncode == 0, q.stderr[:1500]
    return subprocess.run([str(exe)], timeout=15).returncode


class ViewAngleEmitterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = (C / 'conker.us.bin').read_bytes()
        cls.words = list(struct.unpack_from('>221I', cls.rom, 0xFACA8))

    def test_linked(self):
        elf = (C / 'build/conker.us.elf').read_bytes()

        def linked(addr, size):
            start = elf_slot_offset(elf, addr, size)
            return elf[start:start+size]

        symbols = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
        self.assertEqual(symbols[NAME], g.ENTRY)
        self.assertEqual(linked(g.ENTRY, 884), self.rom[0xFACA8:0xFB01C])
        self.assertEqual(linked(0x800A0754, 80), g.POOL)
        self.assertEqual(linked(g.TABLE, 20), struct.pack('>5I', *g.BASES))
        for addr, count in [(0x1500FFCC, 81), (0x150CDB6C, 17), (g.ANGLE, 22), (g.EMIT, 146)]:
            offset = addr - 0x15000000 + 0x2D4B0
            self.assertEqual(linked(addr, 4*count), self.rom[offset:offset+4*count])
        self.assertEqual(linked(0x8008A4E8+23*4, 4), struct.pack('>I', g.ENTRY))
        self.assertEqual(linked(0x15149264, 180), self.rom[0x176714:0x1767C8])
        data, refs = payload(C / 'build' / (SOURCE + '.o'), NAME)
        self.assertEqual(len(refs), 49)
        self.assertEqual(bound_blob(data, refs, symbols), self.words)
        with (C / 'retail_word_patches.us.csv').open() as ledger:
            guards = [r for r in csv.DictReader(ledger) if r['function'] == NAME]
        self.assertEqual(guards, [])

    def test_paths(self):
        visited = set()
        for case in g.cases():
            visited.update(g.check(self.words, case).visits)
        missing = [i for i, w in enumerate(self.words) if g.ENTRY+4*i not in visited]
        self.assertEqual(missing, [81])

    def test_native(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            self.assertEqual(vectors(path), 273)
            for opt in ('-O0', '-O2', '-O3'):
                self.assertEqual(execute((C/SOURCE).read_text(), path, opt), 0, opt)
