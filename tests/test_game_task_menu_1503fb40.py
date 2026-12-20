"""Check the task menu against US instructions and native helper traces."""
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
    words = struct.unpack('>515I', raw)
    assert words[495] == 0x01001025  # move v0,t0 before loop branch
    order = list(range(514))
    order[21:23] = [22, 21]
    order[470:] = [482,471,483,481,470,490,489,494,493,*range(472,481),
                   486,488,492,484,485,487,491,*range(496,515)]
    assert sorted(order) == [i for i in range(515) if i != 495]
    out = []
    for i, j in enumerate(order):
        w = words[j]
        if i in (96,103,495):
            w += 1 if i == 495 else -1
        if i in (265,400,491):
            w += 4
        if i == 315:
            w -= 12
        if i in (353,354,359,373,375,387,388,392):
            w -= 8
        if i in (302,426):
            w ^= (((w >> 21) ^ (w >> 16)) & 31) * 0x210000
        if 467 <= i <= 490 and i not in (480,481,482,484,486,487,488):
            registers = {11:10,15:12,10:11,12:15,9:13,13:9}
            for shift in ([21,16,11] if w >> 26 == 0 else [21,16]):
                r = (w >> shift) & 31
                w ^= (r ^ registers.get(r,r)) << shift
        out.append(w)
    return struct.pack('>514I', *out), order


ENTRY, END, SP = 0x1503FB40, 0x151FFFF0, 0x180000
FN = 'func_1503FB40'


def cases():
    for count in (1, 6, 19, 25, 204):
        for i in range(96):
            buttons = (0, 4, 8, 16, 32, 48, 0x4000, 128, 256, 384, 0, 0)[i % 12]
            yield (count, buttons, (0, count-1, count//2)[i % 3], i//4 % 3-1,
                   i % 11, (0, 0, 1, 4)[i//12 % 4], i//12 % 3+1,
                   0x2000 if i % 2 else 0, (0, 255)[i//48], i % 5, (i//3 % 3-1)*80)


def replay(code, rom):
    from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE
    from unicorn import mips_const as r

    cpu = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
    cpu.mem_map(0, 0x200000)
    cpu.mem_map(0x15000000, 0x200000)
    cpu.mem_map(0x10022000, 4096)
    cpu.mem_write(0x1503F9F0, rom[0x6CEA0:0x6CFF0])
    cpu.mem_write(ENTRY, code)

    def put(addr, value, fmt='I'):
        cpu.mem_write(addr & 0x1FFFFFFF, struct.pack('>' + fmt, value))

    def get(addr, width=4):
        return int.from_bytes(cpu.mem_read(addr & 0x1FFFFFFF, width), 'big')

    def label(addr):
        return {0: 0, 0x80098930: 1, 0x80098944: 2, 0x80098948: 3,
                0x8008449C: 4, 0x110000: 5}[addr]

    def hook(u, pc, size, data):
        a, b, c, e = (u.reg_read(r.UC_MIPS_REG_A0+j) for j in range(4))
        result = 0
        if pc == 0x1509CB68:
            result = count
        elif pc == 0x15017790:
            trace.append(1)
            u.mem_write(0x120000, bytes(32))
        elif pc == 0x150177F8:
            trace.append(2)
        elif pc == 0x1509CA98:
            result = a-1
            trace.extend((3, a))
        elif pc == 0x1509CA10:
            result = 0x110000 if a % 7 else 0
        elif pc == 0x1509CA78:
            result = (a & 1) << 31
        elif pc == 0x150428D4:
            put(b, label(a)*5)
            put(c, label(a)+6)
            put(e, 0)
        elif pc == 0x10022EEC:
            result = label(a)+1
        elif pc == 0x150417AC:
            trace.extend((4, a, b, c, label(e)))
            trace.extend(get(SP-232+j) for j in range(16, 44, 4))
            result = a+8
        else:
            raise AssertionError(hex(pc))
        u.reg_write(r.UC_MIPS_REG_V0, result)

    for pc in (0x1509CB68, 0x15017790, 0x150177F8, 0x1509CA98, 0x1509CA10,
               0x1509CA78, 0x150428D4, 0x10022EEC, 0x150417AC):
        put(pc, 0x03E00008)
        cpu.hook_add(UC_HOOK_CODE, hook, begin=pc, end=pc)
    for count, buttons, cursor, direction, delta, reset, ticks, held, bits, blink, axis in cases():
        trace = []
        for addr, val in [(0x84488, direction & 0xffffffff), (0x8448C, reset), (0xBE9E4, ticks),
                          (0xBE620, 321), (0xBE728, 0x100000), (0x100000, 0x101000),
                          (0xD2E4C, 0x120000), (0x102000, 0x130000)]:
            put(addr, val)
        put(0xC6850, direction*delta, 'f')
        put(0xBE710, buttons, 'H')
        put(0x84484, 1, 'H')
        put(0x101000, held, 'H')
        put(0x101003, axis, 'b')
        put(0x84490, blink, 'B')
        put(0x84494, 0, 'B')
        put(0x84498, cursor, 'B')
        cpu.mem_write(0x120000, bytes([bits])*32)
        for j, v in enumerate((0x102000, 128, 256)):
            cpu.reg_write(r.UC_MIPS_REG_A0+j, v)
        cpu.reg_write(r.UC_MIPS_REG_SP, SP)
        cpu.reg_write(r.UC_MIPS_REG_RA, END)
        cpu.emu_start(ENTRY, END, count=20000)
        assert cpu.reg_read(r.UC_MIPS_REG_PC) == END and cpu.reg_read(r.UC_MIPS_REG_SP) == SP
        assert (get(0x130000), get(0x130004)) == (0xDE000000, 0x800859A0)
        trace.extend((cpu.reg_read(r.UC_MIPS_REG_V0), get(0x102000), get(0x84488),
                      get(0x8448C), get(0x84490, 1), get(0x84494, 1), get(0x84498, 1), get(0xC6850)))
        yield struct.pack('<%dI' % len(trace), *trace)


HARNESS = r"""
u8 D_80084494, D_80084498, D_80098930[8], D_80098944[8], D_80098948[8], D_8008449C[8], title[8];
s8 D_80084490;
u16 D_800BE710;
s16 D_80084484;
s32 D_80084488, D_8008448C, D_800BE9E4, D_800BE620=321, count;
f32 D_800C6850;
Gfx D_800859A0[1], commands[64];
ControllerAxes1503F9F0 pad, *pads[]={&pad}, **D_800BE728=pads;
u8 mask[32], *D_800D2E4C=mask;
static u32 trace[480*600], n;
static void put(u32 v) { trace[n++]=v; }
static void putf(float v) { union {float f; u32 w;} x={v}; put(x.w); }
s32 func_1509CB68(void) { return count; }
void func_15017790(void) { put(1); for(int j=0;j<32;j++) mask[j]=0; }
void func_150177F8(void) { put(2); }
s32 func_1509CA98(u32 a) { put(3); put(a); return a-1; }
s32 func_1509CA10(s32 a) { return a%7 ? (s32)title:0; }
s32 func_1509CA78(s32 a) { return (u32)(a&1)<<31; }
static int label_id(u8 *p) {
    return !p ? 0:p==D_80098930 ? 1:p==D_80098944 ? 2:p==D_80098948 ? 3:p==D_8008449C ? 4:5;
}
void func_150428D4(u8 *p,s32 *w,s32 *h,s32 *o) { *w=label_id(p)*5; *h=label_id(p)+6; *o=0; }
Gfx *func_150417AC(Gfx *dl,f32 x,f32 y,u8 *p,u8 r,u8 g,u8 b,u8 a,f32 sx,f32 sy,s32 len) {
    put(4); put(0x130000+8*(dl-commands)); putf(x); putf(y); put(label_id(p));
    put(r); put(g); put(b); put(a); putf(sx); putf(sy); put(len);
    return dl+1;
}
void _start(void) {
    for (unsigned i=0;i<sizeof(rows)/sizeof(rows[0]);i++) {
        const int *v=rows[i];
        count=v[0]; D_800BE710=v[1]; D_80084498=v[2]; D_80084488=v[3]; D_800C6850=v[3]*v[4];
        D_8008448C=v[5]; D_800BE9E4=v[6]; pad.buttons=v[7]; pad.y=v[10];
        D_80084490=v[9]; D_80084494=0; D_80084484=1;
        for(int j=0;j<32;j++) mask[j]=v[8];
        Gfx *dl=commands;
        int result=func_1503FB40(&dl,128,256);
        put(result); put(0x130000+8*(dl-commands)); put(D_80084488); put(D_8008448C);
        put(D_80084490); put(D_80084494); put(D_80084498); putf(D_800C6850);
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
        c = Path(tmp) / 'menu.c'
        prefix = 'static const int rows[][11]={' + data + '};\n'
        prefix += 'static int label_id(unsigned char *);\n'
        source = source.replace('strlen((char *)', '1+label_id((u8 *)')
        source = source.replace('if (fabsf(', 'if (__builtin_fabsf(')
        c.write_text(prefix + source + HARNESS)
        exe = c.with_suffix('')
        subprocess.run([*native_command(opt), c, '-o', exe], cwd=ROOT, check=True)
        return subprocess.check_output([exe])


ROOT = Path(__file__).resolve().parents[2]

C = ROOT / 'conker'


class TaskMenuTest(unittest.TestCase):
    project = C
    image = C / 'build/conker.us.elf'

    @classmethod
    def setUpClass(cls):
        cls.source = (cls.project / 'src/game/generated_6CEA0.c').read_text()
        cls.rom = (C / 'conker.us.bin').read_bytes()
        cls.gold = cls.rom[0x6CFF0:0x6D7F8]
        cls.elf = cls.image.read_bytes()
        recipe = subprocess.check_output(
            ['make', '--no-print-directory', '-Bn', '-f', str(cls.project / 'Makefile'), 'build/src/game/generated_6CEA0.c.o'],
            cwd=C, text=True)
        cmd, = [shlex.split(row) for row in recipe.replace('\\\n', ' ').splitlines()
                if row.startswith('../ido/') and row.endswith('src/game/generated_6CEA0.c')
                and '.paired.compact' in row]
        with tempfile.TemporaryDirectory(dir=C / 'build') as tmp:
            src = Path(tmp) / 'menu.c'
            src.write_text(cls.source)
            obj = src.with_suffix('.o')
            subprocess.run([*cmd[:-2], obj.relative_to(C), src.relative_to(C)],
                           cwd=C, check=True, capture_output=True)
            raw, refs = payload(obj, FN)
        symbols = {n: r[1] for _, n, r, _ in symbol_rows(cls.elf) if n}
        cls.raw = struct.pack('>515I', *bound_blob(raw, refs, symbols))

    def test_schedule_and_neighbors(self):
        self.assertEqual(hashlib.sha256(self.raw).hexdigest(),
                         '62c61c37504b30444718c2f62871ffab6302b7d50a54ac209f01bf70c30c2d5d')
        self.assertEqual(schedule(self.raw)[0], self.gold)
        start = elf_slot_offset(self.elf, ENTRY - 336, 336)
        self.assertEqual(self.elf[start:start+2392], self.rom[0x6CEA0:0x6D7F8])
        for opcode in (ENTRY, 0x08000000 | ((ENTRY >> 2) & 0x3ffffff),
                       0x0C000000 | ((ENTRY >> 2) & 0x3ffffff)):
            self.assertNotIn(struct.pack('>I', opcode), self.rom)

    def test_traces(self):
        gold = b''.join(replay(self.gold, self.rom))
        self.assertEqual(b''.join(replay(self.raw, self.rom)), gold)
        for opt in ('-O0', '-O2'):
            result = native(self.source, opt)
            self.assertEqual(hashlib.sha256(result).digest(), hashlib.sha256(gold).digest())
        for old, new in [('return -2;', 'return -1;'), ('? 3 : 1', '? 2 : 1'),
                         ('row * 64', 'row * 63')]:
            self.assertNotEqual(native(self.source.replace(old, new), '-O2'), gold)
