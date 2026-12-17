"""Exercise the dual-rate emitter against its linked slot and a native SDK32 build."""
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
from tools.tests import game_dual_rate_emitter as g

ROOT = Path(__file__).resolve().parents[2]
C = ROOT / 'conker'
SOURCE = 'src/game/generated_E2880.c'
NAME = 'func_150B54A8'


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
            args = list(args) + [0]*(12-len(args))
            record = obs[1]
            before = [int.from_bytes(bytes(record[pos:pos+4]), 'big') for pos in (48, 52)]
            before.extend([record[12], record[1], obs[3]])
            data = obs[0] if target == g.TRAIL else [0]*4
            steps.append('{' + hex(target) + ',' + ','.join(map(array, (args, before, data))) + '}')
        entries = [c.first, c.second, c.step, len(c.float_draws), len(c.integer_draws), c.mode,
                   c.priority, c.context, c.active, c.identity, c.expected, c.status, start,
                   len(calls), g.read(final, g.RECORD+48), g.read(final, g.RECORD+52), g.read(final, g.RECORD+14, 2)]
        rows.append('{' + ','.join([*(f'{g.u32(v)}u' for v in entries), array(c.float_draws),
                                     array(c.integer_draws)]) + '}')
    header = 'typedef struct { u32 target,args[12],before[5],data[4]; } Step;\n'
    header += 'typedef struct { u32 first,second,step,nf,ni,mode,priority,context,active,identity,expected,status,start,count,final0,final1,life;'
    header += ' u32 floats[6],ints[10]; } Row;\n'
    header += 'static const Step steps[]={' + ',\n'.join(steps) + '};\n'
    header += 'static const Row rows[]={' + ',\n'.join(rows) + '};\n'
    (destination/'native-vectors.h').write_text(header)
    return len(rows)


HARNESS = r"""
#include "native-vectors.h"
typedef struct { struct260 header; u8 reserved[4]; OwnerDefaultLifetimePayload state; } Record;
typedef char Layout[sizeof(Record)==56 && sizeof(OwnerDefaultLifetimePayload)==16 ? 1 : -1];
typedef union { u32 word; f32 number; } FloatBits;
static u32 raw(f32 x) { FloatBits f; f.number=x; return f.word; }
static f32 number(u32 x) { FloatBits f; f.word=x; return f.number; }
static Record record;
static struct127 actor;
static const Row *row;
static u32 failed, step, nf, ni, trails, bursts;
f32 D_800BE9A4;

static void check(int ok) { if (!ok) failed=1; }

static const Step *next(u32 target) {
    const Step *s;
    if (step>=row->count) { failed=1; return &steps[0]; }
    s=&steps[row->start+step++];
    check(s->target==target && raw(record.state.value0)==s->before[0]);
    check(raw(record.state.value1)==s->before[1] && raw(D_800BE9A4)==s->before[4]);
    check(record.header.pad0[12]==s->before[2] && record.header.pad0[1]==s->before[3]);
    return s;
}

f32 func_150ADA68(void) {
    next(0x150ADA68);
    if (!nf && (row->mode&1)) { D_800BE9A4=.5f; record.state.value0=2.25f; }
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

void func_1502EA98(u8 *owner,u8 r,u8 g,u8 b,u8 a,s32 flags,u8 time) {
    const Step *s=next(0x1502EA98);
    u32 args[]={r,g,b,a,flags,time},i;
    check(owner==(u8 *)&actor);
    for (i=0;i<6;i++) check(args[i]==s->args[i+1]);
}

void *func_15107700(struct127 *owner,s16 heading,s16 pitch,s16 duration,s32 pieces,
                    f32 width,f32 spread,s16 low,s16 high,u8 *color,u8 priority,s32 context) {
    const Step *s=next(0x15107700);
    u32 args[]={heading,pitch,duration,pieces,raw(width),raw(spread),low,high},i;
    check(owner==&actor);
    for (i=0;i<8;i++) check(args[i]==s->args[i+1]);
    check(priority==s->args[10] && (u32)context==s->args[11]);
    for (i=0;i<4;i++) check(color[i]==s->data[i]);
    if (row->mode&2) {
        for (i=0;i<4;i++) color[i]=0;
        D_800BE9A4=.25f;
        record.state.value1=3.125f;
    }
    if ((row->mode&4) && !trails) record.state.value0=1.25f;
    ++trails;
    return &actor;
}

void func_15107B78(struct127 *owner,s16 heading,s16 pitch,u8 priority,s32 context) {
    const Step *s=next(0x15107B78);
    check(owner==&actor && (u32)heading==s->args[1] && (u32)pitch==s->args[2]);
    check(priority==s->args[3] && (u32)context==s->args[4]);
    if ((row->mode&4) && !bursts) record.state.value1=.75f;
    ++bursts;
}

static int run(void) {
    u32 i;
    for (i=0;i<sizeof(rows)/sizeof(rows[0]);i++) {
        row=&rows[i];
        step=nf=ni=trails=bursts=0;
        actor.interaction_state=row->active;
        actor.unique_id=row->identity;
        ((u8 *)&actor)[4]=row->status;
        record.state.owner=(u8 *)&actor;
        record.state.ownerId=row->expected;
        record.state.value0=number(row->first);
        record.state.value1=number(row->second);
        record.header.unkE=100;
        record.header.pad0[12]=row->priority;
        record.header.pad0[1]=row->context;
        D_800BE9A4=number(row->step);
        func_150B54A8(&record.header);
        check(step==row->count && raw(record.state.value0)==row->final0);
        check(raw(record.state.value1)==row->final1 && (u16)record.header.unkE==row->life);
        if (failed) return 1;
    }
    return 0;
}
"""


def execute(source, path, opt, root=ROOT):
    src, exe = path/'emitter.c', path/'emitter'
    typedef_end = source.index('} OwnerDefaultLifetimePayload;') + len('} OwnerDefaultLifetimePayload;')
    state = source[source.rindex('typedef struct {', 0, typedef_end):typedef_end]
    body = source[source.index('extern f32 D_800BE9A4;'):source.index('void func_150B57C4(')]
    preamble = '#include <ultra64.h>\n#include "structs.h"\n'
    src.write_text(preamble + state + '\n' + body + HARNESS + native.START)
    cmd = native.native_command(opt)+['-fstrict-aliasing','-mstackrealign','-mincoming-stack-boundary=2',str(src),'-o',str(exe)]
    q = subprocess.run(cmd, cwd=root, capture_output=True, text=True)
    assert q.returncode == 0, q.stderr[:1500]
    return subprocess.run([str(exe)], timeout=15).returncode


class DualRateEmitterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = (C / 'conker.us.bin').read_bytes()
        cls.words = list(struct.unpack_from('>199I', cls.rom, 0xE2958))

    def test_linked(self):
        elf = (C / 'build/conker.us.elf').read_bytes()

        def linked(addr, size):
            start = elf_slot_offset(elf, addr, size)
            return elf[start:start+size]

        symbols = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
        self.assertEqual(symbols[NAME], g.ENTRY)
        self.assertEqual(linked(g.ENTRY, 796), self.rom[0xE2958:0xE2C74])
        self.assertEqual(linked(g.POOL, 16), struct.pack('>4I', *g.LITERALS))
        self.assertEqual(linked(0x8008A4E8+36*4, 4), struct.pack('>I', g.ENTRY))
        self.assertEqual(linked(0x15149264, 180), self.rom[0x176714:0x1767C8])
        data, refs = payload(C / 'build' / (SOURCE + '.o'), NAME)
        self.assertEqual(len(refs), 24)
        self.assertEqual(bound_blob(data, refs, symbols), self.words)
        with (C / 'retail_word_patches.us.csv').open() as ledger:
            guards = [r for r in csv.DictReader(ledger) if r['function'] == NAME]
        self.assertEqual(guards, [])
        self.assertEqual(linked(0x150B53D0, 216), self.rom[0xE2880:0xE2958])

    def test_paths(self):
        visited = set()
        for case in g.cases():
            visited.update(g.check(self.words, case).visits)
        missing = [i for i, w in enumerate(self.words) if g.ENTRY+4*i not in visited]
        self.assertEqual(missing, [83, 122, 171])

    def test_native(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            self.assertEqual(vectors(path), 155)
            for opt in ('-O0', '-O2', '-O3'):
                self.assertEqual(execute((C/SOURCE).read_text(), path, opt), 0, opt)
