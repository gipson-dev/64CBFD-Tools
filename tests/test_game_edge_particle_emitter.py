"""Exercise the edge emitter against its linked slot and a native SDK32 build."""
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
from tools.tests import game_edge_particle_emitter as g

ROOT = Path(__file__).resolve().parents[2]
C = ROOT / 'conker'
SOURCE = 'src/game/generated_DDB60.c'
NAME = 'func_150B0D20'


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
            data = obs[3]+obs[4] if target in (g.EMIT, g.SAMPLE) else [0]*6
            steps.append('{' + hex(target) + ',' + ','.join(map(array, (args, before, data))) + '}')
        entries = [c.first, c.speed, c.reference_speed, c.step, len(c.float_draws), len(c.integer_draws), c.mode,
                   c.priority, c.context, c.active, c.identity, c.expected, c.player, c.kind, c.heading, c.lookup, start,
                   len(calls), g.read(final, g.RECORD+48), g.read(final, g.RECORD+14, 2)]
        rows.append('{' + ','.join([*(f'{g.u32(v)}u' for v in entries), array(c.float_draws),
                                     array(c.integer_draws)]) + '}')
    header = 'typedef struct { u32 target,args[16],before[4],data[6]; } Step;\n'
    header += 'typedef struct { u32 first,speed,refSpeed,step,nf,ni,mode,priority,context,active,identity,expected,player,kind,heading,lookup,start,count,final0,life;'
    header += ' u32 floats[6],ints[10]; } Row;\n'
    header += 'static const Step steps[]={' + ',\n'.join(steps) + '};\n'
    header += 'static const Row rows[]={' + ',\n'.join(rows) + '};\n'
    (destination/'native-vectors.h').write_text(header)
    return len(rows)


HARNESS = r"""
#include "native-vectors.h"
typedef struct { u8 header[14]; s16 life; u8 reserved[24]; OwnerPayload state; } Record;
typedef char Layout[sizeof(Record)==52 && sizeof(OwnerPayload)==12 ? 1 : -1];
typedef union { u32 word; f32 number; } FloatBits;
static u32 raw(f32 x) { FloatBits f; f.number=x; return f.word; }
static f32 number(u32 x) { FloatBits f; f.word=x; return f.number; }
static Record record;
static struct { s32 active; u8 pad[56]; f32 speed, degrees; u8 other[224]; u8 player; } actor;
static u8 profile[80];
EdgePlayer D_800CC2D0[256];
f32 D_8009F860[]={1.f,1.259000063f}, D_8009F868[]={0.f,1.078999996f};
f32 D_800A5480[3], motionVector[3];
static f32 *position, *velocity;
static const Row *row;
static u32 failed, step, nf, ni, vectors, emissions;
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
    if (!row->lookup) return 0;
    *out=motionVector;
    return 1;
}

void func_1514373C(f32 angle, f32 distance, f32 *x, f32 *z) {
    const Step *s=next(0x1514373C);
    check(raw(angle)==s->args[0] && raw(distance)==s->args[1]);
    *x=.375f;
    *z=-.75f;
}

void func_150B0A60(u8 *owner, u8 *player, f32 *forward, f32 *side, f32 *out, s16 *heading) {
    const Step *s=next(0x150B0A60);
    u32 i, n=emissions+1;
    check(owner==(u8 *)&actor && player==D_800CC2D0[row->player].bytes);
    for (i=0;i<2;i++) {
        check(raw(forward[i])==s->data[i]);
        check(raw(side[i])==s->data[i+2]);
    }
    position=out;
    out[0]=12.125f*n; out[1]=-4.f*n; out[2]=.5f*n;
    *heading=(s16)(row->heading+n);
}

void func_15143794(s16 heading, s16 pitch, f32 length, f32 *out) {
    const Step *s=next(0x15143794);
    check((u32)heading==s->args[0] && (u32)pitch==s->args[1] && raw(length)==s->args[2]);
    ++vectors; velocity=out;
    out[0]=.125f*vectors; out[1]=-4.5f*vectors; out[2]=1.75f*vectors;
}

void *func_151D9014(void *point, f32 *motion, u8 kind, f32 factor, s16 duration, u8 alpha,
                    f32 size, u8 flag, f32 x, f32 y, u8 mode, s32 surface,
                    u8 enabled, u8 slot, u8 priority, s32 context) {
    const Step *s=next(0x151D9014);
    u32 args[]={0,0,kind,raw(factor),duration,alpha,raw(size),flag,raw(x),raw(y),mode,
                surface,enabled,slot,priority,context},i;
    check(point==position && motion==velocity);
    for (i=2;i<16;i++) check(args[i]==s->args[i]);
    for (i=0;i<3;i++) {
        check(raw(position[i])==s->data[i]);
        check(raw(velocity[i])==s->data[i+3]);
    }
    if ((row->mode&2) && !emissions) record.state.value=3.25f;
    if (row->mode&4) motionVector[2]=-.75f*(emissions+1);
    return (++emissions&1) ? &actor : 0;
}

static int run(void) {
    u32 i;
    for (i=0;i<sizeof(rows)/sizeof(rows[0]);i++) {
        row=&rows[i];
        step=nf=ni=vectors=emissions=0;
        actor.active=row->active;
        ((u8 *)&actor)[59]=row->identity;
        actor.speed=number(row->speed);
        actor.degrees=137.25f;
        actor.player=row->player;
        profile[79]=row->kind;
        *(u8 **)(D_800CC2D0[row->player].bytes+0x31C)=profile;
        *(f32 *)(D_800CC2D0[row->player].bytes+68)=number(row->refSpeed);
        motionVector[0]=.125f; motionVector[1]=-1.75f; motionVector[2]=9.5f;
        record.state.owner=(u8 *)&actor;
        record.state.owner_id=row->expected;
        record.state.value=number(row->first);
        record.life=100;
        record.header[12]=row->priority;
        record.header[1]=row->context;
        D_800BE9A4=number(row->step);
        func_150B0D20((u8 *)&record);
        check(step==row->count && raw(record.state.value)==row->final0);
        check((u16)record.life==row->life);
        if (failed) return 1;
    }
    return 0;
}
"""


def execute(source, path, opt, root=ROOT):
    src, exe = path/'emitter.c', path/'emitter'
    end = source.index('} OwnerPayload;')
    body = source[source.rindex('typedef struct {', 0, end):end+len('} OwnerPayload;')]
    body += '\nvoid func_150B0A60(u8 *, u8 *, f32 *, f32 *, f32 *, s16 *);\n'
    body += source[source.index('typedef struct { u8 bytes[0x32C];'):]
    preamble = '#include <ultra64.h>\nextern f32 D_800BE9A4;\ns32 func_150ADA20(void);\nf32 func_150ADA68(void);\n'
    src.write_text(preamble + body + HARNESS + native.START)
    cmd = native.native_command(opt)+['-fstrict-aliasing','-mstackrealign','-mincoming-stack-boundary=2',str(src),'-o',str(exe)]
    q = subprocess.run(cmd, cwd=root, capture_output=True, text=True)
    assert q.returncode == 0, q.stderr[:1500]
    return subprocess.run([str(exe)], timeout=15).returncode


class EdgeParticleEmitterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = (C / 'conker.us.bin').read_bytes()
        cls.words = list(struct.unpack_from('>242I', cls.rom, 0xDE1D0))

    def test_linked(self):
        elf = (C / 'build/conker.us.elf').read_bytes()

        def linked(addr, size):
            start = elf_slot_offset(elf, addr, size)
            return elf[start:start+size]

        symbols = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
        self.assertEqual(symbols[NAME], g.ENTRY)
        self.assertEqual(linked(g.ENTRY, 976), self.rom[0xDE1D0:0xDE5A0])
        self.assertEqual(linked(g.POOL, 56), struct.pack('>14I', *g.LITERALS))
        self.assertEqual(linked(0x8008A4E8+88*4, 4), struct.pack('>I', g.ENTRY))
        self.assertEqual(linked(0x15149264, 180), self.rom[0x176714:0x1767C8])
        data, refs = payload(C / 'build' / (SOURCE + '.o'), NAME)
        self.assertEqual(len(refs), 41)
        self.assertEqual(bound_blob(data, refs, symbols), self.words)
        with (C / 'retail_word_patches.us.csv').open() as ledger:
            guards = [r for r in csv.DictReader(ledger) if r['function'] == NAME]
        self.assertEqual(guards, [])
        # Verify the compiler output before padding or ledger processing.
        plan = subprocess.check_output(
            ['make', '-n', '-W', SOURCE, 'build/' + SOURCE + '.o'], cwd=C, text=True
        )
        (cmd,) = [shlex.split(line) for line in plan.splitlines()
                  if line.startswith('../ido/') and f' -o build/{SOURCE}.o.compact ' in line]
        self.assertEqual(cmd[-1], SOURCE)
        with tempfile.TemporaryDirectory() as temp:
            obj = Path(temp) / 'emitter.o'
            subprocess.run([*cmd[:-2], obj, SOURCE], cwd=C, check=True)
            raw, reloc = payload(obj, NAME)
            pool = Path(temp) / 'pool.bin'
            subprocess.run(['mips-linux-gnu-objcopy', '-O', 'binary', '-j', '.rodata', obj, pool],
                           check=True)
            self.assertEqual(pool.read_bytes()[:36], struct.pack('>9I', *g.LITERALS[5:]))
        self.assertEqual(raw, data)
        self.assertEqual(len(reloc), 41)
        symbols['.rodata'] = symbols['D_8009F874']
        self.assertEqual(bound_blob(raw, reloc, symbols, elf_order=True), self.words)
        self.assertEqual(self.words[87], 0xC6920008)
        self.assertNotIn(87*4, refs)
        self.assertEqual(linked(g.ZERO, 12), bytes(12))
        self.assertEqual(linked(g.SAMPLE, 468), self.rom[0xDDF10:0xDE0E4])
        self.assertEqual(linked(0x150B0C58, 136), self.rom[0xDE108:0xDE190])

    def test_paths(self):
        visited = set()
        for case in g.cases():
            visited.update(g.check(self.words, case).visits)
        missing = [i for i, w in enumerate(self.words) if g.ENTRY+4*i not in visited]
        self.assertEqual(missing, [30])

    def test_native(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            self.assertEqual(vectors(path), 126)
            for opt in ('-O0', '-O2', '-O3'):
                self.assertEqual(execute((C/SOURCE).read_text(), path, opt), 0, opt)
