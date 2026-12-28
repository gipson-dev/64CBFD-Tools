"""Exercise the timed attachment burst against its linked slot and a native SDK32 build."""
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
from tools.tests import game_timed_attachment_trails as g
from tools.tests.game_randomized_map_particle_emitter_150ec6b0_native import values

ROOT = Path(__file__).resolve().parents[2]
C = ROOT / 'conker'
SOURCE = 'src/game/generated_1228D0.c'
NAME = 'func_150F64DC'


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
            args = list(args) + [0]*(14-len(args))
            record = obs[1]
            before = [int.from_bytes(bytes(record[46:48]), 'big'), record[12], record[1]]
            data = [0]*7
            if target == g.FLASH:
                data = values(obs[0], [(16, 1), (17, 1), (18, 2), (20, 1), (4, 4), (8, 4), (12, 4)])
            elif target == g.TRAIL:
                data[:4] = obs[0][:4]
            steps.append('{' + hex(target) + ',' + ','.join(map(array, (args, before, data))) + '}')
        entries = [c.timer, c.ticks, len(c.float_draws), len(c.integer_draws), c.flags, c.mode,
                   c.priority, c.context, c.active, c.identity, c.expected, c.attachment, start,
                   len(calls), g.read(final, g.RECORD+46, 2), g.read(final, g.RECORD+14, 2)]
        rows.append('{' + ','.join([*(f'{g.u32(v)}u' for v in entries), array(c.float_draws),
                                     array(c.integer_draws), array(c.coordinates+c.point)]) + '}')
    header = 'typedef struct { u32 target,args[14],before[3],data[7]; } Step;\n'
    header += 'typedef struct { u32 timer,ticks,nf,ni,flags,mode,priority,context,active,identity,expected,attached,start,count,finalValue,life;'
    header += ' u32 floats[3],ints[16],points[6]; } Row;\n'
    header += 'static const Step steps[]={' + ',\n'.join(steps) + '};\n'
    header += 'static const Row rows[]={' + ',\n'.join(rows) + '};\n'
    (destination/'native-vectors.h').write_text(header)
    return len(rows)


HARNESS = r"""
#include "native-vectors.h"
typedef struct { struct260 header; u8 reserved[4]; struct182 state; } Record;
typedef char Layout[sizeof(Record)==48 && sizeof(struct182)==8 ? 1 : -1];
typedef union { u32 word; f32 number; } FloatBits;
static u32 raw(f32 x) { FloatBits f; f.number=x; return f.word; }
static f32 number(u32 x) { FloatBits f; f.word=x; return f.number; }
static Record record;
static struct127 owner;
static u8 attachment[512];
MapTrailPoint D_800A1B30={0,465,-102};
static const Row *row;
static u32 failed, step, nf, ni;
s32 D_800BE9E4;

static void check(int ok) { if (!ok) failed=1; }

static const Step *next(u32 target) {
    const Step *s;
    if (step>=row->count) { failed=1; return &steps[0]; }
    s=&steps[row->start+step++];
    check(s->target==target && (u16)record.state.unk6==s->before[0]);
    check(record.header.pad0[12]==s->before[1] && record.header.pad0[1]==s->before[2]);
    return s;
}

f32 func_150ADA68(void) {
    next(0x150ADA68);
    return number(row->floats[nf++%row->nf]);
}

s32 func_150ADA20(void) {
    next(0x150ADA20);
    ++ni;
    if ((row->mode&8) && (ni==5 || ni==9 || ni==13)) {
        record.header.pad0[12]=ni;
        record.header.pad0[1]=255-ni;
    }
    return (s32)row->ints[(ni-1)%row->ni];
}

u16 func_10010F88(s32 a,u16 b,s16 c,u8 d,s32 e,s16 x,s16 y,s16 z,s16 p,s16 q) {
    const Step *s=next(0x10010F88);
    u32 args[]={a,b,c,d,e,x,y,z,p,q},i;
    for (i=0;i<10;i++) check(args[i]==s->args[i]);
    if (row->mode&1) owner.unk1D4=(struct255 *)(attachment+128);
    return 0;
}

void func_15143134(f32 *input, f32 *output, u8 *matrix) {
    u32 i;
    next(0x15143134);
    check(input==&D_800A1B30.x && matrix==(u8 *)owner.unk1D4);
    for (i=0;i<3;i++) output[i]=number(row->points[3+i]);
    if (row->mode&2) { record.header.pad0[12]=17; record.header.pad0[1]=37; }
}

struct225 *func_151602C0(Header *h, Header2 *p, s32 a,s32 b,s32 c,s32 d,u8 e,u8 f,s32 j,u8 k,s32 l) {
    const Step *s=next(0x151602C0);
    u32 args[]={a,b,c,d,e,f,j,k,l},i;
    u32 fields[]={(u8)h->unk0,(u8)h->unk1,h->unk2,h->unk4,p->unk0,p->unk4,p->unk8};
    for (i=0;i<9;i++) check(args[i]==s->args[i+2]);
    for (i=0;i<7;i++) check(fields[i]==s->data[i]);
    return 0;
}

void *func_15107C1C(struct127 *actor,u8 a,MapTrailPoint *p,s16 heading,s16 pitch,s16 duration,
                    s32 pieces,f32 width,f32 spread,s16 low,s16 high,u8 *color,u8 priority,s32 context) {
    const Step *s=next(0x15107C1C);
    u32 args[]={heading,pitch,duration,pieces,raw(width),raw(spread),low,high},i;
    check(actor==&owner && a==s->args[1] && p==&D_800A1B30);
    for (i=0;i<8;i++) check(args[i]==s->args[i+3]);
    check(priority==s->args[12] && (u32)context==s->args[13]);
    for (i=0;i<4;i++) check(color[i]==s->data[i]);
    if (row->mode&4) { for (i=0;i<4;i++) color[i]=0; record.state.unk6=17; }
    return 0;
}

static int run(void) {
    u32 i;
    for (i=0;i<sizeof(rows)/sizeof(rows[0]);i++) {
        row=&rows[i];
        step=nf=ni=0;
        owner.interaction_state=row->active;
        owner.unique_id=row->identity;
        owner.unk94=row->flags;
        owner.unk1D4=row->attached ? (struct255 *)attachment : 0;
        owner.x_position=number(row->points[0]);
        owner.y_position=number(row->points[1]);
        owner.z_position=number(row->points[2]);
        record.state.unk0=&owner;
        record.state.unk4=row->expected;
        record.state.unk6=row->timer;
        record.header.unkE=100;
        record.header.pad0[12]=row->priority;
        record.header.pad0[1]=row->context;
        D_800BE9E4=row->ticks;
        func_150F64DC(&record.header);
        check(step==row->count && (u16)record.state.unk6==row->finalValue);
        check((u16)record.header.unkE==row->life);
        if (failed) return 1;
    }
    return 0;
}
"""


def execute(source, path, opt, root=ROOT):
    src, exe = path/'emitter.c', path/'emitter'
    body = source[source.index('#include "game/map_trail.h"'):source.index('void func_150F6850(')]
    preamble = '#include <ultra64.h>\n#include "structs.h"\ns32 func_150ADA20(void);\nf32 func_150ADA68(void);\n'
    preamble += 'u16 func_10010F88(s32,u16,s16,u8,s32,s16,s16,s16,s16,s16);\n'
    src.write_text(preamble + body + HARNESS + native.START)
    cmd = native.native_command(opt)+['-fstrict-aliasing','-mstackrealign','-mincoming-stack-boundary=2',str(src),'-o',str(exe)]
    q = subprocess.run(cmd, cwd=root, capture_output=True, text=True)
    assert q.returncode == 0, q.stderr[:1500]
    return subprocess.run([str(exe)], timeout=15).returncode


class TimedAttachmentTrailTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = (C / 'conker.us.bin').read_bytes()
        cls.words = list(struct.unpack_from('>221I', cls.rom, 0x12398C))

    def test_linked(self):
        elf = (C / 'build/conker.us.elf').read_bytes()

        def linked(addr, size):
            start = elf_slot_offset(elf, addr, size)
            return elf[start:start+size]

        symbols = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
        self.assertEqual(symbols[NAME], g.ENTRY)
        self.assertEqual(linked(g.ENTRY, 884), self.rom[0x12398C:0x123D00])
        self.assertEqual(linked(g.POINT, 12), struct.pack('>3f', 0, 465, -102))
        self.assertEqual(linked(0x8008A4E8+85*4, 4), struct.pack('>I', g.ENTRY))
        self.assertEqual(linked(0x15149264, 180), self.rom[0x176714:0x1767C8])
        data, refs = payload(C / 'build' / (SOURCE + '.o'), NAME)
        self.assertEqual(len(refs), 19)
        self.assertEqual(bound_blob(data, refs, symbols), self.words)
        with (C / 'retail_word_patches.us.csv').open() as ledger:
            guards = [r for r in csv.DictReader(ledger) if r['function'] == NAME]
        self.assertEqual(sorted(int(r['offset'], 16)//4 for r in guards),
                         [70, 71, 72, 73, 74])
        # Compare the fresh IDO stream with the fitted object before replay.
        obj = 'build/' + SOURCE + '.o'
        plan = subprocess.check_output(['make', '-Bn', obj], cwd=C, text=True)
        command, = [shlex.split(line) for line in plan.splitlines()
                    if '/cc -c ' in line and f' -o {obj}.compact ' in line]
        with tempfile.TemporaryDirectory(dir='/tmp') as directory:
            path = Path(directory) / 'trails.o'
            subprocess.run([*command[:-2], path, command[-1]], cwd=C, check=True)
            raw, bindings = payload(path, NAME)
        self.assertEqual(len(raw), len(data))
        # Only the owner reload and point address move across the signed count.
        for i in range(221):
            j = {70: 73, 71: 70, 72: 71, 73: 74, 74: 72}.get(i, i)
            self.assertEqual(raw[4*i:4*i+4], data[4*j:4*j+4], i)
            self.assertEqual(bindings.get(4*i), refs.get(4*j), i)
        raw_words = bound_blob(raw, bindings, symbols)
        for case in g.cases():
            g.check(raw_words, case)

    def test_paths(self):
        visited = set()
        for case in g.cases():
            visited.update(g.check(self.words, case).visits)
        missing = [i for i, w in enumerate(self.words) if g.ENTRY+4*i not in visited]
        self.assertEqual(missing, [27, 145, 186, 190])

    def test_native(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            self.assertEqual(vectors(path), 174)
            for opt in ('-O0', '-O2', '-O3'):
                self.assertEqual(execute((C/SOURCE).read_text(), path, opt), 0, opt)
            source = (C/SOURCE).read_text()
            reversed_draws = source.replace(
                'duration = func_150ADA20();\n            spread = func_150ADA68();',
                'spread = func_150ADA68();\n            duration = func_150ADA20();')
            self.assertNotEqual(reversed_draws, source)
            self.assertEqual(execute(reversed_draws, path, '-O2'), 1)
