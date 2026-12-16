"""Compare the expiration preset and conditional payload copy with US code."""
import re
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.test_game_channel_dispatch import array
from tools.tests.test_game_image_grid import GridGuest
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_random_curve_record import START

ROOT = Path(__file__).resolve().parents[2]
C = ROOT/'conker'
ENTRY, CREATE, COPY = 0x1519C9C4, 0x151994B8, 0x10022EC0
ACTOR, OBJECT, HANDLE, DATA = 0x201000, 0x202000, 0x203000, 0x204000
POOL, END = 0x800A8AFC, 0x800A8B74
IDS = (0, 1, 63, 127, 128, 199, 254, 255)


class ExpirationGuest(GridGuest):
    def simulate(self, code, pool, uid, priority, context, success):
        self.memory.update(enumerate(pool, POOL))
        self.put(OBJECT+0x28, ACTOR, 4)
        self.put(OBJECT+12, priority, 1)
        self.put(OBJECT+1, context, 1)
        self.put(ACTOR+0x3B, uid, 1)
        self.r[4] = OBJECT
        self.writes.clear()
        sp = self.STACK-328
        start = sp+40
        pc = 0
        while pc < len(code):
            w = code[pc]
            if w >> 26 == 3:
                dest = 0x10000000 | (w & 0x3FFFFFF)*4
                self.r[31] = ENTRY+pc*4+8
                self.execute(code[pc+1])
                assert self.r[29] == sp and self.get(self.STACK, 4) == OBJECT
                if not self.events:
                    assert dest == CREATE and self.r[4:8] == [8, start, priority, context]
                    fields = sorted((a-start, n, self.get(a, n)) for a, n in self.writes
                                    if start <= a < start+284)
                    assert len(fields) == len(set(x for x, _, _ in fields)) == 89
                    self.memory.update(enumerate(DATA.to_bytes(4, 'big'), HANDLE+0x98))
                    result = HANDLE if success else 0
                else:
                    assert dest == COPY and success
                    assert self.r[4:7] == [DATA+0x158, OBJECT+0x30, 8]
                    result = DATA+0x158
                self.events.append(dest)
                for i in (*range(1, 16), 24, 25):
                    self.r[i] = 0xBAAD0000+i
                self.r[2] = result
                pc += 2
            elif w >> 26 == 4:
                taken = self.r[w >> 21 & 31] == self.r[w >> 16 & 31]
                self.execute(code[pc+1])
                pc += 1+(w & 65535) if taken else 2
            elif w == 0x03E00008:
                assert pc+2 == len(code)
                self.execute(code[pc+1])
                break
            else:
                self.execute(w)
                pc += 1
        else:
            raise AssertionError('missing return')
        assert self.events == ([CREATE, COPY] if success else [CREATE])
        assert all((a, n) in ((sp+20, 4), (self.STACK, 4)) or start <= a <= start+284-n
                   for a, n in self.writes)
        assert self.r[16:24]+self.r[28:] == self.before[16:24]+self.before[28:]
        assert self.f[20:] == self.saved
        return fields


class ExpiringEffectTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.elf = (C/'build/conker.us.elf').read_bytes()
        cls.rom = (C/'conker.us.bin').read_bytes()
        pos = elf_slot_offset(cls.elf, POOL, END-POOL)
        cls.pool = cls.elf[pos:pos+END-POOL]
        source = (C/'src/game/generated_1C2C60.c').read_text()
        cls.types = source[source.index('typedef struct { f32 axis[3]; } EffectPoint15196438;'):
                           source.index('extern EffectPreset15196438')]
        start = source.rindex('typedef struct {', 0, source.index('} EffectHeader151994B8;'))
        cls.types += source[start:source.index('extern void (*D_8008F8A4')]
        cls.fragment = source[source.index('extern f32 D_800A8B04'):source.index('void func_1519CD64(')]
        cls.code = list(struct.unpack_from('>232I', cls.rom, 0x1C9E74))

    def test_linked(self):
        syms = {n: r[1] for _, n, r, _ in symbol_rows(self.elf) if n}
        self.assertEqual(syms['D_8008A4C0'], 0x8008A4C0)
        self.assertEqual(syms['func_1519C9C4'], ENTRY)
        base = 0x22EF9C+POOL-0x8008A4DC
        self.assertEqual(self.pool, self.rom[base:base+END-POOL])
        pos = elf_slot_offset(self.elf, 0x8008A4DC, 4)
        self.assertEqual(struct.unpack_from('>I', self.elf, pos)[0], ENTRY)
        self.assertEqual(struct.unpack_from('>I', self.rom, 0x22EF9C)[0], ENTRY)
        raw, refs = payload(C/'build/src/game/generated_1C2C60.c.o', 'func_1519C9C4')
        self.assertEqual(len(refs), 62)
        self.assertEqual(bound_blob(raw, refs, syms), self.code)
        for entry, count in ((ENTRY, 232), (0x15149264, 45), (CREATE, 223), (COPY, 11)):
            pos = elf_slot_offset(self.elf, entry, count*4)
            off = entry-0x15000000+0x2D4B0 if entry != COPY else COPY-0x10000000
            self.assertEqual(self.elf[pos:pos+4*count], self.rom[off:off+4*count])

    def test_native(self):
        rows = []
        for uid in IDS:
            for success in (0, 1):
                priority, context = 255-uid, uid ^ 0x81
                fields = ExpirationGuest([0., 0., 0.]).simulate(
                    self.code, self.pool, uid, priority, context, success)
                values = {k: v for k, _, v in fields}
                self.assertEqual([values[k] for k in (0, 4, 8, 9, 84)], [15, ACTOR, uid, 9, 15])
                rows.append((priority, context, uid, success, fields))
        constants = []
        for symbol in sorted(set(re.findall(r'\bD_800A8B[0-9A-F]{2}\b', self.fragment))):
            addr = int(symbol[2:], 16)
            value = struct.unpack_from('>f', self.pool, addr-POOL)[0]
            constants.append('f32 %s = %sf;' % (symbol, value.hex()))
        source = '#include <ultra64.h>\n#include "structs.h"\n#include <string.h>\n'+self.types
        source += 'u8 *func_151994B8(s32, EffectInput151994B8 *, u8, s32);\n'
        source += self.fragment+'\n'+'\n'.join(constants)+"""
static const struct Fixture {
    u32 priority, context, id, success, fields[89][3];
} fixtures[] = """+array(rows)+""";
static const struct Fixture *row;
static struct127 actor;
static int calls, copies, failed;
static u8 object[64] __attribute__((aligned(8)));
static u8 handle[160] __attribute__((aligned(8)));
static u8 payload[0x164];
u8 *func_151994B8(s32 extra, EffectInput151994B8 *data, u8 priority, s32 context) {
    const u8 *bytes=(const u8 *)data;
    if (++calls!=1 || extra!=8 || priority!=row->priority || (u32)context!=row->context ||
        data->header.owner!=&actor) failed=1;
    for(int j=0;j<89;j++) {
        const u32 *field=row->fields[j];
        u32 value=0;
        if(field[0]==4) continue;
        for(u32 k=0;k<field[1];k++) value|=(u32)bytes[field[0]+k]<<(8*k);
        if(value!=field[2]) failed=2;
    }
    for(int i=0;i<8;i++) object[0x30+i]=row->id+i+1;
    *(u8 **)(handle+0x98)=payload;
    return row->success?handle:NULL;
}
void *memcpy(void *out, const void *in, size_t size) {
    if (++copies!=1 || !row->success || calls!=1 || out!=payload+0x158 ||
        in!=object+0x30 || size!=8) { failed=3; return out; }
    for(int i=0;i<8;i++) ((u8 *)out)[i]=((const u8 *)in)[i];
    return out;
}
static int run(void) {
    if(sizeof(EffectInput151994B8)!=284) return 1;
    for(row=fixtures;row<fixtures+sizeof(fixtures)/sizeof(*fixtures);row++) {
        calls=copies=failed=0;
        actor.unique_id=row->id;
        *(struct127 **)(object+0x28)=&actor;
        object[1]=row->context;
        object[12]=row->priority;
        for(int i=0;i<(int)sizeof(payload);i++) payload[i]=0xAD;
        func_1519C9C4((struct260 *)object);
        if(calls!=1 || failed || (u32)copies!=row->success || actor.unique_id!=row->id) return 2;
        for(int i=0;i<(int)sizeof(payload);i++) {
            u8 expected=row->success && i>=0x158 && i<0x160 ? row->id+i-0x158+1 : 0xAD;
            if(payload[i]!=expected) return 3;
        }
    }
    return 0;
}
"""
        with tempfile.TemporaryDirectory() as temp:
            src, exe = Path(temp)/'presets.c', Path(temp)/'presets'
            src.write_text(source+START)
            proc = subprocess.run([*native_command('-O2'), '-mstackrealign',
                                   '-Wno-error=unused-variable', str(src), '-o', str(exe)],
                                  cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, proc.stderr[:1400])
            self.assertEqual(subprocess.run([str(exe)], timeout=5).returncode, 0,
                             'native expiration fixture failed')
