"""Exercise the type 91 emitter against its linked slot and a native SDK32 build."""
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
from tools.tests import game_type91_particles as g
from tools.tests.game_randomized_map_particle_emitter_150ec6b0_native import (
    EXTRA, FIELDS, hash_output, values,
)

ROOT = Path(__file__).resolve().parents[2]
C = ROOT / 'conker'
SOURCE = 'src/game/generated_209B50.c'
NAME = 'func_151DC97C'


def vectors(destination):
    rows=[];steps=[]
    for c in [c for c in g.cases()if c.fcsr==0 and c.phase==0]:
        memory=g.fixture(c);final,calls,observations,fcsr=g.reference(memory,c);start=len(steps)
        for (target,args),obs in zip(calls,observations):
            args=list(args)+[0]*(6-len(args))
            if target==g.FACTORY:args[0]=1
            if target==g.COPY:args[1]=1
            record=obs[2];before=[int.from_bytes(bytes(record[i:i+4]),'big')for i in(40,44,48,52)]+[record[12],record[1],obs[3]]
            data=values(obs[0],FIELDS)if target==g.FACTORY else [0]*len(FIELDS)
            extra=values(obs[1],EXTRA)if target==g.COPY else [0]*7
            steps.append((target,args,before,data,extra))
        rows.append((c,start,len(calls),g.read(final,g.RECORD+52),hash_output(final)))
    arr=lambda a:'{'+','.join('0x%Xu'%g.u32(x)for x in a)+'}'
    text=f'typedef struct{{u32 target,args[6],before[7],data[{len(FIELDS)}],extra[7];}}Step;\n'
    text+='typedef struct{u32 accumulator,timestep,floats[5],floatCount,integers[11],integerCount,mask,mode,priority,context,flag,start,count,finalAccumulator,outputHash;}Row;\n'
    text+='static const Step steps[]={'+','.join('{'+f'0x{t:X}u,'+','.join(map(arr,(a,b,d,e)))+'}'for t,a,b,d,e in steps)+'};\n'
    text+='static const Row rows[]={'+','.join('{'+','.join((f'0x{c.accumulator:X}u',f'0x{c.timestep:X}u',arr(list(c.float_draws)+[0]*(5-len(c.float_draws))),str(len(c.float_draws)),arr(list(c.integer_draws)+[0]*(11-len(c.integer_draws))),str(len(c.integer_draws)),str(c.allocation_mask),str(c.mode),str(c.priority),str(c.context),str(c.flag),str(start),str(count),f'0x{final:X}u',f'0x{h:X}u'))+'}'for c,start,count,final,h in rows)+'};\n'
    text+='static const u32 fields[][2]={'+','.join('{%d,%d}'%v for v in FIELDS)+'};\n'
    text+='static const u32 extraFields[][2]={'+','.join('{%d,%d}'%v for v in EXTRA)+'};\n'
    (destination/'native-vectors.h').write_text(text);return len(rows)

def execute(source, path, opt, root=ROOT):
    # Reuse the map particle checks for the same 112-byte descriptor and 16-byte extension.
    harness = native.HARNESS.replace('sizeof(RandomParticleRecord1199D0)==56',
                                     'sizeof(RandomParticleRecord1199D0)==60')
    harness = harness.replace('RandomParticleDefinition1199D0', 'PointParticle209B50')
    harness = harness.replace('RandomParticleExtra1199D0', 'PointParticleExtra209B50')
    harness = harness.replace('u32 func_150ADA20', 's32 func_150ADA20')
    harness = harness.replace('func_150EC6B0(&record.header)', 'record.emitter.flag=r->flag;func_151DC97C(&record.header)')
    harness = harness.replace('definition->rgba14', 'definition->primary')
    harness = harness.replace('func_15130280(PointParticle209B50*definition,', 'func_15130280(void*ptr,')
    harness = harness.replace('s32 context){const Row*', 's32 context){PointParticle209B50*definition=ptr;const Row*')
    headers = """#include <ultra64.h>
#include "structs.h"
f32 func_150ADA68(void);
s32 func_150ADA20(void);
void *memcpy(void *, const void *, u32);
"""
    record = """
typedef struct {
    struct260 header;
    u8 reserved[4];
    Type91PointPayload emitter;
} RandomParticleRecord1199D0;
PointPalette209B50 D_800AB500 = {{{239,224,205},{158,156,160},{158,156,160}}};
PointPalette209B50 D_800AB50C = {{{48,48,48},{154,105,210},{213,131,145}}};
"""
    start = source.rindex('typedef struct {', 0, source.index('} Type91PointPayload;'))
    point = source[start:source.index('} Type91PointPayload;')+len('} Type91PointPayload;')]
    body = source[source.rindex('typedef struct {', 0, source.index('} PointParticle209B50;')):]
    src, exe = path/'emitter.c', path/'emitter'
    src.write_text(headers+point+'\n'+body+record+'\n#include "native-vectors.h"\n'+harness+native.START)
    cmd = native.native_command(opt)+['-fstrict-aliasing','-mstackrealign','-mincoming-stack-boundary=2',str(src),'-o',str(exe)]
    q = subprocess.run(cmd, cwd=root, capture_output=True, text=True)
    assert q.returncode == 0, q.stderr[:1500]
    return subprocess.run([str(exe)], timeout=15).returncode


class PointParticleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = (C / 'conker.us.bin').read_bytes()
        cls.words = list(struct.unpack_from('>280I', cls.rom, 0x209E2C))

    def test_linked(self):
        elf = (C / 'build/conker.us.elf').read_bytes()

        def linked(addr, size):
            start = elf_slot_offset(elf, addr, size)
            return elf[start:start+size]

        symbols = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
        self.assertEqual(symbols[NAME], g.ENTRY)
        self.assertEqual(linked(g.ENTRY, 1124), self.rom[0x209E2C:0x20A290])
        self.assertEqual(linked(0x800AB528, 28), struct.pack('>7I', *g.LITERALS))
        for i, colors in enumerate(g.PALETTES):
            self.assertEqual(linked(0x800AB500+12*i, 9), colors)
        self.assertEqual(linked(0x8008A4E8+91*4, 4), struct.pack('>I', g.ENTRY))
        self.assertEqual(linked(0x15149264, 180), self.rom[0x176714:0x1767C8])
        data, refs = payload(C / 'build' / (SOURCE + '.o'), NAME)
        self.assertEqual(len(refs), 34)
        self.assertEqual(bound_blob(data, refs, symbols), self.words)
        with (C / 'retail_word_patches.us.csv').open() as ledger:
            guards = [r for r in csv.DictReader(ledger) if r['function'] == NAME]
        self.assertEqual(len(guards), 30)
        for row in guards:
            self.assertEqual(row['expected_relocations'], row['replacement_relocations'])
            self.assertFalse(row['insert_after'])
            self.assertEqual(row['omit'], 'false')
            before, after = int(row['expected'], 0), int(row['replacement'], 0)
            # Only integer register fields may change. MFHI has its destination at bit 11.
            mask = 31 << 11 if before >> 26 == 0 and before & 63 == 16 else 31 << 21 | 31 << 16
            self.assertEqual((before ^ after) & ~mask, 0)

    def test_paths(self):
        visited = set()
        for case in g.cases():
            visited.update(g.check(self.words, case).visits)
        missing = [w for i, w in enumerate(self.words) if g.ENTRY+4*i not in visited]
        self.assertEqual(missing, [0x0007000D] * 4)

    def test_native(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            self.assertEqual(vectors(path), 253)
            for opt in ('-O0', '-O2', '-O3'):
                self.assertEqual(execute((C/SOURCE).read_text(), path, opt), 0, opt)
