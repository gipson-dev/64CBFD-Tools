"""Exercise the region emitter against its linked slot and a native SDK32 build."""
import csv
import shlex

from tools.check_rate_driven_emitter_150e9e34_pool import _sections
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests import game_randomized_map_particle_emitter_150ec6b0_native as native
from tools.tests import game_region_emitter as g
from tools.tests.game_randomized_map_particle_emitter_150ec6b0_native import values

FIELDS = native.FIELDS + [(92, 4)]
EXTRA = [(i, 4) for i in range(0, 20, 4)]

ROOT = Path(__file__).resolve().parents[2]
C = ROOT / 'conker'
SOURCE = 'src/game/generated_135780.c'
NAME = 'func_151082D0'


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
            if target == g.ANGLE:
                args[2:4] = [1, 1]
            record = obs[2]
            before = [int.from_bytes(bytes(record[40:44]), 'big'), record[12], record[1], obs[3]]
            data = values(obs[0], FIELDS) if target == g.FACTORY else [0]*len(FIELDS)
            extra = values(obs[1], EXTRA) if target == g.COPY else [0]*5
            steps.append('{' + hex(target) + ',' + ','.join(map(array, (args, before, data, extra))) + '}')
        entries = [c.accumulator, c.timestep, len(c.float_draws), len(c.integer_draws),
                   c.allocation_mask, c.mode, c.priority, c.context, c.flags, start,
                   len(calls), g.read(final, g.RECORD+40)]
        rows.append('{' + ','.join([*(f'{v}u' for v in entries), array(c.float_draws),
                                     array(c.integer_draws), '{' + ','.join(map(str, c.region)) + '}']) + '}')
    header = f'typedef struct {{ u32 target,args[6],before[4],data[{len(FIELDS)}],extra[5]; }} Step;\n'
    header += 'typedef struct { u32 value,step,nf,ni,mask,mode,priority,context,flags,start,count,finalValue;'
    header += ' u32 floats[5],ints[11]; s16 region[5]; } Row;\n'
    header += 'static const Step steps[]={' + ',\n'.join(steps) + '};\n'
    header += 'static const Row rows[]={' + ',\n'.join(rows) + '};\n'
    header += 'static const u32 fields[][2]={' + ','.join(map(array, FIELDS)) + '};\n'
    (destination/'native-vectors.h').write_text(header)
    return len(rows)


HARNESS = r"""
#include "native-vectors.h"
typedef struct { struct260 header; u8 reserved[4]; RegionEmitter state; } Record;
typedef char Layout[sizeof(Record)==52 && sizeof(RegionEmitter)==12 &&
                    sizeof(RegionParticle)==112 && sizeof(RegionExtra)==20 ? 1 : -1];
typedef union { u32 word; f32 number; } FloatBits;
static u32 raw(f32 x) { FloatBits f; f.number=x; return f.word; }
static f32 number(u32 x) { FloatBits f; f.word=x; return f.number; }
static Record record;
static s16 region[5];
static u32 output[8][48];
static const Row *row;
static u32 failed, step, nf, ni, angles, attempts, copies;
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
    if (!nf && (row->mode&1)) { D_800BE9A4=.5f; record.state.value=2.5f; }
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

void func_1514373C(f32 angle, f32 radius, f32 *x, f32 *z) {
    const Step *s=next(0x1514373C);
    check(raw(angle)==s->args[0] && raw(radius)==s->args[1] && x!=z);
    *x=-radius;
    *z=radius;
    ++angles;
    if (row->mode&16) region[0]=(s16)(angles+77);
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
    if (row->mode&2) ++((RegionParticle *)ptr)->color14;
    if (++attempts>8) { failed=1; return 0; }
    return row->mask&(1u<<(attempts-1)) ? output[attempts-1] : 0;
}

void *memcpy(void *dst, const void *src, u32 bytes) {
    const Step *s=next(0x10022EC0);
    u32 i;
    check(attempts>0 && attempts<=8 && bytes==20);
    if (failed) return dst;
    check(dst==(u8 *)output[attempts-1]+168 && s->args[0]==0x60000+192*(attempts-1)+168);
    if (failed) return dst;
    for (i=0;i<bytes;i++) ((u8 *)dst)[i]=((const u8 *)src)[i];
    for (i=0;i<5;i++) check(field(dst,4*i,4)==s->extra[i]);
    if (row->mode&2) ((RegionExtra *)src)->offset=5.f;
    if ((row->mode&4) && !copies) record.state.value=.5f;
    ++copies;
    return dst;
}

static int run(void) {
    u32 i,j;
    for (i=0;i<sizeof(rows)/sizeof(rows[0]);i++) {
        row=&rows[i];
        step=nf=ni=angles=attempts=copies=0;
        for (j=0;j<5;j++) region[j]=row->region[j];
        record.state.value=number(row->value);
        record.state.flags=row->flags;
        record.state.region=row->flags&1 ? region : 0;
        record.header.pad0[12]=row->priority;
        record.header.pad0[1]=row->context;
        D_800BE9A4=number(row->step);
        func_151082D0(&record.header);
        check(step==row->count && raw(record.state.value)==row->finalValue);
        if (failed) return 1;
    }
    return 0;
}
"""


def execute(source, path, opt, root=ROOT):
    src, exe = path/'emitter.c', path/'emitter'
    src.write_text(source[:source.index('/* Measured phase fields')] + HARNESS + native.START)
    cmd = native.native_command(opt)+['-fstrict-aliasing','-mstackrealign','-mincoming-stack-boundary=2',str(src),'-o',str(exe)]
    q = subprocess.run(cmd, cwd=root, capture_output=True, text=True)
    assert q.returncode == 0, q.stderr[:1500]
    return subprocess.run([str(exe)], timeout=15).returncode


class RegionEmitterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = (C / 'conker.us.bin').read_bytes()
        cls.words = list(struct.unpack_from('>226I', cls.rom, 0x135780))

    def test_linked(self):
        elf = (C / 'build/conker.us.elf').read_bytes()

        def linked(addr, size):
            start = elf_slot_offset(elf, addr, size)
            return elf[start:start+size]

        symbols = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
        self.assertEqual(symbols[NAME], g.ENTRY)
        self.assertEqual(linked(g.ENTRY, 904), self.rom[0x135780:0x135B08])
        self.assertEqual(linked(0x800A2450, 16), struct.pack('>4I', *g.LITERALS))
        self.assertEqual(linked(0x15014220, 140), self.rom[0x416D0:0x4175C])
        self.assertEqual(linked(g.ANGLE, 88), self.rom[0x170BEC:0x170C44])
        self.assertEqual(linked(0x151087FC, 84), self.rom[0x135CAC:0x135D00])
        self.assertEqual(linked(0x8008A4E8+38*4, 4), struct.pack('>I', g.ENTRY))
        self.assertEqual(linked(0x15149264, 180), self.rom[0x176714:0x1767C8])
        data, refs = payload(C / 'build' / (SOURCE + '.o'), NAME)
        self.assertEqual(len(refs), 20)
        self.assertEqual(bound_blob(data, refs, symbols), self.words)
        with (C / 'retail_word_patches.us.csv').open() as ledger:
            guards = [r for r in csv.DictReader(ledger) if r['function'] == NAME]
        self.assertEqual(guards, [])

        # Compare before padding, including the constants carried by this object.
        obj = 'build/' + SOURCE + '.o'
        plan = subprocess.check_output(['make', '-Bn', obj], cwd=C, text=True,
                                       stderr=subprocess.PIPE)
        command, = [line for line in plan.splitlines()
                    if '/cc -c ' in line and ' -o ' + obj + '.compact ' in line]
        args = shlex.split(command)
        self.assertEqual(args[-1], SOURCE)
        with tempfile.TemporaryDirectory(dir='/tmp') as directory:
            raw = Path(directory) / 'region.o'
            subprocess.run(args[:-2] + [raw, SOURCE], cwd=C, check=True)
            code, relocations = payload(raw, NAME)
            sections, chunk = _sections(raw.read_bytes())
            pool, = [chunk(row[4], row[5]) for _, name, row in sections if name == '.rodata']
        self.assertEqual(pool, struct.pack('>4I', *g.LITERALS))
        bindings = {off: [(kind, 'D_800A2450' if sym == '.rodata' else sym)
                          for kind, sym in entries] for off, entries in relocations.items()}
        self.assertEqual((code, bindings), (data, refs))

    def test_paths(self):
        visited = set()
        for case in g.cases():
            visited.update(g.check(self.words, case).visits)
        missing = [i for i, w in enumerate(self.words) if g.ENTRY+4*i not in visited]
        self.assertEqual(missing, [])

    def test_dispatcher(self):
        entry = 0x15149264
        caller = struct.unpack_from('>45I', self.rom, 0x176714)
        connected = dict(zip(range(g.ENTRY, g.ENTRY + 904, 4), self.words))
        for flags in (0, 1):
            for mask in (0, 1, 3):
                for phase in (0, 8):
                    case = g.Case(flags=flags, allocation_mask=mask, phase=phase)
                    memory = g.fixture(case)
                    memory[g.RECORD + 13] = 0
                    memory[g.RECORD + 17] = 38
                    g.put(memory, 0x8008A580, g.ENTRY)
                    vm = g.Oracle(caller, case, entry=entry, connected=connected, memory=memory).run()
                    final, calls, observations, fcsr = g.reference(vm.initial, case, home=vm.home)
                    self.assertEqual(vm.calls, [(g.ENTRY, (g.RECORD,))] + calls)
                    self.assertEqual(vm.observations[1:], observations)
                    self.assertEqual(g.public(vm.memory), g.public(final))
                    self.assertEqual(vm.fcsr, fcsr)

    def test_native(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            self.assertEqual(vectors(path), 255)
            for opt in ('-O0', '-O2', '-O3'):
                source = (C/SOURCE).read_text()
                self.assertEqual(execute(source, path, opt), 0, opt)
            for bit in ('0x8000', '0x4000'):
                changed = source.replace(' | ' + bit, '', 1)
                self.assertNotEqual(source, changed)
                self.assertEqual(execute(changed, path, '-O2'), 1, bit)
