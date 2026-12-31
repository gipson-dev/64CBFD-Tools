"""Check shared texture and palette updates across all 25 regular actor slots."""
import csv
import hashlib
from pathlib import Path
import shlex
import struct
import subprocess
import tempfile
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob

def schedule(raw):
    words = struct.unpack('>554I', raw)
    order = list(range(554))
    order[23:26] = [24, 25, 23]
    # The model load and the constant rate copy are independent. Keep
    # the copy store in the branch delay slot on either outcome.
    order[236:241] = [238, 236, 240, 239, 237]
    order[482], order[484] = 484, 482
    assert sorted(order) == list(range(554))
    out = []
    for i, j in enumerate(order):
        w = words[j]
        if i == 224:
            w ^= (((w >> 21) ^ (w >> 16)) & 31) * 0x210000
        out.append(w)
    return struct.pack('>554I', *out), order


FN = 'func_15061B4C'
ENTRY, END, SP = 0x15061B4C, 0x151FFFF0, 0x180000
ACTORS, FX, STRIDE = 0xCC2D0, 0xCC298, 0x32C
IDS = [19, 35, 36, 44, 58, 63, 75, 69, 91, 84, 138, 66, 123, 146, 67, 0]
HELPERS = [0x100226F0, 0x15062D10, 0x15062E24, 0x150ADA20, 0x150489B0,
           0x1501B660, 0x15062FC0, 0x150F1CB0]


def cases():
    import random
    rand = random.Random(ENTRY)
    for case in range(256):
        row = [case % 5 + 1, 48 if case & 1 else 5, (case >> 1) & 1,
               case % 7, case % 3, case % 5 - 2, [0, 20, 41][case % 3], -1,
               255, 128, 65, case, case % 6, [0, 20, 21, 234, 235, 255][case % 6],
               case * 101]
        for slot in range(26):
            actor = IDS[(case + slot) % 16] if case < 128 else rand.choice(IDS)
            if slot == 25:
                actor = 67  # sentinel immediately outside the scan
            row.extend([actor, int(slot == 25 or rand.randrange(8) != 0),
                        int(slot == 25 or rand.randrange(8) != 0), rand.randrange(2),
                        rand.randrange(2), rand.choice([0, 1, 2, 20]), rand.choice([12, 13, 21]),
                        rand.randrange(6), *rand.choices([0, 1, 2, 10, 17], k=2)])
        yield row


def replay(code, rom):
    from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE
    from unicorn import mips_const as r
    cpu = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
    cpu.mem_map(0, 0x200000)
    cpu.mem_map(0x15000000, 0x200000)
    cpu.mem_map(0x10022000, 4096)
    cpu.mem_write(ENTRY, code)
    cpu.mem_write(0x860F0, rom[0x22ABB0:0x22ABB4])
    for addr, length in [(0x9942C, 12), (0x99690, 4)]:
        pos = 0x2275E0 + addr - 0x82B20
        cpu.mem_write(addr, rom[pos:pos+length])

    def put(addr, val, fmt='I'):
        cpu.mem_write(addr, struct.pack('>'+fmt, val))

    def get(addr):
        return int.from_bytes(cpu.mem_read(addr, 4), 'big')

    def hook(u, pc, size, index):
        nonlocal rng
        a, b, c, e = (u.reg_read(r.UC_MIPS_REG_A0+j) for j in range(4))
        sp = u.reg_read(r.UC_MIPS_REG_SP)
        trace.append(index)
        if index == 0:
            assert b == 10
            u.mem_write(a, bytes(b))
        elif index in (1, 2, 6):
            if index == 6:
                a = (a - 0x80000000 - ACTORS) // STRIDE
            trace.extend((a, b, c, e))
            trace.extend(get(sp+16+j*4) for j in range({1: 2, 2: 3, 6: 4}[index]))
        elif index == 3:
            trace.append(rng)
            u.reg_write(r.UC_MIPS_REG_V0, rng)
            rng = (rng*1664525+1013904223) & 0xFFFFFFFF
        elif index == 4:
            trace.append(a)
            put(0x110000, (a-128)/128, 'f')
        elif index == 5:
            trace.extend(((a - 0x80000000 - ACTORS)//STRIDE, c))
            trace.extend(get(b+4*j) for j in range(4 if c else 1))
        else:
            trace.append((a - 0x80000000 - ACTORS)//STRIDE)

    for j, pc in enumerate(HELPERS):
        put(pc, 0x03E00008)
        if j == 4:
            put(pc, 0x3C020011)
            put(pc+4, 0x03E00008)
            put(pc+8, 0xC4400000)
        cpu.hook_add(UC_HOOK_CODE, hook, begin=pc, end=pc, user_data=j)
    for v in cases():
        trace = []
        rng = v[14]
        put(0xBE9E4, v[0])
        put(0xBE9F0, v[1])
        put(0xC4020+36*4, 0x100000 if v[2] else 0)
        put(0x100000, 57)
        put(0x100004, 69)
        put(FX, v[3]+0.5, 'f')
        put(FX+4, v[4]+0.5, 'f')
        cpu.mem_write(FX+8, bytes(i & 255 for i in v[5:14]))
        for slot in range(26):
            p = ACTORS+STRIDE*slot
            j = 15+slot*10
            put(p, v[j+1])
            put(p+4, v[j], 'B')
            put(p+0x2FA, v[j+2], 'B')
            put(p+0x1D4, v[j+3])
            put(p+0x2EC, v[j+4])
            put(p+0x84, v[j+5], 'H')
            cpu.mem_write(p+104, bytes(v[j+6:j+8]))
            cpu.mem_write(p+108, bytes(v[j+8:j+10]))
        cpu.mem_write(SP-256, b'\xAA'*256)
        cpu.reg_write(r.UC_MIPS_REG_RA, END)
        cpu.reg_write(r.UC_MIPS_REG_SP, SP)
        cpu.emu_start(ENTRY, END, count=12000)
        assert cpu.reg_read(r.UC_MIPS_REG_PC) == END and cpu.reg_read(r.UC_MIPS_REG_SP) == SP
        trace.extend([get(FX), get(FX+4), *cpu.mem_read(FX+8, 9)])
        for slot in range(26):
            trace.extend(cpu.mem_read(ACTORS+slot*STRIDE+104, 2))
        yield struct.pack('<%dI' % len(trace), *trace)


PRELUDE = r"""
#include <ultra64.h>
#include "structs.h"
static u32 trace[256*1024], n, rng;
static void put(u32 v) { trace[n++]=v; }
static void putf(float f) { union {float f;u32 u;} v={f}; put(v.u); }
struct127 D_800CC2D0[26];
s16 D_800CC298[12] __attribute__((aligned(4)));
s32 D_800BE9E4, D_800BE9F0;
s32 D_8009942C[]={18,11,19};
f32 D_80099690=1.0f/255.0f;
u32 D_800C4020[256], parts[]={57,69};
s32 func_150ADA20(void) {
    u32 old=rng;
    put(3); put(old); rng=old*1664525U+1013904223U;
    return old;
}
void bzero(void *p, int length) {
    put(0);
    for(int j=0;j<length;j++) ((u8 *)p)[j]=0;
}
void func_15062D10(s32 a,s32 b,s32 c,s32 d,s32 e,s32 f) {
    put(1); put(a); put(b); put(c); put(d); put(e); put(f);
}
void func_15062E24(s32 a,s32 b,s32 c,s32 d,s32 e,s32 f,s32 g) {
    put(2); put(a); put(b); put(c); put(d); put(e); put(f); put(g);
}
void func_15062FC0(struct127 *a,s32 b,s32 c,s32 d,s32 e,s32 f,u32 g,u32 h) {
    put(6); put(a-D_800CC2D0); put(b); put(c); put(d); put(e); put(f); put(g); put(h);
}
f32 func_150489B0(u8 phase) { put(4); put(phase); return (phase-128)/128.f; }
void func_1501B660(struct127 *a,f32 *weights,s32 perGroup) {
    put(5); put(a-D_800CC2D0); put(perGroup);
    for(int j=0;j<(perGroup?4:1);j++) putf(weights[j]);
}
void func_150F1CB0(u8 *p) { put(7); put((struct127 *)p-D_800CC2D0); }
"""

HARNESS = r"""
PaletteRates D_800860F0={{4,6,4,5}};
void _start(void) {
    ActorVisualState *state=(ActorVisualState *)D_800CC298;
    for(unsigned i=0;i<sizeof(rows)/sizeof(rows[0]);i++) {
        const int *v=rows[i];
        D_800BE9E4=v[0]; D_800BE9F0=v[1]; D_800C4020[36]=v[2]?(u32)parts:0;
        state->fastAngle=v[3]+.5f; state->slowAngle=v[4]+.5f;
        for(int j=0;j<9;j++) ((u8 *)state)[8+j]=v[5+j];
        rng=v[14];
        for(int slot=0;slot<26;slot++) {
            struct127 *a=D_800CC2D0+slot;
            const int *r=v+15+slot*10;
            a->id=r[0]; a->interaction_state=r[1]; a->unk2FA=r[2];
            a->unk1D4=(struct255 *)r[3]; a->unk2EC=r[4]; a->unk84.uh=r[5];
            for(int j=0;j<2;j++) {
                ((u8 *)a)[104+j]=r[6+j];
                ((u8 *)a)[108+j]=r[8+j];
            }
        }
        func_15061B4C();
        putf(state->fastAngle); putf(state->slowAngle);
        for(int j=0;j<9;j++) put(((u8 *)state)[8+j]);
        for(int slot=0;slot<26;slot++) {
            u8 *p=(u8 *)(D_800CC2D0+slot);
            put(p[104]); put(p[105]);
        }
    }
    int written;
    asm volatile("int $0x80":"=a"(written):"a"(4),"b"(1),"c"(trace),"d"(4*n):"memory");
    asm volatile("int $0x80"::"a"(1),"b"((u32)written!=4*n));
    __builtin_unreachable();
}
"""


def native(source, opt):
    from tools.tests.test_game_projected_packet_draw import native_command
    data = ',\n'.join('{' + ','.join(map(str, v)) + '}' for v in cases())
    with tempfile.TemporaryDirectory() as tmp:
        c = Path(tmp) / 'visual.c'
        body = source[source.index('/* The shared 24-byte block'):source.index('#undef FX')+9]
        c.write_text('static const int rows[][275]={' + data + '};\n' + PRELUDE + body + '\n' + HARNESS)
        exe = c.with_suffix('')
        subprocess.run([*native_command(opt), c, '-o', exe], cwd=ROOT, check=True)
        return subprocess.check_output([exe])


ROOT = Path(__file__).resolve().parents[2]

C = ROOT / 'conker'


class ActorVisualTest(unittest.TestCase):
    project = C
    image = C / 'build/conker.us.elf'

    @classmethod
    def setUpClass(cls):
        cls.source = (cls.project / 'src/game_83300.c').read_text()
        cls.rom = (C / 'conker.us.bin').read_bytes()
        cls.gold = cls.rom[0x8EFFC:0x8F8A4]
        cls.elf = cls.image.read_bytes()
        recipe = subprocess.check_output(
            ['make', '--no-print-directory', '-Bn', 'build/src/game_83300.c.o'],
            cwd=C, text=True)
        cmd, = [shlex.split(row) for row in recipe.replace('\\\n', ' ').splitlines()
                if row.startswith('../ido/') and row.endswith('src/game_83300.c')
                and 'game_83300.c.o.compact ' in row]
        with tempfile.TemporaryDirectory(dir=C / 'build') as tmp:
            src = Path(tmp) / 'visual.c'
            preprocess = next(row for row in recipe.splitlines() if row.endswith(' > ' + cmd[-1]))
            with src.open('wb') as output:
                subprocess.run(shlex.split(preprocess.split(' > ')[0]), cwd=C, stdout=output, check=True)
            obj = src.with_suffix('.o')
            subprocess.run([*cmd[:-2], obj.relative_to(C), src.relative_to(C)],
                           cwd=C, check=True, capture_output=True)
            raw, refs = payload(obj, FN)
        symbols = {n: r[1] for _, n, r, _ in symbol_rows(cls.elf) if n}
        cls.raw = struct.pack('>554I', *bound_blob(raw, refs, symbols))

    def test_schedule_and_callers(self):
        self.assertEqual(hashlib.sha256(self.raw).hexdigest(),
                         '236957bcba0e9b9db82ea5bb344d050263e709c1d012e73ceb592dea590c20b9')
        self.assertEqual(self.raw[241*4:265*4], self.gold[241*4:265*4])
        adjusted, order = schedule(self.raw)
        self.assertEqual(adjusted, self.gold)
        self.assertEqual(self.raw[:4], bytes.fromhex('27bdff48'))  # 184-byte frame
        expected = {i for i, j in enumerate(order) if i != j} | {224}
        with (C / 'retail_word_patches.us.csv').open() as stream:
            rows = [row for row in csv.DictReader(stream) if row['function'] == FN]
        self.assertEqual(len(rows), 10)
        self.assertEqual([int(row['offset'], 0) for row in rows], sorted(4*i for i in expected))
        start = elf_slot_offset(self.elf, ENTRY, 2216)
        self.assertEqual(self.elf[start:start+2216], self.gold)
        jal = struct.pack('>I', 0x0C000000 | ((ENTRY >> 2) & 0x3ffffff))
        self.assertEqual(self.rom.count(jal), 2)
        for pc in (0x50CEC, 0x78224):
            self.assertEqual(self.rom[pc:pc+4], jal)
            off = elf_slot_offset(self.elf, pc+0x14FD2B50, 4)
            self.assertEqual(self.elf[off:off+4], jal)

    def test_traces(self):
        gold = b''.join(replay(self.gold, self.rom))
        self.assertEqual(b''.join(replay(self.raw, self.rom)), gold)
        for opt in ('-O0', '-O2', '-O3'):
            result = native(self.source, opt)
            self.assertEqual(hashlib.sha256(result).digest(), hashlib.sha256(gold).digest())
        for old, new in [('updated[6] = 1;', 'updated[6] = 0;'), ('FX.fade + 20', 'FX.fade + 19'),
                         ('D_800CC2D0 + 25', 'D_800CC2D0 + 26')]:
            self.assertNotEqual(native(self.source.replace(old, new), '-O2'), gold)
