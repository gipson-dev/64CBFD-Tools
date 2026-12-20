"""Actor slot 12. Run owner under WSL, guest with Unicorn, then native under WSL."""
from pathlib import Path
import hashlib
import random
import struct
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
CONKER = ROOT / 'conker'
OUT = CONKER / 'build/game-actor-150528C8-study'
SRC = 'src/game_77AD0.c'
ENTRY = 0x150528C8
ACTOR = 0x12000
STATE = 0x13000
HELPERS = {0x1505A630: 3, 0x150D7790: 1, 0x1504CA60: 0, 0x15058EA4: 6,
           0x150585F0: 1, 0x15056B08: 0, 0x15059140: 0, 0x15052760: 1,
           0x150535F4: 0, 0x1502178C: 2}


def retail(rom, pc, size):
    pos = pc - 0x15000000 + 0x2D4B0
    return rom[pos:pos + size]


def extract(source):
    start = source.index('extern f32 D_80099350,')
    end = source.index('\n}', source.index('void func_150528C8(struct127 *actor)', start)) + 2
    return source[start:end]


def native_order(data, halves, words):
    result = bytearray(data)
    for size, offsets in ((2, halves), (4, words)):
        for i in offsets:
            result[i:i + size] = result[i:i + size][::-1]
    return result


class ActorHeightStudy(unittest.TestCase):
    def test_owner(self):
        from tools.experiments.game_remaining_donor_candidates import compile_owner
        from tools.experiments.game_actor_state_tick_integration import same_functions, elf_slot_offset
        from tools.pad_generated_object import parse_object
        OUT.mkdir(exist_ok=True)
        source = (CONKER / SRC).read_text()
        stub = 's32 func_150528C8() {\n    return 0;\n}'
        old = source.replace(extract(source), stub).replace('void func_150528C8(struct127 *);',
                                                            's32 func_150528C8();')
        old = old.replace('void func_15052760(struct127 *, s16);', 's32 func_15052760();')
        control, _ = compile_owner(ROOT, OUT, old, 'control')
        obj, _ = compile_owner(ROOT, OUT, source, 'trial')
        name = 'func_150528C8'
        self.assertEqual(same_functions(control, obj, (name,)), 57)
        rom = (CONKER / 'conker.us.bin').read_bytes()
        expected = retail(rom, ENTRY, 1576)
        self.assertNotIn(',' + name + ',', (CONKER / 'retail_word_patches.us.csv').read_text())
        for path in (obj, CONKER / ('build/' + SRC + '.o')):
            text, functions, relocs = parse_object(path)
            start = functions[name]['value']
            self.assertEqual(functions[name]['size'], len(expected))
            body = bytearray(text[start:start + len(expected)])
            for offset, refs in relocs.items():
                if start <= offset < start + len(expected):
                    ((kind, symbol),) = refs
                    addr = int(symbol.split('_')[1], 16)
                    add = {'R_MIPS_HI16': (addr + 32768) >> 16, 'R_MIPS_LO16': addr & 65535,
                           'R_MIPS_26': (addr >> 2) & 0x3FFFFFF}[kind]
                    word, = struct.unpack_from('>I', body, offset - start)
                    struct.pack_into('>I', body, offset - start, word + add)
            self.assertEqual(body, expected)
        elf = (CONKER / 'build/conker.us.elf').read_bytes()
        start = elf_slot_offset(elf, ENTRY, len(expected))
        self.assertEqual(elf[start:start + len(expected)], expected)

    def test_guest(self):
        import unicorn as uc
        from unicorn import mips_const as reg
        rom = (CONKER / 'conker.us.bin').read_bytes()
        self.assertEqual(rom[0x22AB04:0x22AB08], struct.pack('>I', ENTRY))
        self.assertNotIn(struct.pack('>I', 0x0C000000 | (ENTRY >> 2 & 0x3FFFFFF)), rom)
        cpu = uc.Uc(uc.UC_ARCH_MIPS, uc.UC_MODE_BIG_ENDIAN | uc.UC_MODE_MIPS32)
        cpu.mem_map(0, 0x100000)
        cpu.mem_map(0x15000000, 0x100000)
        cpu.mem_write(0x1504AB00, retail(rom, 0x1504AB00, 56))
        cpu.mem_write(ENTRY, retail(rom, ENTRY, 1576))
        cpu.mem_write(0x86014, rom[0x22AAD4:0x22AB10])
        pos = 0x22ED64 + 0x99350 - 0x8A2A4
        constants = rom[pos:pos+24]
        cpu.mem_write(0x99350, constants)
        cpu.mem_write(0xD2104, struct.pack('>I', 0x18000))
        cpu.mem_write(0x18004, struct.pack('>I', 0x19000))
        stream = native_order(constants, [], range(0, 24, 4))
        seen = set()

        def helper(machine, pc, size, user):
            seen.add(pc)
            calls.append(pc)
            if pc == 0x1505A630:
                args = [cpu.reg_read(x) for x in (reg.UC_MIPS_REG_F12, reg.UC_MIPS_REG_F14, reg.UC_MIPS_REG_A2)]
                cpu.reg_write(reg.UC_MIPS_REG_V0, (i * 107) & 65535)
            else:
                self.assertEqual(cpu.reg_read(reg.UC_MIPS_REG_A0), ACTOR)
                args = [cpu.reg_read(reg.UC_MIPS_REG_A1 + j) for j in range(min(3, HELPERS[pc]))]
                if pc == 0x15058EA4:
                    args.extend(struct.unpack('>3I', cpu.mem_read(cpu.reg_read(reg.UC_MIPS_REG_SP)+16, 12)))
                if pc == 0x150535F4:
                    cpu.reg_write(reg.UC_MIPS_REG_V0, i & 1)
                if pc == 0x1504CA60:
                    cpu.mem_write(ACTOR+32, struct.pack('>f', (i % 101) - 60))
                if pc == 0x15059140:
                    cpu.mem_write(ACTOR+118, b'\x12\x34')
            stream.extend(struct.pack('<I' + 'I'*len(args), pc, *(x & 0xFFFFFFFF for x in args)))

        for pc in HELPERS:
            cpu.mem_write(pc, bytes.fromhex('03e0000800000000'))
            cpu.hook_add(uc.UC_HOOK_CODE, helper, begin=pc, end=pc)
        rng = random.Random(0x150528C8)
        halves = (118, 122, 548, 556)
        words = (0, 24, 32, 36, 60, 64, 184, 248, 468, 604, 740, 796)
        for i in range(512):
            actor = bytearray(812)
            state = bytearray(428)
            calls = []
            actor[4] = (79, 131, 8, 10, 73, 158, 12)[i % 7]
            actor[101] = i % 2
            actor[260] = (i >> 1) & 1
            actor[292] = actor[319] = actor[546] = 1
            actor[458] = int(i % 5 != 0)
            actor[542] = i % 3
            actor[547] = (3, 14, 0, 1)[i % 4]
            actor[550] = rng.choice([0, 255, 255, 1, 17, 230])
            actor[555] = rng.choice([0, 20, 60, 255])
            actor[593] = (i >> 2) & 1
            struct.pack_into('>I', actor, 0, 14 if i == 1 else 12)
            struct.pack_into('>HH', actor, 118, rng.randrange(65536), 0)
            struct.pack_into('>H', actor, 122, rng.randrange(65536))
            for j in (24, 32, 36, 60, 184):
                struct.pack_into('>f', actor, j, rng.randint(-80, 120))
            for j, x in ((248, 0x20), (468, i % 3), (604, 512 if i == 0 else 0),
                         (740, 345), (796, STATE if i % 6 else 0)):
                struct.pack_into('>I', actor, j, x)
            struct.pack_into('>h', actor, 548, rng.choice([-25, 0, 0, 75]))
            struct.pack_into('>H', actor, 556, i & 8)
            state[117] = i & 255
            struct.pack_into('>H', state, 140, (i & 2) << 12)
            struct.pack_into('>H', state, 300, i % 8)
            path = struct.pack('>16h', 0, 50, 0, 0, 0, 35, 0, 0, 0, -10, 0, 0, 0, 70, 0, 0)
            cpu.mem_write(0x19000, path)
            cpu.mem_write(0xCC2D0+336, struct.pack('>f', 0.25))
            cpu.mem_write(0xCC2D0+295, bytes([255 if i & 2 else 0]))
            cpu.mem_write(0xCC2D0+812+24, struct.pack('>f', 40))
            cpu.mem_write(0xBE9A4, struct.pack('>f', 1.5))
            cpu.mem_write(0xBE9E4, struct.pack('>I', 3))
            cpu.mem_write(0xBE616, bytes([(i >> 2) & 1]))
            cpu.mem_write(0xC3E78, bytes([i % 5]))
            cpu.mem_write(0x8FD90, bytes([255 if i % 3 == 1 else 3]))
            cpu.mem_write(ACTOR, bytes(actor))
            cpu.mem_write(STATE, bytes(state))
            stream.extend(native_order(actor, halves, words))
            stream.extend(native_order(state, (140, 300), ()))
            sp = 0x70000 - (i & 1)*8
            cpu.reg_write(reg.UC_MIPS_REG_SP, sp)
            cpu.reg_write(reg.UC_MIPS_REG_S0, ACTOR)
            stop = 0x1504AB38 if i < 2 else 0x1504AB34
            cpu.emu_start(0x1504AB00, stop, count=1000)
            self.assertEqual(cpu.reg_read(reg.UC_MIPS_REG_PC), stop, i)
            self.assertEqual(cpu.reg_read(reg.UC_MIPS_REG_SP), sp)
            self.assertEqual(cpu.reg_read(reg.UC_MIPS_REG_S0), ACTOR)
            if i < 2:
                self.assertFalse(calls)
                self.assertEqual(cpu.mem_read(ACTOR, 812), actor)
            else:
                self.assertIn(0x15059140, calls)
                bypass = bool(i & 4 and i % 3 != 1 and i % 5 < 3)
                self.assertEqual(0x150535F4 in calls, not bypass)
                self.assertEqual(0x1502178C in calls, bypass or not i & 1)
            stream.extend(native_order(cpu.mem_read(ACTOR, 812), halves, words))
            stream.extend(native_order(cpu.mem_read(STATE, 428), (140, 300), ()))
        self.assertEqual(seen, set(HELPERS))
        OUT.mkdir(exist_ok=True)
        (OUT / 'slot12.bin').write_bytes(stream)
        self.assertEqual(hashlib.sha256(stream).hexdigest(), FIXTURE)

    def test_native(self):
        candidate = extract((CONKER / SRC).read_text())
        path = OUT / 'slot12.bin'
        self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), FIXTURE)
        fixture = path.relative_to(CONKER).as_posix()
        with tempfile.TemporaryDirectory() as td:
            exe = Path(td) / 'height'

            def run(source, opt):
                code = PRELUDE + source + '\n' + HARNESS.replace('FIXTURE_PATH', fixture)
                subprocess.run(['gcc', '-m32', '-D_LANGUAGE_C', '-D_FINALROM', '-DF3DEX_GBI_2',
                                '-D_MIPS_SZLONG=32', '-nostdinc', '-Iinclude', '-Iinclude/2.0L',
                                '-Iinclude/2.0L/PR', '-Iinclude/libc', '-msse2', '-mfpmath=sse',
                                '-ffp-contract=off', '-fno-strict-aliasing', '-ffreestanding', '-nostdlib',
                                '-fno-stack-protector', '-no-pie', '-static', '-O' + str(opt),
                                '-x', 'c', '-', '-o', str(exe)], input=code.encode(), cwd=CONKER, check=True)
                return subprocess.run([str(exe)], timeout=10).returncode

            for opt in (0, 2, 3):
                self.assertEqual(run(candidate, opt), 0, opt)
            for old, new in [('284.0f', '280.0f'), ('(s8)actor->unk22B', 'actor->unk22B'),
                             ('0x7F', '0x3F'), ('-2.5f', '-2.0f'), ('timer->ticks -=', 'timer->ticks +='),
                             ('D_800C3E78 <', 'D_800C3E78 >'), ('actor, heading', 'actor, actor->unk76')]:
                self.assertEqual(candidate.count(old), 1)
                self.assertIn(run(candidate.replace(old, new), 2), range(10, 16), old)


FIXTURE = '5491f0860d19773902ef2632031acc4e39b4acda68e6aa167b98edd107eab508'
PRELUDE = """
#include <ultra64.h>
#include "functions.h"
#include "variables.h"
void func_15052760(struct127 *, s16);
s32 func_15056B08(s32);
void func_150585F0(struct127 *, f32);
s32 func_150535F4(struct127 *);
void func_1502178C(void *, s32, s32);
void func_1504CA60(struct127 *);
"""
HARNESS = r'''asm(".pushsection .rodata\n.balign 4\nfeed_start:\n.incbin \"FIXTURE_PATH\"\nfeed_end:\n.popsection");
extern const u8 feed_start[], feed_end[];
static const u8 *stream;
static __attribute__((noreturn)) void finish(int status) {
    asm volatile("int $0x80"::"a"(1),"b"(status));
    __builtin_unreachable();
}
static void take(void *dst, u32 n) {
    u8 *p = dst;
    if (stream+n>feed_end) finish(99);
    while(n--) *p++=*stream++;
}
static void check(const void *src, u32 n, int code) {
    const u8 *p = src;
    if (stream+n>feed_end) finish(99);
    while(n--) if (*p++!=*stream++) finish(code);
}


_Static_assert(sizeof(struct127)==812 && sizeof(struct126)==428, "o32 actor");
struct127 D_800CC2D0[26], current;
static struct126 state;
static s16 path[16]={0,50,0,0,0,35,0,0,0,-10,0,0,0,70,0,0};
static s32 paths[2];
s32 *D_800D2104=paths;
f32 D_800BE9A4=1.5f;
s32 D_800BE9E4=3;
u8 D_800BE616, D_800C3E78;
s8 D_8008FD90;
f32 D_80099350, D_80099354, D_80099358, D_8009935C, D_80099360, D_80099364;
static u32 i;
static void arg(u32 x){check(&x,4,11);}
static void value(f32 x){check(&x,4,12);}
static void call(void *p, u32 pc){if(p!=&current)finish(10);arg(pc);}
u16 func_1505A630(f32 x,f32 y,s32 z){
    arg(0x1505A630);value(x);value(y);arg(z);return i*107;
}
void func_150D7790(struct127 *p,s32 x){call(p,0x150D7790);arg(x);}
void func_1504CA60(struct127 *p){call(p,0x1504CA60);p->y_velocity=(s32)(i%101)-60;}
void func_15058EA4(struct127 *p,f32 a,f32 b,f32 c,f32 d,f32 e,f32 f){
    call(p,0x15058EA4);value(a);value(b);value(c);value(d);value(e);value(f);
}
void func_150585F0(struct127 *p,f32 a){call(p,0x150585F0);value(a);}
s32 func_15056B08(s32 p){call((void*)p,0x15056B08);return 0;}
void func_15059140(struct127 *p){call(p,0x15059140);p->unk76=0x1234;}
void func_15052760(struct127 *p,s16 a){call(p,0x15052760);arg(a);}
s32 func_150535F4(struct127 *p){call(p,0x150535F4);return i&1;}
void func_1502178C(void *p,s32 a,s32 b){call(p,0x1502178C);arg(a);arg(b);}
__attribute__((force_align_arg_pointer)) void _start(void){
    stream=feed_start;
    take(&D_80099350,4);take(&D_80099354,4);take(&D_80099358,4);
    take(&D_8009935C,4);take(&D_80099360,4);take(&D_80099364,4);
    paths[1]=(s32)path;
    D_800CC2D0[0].y_scale=0.25f;
    D_800CC2D0[1].y_position=40;
    for(i=0;i<512;i++){
        take(&current,812);take(&state,428);
        struct126 *guest=current.unk31C;
        if(guest) current.unk31C=&state;
        D_800CC2D0[0].unk127=i&2 ? 255 : 0;
        D_800BE616=(i>>2)&1;
        D_800C3E78=i%5;
        D_8008FD90=i%3==1 ? -1 : 3;
        if(i>=2)func_150528C8(&current);
        if(current.unk31C!=(guest ? &state : 0))finish(13);
        current.unk31C=guest;
        check(&current,812,14);check(&state,428,15);
    }
    finish(stream==feed_end ? 0 : 99);
}'''
