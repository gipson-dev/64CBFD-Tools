"""Exercise the preset particle emitter against its linked slot and a native SDK32 build."""
import csv
import shlex
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests import game_randomized_map_particle_emitter_150ec6b0_native as native
from tools.tests import game_preset_particle_emitter as g

ROOT = Path(__file__).resolve().parents[2]
C = ROOT / 'conker'
SOURCE = 'src/game/generated_10E240.c'
NAME = 'func_150E114C'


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
            before = [int.from_bytes(bytes(record[52:56]), 'big'), record[12], record[1], obs[1]]
            data = [0]*39
            if target == g.CREATE:
                packet = bytes(obs[3])
                # Only fields initialized by the callback are readable in native C.
                fields = [(0, 4), (4, 4), (8, 2), (10, 2), (12, 4), (16, 4)]
                fields += [(i, 1) for i in range(20, 30)] + [(i, 2) for i in (30, 32, 34)]
                fields += [(i, 4) for i in (36, 40, 44, 48, 52, 56, 60, 64, 68, 72, 76, 80, 84, 88)]
                fields += [(i, 1) for i in range(96, 102)]
                data = [int.from_bytes(packet[i:i+n], 'big') for i, n in fields]
            if target == g.COPY:
                data[0] = obs[3]
            steps.append('{' + hex(target) + ',' + ','.join(map(array, (args, before, data))) + '}')
        entries = [c.first, c.step, len(c.float_draws), len(c.integer_draws), c.mode,
                   c.priority, c.context, c.index, c.mask, c.last, c.success, start,
                   len(calls), g.read(final, g.RECORD+52), g.read(final, g.RECORD+14, 2)]
        rows.append('{' + ','.join([*(f'{g.u32(v)}u' for v in entries), array(c.float_draws),
                                     array(c.integer_draws)]) + '}')
    header = 'typedef struct { u32 target,args[5],before[4],data[39]; } Step;\n'
    header += 'typedef struct { u32 first,step,nf,ni,mode,priority,context,index,mask,last,success,start,count,final0,life;'
    header += ' u32 floats[6],ints[10]; } Row;\n'
    header += 'static const Step steps[]={' + ',\n'.join(steps) + '};\n'
    header += 'static const Row rows[]={' + ',\n'.join(rows) + '};\n'
    (destination/'native-vectors.h').write_text(header)
    return len(rows)


HARNESS = r"""
#include "native-vectors.h"
typedef struct { u8 header[14]; s16 life; u8 reserved[24]; PresetPayload state; } Record;
typedef char Layout[sizeof(PresetParticle)==112 && sizeof(Record)==56 && sizeof(PresetPayload)==16 ? 1 : -1];
typedef union { u32 word; f32 number; } FloatBits;
static u32 raw(f32 x) { FloatBits f; f.number=x; return f.word; }
static f32 number(u32 x) { FloatBits f; f.word=x; return f.number; }
static Record record;
static PresetHeader resource;
static s16 handle[2];
struct17 D_800A0FE4[2], D_800A0FFC[2];
s32 D_80082FA0;
static u8 results[8][256];
static const Row *row;
static u32 failed, step, nf, ni, emissions;
f32 D_800BE9A4;

static void check(int ok) { if (!ok) failed=1; }

static const Step *next(u32 target) {
    const Step *s;
    if (step>=row->count) { failed=1; return &steps[0]; }
    s=&steps[row->start+step++];
    check(s->target==target && raw(record.state.zero)==s->before[0]);
    check(raw(D_800BE9A4)==s->before[3]);
    check(record.header[12]==s->before[1] && record.header[1]==s->before[2]);
    return s;
}

f32 func_150ADA68(void) {
    next(0x150ADA68);
    if (!nf && (row->mode&1)) { D_800BE9A4=.5f; record.state.zero=2.25f; }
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

void func_15145CD0(u8 *model, struct17 **in, struct17 **out, s32 count) {
    next(0x15145CD0);
    check(model==(u8 *)&resource && count==2);
    check(in[0]==&D_800A0FE4[row->index] && in[1]==&D_800A0FFC[row->index]);
    out[0]->unk0=3.125f+row->index;
    out[0]->unk4=-6.25f+row->index;
    out[0]->unk8=1.5f+row->index;
    out[1]->unk0=-.375f+row->index;
    out[1]->unk4=.75f+row->index;
    out[1]->unk8=14.25f+row->index;
}

void *func_15130374(void *packet, u8 kind, s32 size, u8 priority, s32 context) {
    const Step *s=next(0x15130374);
    PresetParticle *p=packet;
    u32 n=emissions++, i;
    u32 fields[]={p->flags, p->field04, p->mode, p->lifetime, p->field0C, p->field10,
        p->color[0], p->color[1], p->color[2], p->color[3], p->color[4], p->color[5],
        p->color[6], p->color[7], p->color[8], p->style, p->field1E, p->field20, p->field22,
        raw(p->scale), raw(p->width), raw(p->height),
        raw(p->position.unk0), raw(p->position.unk4), raw(p->position.unk8),
        raw(p->velocity.unk0), raw(p->velocity.unk4), raw(p->velocity.unk8),
        raw(p->acceleration.unk0), raw(p->acceleration.unk4), raw(p->acceleration.unk8),
        raw(p->field54), p->renderFlags, (u8)p->callbacks[0], (u8)p->callbacks[1],
        (u8)p->callbacks[2], (u8)p->callbacks[3], (u8)p->callbacks[4], (u8)p->callbacks[5]};
    for (i=0;i<39;i++) check(fields[i]==s->data[i]);
    check(kind==s->args[1] && (u32)size==s->args[2] && priority==s->args[3] && (u32)context==s->args[4]);
    if (!n && (row->mode&2)) record.state.zero=3.25f;
    if (row->mode&4) { handle[1]=0; record.state.index^=1; }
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
        step=nf=ni=emissions=0;
        handle[1]=(s16)row->mask;
        D_80082FA0=(s32)row->last;
        record.state.index=row->index;
        record.state.handle=(s32)handle;
        record.state.resource=&resource;
        record.state.zero=number(row->first);
        record.life=100;
        record.header[12]=row->priority;
        record.header[1]=row->context;
        D_800BE9A4=number(row->step);
        func_150E114C((u8 *)&record);
        check(step==row->count && raw(record.state.zero)==row->final0);
        check((u16)record.life==row->life);
        if (failed) return 1;
    }
    return 0;
}
"""


def execute(source, path, opt, root=ROOT):
    src, exe = path/'emitter.c', path/'emitter'
    body = source[source.index('typedef struct {u8 pad0'):source.index('extern u8 D_800A0FE0')]
    body += source[source.index('typedef struct {\n    u32 flags'):]
    preamble = '#include <ultra64.h>\n#include "structs.h"\nvoid *memcpy(void *, const void *, u32);\n'
    src.write_text(preamble + body + HARNESS + native.START)
    cmd = native.native_command(opt)+['-fno-builtin','-fstrict-aliasing','-mstackrealign','-mincoming-stack-boundary=2',str(src),'-o',str(exe)]
    q = subprocess.run(cmd, cwd=root, capture_output=True, text=True)
    assert q.returncode == 0, q.stderr[:1500]
    return subprocess.run([str(exe)], timeout=15).returncode


class PresetParticleEmitterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = (C / 'conker.us.bin').read_bytes()
        cls.words = list(struct.unpack_from('>263I', cls.rom, 0x10E5FC))

    def test_linked(self):
        elf = (C / 'build/conker.us.elf').read_bytes()

        def linked(addr, size):
            start = elf_slot_offset(elf, addr, size)
            return elf[start:start+size]

        symbols = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
        self.assertEqual(symbols[NAME], g.ENTRY)
        self.assertEqual(linked(g.ENTRY, 1052), self.rom[0x10E5FC:0x10EA18])
        self.assertEqual(linked(g.POOL, 20), struct.pack('>5I', *g.LITERALS))
        self.assertEqual(linked(0x8008A4E8+31*4, 4), struct.pack('>I', g.ENTRY))
        self.assertEqual(linked(0x15149264, 180), self.rom[0x176714:0x1767C8])
        data, refs = payload(C / 'build' / (SOURCE + '.o'), NAME)
        self.assertEqual(len(refs), 27)
        self.assertEqual(bound_blob(data, refs, symbols), self.words)
        with (C / 'retail_word_patches.us.csv').open() as ledger:
            guards = [r for r in csv.DictReader(ledger) if r['function'] == NAME]
        self.assertEqual(guards, [])
        # Check the compiler output before the padder binds the literal pool.
        target = 'build/' + SOURCE + '.o'
        plan = subprocess.check_output(['make', '-Bn', target], cwd=C, text=True)
        cmd, = [shlex.split(line) for line in plan.splitlines()
                if f' -o {target}.compact ' in line]
        with tempfile.TemporaryDirectory() as temp:
            raw = Path(temp) / 'owner.o'
            pool = Path(temp) / 'pool.bin'
            self.assertFalse(any(ch.isspace() for ch in str(raw)))
            subprocess.run([*cmd[:-2], raw, cmd[-1]], cwd=C, check=True)
            subprocess.run(['mips-linux-gnu-objcopy', '-O', 'binary', '-j', '.rodata',
                            raw, pool], check=True)
            self.assertEqual(pool.read_bytes()[:20], linked(g.POOL, 20))
            code, bindings = payload(raw, NAME)
        self.assertEqual(code, data)
        normalized = {i: [(kind, 'D_800A1014' if name == '.rodata' else name)
                          for kind, name in rows] for i, rows in bindings.items()}
        self.assertEqual(normalized, refs)
        self.assertEqual(linked(0x150E1060, 236), self.rom[0x10E510:0x10E5FC])
        self.assertEqual(linked(0x800A0FE0, 52), self.rom[0x245AA0:0x245AD4])
        self.assertEqual(linked(g.ENTRY+1052, 8), bytes(8))

    def test_paths(self):
        visited = set()
        for case in g.cases():
            visited.update(g.check(self.words, case).visits)
        missing = [i for i, w in enumerate(self.words) if g.ENTRY+4*i not in visited]
        self.assertEqual(missing, [202])

    def test_native(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            self.assertEqual(vectors(path), 225)
            for opt in ('-O0', '-O2', '-O3'):
                self.assertEqual(execute((C/SOURCE).read_text(), path, opt), 0, opt)
