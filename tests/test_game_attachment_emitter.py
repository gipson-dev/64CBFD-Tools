"""Exercise the attachment emitter against its linked slot and a native SDK32 build."""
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
from tools.tests import game_attachment_emitter as g
from tools.tests.game_randomized_map_particle_emitter_150ec6b0_native import values

FIELDS = native.FIELDS + [(92, 4), (102, 1), (104, 2), (108, 4)]
EXTRA = [(0, 4)]

ROOT = Path(__file__).resolve().parents[2]
C = ROOT / 'conker'
SOURCE = 'src/game/generated_1228D0.c'
NAME = 'func_150F5C98'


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
            if target == g.FACTORY:
                args[0] = 1
            if target == g.COPY:
                args[1] = 1
            if target == g.TRANSFORM:
                args[:3] = [1, 1, 1]
            record = obs[2]
            before = [int.from_bytes(bytes(record[48:52]), 'big'), record[12], record[1], obs[3]]
            data = values(obs[0], FIELDS) if target == g.FACTORY else [0]*len(FIELDS)
            extra = values(obs[1], EXTRA) if target == g.COPY else [0]
            steps.append('{' + hex(target) + ',' + ','.join(map(array, (args, before, data, extra))) + '}')
        entries = [c.accumulator, c.timestep, len(c.float_draws), len(c.integer_draws),
                   c.allocation_mask, c.mode, c.priority, c.context, c.active, c.identity, c.expected, c.attachment, start,
                   len(calls), g.read(final, g.RECORD+48), g.read(final, g.RECORD+14, 2)]
        rows.append('{' + ','.join([*(f'{v}u' for v in entries), array(c.float_draws),
                                     array(c.integer_draws), array(c.start+c.end)]) + '}')
    header = f'typedef struct {{ u32 target,args[6],before[4],data[{len(FIELDS)}],extra[1]; }} Step;\n'
    header += 'typedef struct { u32 value,step,nf,ni,mask,mode,priority,context,active,identity,expected,attached,start,count,finalValue,life;'
    header += ' u32 floats[5],ints[11]; u32 points[6]; } Row;\n'
    header += 'static const Step steps[]={' + ',\n'.join(steps) + '};\n'
    header += 'static const Row rows[]={' + ',\n'.join(rows) + '};\n'
    header += 'static const u32 fields[][2]={' + ','.join(map(array, FIELDS)) + '};\n'
    (destination/'native-vectors.h').write_text(header)
    return len(rows)


HARNESS = r"""
#include "native-vectors.h"
typedef struct { struct260 header; u8 reserved[4]; Func150F5C08Payload state; } Record;
typedef char Layout[sizeof(Record)==52 && sizeof(Func150F5C08Payload)==12 &&
                    sizeof(AttachmentParticle)==112 ? 1 : -1];
typedef union { u32 word; f32 number; } FloatBits;
static u32 raw(f32 x) { FloatBits f; f.number=x; return f.word; }
static f32 number(u32 x) { FloatBits f; f.word=x; return f.number; }
static Record record;
static struct { u32 active; u8 pad[464]; u8 *attachment; } owner;
static u8 attachment[512];
struct17 D_800A1B00, D_800A1B0C, D_800A5480;
static u32 output[8][48];
static const Row *row;
static u32 failed, step, nf, ni, transforms, attempts, copies;
f32 D_800BE9A4;

static void check(int ok) { if (!ok) failed=1; }

static const Step *next(u32 target) {
    const Step *s;
    if (step>=row->count) { failed=1; return &steps[0]; }
    s=&steps[row->start+step++];
    check(s->target==target && raw(record.state.value)==s->before[0]);
    check(record.header.pad0[12]==s->before[1] && record.header.pad0[1]==s->before[2]);
    check(raw(D_800BE9A4)==s->before[3]);
    return s;
}

f32 func_150ADA68(void) {
    next(0x150ADA68);
    if (!nf && (row->mode&1)) { D_800BE9A4=.5f; record.state.value=2.5f; owner.attachment=attachment+128; }
    if (nf==4 && (row->mode&1)) D_800BE9A4=-.75f;
    return number(row->floats[nf++%row->nf]);
}

s32 func_150ADA20(void) {
    next(0x150ADA20);
    ++ni;
    if (row->mode&8) {
        record.header.pad0[12]=(u8)(row->priority+ni);
        record.header.pad0[1]=(u8)(row->context^ni);
    }
    return (s32)row->ints[(ni-1)%row->ni];
}

void func_15145EA4(struct17 **inputs, struct17 **outputs, u8 *matrix, s32 count) {
    const Step *s=next(0x15145EA4);
    u32 i;
    check((u32)count==s->args[3] && matrix==owner.attachment+320 && ++transforms==1);
    check(inputs[0]==&D_800A1B00 && inputs[1]==&D_800A1B0C && outputs[0]!=outputs[1]);
    for (i=0;i<2;i++) {
        outputs[i]->unk0=number(row->points[3*i]);
        outputs[i]->unk4=number(row->points[3*i+1]);
        outputs[i]->unk8=number(row->points[3*i+2]);
    }
}

static u32 field(const void *ptr, u32 offset, u32 size) {
    const u8 *p=(const u8 *)ptr+offset;
    u32 i, value=0;
    for (i=0;i<size;i++) value|=(u32)p[i]<<(8*i);
    return value;
}

void *func_15130280(void *ptr, u8 kind, void *data, s32 bytes, u8 priority, s32 context) {
    const Step *s=next(0x15130280);
    u32 i;
    check(kind==s->args[1] && (u32)data==s->args[2] && (u32)bytes==s->args[3]);
    check(priority==s->args[4] && (u32)context==s->args[5]);
    for (i=0;i<sizeof(fields)/sizeof(fields[0]);i++)
        check(field(ptr,fields[i][0],fields[i][1])==s->data[i]);
    if (row->mode&2) ++((AttachmentParticle *)ptr)->color14;
    if (++attempts>8) { failed=1; return 0; }
    return row->mask&(1u<<(attempts-1)) ? output[attempts-1] : 0;
}

void *memcpy(void *dst, const void *src, u32 bytes) {
    const Step *s=next(0x10022EC0);
    u32 i;
    check(attempts>0 && attempts<=8 && bytes==4);
    if (failed) return dst;
    check(dst==(u8 *)output[attempts-1]+168 && s->args[0]==0x60000+192*(attempts-1)+168);
    if (failed) return dst;
    for (i=0;i<bytes;i++) ((u8 *)dst)[i]=((const u8 *)src)[i];
    for (i=0;i<1;i++) check(field(dst,4*i,4)==s->extra[i]);
    if (row->mode&2) *(f32 *)src=.625f;
    if ((row->mode&4) && !copies) record.state.value=.5f;
    ++copies;
    return dst;
}

static int run(void) {
    u32 i;
    for (i=0;i<sizeof(rows)/sizeof(rows[0]);i++) {
        row=&rows[i];
        step=nf=ni=transforms=attempts=copies=0;
        owner.active=row->active;
        ((u8 *)&owner)[59]=(u8)row->identity;
        owner.attachment=row->attached ? attachment : 0;
        record.state.owner=(u8 *)&owner;
        record.state.owner_id=(u8)row->expected;
        record.state.value=number(row->value);
        record.header.unkE=100;
        record.header.pad0[12]=row->priority;
        record.header.pad0[1]=row->context;
        D_800BE9A4=number(row->step);
        func_150F5C98(&record.header);
        check(step==row->count && raw(record.state.value)==row->finalValue);
        check((u16)record.header.unkE==row->life);
        if (failed) return 1;
    }
    return 0;
}
"""


def execute(source, path, opt, root=ROOT):
    src, exe = path/'emitter.c', path/'emitter'
    begin = source.index('} Func150F5C08Payload;')
    payload_type = source[source.rindex('typedef struct {', 0, begin):begin] + '} Func150F5C08Payload;\n'
    body = source[source.rindex('typedef struct {', 0, source.index('} AttachmentParticle;')):source.index('void func_150F6138(')]
    preamble = '#include <ultra64.h>\n#include "structs.h"\nvoid *memcpy(void *, const void *, u32);\ns32 func_150ADA20(void);\nf32 func_150ADA68(void);\n'
    src.write_text(preamble + payload_type + body + HARNESS + native.START)
    cmd = native.native_command(opt)+['-fstrict-aliasing','-mstackrealign','-mincoming-stack-boundary=2',str(src),'-o',str(exe)]
    q = subprocess.run(cmd, cwd=root, capture_output=True, text=True)
    assert q.returncode == 0, q.stderr[:1500]
    return subprocess.run([str(exe)], timeout=15).returncode


class AttachmentEmitterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = (C / 'conker.us.bin').read_bytes()
        cls.words = list(struct.unpack_from('>296I', cls.rom, 0x123148))

    def test_linked(self):
        elf = (C / 'build/conker.us.elf').read_bytes()

        def linked(addr, size):
            start = elf_slot_offset(elf, addr, size)
            return elf[start:start+size]

        symbols = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
        self.assertEqual(symbols[NAME], g.ENTRY)
        self.assertEqual(linked(g.ENTRY, 1184), self.rom[0x123148:0x1235E8])
        self.assertEqual(linked(0x800A1B50, 32), struct.pack('>8I', *g.LITERALS))
        self.assertEqual(linked(g.POINTS[0], 24), struct.pack('>6f', 0, 0, 14, 0, 0, 78))
        self.assertEqual(linked(0x800A5480, 12), bytes(12))
        self.assertEqual(linked(0x150F5C08, 144), self.rom[0x1230B8:0x123148])
        transform = g.TRANSFORM - 0x15000000 + 0x2D4B0
        self.assertEqual(linked(g.TRANSFORM, 468), self.rom[transform:transform+468])
        self.assertEqual(linked(0x8008A4E8+81*4, 4), struct.pack('>I', g.ENTRY))
        self.assertEqual(linked(0x15149264, 180), self.rom[0x176714:0x1767C8])
        data, refs = payload(C / 'build' / (SOURCE + '.o'), NAME)
        self.assertEqual(len(refs), 38)
        self.assertEqual(bound_blob(data, refs, symbols), self.words)
        with (C / 'retail_word_patches.us.csv').open() as ledger:
            guards = [r for r in csv.DictReader(ledger) if r['function'] == NAME]
        self.assertEqual(guards, [])

    def test_paths(self):
        visited = set()
        for case in g.cases():
            visited.update(g.check(self.words, case).visits)
        missing = [i for i, w in enumerate(self.words) if g.ENTRY+4*i not in visited]
        self.assertEqual(missing, [30, 165, 171, 175, 176, 177, 186])

    def test_native(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            self.assertEqual(vectors(path), 258)
            for opt in ('-O0', '-O2', '-O3'):
                self.assertEqual(execute((C/SOURCE).read_text(), path, opt), 0, opt)
