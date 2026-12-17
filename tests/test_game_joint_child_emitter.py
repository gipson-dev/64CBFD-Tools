"""Exercise the joint child emitter against its linked slot and a native SDK32 build."""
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
from tools.tests import game_joint_child_emitter as g

ROOT = Path(__file__).resolve().parents[2]
C = ROOT / 'conker'
SOURCE = 'src/game/generated_1DD500.c'
NAME = 'func_151B0B88'


def vectors(destination):
    rows, events = [], []

    def data(values):
        return '{' + ','.join(f'0x{g.u32(v):X}u' for v in values) + '}'

    def values(packet, fields):
        return [int.from_bytes(packet[i:i+n], 'big') for i, n in fields]

    for c in g.cases():
        if c.fcsr or c.phase:
            continue
        final, calls, observations, _ = g.reference(g.fixture(c), c)
        start = len(events)
        for (target, args), obs in zip(calls, observations):
            # Do not read uninitialized native padding or payload motion.
            fields = []
            if target == g.CREATE:
                fields = [(0, 1), (2, 2), (4, 2)] + [(i, 4) for i in (8, 12)]
                fields += [(i, 1) for i in range(16, 20)]
                fields += [(i, 4) for i in range(20, 68, 4)] + [(68, 1), (69, 1)]
            if target == g.COPY:
                fields = [(12, 4)] + [(i, 1) for i in range(16, 20)]
                fields += [(i, 4) for i in range(20, 36, 4)] + [(36, 1), (37, 1)]
            packet = values(obs[2], fields) if fields else [0]
            events.append('{' + hex(target) + ',' + data(args or [0]) + ',' + data(packet) + '}')
        result = [g.read(final, g.RECORD+14, 2), g.read(final, g.STATE+8), g.read(final, g.STATE+144)]
        result += [g.read(final, g.STATE+12+i*4) for i in range(33)]
        fields = [c.mode, c.active, g.bits(c.pending), c.kind, c.seed, c.ticks, c.success, start, len(calls)]
        rows.append('{' + data(fields) + ',' + data(result) + '}')
    header = 'typedef struct {u32 target,args[9],data[23];} Step;\n'
    header += 'typedef struct {u32 setup[9],result[36];} Row;\n'
    header += 'static const Step steps[]={' + ',\n'.join(events) + '};\n'
    header += 'static const Row rows[]={' + ',\n'.join(rows) + '};\n'
    table = g.constants()
    for base in (0x800AA12C, 0x800AA1DC):
        header += f'AttachmentPoint151B0B88 D_{base:X}[11]={{'
        header += ','.join('{'+str(table[base+i*16])+',{0},{0,0,0}}' for i in range(11)) + '};\n'
    header += 'u8 D_800AB310[]=' + data([table[0x800AB310+i] for i in range(3)]) + ';\n'
    (destination/'native-vectors.h').write_text(header)
    return len(rows)


HARNESS = r"""
#include "native-vectors.h"
typedef struct { u8 header[14]; u16 life; u8 reserved[24]; AttachmentState151B0B88 state; } Record;
typedef union { u32 word; f32 number; } FloatBits;
typedef union { u32 align; u8 bytes[512]; } Buffer;
typedef char Layout[sizeof(AttachmentDescriptor151B0B88)==88 && sizeof(AttachmentPayload151B0B88)==40
    && sizeof(Record)==192 && sizeof(AttachmentSlot151B0B88)==12 ? 1 : -1];
static u32 raw(f32 x) { FloatBits f; f.number=x; return f.word; }
static f32 number(u32 x) { FloatBits f; f.word=x; return f.number; }
static Record record;
static Buffer owner, children[11], results[16];
static u8 matrices[16384];
static const Row *row;
static u32 failed, step, nf, ni, transforms, emitted;
f32 D_800BE9A4=1.f, D_800BE9A8=.75f;
f32 D_800AA2E0=307.f,D_800AA2E4=.001f,D_800AA2E8=-703.f,D_800AA2EC=.001f;
s32 D_800BE9E4;
static void check(int ok) { if (!ok) failed=1; }
static const Step *next(u32 target) {
    const Step *s;
    if(step>=row->setup[8]) { failed=1; return &steps[0]; }
    s=&steps[row->setup[7]+step++];
    check(s->target==target);
    return s;
}
f32 func_150ADA68(void) { next(0x150ADA68); return (++nf%7)*.125f; }
s32 func_150ADA20(void) { next(0x150ADA20); return (s32)(++ni*0x9e3779b9u+row->setup[4]); }
void func_151B1918(u8 *p) { next(0x151B1918); check(p==(u8 *)&record); }
void func_15143134(f32 *local, f32 *out, u8 *matrix) {
    const Step *s=next(0x15143134);
    u32 i=s->args[0]-4;
    AttachmentPoint151B0B88 *p=i>=0x800AA1DC ? &D_800AA1DC[(i-0x800AA1DC)/16] : &D_800AA12C[(i-0x800AA12C)/16];
    check(local==&p->offset.x && matrix==matrices+(s->args[2]-0x50000));
    ++transforms;
    for(i=0;i<3;i++) out[i]=transforms*3.5f+i;
}
void func_1513F680(struct171 *actor,u8 a,u8 b,u8 c,u8 d) {
    const Step *s=next(0x1513F680);
    u32 n=(s->args[0]-0x60000)/512;
    f32 *v=(f32 *)((u8 *)actor+272);
    check((u8 *)actor==children[n].bytes && a==16 && b==27 && !c && d==16);
    check(v[1]==0.f && v[0]==(transforms*3.5f-(n+1)*1.5f)*.75f);
    check(v[2]==(transforms*3.5f+2-(n+3)*1.5f)*.75f);
}
void *func_1513D524(void *obj,u8 a,u8 b,u8 c,u8 d,u8 e,s32 f,u8 h,s32 j) {
    const Step *s=next(0x1513D524);
    AttachmentDescriptor151B0B88 *p=obj;
    u32 i,n=emitted++;
    u32 actual[]={p->kind,p->mode,p->lifetime,p->field08,p->field0C,p->color[0],p->color[1],p->color[2],p->color[3],
        raw(p->field14),raw(p->field18),raw(p->position.x),raw(p->position.y),raw(p->position.z),
        raw(p->previous.x),raw(p->previous.y),raw(p->previous.z),raw(p->scale.x),raw(p->scale.y),raw(p->scale.z),
        p->flags,p->intensity,p->alpha};
    check(a==17 && !b && !c && d==16 && e==2 && f==40 && h==165 && j==165 && n<16);
    for(i=0;i<23;i++)check(actual[i]==s->data[i]);
    return n<16 && (row->setup[6]>>n&1) ? results[n].bytes : 0;
}
void *memcpy(void *dst,const void *src,u32 size) {
    const Step *s=next(0x10022EC0);
    const AttachmentPayload151B0B88 *p=src;
    u32 i, actual[]={raw(p->scale),p->flags[0],p->flags[1],p->flags[2],p->flags[3],
        raw(p->extent[0]),raw(p->extent[1]),raw(p->extent[2]),raw(p->extent[3]),p->flip,p->selector};
    check(size==40 && emitted && dst==results[emitted-1].bytes+272);
    for(i=0;i<11;i++)check(actual[i]==s->data[i]);
    for(i=0;i<size;i++)((u8 *)dst)[i]=((const u8 *)src)[i];
    return dst;
}
static int run(void) {
    u32 i,j,k;
    for(i=0;i<sizeof(rows)/sizeof(rows[0]);i++) {
        AttachmentState151B0B88 *s=&record.state;
        const u32 *r,*e;
        row=&rows[i];r=row->setup;e=row->result;
        step=nf=ni=transforms=emitted=0;
        record.life=0xA5A5;record.header[1]=record.header[12]=165;
        s->owner=owner.bytes;s->identity=r[0]==2?3:2;
        owner.align=r[0]!=1;owner.bytes[59]=2;owner.bytes[4]=r[3];owner.bytes[116]=r[0]==3?175:240;
        *(u8 **)(owner.bytes+468)=r[0]==4?0:matrices;
        s->pending=number(r[2]);s->selector=r[4]%3;s->active=0;D_800BE9E4=r[5];
        for(j=0;j<11;j++) {
            AttachmentSlot151B0B88 *slot=&s->slots[j];
            slot->child=r[1]>>j&1?children[j].bytes:0;
            slot->ticks=j%3;slot->next=0;
            if(slot->child)s->active++;
            *(u32 *)(children[j].bytes+88)=0x104;
            for(k=0;k<3;k++)*(f32 *)(children[j].bytes+52+4*k)=1.5f*(j+k+1);
        }
        func_151B0B88((u8 *)&record);
        check(step==r[8] && record.life==e[0] && (u32)s->active==e[1] && raw(s->pending)==e[2]);
        for(j=0;j<11;j++) {
            AttachmentSlot151B0B88 *slot=&s->slots[j];
            u32 a=e[3+3*j],link=e[5+3*j];
            check(slot->child==(a>=0x70000?results[(a-0x70000)/512].bytes:a?children[j].bytes:0));
            check((u32)slot->ticks==e[4+3*j]);
            check(slot->next==(link?&s->slots[(link-0x30034)/12]:0));
        }
        if(failed)return 1;
    }
    return 0;
}
"""



def execute(source, path, opt, root=ROOT):
    src, exe = path/'emitter.c', path/'emitter'
    start = source.index('typedef struct {\n    f32 x;\n    f32 y;\n    f32 z;\n} AttachmentMotion151B0B88;')
    function = source.index('void func_151B0B88(u8 *record) {', start)
    end = source.index('\n}', function) + 2
    body = source[start:end] + '\n'
    preamble = """#include <ultra64.h>
#include "structs.h"
void *memcpy(void *, const void *, u32);
s32 func_150ADA20(void);
f32 func_150ADA68(void);
void func_15143134(f32 *, f32 *, u8 *);
extern s32 D_800BE9E4;
typedef struct { f32 x,y,z; } TrailPoint151B0050;
"""
    src.write_text(preamble + body + HARNESS + native.START)
    cmd = native.native_command(opt)+['-fno-builtin','-fstrict-aliasing','-mstackrealign','-mincoming-stack-boundary=2',str(src),'-o',str(exe)]
    q = subprocess.run(cmd, cwd=root, capture_output=True, text=True)
    assert q.returncode == 0, q.stderr[:1500]
    return subprocess.run([str(exe)], timeout=15).returncode


class JointChildEmitterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = (C / 'conker.us.bin').read_bytes()
        cls.words = list(struct.unpack_from('>385I', cls.rom, 0x1DE038))

    def test_linked(self):
        elf = (C / 'build/conker.us.elf').read_bytes()

        def linked(addr, size):
            start = elf_slot_offset(elf, addr, size)
            return elf[start:start+size]

        symbols = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
        self.assertEqual(symbols[NAME], g.ENTRY)
        self.assertEqual(linked(g.ENTRY, 1540), self.rom[0x1DE038:0x1DE63C])
        self.assertEqual(linked(0x800AA2E0, 16), self.rom[0x24EDA0:0x24EDB0])
        self.assertEqual(linked(0x8008A4E8+19*4, 4), struct.pack('>I', g.ENTRY))
        self.assertEqual(linked(0x15149264, 180), self.rom[0x176714:0x1767C8])
        data, refs = payload(C / 'build' / (SOURCE + '.o'), NAME)
        self.assertEqual(len(refs), 43)
        self.assertEqual(bound_blob(data, refs, symbols), self.words)
        with (C / 'retail_word_patches.us.csv').open() as ledger:
            guards = [r for r in csv.DictReader(ledger) if r['function'] == NAME]
        self.assertEqual(len(guards), 55)
        self.assertEqual([r['insert_after'] for r in guards if r['insert_after']], ['0x00000000'])
        self.assertFalse(any(r['omit'].lower() == 'true' for r in guards))
        self.assertEqual(linked(0x151B09BC, 460), self.rom[0x1DDE6C:0x1DE038])

    def test_paths(self):
        visited = set()
        for case in g.cases():
            visited.update(g.check(self.words, case).visits)
        missing = [i for i, w in enumerate(self.words) if g.ENTRY+4*i not in visited]
        self.assertEqual(missing, [234, 257, 266, 275, 284])

    def test_native(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            self.assertEqual(vectors(path), 252)
            for opt in ('-O0', '-O2', '-O3'):
                self.assertEqual(execute((C/SOURCE).read_text(), path, opt), 0, opt)
