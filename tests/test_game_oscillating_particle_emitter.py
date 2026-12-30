"""Exercise the oscillating emitter against its linked slot and a native SDK32 build."""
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
from tools.tests import game_oscillating_particle_emitter as g

ROOT = Path(__file__).resolve().parents[2]
C = ROOT / 'conker'
SOURCE = 'src/game/generated_FFBA0.c'
NAME = 'func_150D2924'


def vectors(destination):
    rows, steps = [], []

    def array(words):
        return '{' + ','.join(f'0x{g.u32(v):X}u' for v in words) + '}'

    for c in g.cases():
        if c.fcsr or c.phase or g.floating(c.age) < -1.e8:
            continue
        memory = g.fixture(c)
        final, calls, observations, _ = g.reference(memory, c)
        start = len(steps)
        for (target, args), obs in zip(calls, observations):
            rec = bytes(obs[0])
            before = [int.from_bytes(rec[i:i+4], 'big') for i in (44, 60, 64)]
            data = []
            if target == g.EMIT:
                buf = obs[3]
                data = [int.from_bytes(buf[i:i+4], 'big') for i in (0, 8, 12, *range(16, 76, 4))]
                data += [int.from_bytes(buf[4:6], 'big'), buf[76]]
            elif target == g.COPY:
                data = list(struct.unpack('>12I', obs[3]))
            steps.append('{' + ','.join([hex(target), array(args or [0]), array(before), array(data or [0])]) + '}')
        fields = [c.first, c.age, c.step, c.rate, c.interval, c.speed, c.angle, c.allocations,
                  c.mode, c.priority, c.context, start, len(calls), len(c.float_draws)]
        after = [g.read(final, g.STATE+i) for i in (4, 20, 24)]
        rows.append('{' + ','.join(list(map(str,fields))+[array(c.float_draws),array(c.command),array(c.color),array(after)])+'}')
    header = 'typedef struct { u32 target, args[12], before[3], data[20]; } Step;\n'
    header += 'typedef struct { u32 first, age, step, rate, interval, speed, angle, alloc, mode, priority, context, start, count, draws; u32 floats[9], command[5], color[3], after[3]; } Row;\n'
    header += 'static const Step steps[]={' + ',\n'.join(steps) + '};\n'
    header += 'static const Row rows[]={' + ',\n'.join(rows) + '};\n'
    (destination/'native-vectors.h').write_text(header)
    return len(rows)


HARNESS = r"""
#include "native-vectors.h"
typedef struct { u8 header[40]; RandomEffectPayload150D278C state; } Record;
typedef char Layout[sizeof(Record)==136 && sizeof(EffectDescriptorFFBA0)==88 &&
                    sizeof(OscillationFFBA0)==48 && sizeof(void*)==4 ? 1 : -1];
typedef union { u32 word; f32 number; } FloatBits;
static u32 raw(f32 x) { FloatBits f; f.number=x; return f.word; }
static f32 number(u32 x) { FloatBits f; f.word=x; return f.number; }
static Record record;
static s16 command[5];
static u8 output[320];
static const Row *row;
static u32 failed, step, draws, emissions, axes;
s32 D_800A4AA0;
f32 D_800BE9A4, D_800A09B0=.001f, D_800A09B4=.001f;
static void check(int ok) { if (!ok) failed=1; }
static const Step *next(u32 target) {
    const Step *s;
    if (step>=row->count) { failed=1; return &steps[0]; }
    s=&steps[row->start+step++];
    check(s->target==target);
    check(raw(record.state.randomPhase)==s->before[0]);
    check(raw(record.state.zero14)==s->before[1] && raw(record.state.zero18)==s->before[2]);
    return s;
}
void func_1514373C(f32 angle, f32 radius, f32 *x, f32 *z) {
    const Step *s=next(0x1514373C);
    check(raw(angle)==s->args[0] && raw(radius)==s->args[1]);
    ++axes;
    *x=.375f*axes; *z=-.75f*axes;
    if (row->mode&2) command[4]=17+axes;
}
void func_150A7960(f32 *matrix, f32 x, f32 y, f32 z, f32 *a, f32 *b, f32 *c) {
    const Step *s=next(0x150A7960);
    check((u8 *)matrix==record.state.parameters && raw(x)==s->args[1] && raw(y)==s->args[2] && raw(z)==s->args[3]);
    check(b==a+1 && c==a+2);
    *a=12.125f*axes; *b=-4.f*axes; *c=.5f*axes;
}
f32 func_150ADA68(void) {
    next(0x150ADA68);
    ++draws;
    if (row->mode&1) { record.header[12]=draws; record.header[1]=255-draws; }
    return number(row->floats[(draws-1)%row->draws]);
}
void *func_1513D2F0(void *ptr, s32 table, u8 kind, u8 mode, u8 first, u8 index,
                   u8 flag, s32 a, s32 b, s32 size, u8 priority, s32 context) {
    const Step *s=next(0x1513D2F0);
    EffectDescriptorFFBA0 *p=ptr;
    const u32 *d=s->data;
    u32 args[12]={0,0,kind,mode,first,index,flag,a,b,size,priority,context};
    u32 i;
    check(table==(s32)&D_800A4AA0);
    for (i=2;i<12;i++) check(args[i]==s->args[i]);
    check(((u32)p->style<<24 | p->mode<<16 | p->flags)==d[0]);
    check(p->field08==d[1] && p->field0C==d[2]);
    for (i=0;i<4;i++) check(p->color[i]==(u8)(d[3]>>(24-8*i)));
    check(raw(p->size)==d[4] && raw(p->scale)==d[5]);
    for (i=0;i<3;i++) {
        check(raw(p->origin[i])==d[6+i]);
        check(raw(p->position[i])==d[9+i]);
        check(raw(p->factors[i])==d[12+i]);
    }
    check(p->render==d[15] && ((u32)p->opacity<<24 | p->alpha<<16 | p->field46<<8 | p->field47)==d[16]);
    check(p->field48==d[17] && p->lifetime==(s16)d[18] && p->field4C==d[19]);
    if ((row->mode&4) && !emissions) {
        record.state.zero14=3.25f; record.state.inverseRate=.25f;
        record.state.randomPhase=15.f; record.state.signedSpeed=.75f;
    }
    ++emissions;
    if (row->mode&8) { command[3]=-3*emissions; record.state.colour[0]=17; }
    return row->alloc&(1u<<(emissions-1)) ? output : 0;
}
void *memcpy(void *dest,const void *src,u32 size) {
    const Step *s=next(0x10022EC0);
    u32 i;
    check(dest==output+272 && size==48);
    if (failed) return dest;
    for (i=0;i<size;i++) {
        u8 value=((const u8*)src)[i];
        check(value==(u8)(s->data[i/4]>>(8*(i%4))));
        ((u8*)dest)[i]=value;
    }
    return dest;
}
static int run(void) {
    u32 i,j;
    for (i=0;i<sizeof(rows)/sizeof(rows[0]);i++) {
        row=&rows[i]; step=draws=axes=emissions=0;
        for (j=0;j<5;j++) command[j]=row->command[j];
        for (j=0;j<3;j++) record.state.colour[j]=row->color[j];
        record.state.command=(u32)command;
        record.state.randomPhase=number(row->angle);
        record.state.rate=number(row->rate);
        record.state.inverseRate=number(row->interval);
        record.state.signedSpeed=number(row->speed);
        record.state.zero14=number(row->first);
        record.state.zero18=number(row->age);
        record.header[12]=row->priority;
        record.header[1]=row->context;
        D_800BE9A4=number(row->step);
        func_150D2924((u8 *)&record);
        check(step==row->count && raw(record.state.randomPhase)==row->after[0]);
        check(raw(record.state.zero14)==row->after[1] && raw(record.state.zero18)==row->after[2]);
        if (failed) return 1;
    }
    return 0;
}
"""


def execute(source, path, opt, root=ROOT):
    src, exe = path/'emitter.c', path/'emitter'
    end = source.index('} OscillationFFBA0;') + len('} OscillationFFBA0;')
    body = source[source.index('typedef struct {'):end]
    end = source.index('} RandomEffectPayload150D278C;') + len('} RandomEffectPayload150D278C;')
    body += source[source.rindex('typedef struct {', 0, end):end]
    end = source.index('\n}', source.index('void func_150D2924(')) + 2
    body += source[source.index('typedef struct {\n    u8 style, mode;'):end] + '\n'
    preamble = '#include <ultra64.h>\nextern f32 D_800BE9A4;\nf32 func_150ADA68(void);\nvoid *memcpy(void *, const void *, u32);\n'
    src.write_text(preamble + body + HARNESS + native.START)
    cmd = native.native_command(opt)+['-fstrict-aliasing','-mstackrealign','-mincoming-stack-boundary=2',str(src),'-o',str(exe)]
    q = subprocess.run(cmd, cwd=root, capture_output=True, text=True)
    assert q.returncode == 0, q.stderr[:1500]
    return subprocess.run([str(exe)], timeout=15).returncode


class OscillatingParticleEmitterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = (C / 'conker.us.bin').read_bytes()
        cls.words = list(struct.unpack_from('>274I', cls.rom, 0xFFDD4))

    def test_linked(self):
        elf = (C / 'build/conker.us.elf').read_bytes()

        def linked(addr, size):
            start = elf_slot_offset(elf, addr, size)
            return elf[start:start+size]

        symbols = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
        self.assertEqual(symbols[NAME], g.ENTRY)
        self.assertEqual(linked(g.ENTRY, 1096), self.rom[0xFFDD4:0x10021C])
        self.assertEqual(linked(g.POOL, 8), struct.pack('>ff', .001, .001))
        self.assertEqual(linked(0x8008A4E8+50*4, 4), struct.pack('>I', g.ENTRY))
        self.assertEqual(linked(0x15149264, 180), self.rom[0x176714:0x1767C8])
        data, refs = payload(C / 'build' / (SOURCE + '.o'), NAME)
        self.assertEqual(len(refs), 19)
        self.assertEqual(bound_blob(data, refs, symbols), self.words)
        with (C / 'retail_word_patches.us.csv').open() as ledger:
            guards = [r for r in csv.DictReader(ledger) if r['function'] == NAME]
        self.assertEqual(len(guards), 37)
        self.assertEqual([(int(r['offset'], 0)//4, int(r['insert_after'], 0))
                          for r in guards if r['insert_after']], [(40, 0), (237, 0)])
        self.assertEqual(linked(0x150D278C, 408), self.rom[0xFFC3C:0xFFDD4])
        self.assertEqual(linked(0x150D317C, 384), self.rom[0x10062C:0x1007AC])

    def test_paths(self):
        visited = set()
        for case in g.cases():
            visited.update(g.check(self.words, case).visits)
        missing = [i for i, w in enumerate(self.words) if g.ENTRY+4*i not in visited]
        self.assertEqual(missing, [214])

    def test_native(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            self.assertEqual(vectors(path), 167)
            for opt in ('-O0', '-O2', '-O3'):
                self.assertEqual(execute((C/SOURCE).read_text(), path, opt), 0, opt)
