"""Exercise the owner trail particle emitter against its linked slot and a native SDK32 build."""
import csv
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.particle_emitter_object import compile_emitter
from tools.tests import game_randomized_map_particle_emitter_150ec6b0_native as native
from tools.tests import game_owner_trail_particle_emitter as g

ROOT = Path(__file__).resolve().parents[2]
C = ROOT / 'conker'
SOURCE = 'src/game/generated_1028F0.c'
NAME = 'func_150D54C8'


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
            record = obs[0]
            before = [int.from_bytes(bytes(record[48:52]), 'big'), record[12], record[1], obs[1]]
            data = [0]*41
            if target == g.CREATE:
                packet = bytes(obs[3])
                # Only fields initialized by the callback are readable in native C.
                fields = [(0, 4), (4, 4), (8, 2), (10, 2), (12, 4), (16, 4)]
                fields += [(i, 1) for i in range(20, 30)] + [(i, 2) for i in (30, 32, 34)]
                fields += [(i, 4) for i in (36, 40, 44, 48, 52, 56, 60, 64, 68, 72, 76, 80, 84, 88, 92)]
                fields += [(i, 1) for i in range(96, 103)]
                data = [int.from_bytes(packet[i:i+n], 'big') for i, n in fields]
            steps.append('{' + hex(target) + ',' + ','.join(map(array, (args, before, data))) + '}')
        entries = [c.first, c.step, len(c.float_draws), len(c.integer_draws), c.mode,
                   c.priority, c.context, c.live, c.identity, c.surface, c.height, c.lookup, start,
                   len(calls), g.read(final, g.RECORD+48), g.read(final, g.RECORD+14, 2)]
        rows.append('{' + ','.join([*(f'{g.u32(v)}u' for v in entries), array(c.float_draws),
                                     array(c.integer_draws)]) + '}')
    header = 'typedef struct { u32 target,args[6],before[4],data[41]; } Step;\n'
    header += 'typedef struct { u32 first,step,nf,ni,mode,priority,context,live,identity,surface,height,lookup,start,count,final0,life;'
    header += ' u32 floats[6],ints[10]; } Row;\n'
    header += 'static const Step steps[]={' + ',\n'.join(steps) + '};\n'
    header += 'static const Row rows[]={' + ',\n'.join(rows) + '};\n'
    (destination/'native-vectors.h').write_text(header)
    return len(rows)


HARNESS = r"""
#include "native-vectors.h"
typedef struct { u8 header[14]; s16 life; u8 reserved[24]; OwnerPayload state; } Record;
typedef char Layout[sizeof(TrailParticle)==112 && sizeof(Record)==52 && sizeof(OwnerPayload)==12 ? 1 : -1];
typedef union { u32 word; f32 number; } FloatBits;
static u32 raw(f32 x) { FloatBits f; f.number=x; return f.word; }
static f32 number(u32 x) { FloatBits f; f.word=x; return f.number; }
static Record record;
static struct {
    s32 live;
    u8 pad04[16];
    f32 x, unused, z;
    u8 pad20[8];
    f32 height;
    u8 pad2C[15], identity, pad3C[4];
    f32 yaw;
    u8 pad44[316];
    f32 y;
    u32 surface;
} actor;
static f32 motion[3];
f32 D_800A5480[3];
static const Row *row;
static u32 failed, step, nf, ni, emissions;
f32 D_800BE9A4;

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

s32 func_1515C0F8(void *owner, f32 **out) {
    next(0x1515C0F8);
    check(owner==&actor);
    if (row->lookup) *out=motion;
    return row->lookup;
}

void func_1514373C(f32 yaw, f32 scale, f32 *x, f32 *z) {
    const Step *s=next(0x1514373C);
    check(raw(yaw)==s->args[0] && raw(scale)==s->args[1]);
    *x=.6f;
    *z=-.8f;
}

void *func_15130280(void *packet, u8 kind, void *link, s32 size, u8 priority, s32 context) {
    const Step *s=next(0x15130280);
    TrailParticle *p=packet;
    u32 n=emissions++, i;
    u32 fields[]={p->flags, p->field04, p->mode, p->lifetime, p->field0C, p->field10,
        p->color[0], p->color[1], p->color[2], p->color[3], p->color[4], p->color[5],
        p->color[6], p->color[7], p->color[8], p->style, p->field1E, p->field20, p->field22,
        raw(p->scale), raw(p->width), raw(p->height),
        raw(p->position[0]), raw(p->position[1]), raw(p->position[2]),
        raw(p->velocity[0]), raw(p->velocity[1]), raw(p->velocity[2]),
        raw(p->acceleration[0]), raw(p->acceleration[1]), raw(p->acceleration[2]),
        raw(p->field54), p->renderFlags, p->field5C, (u8)p->callbacks[0], (u8)p->callbacks[1],
        (u8)p->callbacks[2], (u8)p->callbacks[3], (u8)p->callbacks[4], (u8)p->callbacks[5], p->field66};
    for (i=0;i<41;i++) check(fields[i]==s->data[i]);
    check(kind==s->args[1] && !link && !size && priority==s->args[4] && (u32)context==s->args[5]);
    if (!n && (row->mode&2)) record.state.value=3.25f;
    if (row->mode&4) { actor.x=emissions*7.25f; motion[0]=emissions*-.75f; }
    check(n<16);
    return 0;
}

static int run(void) {
    u32 i;
    for (i=0;i<sizeof(rows)/sizeof(rows[0]);i++) {
        row=&rows[i];
        step=nf=ni=emissions=0;
        actor.live=row->live;
        actor.identity=row->identity;
        actor.surface=row->surface;
        actor.height=number(row->height);
        actor.x=8.25f; actor.z=-11.75f; actor.y=5.5f; actor.yaw=30.0f;
        motion[0]=1.5f; motion[2]=-3.25f;
        record.state.owner=(u8 *)&actor;
        record.state.owner_id=241;
        record.state.value=number(row->first);
        record.life=100;
        record.header[12]=row->priority;
        record.header[1]=row->context;
        D_800BE9A4=number(row->step);
        func_150D54C8((u8 *)&record);
        check(step==row->count && raw(record.state.value)==row->final0);
        check((u16)record.life==row->life);
        if (failed) return 1;
    }
    return 0;
}
"""


def execute(source, path, opt, root=ROOT):
    src, exe = path/'emitter.c', path/'emitter'
    end = source.index('} OwnerPayload;')+len('} OwnerPayload;')
    body = source[source.rindex('typedef struct {', 0, end):end]+'\n'
    body += source[source.index('typedef struct {\n    u32 flags'):source.index('/* Release matching owner links')]
    preamble = '#include <ultra64.h>\n#include "structs.h"\nvoid *memcpy(void *, const void *, u32);\n'
    src.write_text(preamble + body + HARNESS + native.START)
    cmd = native.native_command(opt)+['-fno-builtin','-fstrict-aliasing','-mstackrealign','-mincoming-stack-boundary=2',str(src),'-o',str(exe)]
    q = subprocess.run(cmd, cwd=root, capture_output=True, text=True)
    assert q.returncode == 0, q.stderr[:1500]
    return subprocess.run([str(exe)], timeout=15).returncode


class OwnerTrailParticleEmitterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = (C / 'conker.us.bin').read_bytes()
        cls.words = list(struct.unpack_from('>297I', cls.rom, 0x102978))

    def test_linked(self):
        elf = (C / 'build/conker.us.elf').read_bytes()

        def linked(addr, size):
            start = elf_slot_offset(elf, addr, size)
            return elf[start:start+size]

        symbols = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
        self.assertEqual(symbols[NAME], g.ENTRY)
        self.assertEqual(linked(g.ENTRY, 1188), self.rom[0x102978:0x102E1C])
        self.assertEqual(linked(g.POOL, 40), struct.pack('>10I', *g.LITERALS))
        self.assertEqual(linked(0x8008A4E8+56*4, 4), struct.pack('>I', g.ENTRY))
        self.assertEqual(linked(0x15149264, 180), self.rom[0x176714:0x1767C8])
        data, refs = payload(C / 'build' / (SOURCE + '.o'), NAME)
        self.assertEqual(len(refs), 37)
        self.assertEqual(bound_blob(data, refs, symbols), self.words)
        with (C / 'retail_word_patches.us.csv').open() as ledger:
            guards = [r for r in csv.DictReader(ledger) if r['function'] == NAME]
        self.assertEqual(guards, [])
        # Verify the compiler output before padding or ledger processing.
        raw, reloc, pool = compile_emitter(C, SOURCE, NAME)
        self.assertEqual(pool[:40], struct.pack('>10I', *g.LITERALS))
        self.assertEqual(raw, data)
        self.assertEqual(len(reloc), 37)
        symbols['.rodata'] = symbols['D_800A0A3C']
        self.assertEqual(bound_blob(raw, reloc, symbols, elf_order=True), self.words)
        self.assertEqual(symbols[".rodata"], g.POOL)
        self.assertEqual(linked(0x150D5440, 136), self.rom[0x1028F0:0x102978])
        self.assertEqual(linked(g.ZERO, 12), bytes(12))

    def test_paths(self):
        visited = set()
        for case in g.cases():
            visited.update(g.check(self.words, case).visits)
        missing = [i for i, w in enumerate(self.words) if g.ENTRY+4*i not in visited]
        self.assertEqual(missing, [26])

    def test_native(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            self.assertEqual(vectors(path), 126)
            for opt in ('-O0', '-O2', '-O3'):
                self.assertEqual(execute((C/SOURCE).read_text(), path, opt), 0, opt)
