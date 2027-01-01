"""Compare projected particle draws with US MIPS and native graphics commands."""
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

def rename(word, mapping, shifts):
    for shift in shifts:
        old = (word >> shift) & 31
        word ^= (old ^ mapping.get(old, old)) << shift
    return word


def schedule(raw):
    words = struct.unpack('>568I', raw)
    order = list(range(568))
    # Place the view table address around the scale load, then interleave
    # the view index calculation with the projected width product.
    order[91:103] = [96, 91, 92, 97, 93, 94, 95, 99, 100, 98, 101, 102]
    order[176], order[178] = 178, 176
    order[421:435] = [422, 424, 432, 427, 421, 423, 425, 428, 426, 429, 434, 430, 433, 431]
    assert sorted(order) == list(range(568))
    out = []
    for i, j in enumerate(order):
        w = words[j]
        op = w >> 26
        gp = (21, 16, 11) if op == 0 else (21, 16)
        if 98 <= i <= 103 and i not in (100, 103):
            w = rename(w, {25: 11, 11: 25}, gp)
        if i in (106, 114, 214, 217):
            w ^= (((w >> 11) ^ (w >> 16)) & 31) * 0x10800
        if i in (150, 157, 163):
            # The common exit already loads the cursor. Branch to its load on false.
            assert w >> 16 == 0x4502 and words[j+1] == words[561]
            w -= 0x20001
        if i in (151, 158, 164):
            w = 0
        if i in (107, 112, 114, 116, 217, 218):
            floats = {4: 10, 10: 4}
        elif 115 <= i <= 214:
            floats = {6: 4, 4: 10, 10: 6}
            if i in (131, 144, 146, 148, 152, 155, 177, 181):
                floats.update({12: 14, 14: 12})
            if i in (159, 161, 165, 169, 179, 183):
                floats.update({2: 16, 16: 2})
        else:
            floats = {4: 6, 6: 10, 10: 4}
        if i == 218:
            floats = {4: 6, 10: 4}
        if 107 <= i <= 472 and i not in (110, 111, 215, 216):
            if op in (49, 57):
                w = rename(w, floats, (16,))
            if op == 17 and (w >> 21) & 31 != 8:
                w = rename(w, floats, (11,) if (w >> 21) & 31 in (0, 4) else (16, 11, 6))
        if i == 417:
            w = rename(w, {13: 24}, gp)
        if 421 <= i <= 434:
            # Combine both table words before enabling Z comparison, then copy the low mode.
            mapping = {422: {13: 24, 25: 15}, 424: {5: 25}, 425: {11: 14}, 426: {11: 14},
                       427: {25: 15, 11: 14}, 428: {14: 12}, 429: {24: 13},
                       430: {5: 25, 12: 5}, 431: {15: 12, 14: 13},
                       432: {24: 6, 15: 25}, 434: {5: 6, 12: 25}}
            w = rename(w, mapping.get(i, {}), gp)
        if 445 <= i <= 559 and op != 17 and op not in (49, 57):
            w = rename(w, {13: 24, 25: 15, 24: 12, 15: 13, 14: 25, 12: 11, 11: 14},
                       gp if op != 1 else (21,))
        out.append(w)
    return struct.pack('>568I', *out), order


FN = 'func_15130A9C'
ENTRY, END = 0x15130A9C, 0x151FFFF0
P, OWNER, VIEWS, DL, SP = 0x100000, 0x101000, 0x102000, 0x104000, 0x180000
HELPERS = (0x151FF000, 0x15144CEC, 0x1515E888, 0x1513F4E4, 0x15142B7C,
           0x15142CF0, 0x15142C10, 0x15142E24, 0x15142FBC)


def cases():
    import random
    r = random.Random(ENTRY)
    for i in range(768):
        flags = r.getrandbits(24)
        view = i % 4
        mask = 0 if i % 17 == 0 else 15
        owner = -1 if i % 11 == 0 else 0 if i % 19 == 0 else 15
        yield [flags, view, mask, owner, -1 if i % 3 == 0 else 0, int(i % 13 != 0),
               int(i % 23 != 0), r.choice([-120, -5, 0, 3, 16, 160, 319, 420]),
               r.choice([-80, -2, 0, 6, 120, 240, 310]), r.choice([0, 1, 2, 8]),
               r.choice([0, 1, 4, 6]), r.choice([1, 2, 7]), r.choice([4, 12, 100]),
               i % 9, i % 10, i % 7, i % 2, i % 5]


def replay(code, rom):
    from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE
    from unicorn import mips_const as r
    cpu = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
    cpu.mem_map(0, 0x200000)
    cpu.mem_map(0x15000000, 0x200000)
    cpu.mem_write(ENTRY, code)
    cpu.mem_write(0x1513137C, rom[0x15E82C:0x15EB5C])
    cpu.mem_write(0xA37FC, rom[0x2482BC:0x248304])

    def put(addr, val, fmt='I'):
        cpu.mem_write(addr & 0x1fffffff, struct.pack('>'+fmt, val))

    def get(addr, n=4):
        return int.from_bytes(cpu.mem_read(addr & 0x1fffffff, n), 'big')

    def hook(u, pc, size, index):
        a, b, c, e = (u.reg_read(r.UC_MIPS_REG_A0+j) for j in range(4))
        stack = u.reg_read(r.UC_MIPS_REG_SP)
        args = [a, b, c, e] + [get(stack+16+4*j) for j in range(7)]
        trace.append(index)
        result = 0
        if index == 0:
            assert a == P
            trace.append(b)
            result = v[5]
        elif index == 1:
            trace.extend([args[5], get(a), get(a+4), get(a+8)])
            for dest, val in zip((b, b+4, c, e, args[4]), (v[7]+.25, v[8]-.5, 1.25, 2, .5)):
                put(dest, val, 'f')
            result = v[6]
        elif index == 2:
            trace.extend(args[:5]+args[6:8])
            u.mem_write(args[5], bytes([23, 94, 151]))
        else:
            trace.append(a-DL)
            result = a+8
            if index == 7:
                args[1] = (b-0x80090B60)//12
            if index == 4:
                trace.extend([b, c])
            else:
                sync = {3: 2, 5: 7, 6: 5, 7: 9, 8: 3}[index]
                trace.extend(args[1:sync])
                trace.append(get(args[sync], 1))
                put(args[sync], 1, 'B')
                if index == 7:
                    trace.append(args[10])
        u.reg_write(r.UC_MIPS_REG_V0, result)

    for j, pc in enumerate(HELPERS):
        put(pc, 0x03E00008)
        cpu.hook_add(UC_HOOK_CODE, hook, begin=pc, end=pc, user_data=j)
    put(0x89804, HELPERS[0])
    put(0xBE628, VIEWS)
    put(0xD2C9C, 0x400000)
    for v in cases():
        trace = []
        cpu.mem_write(P, bytes(128))
        cpu.mem_write(DL, bytes(128))
        put(P+16, 0x123)
        put(P+20, 0x456)
        put(P+24, 0x5500+v[17], 'H')
        put(P+28, 0x40000)
        cpu.mem_write(P+36, bytes(range(176, 185)))
        put(P+45, v[15], 'B')
        for i, val in enumerate((v[9], v[10], -3.5, 7.25, 1.75, 9, -10, 12)):
            put(P+56+i*4, val, 'f')
        put(P+104, v[0])
        put(P+108, OWNER if v[3] >= 0 else 0)
        put(OWNER+2, max(0, v[3]), 'h')
        put(P+112, v[13], 'B')
        put(P+113, v[14], 'B')
        put(P+116, v[4], 'b')
        put(P+118, v[2], 'B')
        put(P+120, v[11], 'h')
        put(P+124, v[12], 'f')
        addr = VIEWS+384*v[1]
        for i, val in enumerate((1.25, .75, 0, 240, 0, 320)):
            put(addr+28+4*i, val, 'f')
        put(0xBE9C0, v[16], 'B')
        put(addr+68+16*v[16], 19, 'h')
        put(addr+76+16*v[16], 50, 'h')
        put(0x90B60+12*v[15]+6, 32+v[15], 'H')
        put(0x90B60+12*v[15]+8, 16+v[15], 'H')
        put(0xA4AC8+8*v[17], 128+v[17])
        put(0xA4ACC+8*v[17], 0x1000)
        for i, val in enumerate((DL, P, v[1])):
            cpu.reg_write(r.UC_MIPS_REG_A0+i, val)
        cpu.reg_write(r.UC_MIPS_REG_RA, END)
        cpu.reg_write(r.UC_MIPS_REG_SP, SP)
        cpu.emu_start(ENTRY, END, count=1600)
        assert cpu.reg_read(r.UC_MIPS_REG_PC) == END and cpu.reg_read(r.UC_MIPS_REG_SP) == SP
        length = cpu.reg_read(r.UC_MIPS_REG_V0)-DL
        assert length in (0, 88)
        trace.append(length)
        trace.extend(get(DL+j) for j in range(0, length, 4))
        yield struct.pack('<%dI' % len(trace), *trace)


HARNESS = r"""
static u32 trace[768*100], n;
static const int *v;
static void put(u32 val) { trace[n++]=val; }
static void putf(float f) { union {float f;u32 u;} x={f}; put(x.u); }
static Gfx commands[16];
static ParticleView15D730 views[4];
ParticleView15D730 *D_800BE628=views;
GameTextureSource D_80090B60[7];
u32 D_800A4AC8[5][2], D_800D2C9C=0x400000;
u8 D_800BE9C0;
f32 D_800A37FC=16.94900131f;
static s32 filter(ParticleDraw15D730 *p,s16 view) { put(0); put(view); return v[5]; }
s32 (*D_80089804[])(ParticleDraw15D730 *,s16)={filter};
s32 func_15144CEC(struct17 *p,f32 *xy,f32 *z,f32 *w,f32 *recip,u8 view) {
    put(1); put(view); putf(p->unk0); putf(p->unk4); putf(p->unk8);
    xy[0]=v[7]+.25f; xy[1]=v[8]-.5f; *z=1.25f; *w=2; *recip=.5f;
    return v[6];
}
void func_1515E888(s32 view,s32 x,s32 y,s32 z,s32 mask,u8 *rgb,s32 shade,u32 opt) {
    put(2); put(view); put(x); put(y); put(z); put(mask); put(shade); put(opt);
    rgb[0]=23; rgb[1]=94; rgb[2]=151;
}
static void begin(u32 index,Gfx *p) { put(index); put((p-commands)*8); }
static void syncByte(u8 *p) { put(*p); *p=1; }
Gfx *func_1513F4E4(Gfx *p,u8 mode,u8 *s) {
    begin(3,p); put(mode); syncByte(s); return p+1;
}
Gfx *func_15142B7C(Gfx *p,u32 a,u32 b) {
    begin(4,p); put(a); put(b); return p+1;
}
Gfx *func_15142CF0(Gfx *p,s32 a,s32 b,s32 c,s32 d,s32 e,s32 f,u8 *s) {
    begin(5,p); put(a); put(b); put(c); put(d); put(e); put(f); syncByte(s); return p+1;
}
Gfx *func_15142C10(Gfx *p,s32 a,s32 b,s32 c,s32 d,u8 *s) {
    begin(6,p); put(a); put(b); put(c); put(d); syncByte(s); return p+1;
}
Gfx *func_15142E24(Gfx *p,GameTextureSource *src,s32 a,s32 b,s32 c,s32 d,s32 e,u8 f,u8 *q,u8 *s,s32 flags) {
    begin(7,p); put(src-D_80090B60); put(a); put(b); put(c); put(d);
    put(e); put(f); put((u32)q); syncByte(s); put(flags); return p+1;
}
Gfx *func_15142FBC(Gfx *p,u32 a,u32 b,u8 *s) {
    begin(8,p); put(a); put(b); syncByte(s); return p+1;
}
static ParticleDraw15D730 p;
static s16 owner[2];
void _start(void) {
    for (unsigned i=0;i<sizeof(rows)/sizeof(rows[0]);i++) {
        v=rows[i];
        p.geometry0=0x123; p.geometry1=0x456; p.material=0x5500+v[17]; p.frame=0x40000;
        for(int j=0;j<9;j++) ((u8 *)&p)[36+j]=176+j;
        p.texture=v[15]; p.width=v[9]; p.height=v[10];
        p.pos=(struct17){-3.5f,7.25f,1.75f}; p.offset=(struct17){9,-10,12};
        p.flags=v[0]; p.owner=v[3]>=0?owner:0; owner[1]=v[3];
        p.modes[0]=v[13]; p.modes[1]=v[14]; p.filter=v[4]; p.views=v[2];
        p.minimum=v[11]; p.maximum=v[12];
        ParticleView15D730 *vp=views+v[1];
        vp->scaleX=1.25f; vp->scaleY=.75f; vp->bottom=240; vp->right=320;
        D_800BE9C0=v[16]; vp->depth[v[16]].scaleZ=19; vp->depth[v[16]].centerZ=50;
        D_80090B60[v[15]].unk6=32+v[15]; D_80090B60[v[15]].unk8=16+v[15];
        D_800A4AC8[v[17]][0]=128+v[17]; D_800A4AC8[v[17]][1]=0x1000;
        Gfx *end=func_15130A9C(commands,&p,v[1]);
        put((end-commands)*8);
        for(Gfx *cmd=commands;cmd<end;cmd++) {put(cmd->words.w0); put(cmd->words.w1);}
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
        c = Path(tmp) / 'draw.c'
        body = source[source.index('typedef struct {\n    u8 pad0[0x10];\n    u32 geometry0'):
                      source.index('s32 func_151316AC(')]
        prefix = '#include <ultra64.h>\n#include "structs.h"\n'
        c.write_text(prefix + 'static const int rows[][18]={' + data + '};\n' + body + HARNESS)
        exe = c.with_suffix('')
        subprocess.run([*native_command(opt), c, '-o', exe], cwd=ROOT, check=True)
        return subprocess.check_output([exe])


ROOT = Path(__file__).resolve().parents[2]

C = ROOT / 'conker'


class ParticleDrawTest(unittest.TestCase):
    project = C
    image = C / 'build/conker.us.elf'

    @classmethod
    def setUpClass(cls):
        cls.source = (cls.project / 'src/game/generated_15D730.c').read_text()
        cls.rom = (C / 'conker.us.bin').read_bytes()
        cls.gold = cls.rom[0x15DF4C:0x15E82C]
        cls.elf = cls.image.read_bytes()
        recipe = subprocess.check_output(
            ['make', '--no-print-directory', '-Bn', 'build/src/game/generated_15D730.c.o'],
            cwd=C, text=True)
        cmd, = [shlex.split(row) for row in recipe.replace('\\\n', ' ').splitlines()
                if row.startswith('../ido/') and row.endswith('src/game/generated_15D730.c')
                and '.paired.compact' not in row]
        with tempfile.TemporaryDirectory(dir=C / 'build') as tmp:
            src = Path(tmp) / 'particle.c'
            src.write_text(cls.source)
            obj = src.with_suffix('.o')
            subprocess.run([*cmd[:-2], obj.relative_to(C), src.relative_to(C)],
                           cwd=C, check=True, capture_output=True)
            raw, refs = payload(obj, FN)
        symbols = {n: r[1] for _, n, r, _ in symbol_rows(cls.elf) if n}
        fitted, bindings = payload(C / 'build/src/game/generated_15D730.c.o', FN)
        adjusted, order = schedule(raw)
        if adjusted != fitted or {4*i: refs[4*j] for i, j in enumerate(order) if 4*j in refs} != bindings:
            raise AssertionError('Particle schedule or relocation bindings differ from the fitted object')
        cls.raw = struct.pack('>568I', *bound_blob(raw, refs, symbols))

    def test_schedule_and_callbacks(self):
        self.assertEqual(hashlib.sha256(self.raw).hexdigest(),
                         '4f39b45a8919929f392a09acfce5d7d01f5ae6d1931f624609db17c4b372b348')
        # Material extraction and rectangle stack slots now match IDO directly.
        self.assertEqual(self.raw[20*4:25*4], self.gold[20*4:25*4])
        self.assertEqual(self.raw[103*4:106*4], self.gold[103*4:106*4])
        self.assertEqual(schedule(self.raw)[0], self.gold)
        start = elf_slot_offset(self.elf, ENTRY, 2272)
        self.assertEqual(self.elf[start:start+2272], self.gold)
        self.assertEqual(self.elf[start+2272:start+2272+816], self.rom[0x15E82C:0x15EB5C])
        for op in (0x08000000, 0x0C000000):
            self.assertNotIn(struct.pack('>I', op | ((ENTRY >> 2) & 0x3ffffff)), self.rom)
        self.assertEqual(self.rom.count(struct.pack('>I', ENTRY)), 3)
        for off in (0x23082C, 0x230DDC, 0x231018):
            self.assertEqual(struct.unpack_from('>3I', self.rom, off-8), (0x151303EC, 0, ENTRY))

    def test_traces(self):
        cases_us = list(replay(self.gold, self.rom))
        self.assertEqual(sum(len(row) > 100 for row in cases_us), 322)
        self.assertEqual(list(replay(self.raw, self.rom)), cases_us)
        gold = b''.join(cases_us)
        for opt in ('-O0', '-O2'):
            result = native(self.source, opt)
            self.assertEqual(hashlib.sha256(result).digest(), hashlib.sha256(gold).digest())
        for old, new in [('32.0f), 0);', '31.0f), 0);'), ('envG = rgb[1]', 'envG = rgb[2]'),
                         ('p->flags & 0x40)', 'p->flags & 0x80)')]:
            self.assertNotEqual(native(self.source.replace(old, new), '-O2'), gold)
