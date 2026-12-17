"""Exercise the paired attachment particle emitter against its linked slot and a native SDK32 build."""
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
from tools.tests import game_paired_attachment_particle_emitter as g

ROOT = Path(__file__).resolve().parents[2]
C = ROOT / 'conker'
SOURCE = 'src/game/generated_1DD500.c'
NAME = 'func_151B1B34'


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
            args = list(args) + [0]*(5-len(args))
            record = obs[0]
            before = [int.from_bytes(bytes(record[48:52]), 'big'), record[12], record[1], obs[1]]
            data = [0]*33
            if target == g.CREATE:
                packet = bytes(obs[3])
                # Only fields initialized by the callback are readable in native C.
                fields = [(0, 4), (4, 4), (8, 2), (10, 2), (12, 4), (16, 4)]
                fields += [(i, 1) for i in range(20, 30) if i != 26] + [(i, 2) for i in (30, 32, 34)]
                fields += [(i, 4) for i in (36, 40, 44, 48, 52, 56, 72, 76, 80, 84, 88)]
                fields += [(i, 1) for i in range(96, 100)]
                data = [int.from_bytes(packet[i:i+n], 'big') for i, n in fields]
            if target == g.TRANSFORM:
                data[:3] = obs[3][3:] if args[2] == g.MATRIX+2048 else obs[3][:3]
            if target == g.COPY:
                data[0] = obs[3]
            steps.append('{' + hex(target) + ',' + ','.join(map(array, (args, before, data))) + '}')
        entries = [c.first, c.step, len(c.float_draws), len(c.integer_draws), c.mode,
                   c.priority, c.context, c.owner, c.heading, c.lookup, c.success, start,
                   len(calls), g.read(final, g.RECORD+48), g.read(final, g.RECORD+14, 2)]
        rows.append('{' + ','.join([*(f'{g.u32(v)}u' for v in entries), array(c.float_draws),
                                     array(c.integer_draws)]) + '}')
    header = 'typedef struct { u32 target,args[5],before[4],data[33]; } Step;\n'
    header += 'typedef struct { u32 first,step,nf,ni,mode,priority,context,owner,heading,lookup,success,start,count,final0,life;'
    header += ' u32 floats[6],ints[10]; } Row;\n'
    header += 'static const Step steps[]={' + ',\n'.join(steps) + '};\n'
    header += 'static const Row rows[]={' + ',\n'.join(rows) + '};\n'
    (destination/'native-vectors.h').write_text(header)
    return len(rows)


HARNESS = r"""
#include "native-vectors.h"
typedef struct { u8 header[14]; s16 life; u8 reserved[24]; Generated1DD500Payload state; } Record;
typedef char Layout[sizeof(PairedParticle)==108 && sizeof(Record)==52 && sizeof(Generated1DD500Payload)==12 ? 1 : -1];
typedef union { u32 word; f32 number; } FloatBits;
static u32 raw(f32 x) { FloatBits f; f.number=x; return f.word; }
static f32 number(u32 x) { FloatBits f; f.word=x; return f.number; }
static Record record;
static struct {
    u8 pad0[122];
    u16 heading;
    u8 pad7C[344];
    u8 *transform;
} actor;
static u8 results[8][256];
static u8 transforms[3072];
static const Row *row;
static u32 failed, step, nf, ni, offsets, vectors, emissions;
f32 D_800BE9A4;
TrailPoint151B0050 D_8008FAD0={19,0,25}, D_8008FADC={19,0,25};

static void check(int ok) { if (!ok) failed=1; }

static const Step *next(u32 target) {
    const Step *s;
    if (step>=row->count) { failed=1; return &steps[0]; }
    s=&steps[row->start+step++];
    check(s->target==target && raw(record.state.value)==s->before[0]);
    check(raw(D_800BE9A4)==s->before[3]);
    check(record.header[12]==s->before[1] && record.header[1]==s->before[2]);
    return s;
}

f32 func_150ADA68(void) {
    next(0x150ADA68);
    if (!nf && (row->mode&1)) { D_800BE9A4=.5f; record.state.value=2.25f; }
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

void func_15143134(f32 *local, f32 *out, u8 *matrix) {
    const Step *s=next(0x15143134);
    u32 i;
    check(matrix==transforms+(s->args[2]-0x60000));
    ++offsets;
    for (i=0;i<3;i++) {
        check(raw(local[i])==s->data[i]);
        out[i]=(i+1)*3.125f*offsets;
    }
}

void func_15143874(s16 angle, f32 speed, f32 *x, f32 *z) {
    const Step *s=next(0x15143874);
    check((u32)angle==s->args[0] && raw(speed)==s->args[1]);
    ++vectors;
    *x=-.375f*vectors;
    *z=.625f*vectors;
}

void *func_15130374(void *packet, u8 kind, s32 size, u8 priority, s32 context) {
    const Step *s=next(0x15130374);
    PairedParticle *p=packet;
    u32 n=emissions++, i;
    u32 fields[]={p->flags, p->field04, p->mode, p->lifetime, p->field0C, p->field10,
        p->color[0], p->color[1], p->color[2], p->color[3], p->color[4], p->color[5],
        p->color[7], p->color[8], p->style, p->field1E, p->field20, p->field22,
        raw(p->scale), raw(p->width), raw(p->height),
        raw(p->position[0]), raw(p->position[1]), raw(p->position[2]),
        raw(p->acceleration[0]), raw(p->acceleration[1]), raw(p->acceleration[2]),
        raw(p->field54), p->renderFlags, (u8)p->callbacks[0], (u8)p->callbacks[1],
        (u8)p->callbacks[2], (u8)p->callbacks[3]};
    for (i=0;i<33;i++) check(fields[i]==s->data[i]);
    check(kind==s->args[1] && (u32)size==s->args[2] && priority==s->args[3] && (u32)context==s->args[4]);
    if (!n && (row->mode&2)) record.state.value=3.25f;
    if (row->mode&4) { actor.transform=transforms+128*emissions; actor.heading=0x21FF; }
    check(n<8);
    return n<8 && (row->success&(1u<<n)) ? results[n] : 0;
}

void *memcpy(void *dest, const void *src, u32 size) {
    const Step *s=next(0x10022EC0);
    u32 i;
    check(size==4 && size==s->args[2] && dest==&results[emissions-1][168]);
    check(raw(*(const f32 *)src)==s->data[0]);
    if (size==4) for (i=0;i<4;i++) ((u8 *)dest)[i]=((const u8 *)src)[i];
    return dest;
}

static int run(void) {
    u32 i;
    for (i=0;i<sizeof(rows)/sizeof(rows[0]);i++) {
        row=&rows[i];
        step=nf=ni=offsets=vectors=emissions=0;
        actor.heading=row->heading;
        actor.transform=row->lookup ? transforms : 0;
        record.state.owner=row->owner ? &actor : 0;
        record.state.value=number(row->first);
        record.life=100;
        record.header[12]=row->priority;
        record.header[1]=row->context;
        D_800BE9A4=number(row->step);
        func_151B1B34((u8 *)&record);
        check(step==row->count && raw(record.state.value)==row->final0);
        check((u16)record.life==row->life);
        if (failed) return 1;
    }
    return 0;
}
"""


def execute(source, path, opt, root=ROOT):
    src, exe = path/'emitter.c', path/'emitter'
    end = source.index('} Generated1DD500Payload;')
    start = source.rindex('typedef struct {', 0, end)
    body = source[source.index('typedef struct { f32 x'):source.index('void func_15143794(')]
    body += 'void func_15143134(f32 *, f32 *, u8 *);\n'
    body += source[start:end+len('} Generated1DD500Payload;')]
    body += source[source.index('typedef struct {', end):source.index('/* Only the record payload')]
    preamble = '#include <ultra64.h>\n#include "structs.h"\nvoid *memcpy(void *, const void *, u32);\n'
    src.write_text(preamble + body + HARNESS + native.START)
    cmd = native.native_command(opt)+['-fno-builtin','-fstrict-aliasing','-mstackrealign','-mincoming-stack-boundary=2',str(src),'-o',str(exe)]
    q = subprocess.run(cmd, cwd=root, capture_output=True, text=True)
    assert q.returncode == 0, q.stderr[:1500]
    return subprocess.run([str(exe)], timeout=15).returncode


class PairedAttachmentParticleEmitterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = (C / 'conker.us.bin').read_bytes()
        cls.words = list(struct.unpack_from('>286I', cls.rom, 0x1DEFE4))

    def test_linked(self):
        elf = (C / 'build/conker.us.elf').read_bytes()

        def linked(addr, size):
            start = elf_slot_offset(elf, addr, size)
            return elf[start:start+size]

        symbols = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
        self.assertEqual(symbols[NAME], g.ENTRY)
        self.assertEqual(linked(g.ENTRY, 1144), self.rom[0x1DEFE4:0x1DF45C])
        self.assertEqual(linked(g.POOL, 28), struct.pack('>7I', *g.LITERALS))
        self.assertEqual(linked(0x8008A4E8+21*4, 4), struct.pack('>I', g.ENTRY))
        self.assertEqual(linked(0x15149264, 180), self.rom[0x176714:0x1767C8])
        data, refs = payload(C / 'build' / (SOURCE + '.o'), NAME)
        self.assertEqual(len(refs), 35)
        self.assertEqual(bound_blob(data, refs, symbols), self.words)
        with (C / 'retail_word_patches.us.csv').open() as ledger:
            guards = [r for r in csv.DictReader(ledger) if r['function'] == NAME]
        self.assertEqual([int(r['offset'], 0)//4 for r in guards], [217, 218, 219])
        self.assertEqual(linked(0x8008FAD0, 24), struct.pack('>6f', *(19., 0., 25.)*2))
        self.assertEqual(linked(0x151B1AB0, 132), self.rom[0x1DEF60:0x1DEFE4])

    def test_paths(self):
        visited = set()
        for case in g.cases():
            visited.update(g.check(self.words, case).visits)
        missing = [i for i, w in enumerate(self.words) if g.ENTRY+4*i not in visited]
        self.assertEqual(missing, [145, 154, 257, 260])

    def test_native(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            self.assertEqual(vectors(path), 121)
            for opt in ('-O0', '-O2', '-O3'):
                self.assertEqual(execute((C/SOURCE).read_text(), path, opt), 0, opt)
