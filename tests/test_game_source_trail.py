"""Exercise the source trail emitter against its linked slot and a native SDK32 build."""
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
from tools.tests import game_source_trail as g
from tools.tests.game_randomized_map_particle_emitter_150ec6b0_native import (
    EXTRA, FIELDS, hash_output, values,
)

ROOT = Path(__file__).resolve().parents[2]
C = ROOT / 'conker'
SOURCE = 'src/game/generated_11C2B0.c'
NAME = 'func_150F1170'


def vectors(destination):
    rows=[];steps=[]
    for c in [c for c in g.cases()if c.fcsr==0 and c.phase==0]:
        memory=g.fixture(c);final,calls,observations,fcsr=g.reference(memory,c);start=len(steps)
        for (target,args),obs in zip(calls,observations):
            args=list(args)+[0]*(6-len(args))
            if target==g.FACTORY:args[0]=1
            if target==g.COPY:args[1]=1
            record=obs[2];before=[int.from_bytes(bytes(record[i:i+4]),'big')for i in(52,56,60,48)]+[record[12],record[1],obs[3]]
            data=values(obs[0],FIELDS)if target==g.FACTORY else [0]*len(FIELDS)
            extra=values(obs[1],EXTRA)if target==g.COPY else [0]*7
            steps.append((target,args,before,data,extra))
        rows.append((c,start,len(calls),g.read(final,g.RECORD+48),hash_output(final)))
    arr=lambda a:'{'+','.join('0x%Xu'%g.u32(x)for x in a)+'}'
    text=f'typedef struct{{u32 target,args[6],before[7],data[{len(FIELDS)}],extra[7];}}Step;\n'
    text+='typedef struct{u32 accumulator,timestep,floats[5],floatCount,integers[11],integerCount,mask,mode,priority,context,active,identity,expected,scale,current[3],start,count,finalAccumulator,outputHash;}Row;\n'
    text+='static const Step steps[]={'+','.join('{'+f'0x{t:X}u,'+','.join(map(arr,(a,b,d,e)))+'}'for t,a,b,d,e in steps)+'};\n'
    text+='static const Row rows[]={'+','.join('{'+','.join((f'0x{c.accumulator:X}u',f'0x{c.timestep:X}u',arr(list(c.float_draws)+[0]*(5-len(c.float_draws))),str(len(c.float_draws)),arr(list(c.integer_draws)+[0]*(11-len(c.integer_draws))),str(len(c.integer_draws)),str(c.allocation_mask),str(c.mode),str(c.priority),str(c.context),str(c.active),str(c.identity),str(c.expected),str(c.scale),arr(c.current),str(start),str(count),f'0x{final:X}u',f'0x{h:X}u'))+'}'for c,start,count,final,h in rows)+'};\n'
    text+='static const u32 fields[][2]={'+','.join('{%d,%d}'%v for v in FIELDS)+'};\n'
    text+='static const u32 extraFields[][2]={'+','.join('{%d,%d}'%v for v in EXTRA)+'};\n'
    (destination/'native-vectors.h').write_text(text);return len(rows)

def execute(source, path, opt, root=ROOT):
    # Reuse the map particle checks for the same 112-byte descriptor and 16-byte extension.
    harness = native.HARNESS.replace('sizeof(RandomParticleRecord1199D0)==56',
                                     'sizeof(RandomParticleRecord1199D0)==64')
    harness = harness.replace('RandomParticleDefinition1199D0', 'AttachedEffectDescriptor150F0BEC')
    harness = harness.replace('RandomParticleExtra1199D0', 'TrailExtra150F1170')
    harness = harness.replace('u32 func_150ADA20', 's32 func_150ADA20')
    harness = harness.replace('record.emitter.accumulator', 'record.emitter.value')
    harness = harness.replace('return number(r->floats', 'if(floatCount==1&&(r->mode&1))D_800BE9A8=-.75f;return number(r->floats')
    harness = harness.replace('func_150EC6B0(&record.header)', """
        source.active=r->active;
        source.id=r->identity;
        source.position.x=number(r->current[0]);
        source.position.y=number(r->current[1]);
        source.position.z=number(r->current[2]);
        record.emitter.source=&source;
        record.emitter.sourceByte=r->expected;
        record.header.unkE=100;
        D_800BE9A8=number(r->scale);
        func_150F1170(&record.header);
        check(record.header.unkE==((r->active&&r->identity==r->expected)?100:-1))
    """)
    harness = harness.replace('definition->rgba14[0]', 'definition->color14')
    harness = harness.replace('func_15130280(AttachedEffectDescriptor150F0BEC*definition,', 'func_15130280(void*ptr,')
    harness = harness.replace('s32 context){const Row*', 's32 context){AttachedEffectDescriptor150F0BEC*definition=ptr;const Row*')
    headers = """#include <ultra64.h>
#include "structs.h"
extern f32 D_800BE9A4;
void *func_15130280(void *, u8, void *, s32, u8, s32);
f32 func_150ADA68(void);
s32 func_150ADA20(void);
void *memcpy(void *, const void *, u32);
"""
    record = """
typedef struct {
    struct260 header;
    u8 reserved[4];
    EffectPositionPayload emitter;
} RandomParticleRecord1199D0;
static struct {
    u32 active;
    u8 pad04[16];
    EffectRayVector position;
    u8 pad20[27];
    u8 id;
} source;
f32 D_800BE9A8;
"""
    def declaration(name):
        end = '} ' + name + ';'
        start = source.rindex('typedef struct {', 0, source.index(end))
        return source[start:source.index(end)+len(end)] + '\n'
    point = ''.join(declaration(n) for n in ('EffectRayVector', 'EffectPositionPayload', 'AttachedEffectDescriptor150F0BEC'))
    start = source.rindex('typedef struct {', 0, source.index('} TrailExtra150F1170;'))
    body = source[start:source.index('void func_150F15F8(')]
    src, exe = path/'emitter.c', path/'emitter'
    src.write_text(headers+point+'\n'+body+record+'\n#include "native-vectors.h"\n'+harness+native.START)
    cmd = native.native_command(opt)+['-fstrict-aliasing','-mstackrealign','-mincoming-stack-boundary=2',str(src),'-o',str(exe)]
    q = subprocess.run(cmd, cwd=root, capture_output=True, text=True)
    assert q.returncode == 0, q.stderr[:1500]
    return subprocess.run([str(exe)], timeout=15).returncode


class SourceTrailTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = (C / 'conker.us.bin').read_bytes()
        cls.words = list(struct.unpack_from('>290I', cls.rom, 0x11E620))

    def test_linked(self):
        elf = (C / 'build/conker.us.elf').read_bytes()

        def linked(addr, size):
            start = elf_slot_offset(elf, addr, size)
            return elf[start:start+size]

        symbols = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
        self.assertEqual(symbols[NAME], g.ENTRY)
        self.assertEqual(linked(g.ENTRY, 1160), self.rom[0x11E620:0x11EAA8])
        self.assertEqual(linked(0x800A1878, 32), struct.pack('>8I', *g.LITERALS))
        self.assertEqual(linked(0x150F10D4, 156), self.rom[0x11E584:0x11E620])
        self.assertEqual(linked(0x8008A4E8+76*4, 4), struct.pack('>I', g.ENTRY))
        self.assertEqual(linked(0x15149264, 180), self.rom[0x176714:0x1767C8])
        data, refs = payload(C / 'build' / (SOURCE + '.o'), NAME)
        self.assertEqual(len(refs), 36)
        self.assertEqual(bound_blob(data, refs, symbols), self.words)
        with (C / 'retail_word_patches.us.csv').open() as ledger:
            guards = [r for r in csv.DictReader(ledger) if r['function'] == NAME]
        self.assertEqual([int(r['offset'], 0)//4 for r in guards],
                         [35, 89, *range(145, 156), 218, 219, 268])
        inserted = [(int(r['offset'], 0)//4, r['insert_after']) for r in guards if r['insert_after']]
        self.assertEqual(inserted, [(154, '0x00000000'), (155, '0x00000000')])
        for row in guards:
            self.assertEqual(row['expected_relocations'], '-')
            self.assertEqual(row['replacement_relocations'], '-')
            self.assertEqual(row['omit'], 'false')

    def test_paths(self):
        visited = set()
        for case in g.cases():
            visited.update(g.check(self.words, case).visits)
        missing = [i for i, w in enumerate(self.words) if g.ENTRY+4*i not in visited]
        self.assertEqual(missing, [37, 177, 186, 229, 238])
        self.assertEqual(self.words[37], self.words[34])
        self.assertEqual([self.words[i] for i in missing[1:]], [0x0007000D] * 4)

    def test_native(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            self.assertEqual(vectors(path), 257)
            for opt in ('-O0', '-O2', '-O3'):
                self.assertEqual(execute((C/SOURCE).read_text(), path, opt), 0, opt)
