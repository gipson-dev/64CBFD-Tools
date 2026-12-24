"""Exercise the surface emitter against its linked slot and a native SDK32 build."""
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
from tools.tests import game_surface_emitter as g

ROOT = Path(__file__).resolve().parents[2]
C = ROOT / 'conker'
SOURCE = 'src/game/generated_FC5F0.c'
NAME = 'func_150CF140'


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
            args = list(args) + [0]*(16-len(args))
            record = obs[0]
            before = [int.from_bytes(bytes(record[48:52]), 'big'), record[12], record[1], obs[1]]
            data = obs[3]+obs[4]+obs[5] if target == g.EMIT else [0]*15
            steps.append('{' + hex(target) + ',' + ','.join(map(array, (args, before, data))) + '}')
        entries = [c.first, c.radius, c.height, c.step, len(c.float_draws), len(c.integer_draws), c.mode,
                   c.priority, c.context, c.active, c.identity, c.expected, c.surface, start,
                   len(calls), g.read(final, g.RECORD+48), g.read(final, g.RECORD+14, 2)]
        rows.append('{' + ','.join([*(f'{g.u32(v)}u' for v in entries), array(c.float_draws),
                                     array(c.integer_draws)]) + '}')
    header = 'typedef struct { u32 target,args[16],before[4],data[15]; } Step;\n'
    header += 'typedef struct { u32 first,radius,height,step,nf,ni,mode,priority,context,active,identity,expected,surface,start,count,final0,life;'
    header += ' u32 floats[6],ints[10]; } Row;\n'
    header += 'static const Step steps[]={' + ',\n'.join(steps) + '};\n'
    header += 'static const Row rows[]={' + ',\n'.join(rows) + '};\n'
    (destination/'native-vectors.h').write_text(header)
    return len(rows)


HARNESS = r"""
#include "native-vectors.h"
typedef struct { u8 header[14]; s16 life; u8 reserved[24]; SurfaceEmitterFC5F0 state; } Record;
typedef char Layout[sizeof(Record)==52 && sizeof(SurfaceEmitterFC5F0)==12 ? 1 : -1];
typedef union { u32 word; f32 number; } FloatBits;
static u32 raw(f32 x) { FloatBits f; f.number=x; return f.word; }
static f32 number(u32 x) { FloatBits f; f.word=x; return f.number; }
static Record record;
static struct { s32 active; u8 pad[464]; s32 surface; } actor;
static u32 *ground;
static f32 *position, *velocity;
static const Row *row;
static u32 failed, step, nf, ni, vectors, emissions;
f32 D_800BE9A4, D_800A0840=.06f, D_800A0844=.0704f;

static void check(int ok) { if (!ok) failed=1; }

static const Step *next(u32 target) {
    const Step *s;
    if (step>=row->count) { failed=1; return &steps[0]; }
    s=&steps[row->start+step++];
    check(s->target==target && raw(record.state.fraction)==s->before[0]);
    check(raw(D_800BE9A4)==s->before[3]);
    check(record.header[12]==s->before[1] && record.header[1]==s->before[2]);
    return s;
}

f32 func_150ADA68(void) {
    next(0x150ADA68);
    if (!nf && (row->mode&1)) { D_800BE9A4=.5f; record.state.fraction=2.25f; }
    return number(row->floats[nf++%row->nf]);
}

s32 func_150ADA20(void) {
    next(0x150ADA20);
    ++ni;
    if (row->mode&8) {
        record.header[12]=ni;
        record.header[1]=255-ni;
    }
    return (s32)row->ints[(ni-1)%row->ni];
}

void func_1515C244(void *owner, f32 *center, f32 *radius, f32 *height) {
    next(0x1515C244);
    check(owner==&actor);
    center[0]=1.25f; center[1]=-2.5f; center[2]=7.125f;
    *radius=number(row->radius); *height=number(row->height);
}

void func_1504715C(void *out, void *owner) {
    u32 i;
    next(0x1504715C);
    check(owner==&actor);
    ground=out;
    for (i=0;i<9;i++) ground[i]=0xC0DE0000+i;
    if (row->mode&2) record.state.fraction=3.25f;
}

void func_15143794(s16 heading, s16 pitch, f32 length, f32 *out) {
    const Step *s=next(0x15143794);
    check((u32)heading==s->args[0] && (u32)pitch==s->args[1] && raw(length)==s->args[2]);
    if (++vectors&1) position=out; else velocity=out;
    out[0]=.125f*vectors; out[1]=-4.5f*vectors; out[2]=1.75f*vectors;
}

void *func_151D9014(void *point, f32 *motion, u8 kind, f32 factor, s16 duration, u8 alpha,
                    f32 size, u8 flag, f32 x, f32 y, u8 mode, void *surface,
                    u8 enabled, u8 slot, u8 priority, s32 context) {
    const Step *s=next(0x151D9014);
    u32 args[]={0,0,kind,raw(factor),duration,alpha,raw(size),flag,raw(x),raw(y),mode,
                0,enabled,slot,priority,context},i;
    check(point==position && motion==velocity && surface==ground);
    for (i=2;i<16;i++) if (i!=11) check(args[i]==s->args[i]);
    for (i=0;i<3;i++) {
        check(raw(position[i])==s->data[i]);
        check(raw(velocity[i])==s->data[i+3]);
    }
    for (i=0;i<9;i++) check(ground[i]==s->data[i+6]);
    if ((row->mode&4) && !emissions) { record.state.fraction=1.75f; ground[0]=0; }
    return (++emissions&1) ? &actor : 0;
}

static int run(void) {
    u32 i;
    for (i=0;i<sizeof(rows)/sizeof(rows[0]);i++) {
        row=&rows[i];
        step=nf=ni=vectors=emissions=0;
        actor.active=row->active;
        ((u8 *)&actor)[59]=row->identity;
        actor.surface=row->surface;
        record.state.owner=(u8 *)&actor;
        record.state.id=row->expected;
        record.state.fraction=number(row->first);
        record.life=100;
        record.header[12]=row->priority;
        record.header[1]=row->context;
        D_800BE9A4=number(row->step);
        func_150CF140((u8 *)&record);
        check(step==row->count && raw(record.state.fraction)==row->final0);
        check((u16)record.life==row->life);
        if (failed) return 1;
    }
    return 0;
}
"""


def execute(source, path, opt, root=ROOT):
    src, exe = path/'emitter.c', path/'emitter'
    end = source.index('} SurfaceEmitterFC5F0;')
    body = source[source.rindex('typedef struct {', 0, end):]
    preamble = '#include <ultra64.h>\nextern f32 D_800BE9A4;\ns32 func_150ADA20(void);\nf32 func_150ADA68(void);\n'
    src.write_text(preamble + body + HARNESS + native.START)
    cmd = native.native_command(opt)+['-fstrict-aliasing','-mstackrealign','-mincoming-stack-boundary=2',str(src),'-o',str(exe)]
    q = subprocess.run(cmd, cwd=root, capture_output=True, text=True)
    assert q.returncode == 0, q.stderr[:1500]
    return subprocess.run([str(exe)], timeout=15).returncode


class SurfaceEmitterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = (C / 'conker.us.bin').read_bytes()
        cls.words = list(struct.unpack_from('>209I', cls.rom, 0xFC5F0))

    def test_linked(self):
        elf = (C / 'build/conker.us.elf').read_bytes()

        def linked(addr, size):
            start = elf_slot_offset(elf, addr, size)
            return elf[start:start+size]

        symbols = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
        self.assertEqual(symbols[NAME], g.ENTRY)
        self.assertEqual(linked(g.ENTRY, 836), self.rom[0xFC5F0:0xFC934])
        self.assertEqual(linked(g.POOL, 24), struct.pack('>6I', *g.LITERALS))
        self.assertEqual(linked(0x8008A4E8+58*4, 4), struct.pack('>I', g.ENTRY))
        self.assertEqual(linked(0x15149264, 180), self.rom[0x176714:0x1767C8])
        data, refs = payload(C / 'build' / (SOURCE + '.o'), NAME)
        self.assertEqual(len(refs), 28)
        self.assertEqual(bound_blob(data, refs, symbols, elf_order=True), self.words)
        with (C / 'retail_word_patches.us.csv').open() as ledger:
            guards = [r for r in csv.DictReader(ledger) if r['function'] == NAME]
        self.assertEqual(guards, [])
        loads = [i for i, entries in refs.items()
                 if entries == [('R_MIPS_LO16', 'D_800A0848')]]
        self.assertEqual(sorted(struct.unpack_from('>H', data, i+2)[0] for i in loads),
                         list(range(0, 16, 4)))
        self.assertEqual(sum(entries == [('R_MIPS_HI16', 'D_800A0848')]
                             for entries in refs.values()), 4)
        self.assertEqual(linked(0x800A0860, 24), self.rom[0x245320:0x245338])

    def test_paths(self):
        visited = set()
        for case in g.cases():
            visited.update(g.check(self.words, case).visits)
        missing = [i for i, w in enumerate(self.words) if g.ENTRY+4*i not in visited]
        self.assertEqual(missing, [30, 99, 130, 179])

    def test_native(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            self.assertEqual(vectors(path), 146)
            for opt in ('-O0', '-O2', '-O3'):
                self.assertEqual(execute((C/'src/game/surface_emitter.c').read_text(), path, opt), 0, opt)
