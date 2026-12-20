"""Verify the sky batcher in its caller and compare native display lists."""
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

from tools.tests.game_sky_batch_15110cfc_schedule import schedule


ENTRY = 0x15110CFC
RENDER = 0x15111AF4
FN = 'func_15110CFC'
ROOT = Path(__file__).resolve().parents[2]

C = ROOT / 'conker'


class SkyBatchTest(unittest.TestCase):
    project = C
    image = C / 'build/conker.us.elf'

    @classmethod
    def setUpClass(cls):
        cls.source = (cls.project / 'src/game/generated_13D350.c').read_text()
        cls.rom = (C / 'conker.us.bin').read_bytes()
        cls.gold = cls.rom[0x13E1AC:0x13EBDC]
        cls.elf = cls.image.read_bytes()
        recipe = subprocess.check_output(
            ['make', '--no-print-directory', '-Bn', 'build/src/game/generated_13D350.c.o'],
            cwd=C, text=True)
        cmd, = [shlex.split(row) for row in recipe.replace('\\\n', ' ').splitlines()
                if row.startswith('../ido/') and row.endswith('src/game/generated_13D350.c')
                and '-Wo,-loopunroll,0' not in row]
        with tempfile.TemporaryDirectory(dir=C / 'build') as tmp:
            src = Path(tmp) / 'sky.c'
            src.write_text(cls.source)
            obj = src.with_suffix('.o')
            subprocess.run([*cmd[:-2], obj.relative_to(C), src.relative_to(C)],
                           cwd=C, check=True, capture_output=True)
            raw, refs = payload(obj, FN)
        symbols = {n: r[1] for _, n, r, _ in symbol_rows(cls.elf) if n}
        symbols['.rodata'] = symbols['jtbl_800A2E00_game']
        assert symbols['D_1673'] == 5747
        cls.raw = struct.pack('>652I', *bound_blob(raw, refs, symbols))


    def test_schedule_and_calls(self):
        self.assertEqual(hashlib.sha256(self.raw).hexdigest(),
                         'f739a4b22fb5a1085822f86abc8ada7b63b38d8a2ac1a6c0791a6b6ac1ac951b')
        self.assertEqual(schedule(self.raw)[0], self.gold)
        ledger = (self.project / 'retail_word_patches.us.csv').read_text()
        self.assertEqual(ledger.count(',' + FN + ','), 361)
        for pc, size in ((ENTRY, 2608), (RENDER, 2604), (0x150A6210, 324)):
            off = elf_slot_offset(self.elf, pc, size)
            start = pc - 0x15000000 + 0x2D4B0
            self.assertEqual(self.elf[off:off + size], self.rom[start:start + size])
        jal = struct.pack('>I', 0x0C000000 | ((ENTRY >> 2) & 0x03FFFFFF))
        self.assertEqual([i + 0x15000000 - 0x2D4B0 for i in range(0x2D4B0, 0x21D1B0, 4)
                          if self.rom[i:i+4] == jal], [0x151122E8])


    def test_guest_and_native(self):
        expected = bytearray()
        gold = replay(self.rom, self.gold)
        self.assertEqual(len(gold), 128)
        for i, (original, compiled) in enumerate(zip(gold, replay(self.rom, self.raw), strict=True)):
            self.assertTrue(original == compiled, i)
            calls, end, data = original
            expected.extend(struct.pack('<I', end - 0x80180000))
            # Halfword vertex fields and 32-bit display-list commands.
            expected.extend(struct.pack('<4096H', *struct.unpack_from('>4096H', data)))
            for k in range(32768, len(data), 4):
                expected.extend(data[k:k+4][::-1])
        self.assertEqual(len(expected), 1518192)
        for opt in ('-O0', '-O2'):
            self.assertTrue(native(self.source, opt) == expected, opt)
        for old, new in (('ax -= 3', 'ax -= 4'), ('(s32)D_1673', '((s32)D_1673+1)')):
            self.assertTrue(native(self.source, '-O2', old, new) != expected, old)


def replay(rom, code):
    from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE
    from unicorn.mips_const import UC_MIPS_REG_A0, UC_MIPS_REG_SP, UC_MIPS_REG_RA, UC_MIPS_REG_PC, UC_MIPS_REG_V0
    # Drive the real caller with controlled texture and visibility providers.
    pc = RENDER

    def f(x):
        return struct.unpack('>I', struct.pack('>f', x))[0]

    def put(a, v, n=4):
        u.mem_write(a & 0xffffff, (v & (1 << 8 * n) - 1).to_bytes(n, 'big'))

    def get(a, n=4):
        return int.from_bytes(u.mem_read(a & 0xffffff, n), 'big')

    def reg(j):
        return u.reg_read(UC_MIPS_REG_A0 + j)
    u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
    u.mem_map(0, 0x400000)
    u.mem_map(0x15000000, 0x200000)
    u.mem_map(0x10000000, 262144)
    u.mem_write(0x15000000, rom[185520:0x22d4b0])
    u.mem_write(0x82b20, rom[0x2275e0:0x2575e0])
    u.mem_write(ENTRY, code)
    helpers = [0x1501a490, 0x1501a680, 0x15110544, 0x151102cc, 0x150a7a48, 0x150a7790, 0x150a6210, 0x1510d0ec]
    sp = 0x80300000
    dl = 0x80180000
    stop = 0x15001000

    def hook(u, a, size, data):
        h = helpers.index(a)
        args = [reg(j) for j in range(4)] + [get(u.reg_read(UC_MIPS_REG_SP) + j * 4) for j in range(4, 8)]
        calls.append((h, args[:[6, 1, 8, 4, 3, 2, 7, 4][h]]))
        if h == 6:
            assert args[6] == f(20000)
        u.reg_write(UC_MIPS_REG_V0, [0, 1, int((len(calls) + i) % 4 != 0), int((len(calls) + i) % 17 == 0)][i // 5 % 4] if h == 6 else 0x80200000 + args[0] * 16 if h == 7 else args[0] + 8)
    for h in helpers:
        u.mem_write(h, bytes.fromhex('03e0000800000000'))
        u.hook_add(UC_HOOK_CODE, hook, begin=h, end=h)
    results = []
    for i in range(128):
        calls = []
        view = i % 4
        scene = [65, 60, 19, 12, 25, 0, 12][i % 7]
        limit = [-1, 0, 299, 300, 400][i % 5]
        put(0x82fa4, view)
        put(0x82fa0, 1 + i % 2)
        put(0xbe628, 0x80130000)
        put(0xb0df0, 0x80140000)
        put(0x140005, 0xffffff if i % 3 else 0x1267bc, 3)
        put(0x140009, i // 7 % 2, 1)
        put(0x891bc, 0x80120000)
        put(0x891c0, 0x80120000)
        put(0xdbe80, 0x80111000)
        u.mem_write(0x111000, bytes([[0, 1], [1, 0], [0, 0], [1, 1]][i // 9 % 4]) * 256)
        put(0xdbeab, i % 2, 1)
        put(0xdbeac, 1, 1)
        put(0xc35ea, 1, 1)
        put(0xc35e8, i % 4, 1)
        put(0xbe9f0, scene)
        put(0xbe9c0, i % 2, 1)
        put(0xdbeb0, 0x80160000)
        put(0xdbe88 + view * 8 + i % 2 * 4, 0x80170000)
        put(0x891bc, 0x80120000)
        for k, v in enumerate([14.5, 91.5, 21.5, 80.5]):
            put(0x130000 + 384 * view + 36 + k * 4, f(v))
        put(0x130000 + 384 * view + 184, 30840, 2)
        for k in range(6):
            put(0x120000 + 4 * k, k + 1)
        u.mem_write(0x170000, bytes([165]) * 131072)
        for j, v in enumerate([dl, f(1), f(2), f(3)]):
            u.reg_write(UC_MIPS_REG_A0 + j, v)
        for j, v in enumerate([f(i * 13 % 181 - 90), f(i * 31 % 361), f(0), limit]):
            put(sp + 16 + 4 * j, v)
        u.reg_write(UC_MIPS_REG_SP, sp)
        u.reg_write(UC_MIPS_REG_RA, stop)
        u.emu_start(pc, stop, count=500000)
        assert u.reg_read(UC_MIPS_REG_PC) == stop
        assert u.reg_read(UC_MIPS_REG_SP) == sp
        results.append((calls, u.reg_read(UC_MIPS_REG_V0), bytes(u.mem_read(0x170000, 32768)) + bytes(u.mem_read(0x180000, u.reg_read(UC_MIPS_REG_V0) - dl))))
    return results


def native(src, opt, old="", new=""):
    record=src[:src.index('} Record13D350;')+15]
    record=record[record.rindex('typedef struct'):]
    helper=src[src.index('typedef struct {\n    u8 *image;'):src.index('/* Process a requested mode')]
    renderer=src[src.index('typedef struct {\n    u16 w, h;'):src.index('#undef VIEW')+11]
    s='#include <ultra64.h>\n'+'static void io(int op,u8*p,int len){\n while(len>0){int z;__asm__ volatile("int $0x80":"=a"(z):"0"(op),"b"(op==4),"c"(p),"d"(len):"memory");\n if(z<=0)__builtin_trap();p+=z;len-=z;}}\n'+record+"""
    s32 D_80082FA4,D_80082FA0,D_800BE9F0;
    s16 D_80082FA6;
    u8 *D_800B0DF0,D_800C35EA,D_800C35E8,D_800DBEAB,D_800DBEAC,D_800BE9C0;
    void *D_800DBE80;
    Record13D350 rect[4],*D_800BE628=rect;
    u16 D_800891EC=0x401,D_800891F0=0x201,D_800891F8=0xfff,D_800891FC=0x100;
    u32 D_800891F4=0x04000800;
    Mtx D_80089470,*D_800DBEB0=(Mtx*)0x80160000;
    Vtx *D_800DBE88[4][2];
    s32 ids[]={1,2,3,4,5,6},*D_800891BC[]={ids,ids};
    static int n,i;
    s32 func_1501A490(Gfx*g,s16 a,s32 b,s32 c,s32 d,s32 e){n++;return (s32)(g+1);}
    Gfx *func_1501A680(Gfx*g){n++;return g+1;}
    Gfx *func_15110544(Gfx*g,s32 a,s32 b,s32 c,s32 d,u8 e,u8 f,u8 h){n++;return g+1;}
    void func_151102CC(f32 m[4][4],f32 p,f32 y,f32 r){n++;}
    void func_150A7A48(f32 a[4][4],f32 b[4][4],f32 c[4][4]){n++;}
    void guMtxF2L(f32 a[4][4],Mtx*b){n++;}
    s32 func_150A6210(f32 m[4][4],f32 a,f32 b,f32 c,f32 x,f32 y,f32 z){n++;switch(i/5%4){case 0:return 0;case 1:return 1;case 2:return (n+i)%4!=0;default:return (n+i)%17==0;}}
    u32 func_1510D0EC(s32 id,s32*p,s32 a,s32 b){n++;return 0x80200000+id*16;}
    """+helper+renderer+"""
    SkyFace13D350 D_800A2DA0[]={
    {360,360,-180,180,-180,180,-180,-180},{360,360,-180,180,-180,-180,-180,180},
    {360,360,-180,180,180,180,-180,180},{360,360,180,180,-180,180,-180,180},
    {360,360,-180,180,180,180,180,-180},{360,360,-180,-180,180,180,-180,-180}};
    static Gfx commands[8192];static Vtx vertices[2048];static u8 config[16],flags[512];
    void _start(void){
     int scene[]={65,60,19,12,25,0,12},limits[]={-1,0,299,300,400};
     D_800DBE80=flags; D_800B0DF0=config;D_800DBEAC=D_800C35EA=1;
     for(i=0;i<128;i++){
      int view=i%4,k,len;Gfx*end;
      n=0;D_80082FA4=view;D_80082FA0=1+i%2;D_800BE9F0=scene[i%7];D_800C35E8=i%4;D_800BE9C0=D_800DBEAB=i%2;
      config[5]=i%3?255:0x12;config[6]=i%3?255:0x67;config[7]=i%3?255:0xbc;config[9]=i/7%2;
      for(k=0;k<512;k++)flags[k]=(i/9%4<2)?((k+i/9)%2):i/9%2;
      rect[view].perspNorm=0x7878;D_800DBE88[view][i%2]=vertices;
      for(k=0;k<sizeof(vertices);k++)((u8*)vertices)[k]=165;
      for(k=0;k<sizeof(commands);k++)((u8*)commands)[k]=165;
      end=func_15111AF4(commands,1,2,3,i*13%181-90,i*31%361,0,limits[i%5]);
      len=(end-commands)*8;
      for(k=0;k<len/8;k++){
       if(commands[k].words.w1==(u32)&D_80089470)commands[k].words.w1=0x80089470;
       if(commands[k].words.w0>>24==1)commands[k].words.w1+=0x80170000-(u32)vertices;
      }
      io(4,(u8*)&len,4);io(4,(u8*)vertices,8192);io(4,(u8*)commands,len);
     }
     __asm__ volatile("int $0x80"::"a"(1),"b"(0));}
    """

    assert old in s
    with tempfile.TemporaryDirectory() as td:
        exe = td + '/run'
        cmd = ['gcc', opt, '-Wl,--defsym,D_1673=5747', '-m32', '-mstackrealign',
               '-mincoming-stack-boundary=2', '-msse2', '-mfpmath=sse', '-fno-strict-aliasing',
               '-fwrapv', '-fno-stack-protector', '-no-pie', '-nostdlib', '-static', '-fno-builtin',
               '-fno-math-errno', '-Iconker/include', '-Iconker/include/2.0L', '-D_LANGUAGE_C',
               '-DF3DEX_GBI_2', '-D_MIPS_SZLONG=32', '-x', 'c', '-', '-o', exe]
        subprocess.run(cmd, cwd=ROOT, input=s.replace(old, new, 1).encode(), check=True)
        return subprocess.check_output([exe])
