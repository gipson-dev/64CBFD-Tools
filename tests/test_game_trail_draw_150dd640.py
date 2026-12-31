"""Compare trail vertices and commands with US MIPS and native graphics commands."""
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

FN = "func_150DD640"


def schedule(raw):
    """Rotate t5..t9 after material setup and restore the saved point slot."""
    words = struct.unpack('>548I', raw)
    order = list(range(548))
    order[321], order[322] = 322, 321
    setup = {13: 24, 14: 25, 15: 13, 24: 14, 25: 15}
    # After the ring wrap comparison, t5 and t7 already match retail.
    strip = {14: 24, 24: 25, 25: 14}
    # IDO writes red before the transverse texture coordinate. Retail
    # computes the halfword address first and reuses its cursor for red.
    # The other cursor reload then supplies the green store at word 364.
    order[357:364] = [359, 360, 361, 362, 363, 358, 357]
    texture = {15: 24, 14: 25, 13: 15, 25: 13}
    out = []
    for i, j in enumerate(order):
        w = words[j]
        op = w >> 26
        if 96 <= i < 364:
            mapping = setup if i < 162 else strip
            if 357 <= i <= 361:
                mapping = texture
            elif i in (362, 363):
                mapping = {24: 25 if i == 362 else 14}
            fields = (21, 16, 11) if op == 0 else (21, 16)
            if op in (2, 3):
                fields = ()
            if op == 17:
                fields = (16,) if (w >> 21) & 31 == 0 else ()
            if op in (49, 57, 53, 61):
                fields = (21,)
            for shift in fields:
                r = (w >> shift) & 31
                w ^= (mapping.get(r, r) ^ r) << shift
        if i in (476, 483):
            assert w & 0xffff == 108
            w += 4
        out.append(w)
    return struct.pack('>548I', *out), order


ENTRY = 0x150DD640
HELPERS = [0x151D5D60, 0x15142E24, 0x15142C10, 0x1513F4E4, 0x15142B7C, 0x15142FBC, 0x10022EC0]
ACT, POINTS, PARAM, VERT, DL, STACK = range(0x10000, 0x70000, 0x10000)


def replay(code, alternate=False):
    from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE
    from unicorn import mips_const as r
    cpu = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
    cpu.mem_map(0, 0x200000)
    cpu.mem_map(0x15000000, 0x200000)
    cpu.mem_map(0x10022000, 0x1000)
    cpu.mem_write(ENTRY, code)

    def put(addr, value, fmt='I'):
        cpu.mem_write(addr, struct.pack('>' + fmt, value))

    def get(addr):
        return int.from_bytes(cpu.mem_read(addr, 4), 'big')

    def hook(u, pc, size, index):
        a, b, c, e = [u.reg_read(r.UC_MIPS_REG_A0 + j) for j in range(4)]
        sp = u.reg_read(r.UC_MIPS_REG_SP)
        args = [a, b, c, e] + [get(sp + 16 + j * 4) for j in range(7)]
        calls.append(index)
        if index == 0:
            assert (a, b, c, args[4]) == (ACT + 132, view, capacity * 32 + 160, 0)
            put(e, 0 if fail else VERT)
        elif index == 6:
            assert c == 32 and b == a - 32 and VERT <= b < VERT + capacity * 32 + 160
            u.mem_write(a, bytes(u.mem_read(b, c)))
            u.reg_write(r.UC_MIPS_REG_V0, a)
        else:
            assert a == DL + (index - 1) * 8
            if index == 1:
                assert args[1:9] == [0x80090B60 + texture * 12, 0, 0, 0, 0, texture, 0, 0]
                assert args[10] == 3
            elif index == 2:
                assert args[1:5] == [i & 255] * 3 + [255]
            elif index == 3:
                assert b == (i & 255) >> 4
            elif index == 4:
                assert (b, c) == (1, 0x160600)
            else:
                assert (b, c) == (0x482CA0, 0x8000 | (i & 15))
            if index != 4:
                sync = args[{1: 9, 2: 5, 3: 2, 5: 3}[index]]
                assert u.mem_read(sync, 1)[0] == (1 if index == 1 else 0)
                put(sync, 0, 'B')
            u.reg_write(r.UC_MIPS_REG_V0, a + 8)

    for j, addr in enumerate(HELPERS):
        put(addr, 0x03E00008)
        cpu.hook_add(UC_HOOK_CODE, hook, begin=addr, end=addr, user_data=j)
    put(0xD2C9C, 0x400000)
    for i in range(256):
        calls = []
        capacity = 5 + i % 9
        count = (i // 2) % capacity
        head = (i * 7) % capacity
        tail = (head - count) % capacity
        view, texture, active, fail = i % 4, i % 7, i % 2, i % 17 == 0
        cpu.mem_write(VERT, bytes(1024))
        cpu.mem_write(DL, bytes(512))
        cpu.mem_write(STACK - 256, bytes(256))
        put(STACK - 40, (head - 1 + int(alternate)) % capacity)
        put(ACT + 0x94, POINTS)
        put(ACT + 0x98, PARAM)
        put(ACT + 0x1e, 2 * active, 'H')
        put(ACT + 0x25, capacity, 'B')
        cpu.mem_write(ACT + 0x2c, bytes([count, tail, head]))
        cpu.mem_write(ACT + 16, struct.pack('>fff', 31.5, 7.5, -24.5))
        put(PARAM + 40, i, 'B')
        put(PARAM + 65, texture, 'B')
        put(PARAM + 66, i, 'B')
        put(PARAM + 96, 2 if i & 4 else 1, 'B')
        put(0xDD1D8 + view * 4, (view - 2) * .5, 'f')
        put(0xDD1E8 + view * 4, (view - 1) * .5, 'f')
        put(0x90B66 + texture * 12, texture + 9, 'H')
        put(0xA4AC8 + (i & 15) * 8, 0x8000)
        put(0xA4ACC + (i & 15) * 8, i & 15)
        for j in range(capacity):
            cpu.mem_write(POINTS + 24 * j, struct.pack('>fffffhBB', j * 5.5, -j, j - 8.5,
                                                       0, j + .5, 17 * j, (i + 11 * j) % 256, 0))
        for reg, value in [(r.UC_MIPS_REG_A0, ACT), (r.UC_MIPS_REG_A1, DL),
                           (r.UC_MIPS_REG_A2, view), (r.UC_MIPS_REG_SP, STACK),
                           (r.UC_MIPS_REG_RA, 0x15000000)]:
            cpu.reg_write(reg, value)
        cpu.emu_start(ENTRY, 0x15000000, count=20000)
        assert cpu.reg_read(r.UC_MIPS_REG_PC) == 0x15000000
        length = cpu.reg_read(r.UC_MIPS_REG_V0) - DL
        if count < 2 or fail:
            assert calls == ([] if count < 2 else [0]) and length == 0
            yield b''
            continue
        edges = count - 1 + active
        assert calls[:6] == list(range(6)) and length == 40 + 24 * edges
        n = 32 * (edges + 1 + calls.count(6))
        assert n <= capacity * 32 + 160
        assert not any(cpu.mem_read(VERT + n, 1024 - n))
        yield bytes(cpu.mem_read(VERT, n)) + bytes(cpu.mem_read(DL + 40, length - 40))


HARNESS = r"""
RibbonTexture D_80090B60[7];
u32 D_800A4AC8[16][2], D_800D2C9C = 0x400000;
f32 D_800DD1D8[4], D_800DD1E8[4];
static Vtx buffer[64];
static Gfx dl[64];
static TrailPoint samples[16];
static EffectActorDCEA0 actor;
static EffectPayloadDBD70 payload;
static int i, copies;
static u8 trace[131072];
static unsigned n;
void *memcpy(void *to,const void *from,u32 size) {
    if(size != 32) __builtin_trap();
    copies++;
    for(unsigned j=0;j<size;j++) ((u8 *)to)[j]=((const u8 *)from)[j];
    return to;
}
void func_151D5D60(void *a,s16 view,s32 size,Vtx **out,u8 *flag) {
    if(view!=i%4 || size!=actor.capacity*32+160 || flag || a!=(u8 *)&actor+132) __builtin_trap();
    *out=i%17 ? buffer : 0;
}
Gfx *func_15142E24(Gfx *d,RibbonTexture *t,s32 a,s32 b,s32 c,s32 e,s32 f,u8 g,u8 *h,u8 *sync,s32 m) {
    if(t!=D_80090B60+i%7 || a || b || c || e || f!=i%7 || g || h || *sync!=1 || m!=3) __builtin_trap();
    *sync=0;
    return d+1;
}
Gfx *func_15142C10(Gfx *d,s32 a,s32 b,s32 c,s32 e,u8 *s) {
    if(a!=i || b!=i || c!=i || e!=255 || *s) __builtin_trap();
    return d+1;
}
Gfx *func_1513F4E4(Gfx *d,u8 a,u8 *s) {
    if(a!=i/16 || *s) __builtin_trap();
    return d+1;
}
Gfx *func_15142B7C(Gfx *d,u32 a,u32 b) {
    if(a!=1 || b!=0x160600) __builtin_trap();
    return d+1;
}
Gfx *func_15142FBC(Gfx *d,u32 a,u32 b,u8 *s) {
    if(a!=0x482ca0 || b!=(0x8000u|(i&15)) || *s) __builtin_trap();
    return d+1;
}
static void emit16(u16 v) {trace[n++]=v>>8; trace[n++]=v;}
static void emit32(u32 v) {emit16(v>>16); emit16(v);}
void _start(void) {
    actor.points=(EffectPointDCEA0 *)samples;
    actor.payload=&payload;
    actor.x=31.5f;actor.y=7.5f;actor.z=-24.5f;
    for(i=0;i<256;i++) {
        int cap=5+i%9,view=i%4;
        actor.capacity=cap;
        actor.count=(i/2)%cap;
        actor.head=i*7%cap;
        actor.tail=(actor.head+cap-actor.count)%cap;
        actor.flags=2*(i%2);
        payload.intensity=payload.renderModes=i;
        payload.textureIndex=i%7;
        payload.variant=(i&4)?2:1;
        D_800DD1D8[view]=(view-2)*.5f;
        D_800DD1E8[view]=(view-1)*.5f;
        D_80090B60[i%7].width=i%7+9;
        D_800A4AC8[i&15][0]=0x8000;
        D_800A4AC8[i&15][1]=i&15;
        for(int j=0;j<cap;j++) {
            samples[j].pos.x=j*5.5f;samples[j].pos.y=-j;samples[j].pos.z=j-8.5f;
            samples[j].width=j+.5f;samples[j].alpha=17*j;samples[j].texture=i+11*j;
        }
        copies=0;
        Gfx *end=func_150DD640(&actor,dl,view);
        if(actor.count<2 || i%17==0) {
            if(end!=dl) __builtin_trap();
            continue;
        }
        int edges=actor.count-1+i%2;
        if(end!=dl+5+3*edges) __builtin_trap();
        for(int j=0;j<2*(edges+1+copies);j++) {
            Vtx *v=buffer+j;
            for(int k=0;k<3;k++) emit16(v->v.ob[k]);
            emit16(v->v.flag);
            emit16(v->v.tc[0]);emit16(v->v.tc[1]);
            for(int k=0;k<4;k++) trace[n++]=v->v.cn[k];
        }
        for(Gfx *g=dl+5;g<end;g++) {
            emit32(g->words.w0);
            emit32((g-dl-5)%3 ? g->words.w1 : g->words.w1-(u32)buffer+0x40000);
        }
    }
    int written;
    asm volatile("int $0x80":"=a"(written):"a"(4),"b"(1),"c"(trace),"d"(n):"memory");
    asm volatile("int $0x80"::"a"(1),"b"((u32)written!=n));
    __builtin_unreachable();
}
"""


def native(source, opt):
    from tools.tests.test_game_projected_packet_draw import native_command
    with tempfile.TemporaryDirectory() as tmp:
        c = Path(tmp) / 'trail.c'
        prefix = '#include <ultra64.h>\n#include "structs.h"\n'
        pos = source[source.index('typedef struct { f32 x, y, z; } OrientedEffectPosition;'):].split('\n')[0]
        types = source[source.index('typedef struct {\n    f32 amplitudeX;'):source.index('} EffectPayloadDBD70;') + len('} EffectPayloadDBD70;')]
        actor = source[source.index('typedef struct {\n    f32 x, y, z, velocityY, width;'):source.index('} EffectActorDCEA0;') + len('} EffectActorDCEA0;')]
        draw = source[source.index('typedef struct {\n    OrientedEffectPosition pos;'):source.index('/* Create a short-lived')]
        c.write_text('\n'.join([prefix, pos, types, actor, 'void *memcpy(void *, const void *, u32);', draw, HARNESS]))
        exe = c.with_suffix('')
        subprocess.run([*native_command(opt), '-Wno-unused-variable', '-Wno-unused-but-set-variable',
                        c, '-o', exe], cwd=ROOT, check=True)
        return subprocess.check_output([exe])


ROOT = Path(__file__).resolve().parents[2]

C = ROOT / 'conker'


class TrailDrawTest(unittest.TestCase):
    project = C
    image = C / 'build/conker.us.elf'

    @classmethod
    def setUpClass(cls):
        cls.source = (cls.project / 'src/game/generated_108E90.c').read_text()
        cls.rom = (C / 'conker.us.bin').read_bytes()
        cls.gold = cls.rom[0x10AAF0:0x10B380]
        cls.elf = cls.image.read_bytes()
        recipe = subprocess.check_output(
            ['make', '--no-print-directory', '-Bn', 'build/src/game/generated_108E90.c.o'],
            cwd=C, text=True)
        cmd, = [shlex.split(row) for row in recipe.replace('\\\n', ' ').splitlines()
                if row.startswith('../ido/') and row.endswith('src/game/generated_108E90.c')
                and '.paired.compact' not in row]
        with tempfile.TemporaryDirectory(dir=C / 'build') as tmp:
            src = Path(tmp) / 'trail.c'
            src.write_text(cls.source)
            obj = src.with_suffix('.o')
            subprocess.run([*cmd[:-2], obj.relative_to(C), src.relative_to(C)],
                           cwd=C, check=True, capture_output=True)
            raw, refs = payload(obj, FN)
        symbols = {n: r[1] for _, n, r, _ in symbol_rows(cls.elf) if n}
        cls.compact, cls.refs = raw, refs
        cls.raw = struct.pack('>548I', *bound_blob(raw, refs, symbols))


    def test_guard_ledger(self):
        adjusted, order = schedule(self.compact)
        fitted, bindings = payload(C / 'build/src/game/generated_108E90.c.o', FN)
        self.assertEqual(adjusted, fitted)
        self.assertEqual(len(self.refs), 17)
        self.assertEqual(self.refs, bindings)
        self.assertEqual([order[i] for i in (321, 322)], [322, 321])
        with (C / 'retail_word_patches.us.csv').open() as stream:
            rows = [row for row in csv.DictReader(stream) if row['function'] == FN]
        offsets = [i for i in range(0, len(fitted), 4)
                   if self.compact[i:i+4] != adjusted[i:i+4]]
        self.assertEqual(len(offsets), 129)
        self.assertEqual([int(row['offset'], 0) for row in rows], offsets)
        for i, row in zip(offsets, rows):
            ref = '|'.join(':'.join(pair) for pair in self.refs.get(i, ())) or '-'
            self.assertEqual(row['expected_relocations'], ref)
            self.assertEqual(row['replacement_relocations'], ref)
            self.assertEqual(int(row['expected'], 0), struct.unpack_from('>I', self.compact, i)[0])
            self.assertEqual(int(row['replacement'], 0), struct.unpack_from('>I', adjusted, i)[0])
            self.assertEqual(row['omit'], 'false')
            self.assertFalse(row['insert_after'] or row['insert_after_relocations'])

    def test_schedule_and_callback(self):
        self.assertEqual(hashlib.sha256(self.raw).hexdigest(),
                         '8addd27548e8b04e7c5e3e62875ad96024f1b3a588f34b146f2c794bffc026b7')
        self.assertEqual(schedule(self.raw)[0], self.gold)
        start = elf_slot_offset(self.elf, ENTRY, 2192)
        self.assertEqual(self.elf[start:start + 2192], self.gold)
        for op in (0x08000000, 0x0C000000):
            self.assertNotIn(struct.pack('>I', op | ((ENTRY >> 2) & 0x3ffffff)), self.rom)
        self.assertEqual(self.rom.count(struct.pack('>I', ENTRY)), 1)
        self.assertEqual(struct.unpack_from('>I', self.rom, 0x22ED74)[0], ENTRY)

    def test_traces(self):
        rows = list(replay(self.gold))
        alternate = list(replay(self.gold, True))
        self.assertEqual(list(replay(self.raw)), rows)
        self.assertEqual(list(replay(self.raw, True)), alternate)
        self.assertEqual(sum(map(bool, rows)), 189)
        changed = [i for i, (a, b) in enumerate(zip(rows, alternate)) if a != b]
        self.assertEqual(len(changed), 90)
        for i in changed:
            self.assertTrue(i & 1)
            for offset in (15, 31):
                self.assertNotEqual(rows[i][offset], alternate[i][offset])
            self.assertEqual(rows[i][:15] + rows[i][16:31] + rows[i][32:],
                             alternate[i][:15] + alternate[i][16:31] + alternate[i][32:])
        expected = b''.join(rows)
        for opt in ('-O0', '-O2', '-O3'):
            self.assertEqual(native(self.source, opt), expected)
        for old, new in [('16384;', '8192;'), ('p->variant == 2', 'p->variant == 1'),
                         ('previous = index;', 'previous = actor->head;')]:
            self.assertNotEqual(native(self.source.replace(old, new, 1), '-O2'), expected)
