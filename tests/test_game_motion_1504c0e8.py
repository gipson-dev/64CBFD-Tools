"""Check movement animation selection against US code and native 32-bit execution."""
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
from tools.tests.test_game_projected_packet_draw import native_command


def schedule(raw):
    words = list(struct.unpack('>475I', raw))
    order = list(range(475))
    # The helper can replace actor->unk31C. Only the path returning from
    # it needs to reload v1. The bypass already holds that pointer.
    assert words[118] == 0x11C00011
    assert words[138] == 0x8C83031C and words[141] == 0x3C014080
    words[118] += 1
    order[136:142] = [138, 136, 137, 139, 141, 140]
    return struct.pack('>475I', *(words[i] for i in order)), order


ENTRY, END = 0x1504C0E8, 0x151FFFF0
ACTOR, STATE, NEXT, PAD, STACK = 0x100000, 0x101000, 0x102000, 0x103000, 0x180000
FORCED, SPECIAL, IDLE, CROUCH, PLAY = 0x15064A14, 0x15064B94, 0x1504C078, 0x1504C0B8, 0x1505E650


def cases():
    for i in range(768):
        path = i % 32
        speed = [0, 1, 2, 5, 7, 12, 19, 24][i // 32 % 8]
        demand = [0, 3, 22][i // 256]
        turn = [-30, -29, 29, 30, 222, -243][i % 6]
        target = 0 if i % 5 else -130
        buttons = 8192 if path in (2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12) else 0
        special = int(path in (11, 12, 13, 14))
        mode = {9: 1, 15: 129, 16: 2}.get(path, 0)
        yield [turn, target, speed, demand, buttons, special, mode, path]


def replay(code, rom, coverage):
    from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE
    from unicorn import mips_const as r

    cpu = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
    cpu.mem_map(0, 0x200000)
    cpu.mem_map(0x15000000, 0x200000)
    cpu.mem_write(ENTRY, code)
    pos = 0x2275E0 + 0x991DC - 0x82B20
    cpu.mem_write(0x991DC, rom[pos:pos+40])

    def put(addr, value, fmt='I'):
        cpu.mem_write(addr, struct.pack('>' + fmt, value))

    def get(addr, width=4):
        return int.from_bytes(cpu.mem_read(addr, width), 'big')

    def hook(u, pc, size, data):
        if ENTRY <= pc < ENTRY + len(code):
            coverage.add(pc)
            return
        assert u.reg_read(r.UC_MIPS_REG_SP) == STACK - 64
        assert u.reg_read(r.UC_MIPS_REG_A0) == ACTOR
        args = [u.reg_read(r.UC_MIPS_REG_A1+j) for j in range(3)]
        events.append(pc)
        result = 0
        if pc == SPECIAL:
            events.extend(args + [get(STACK-48)])
            result = int(path == 13)
            if path in (11, 14):
                put(ACTOR+0x31C, NEXT)
        elif pc == PLAY:
            events.extend(args + [get(STACK-48+4*j) for j in range(3)])
        elif pc == IDLE:
            result = 999
        elif pc == CROUCH:
            result = 27
        else:
            assert pc == FORCED
        u.reg_write(r.UC_MIPS_REG_V0, result)
        u.reg_write(r.UC_MIPS_REG_PC, u.reg_read(r.UC_MIPS_REG_RA))

    cpu.hook_add(UC_HOOK_CODE, hook)
    put(0xCC284, PAD)
    put(0xD1550, 1.0, 'f')
    put(0xCC2B4, 4.0, 'f')
    for turn, target, speed, demand, buttons, special, mode, path in cases():
        events = []
        cpu.mem_write(ACTOR, bytes(0x3000))
        put(ACTOR+0x31C, STATE)
        put(PAD, buttons, 'H')
        put(0xCC2B2, target, 'h')
        put(0xCC2B1, path == 8, 'B')
        put(0xCC27C, path == 24, 'B')
        put(0xCC2BC, 1)
        put(0xBE9F0, 4 if path == 25 else 0)
        put(STATE+18, turn, 'h')
        put(NEXT+78, 1, 'B')
        put(ACTOR+60, speed, 'f')
        put(ACTOR+68, 7 if path in (6, 7, 10) else 0, 'f')
        put(ACTOR+40, 70 if path == 22 else 0, 'f')
        put(ACTOR+0x118, 5 if path == 21 else -10000, 'f')
        put(ACTOR+0x84, 33, 'H')
        for offset, value in [(4, 128 if path == 23 else 0), (0x65, path == 1),
                              (0x81, path == 2), (0x104, path == 3), (0xAD, path == 4),
                              (0x83, path == 5), (0x100, 255), (0x13C, 100 if path == 26 else 0)]:
            put(ACTOR+offset, value, 'B')
        for offset, value in [(0x4E, mode), (0x6B, path == 0), (0x37, path == 7),
                              (0x78, path == 10), (0x4A, path == 17), (0x4B, path == 18),
                              (0x11A, 3 if path == 19 else int(path == 20)),
                              (0x47, path == 27), (0x33, path == 28), (0x1A, path == 29),
                              (9, path == 30), (0x17, path == 31)]:
            put(STATE+offset, value, 'B')
        bits = struct.unpack('>I', struct.pack('>f', demand))[0]
        for j, value in enumerate((ACTOR, special, bits)):
            cpu.reg_write(r.UC_MIPS_REG_A0+j, value)
        cpu.reg_write(r.UC_MIPS_REG_SP, STACK)
        cpu.reg_write(r.UC_MIPS_REG_RA, END)
        cpu.emu_start(ENTRY, END, count=700)
        assert cpu.reg_read(r.UC_MIPS_REG_PC) == END and cpu.reg_read(r.UC_MIPS_REG_SP) == STACK
        values = [len(events), *events, get(0xCC2BC), get(STATE+18, 2), get(ACTOR+0x31C) == NEXT]
        values.extend(get(ACTOR+j, 1) for j in (0x80, 0x83, 0x89, 0xAA, 0x100))
        for state in (STATE, NEXT):
            values.extend([get(state+4), get(state+0x37, 1)])
        yield struct.pack('<%dI' % len(values), *values), cpu.mem_read(ACTOR, 0x3000)


HEAD = r"""
#include <ultra64.h>
#include "structs.h"
f32 D_800991DC=.4f, D_800991E0=.6f, D_800991E4=.2f, D_800991E8=.3f;
f32 D_800991EC=-10000, D_800991F0=.2f, D_800991F4=.8f, D_800991F8=.3f;
f32 D_800991FC=.1f, D_80099200=2.6f, D_800D1550[]={1}, D_800CC2B4=4;
s32 D_800BE9F0, D_800CC284, D_800CC2BC;
s16 D_800CC2B2;
u8 D_800CC27C, D_800CC2B1;
static struct127 actor;
static struct126 state, next;
static u16 buttons;
static int path, bad;
static u32 trace[768*32], n;
static void put(u32 v) { trace[n++] = v; }
static void putf(f32 f) { union {f32 f; u32 u;} v={f}; put(v.u); }
void func_15064A14(struct127 *p) { bad |= p != &actor; put(0x15064A14); }
s32 func_15064B94(struct127 *p, f32 a, f32 b, s32 flag, f32 speed) {
    bad |= p != &actor;
    put(0x15064B94); putf(a); putf(b); put(flag); putf(speed);
    if (path == 11 || path == 14) p->unk31C=&next;
    return path == 13;
}
s32 func_1504C078(void) { put(0x1504C078); return 999; }
s32 func_1504C0B8(void) { put(0x1504C0B8); return 27; }
void func_1505E650(struct127 *p, u16 id, f32 rate, f32 blend, f32 start, f32 end, s32 flag) {
    bad |= p != &actor;
    put(0x1505E650); put(id); putf(rate); putf(blend); putf(start); putf(end); put(flag);
}
"""

TAIL = r"""
static void clear(void *p, int len) {
    volatile u8 *b=p;
    while (len--) *b++=0;
}
void _start(void) {
    for (int i=0; i<768; i++) {
        const int *v=inputs[i];
        int begin=n++;
        clear(&actor,sizeof actor); clear(&state,sizeof state); clear(&next,sizeof next);
        actor.unk31C=&state;
        state.unk12=v[0]; D_800CC2B2=v[1]; actor.xz_velocity=v[2];
        buttons=v[4]; D_800CC284=(s32)&buttons; state.unk4E=v[6]; path=v[7];
        D_800CC2B1=path==8; D_800CC27C=path==24; D_800CC2BC=1;
        D_800BE9F0=path==25 ? 4:0;
        next.unk4E=1;
        actor.unk44=(path==6 || path==7 || path==10) ? 7:0;
        actor.unk28=path==22 ? 70:0;
        actor.unk118=path==21 ? 5:-10000;
        actor.unk84.uh=33; actor.id=path==23 ? 128:0;
        actor.unk65=path==1; actor.unk81=path==2; actor.stunned=path==3;
        actor.in_water=path==4; actor.unk83=path==5; actor.unk100=255;
        actor.unk13C=path==26 ? 100:0;
        state.unk6B=path==0; state.pad37=path==7; state.unk78=path==10;
        state.chased=path==17; state.chasing=path==18;
        state.unk11A=path==19 ? 3:path==20;
        *(s16 *)&state.pad45[1]=path==27; *(u16 *)state.pad32=path==28;
        state.pad1A[0]=path==29; state.unk8=path==30; state.pad17[0]=path==31;
        func_1504C0E8(&actor,v[5],v[3]);
        trace[begin]=n-begin-1;
        put(D_800CC2BC); put((u16)state.unk12); put(actor.unk31C==&next);
        put(actor.unk80); put(actor.unk83); put(actor.disable_run); put(actor.unkAA); put(actor.unk100);
        put(*(u32 *)&state.pad0[4]); put(state.pad37);
        put(*(u32 *)&next.pad0[4]); put(next.pad37);
    }
    int written;
    asm volatile("int $0x80":"=a"(written):"a"(4),"b"(1),"c"(trace),"d"(4*n):"memory");
    asm volatile("int $0x80"::"a"(1),"b"(bad || (u32)written!=4*n));
    __builtin_unreachable();
}
"""

def native(body, opt):
    rows = ','.join('{' + ','.join(map(str, v)) + '}' for v in cases())
    inputs = 'static const int inputs[][8]={' + rows + '};'
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / 'motion.c'
        exe = path.with_suffix('')
        path.write_text(HEAD + body + inputs + TAIL)
        command = native_command(opt, False) + ['-fno-strict-aliasing', '-fwrapv', '-mstackrealign',
                                               str(path), '-o', str(exe)]
        result = subprocess.run(command, capture_output=True, cwd=Path(__file__).resolve().parents[2])
        if result.returncode:
            raise RuntimeError(result.stderr.decode()[-1500:])
        return subprocess.check_output([str(exe)])


FN = 'func_1504C0E8'
ROOT = Path(__file__).resolve().parents[2]

C = ROOT / 'conker'


class MotionTest(unittest.TestCase):
    project = C
    image = C / 'build/conker.us.elf'

    @classmethod
    def setUpClass(cls):
        cls.source = (cls.project / 'src/game_77AD0.c').read_text()
        cls.rom = (C / 'conker.us.bin').read_bytes()
        cls.gold = cls.rom[0x79598:0x79D04]
        cls.elf = cls.image.read_bytes()
        recipe = subprocess.check_output(
            ['make', '--no-print-directory', '-Bn', 'build/src/game_77AD0.c.o'],
            cwd=C, text=True)
        cmd, = [shlex.split(row) for row in recipe.replace('\\\n', ' ').splitlines()
                if row.startswith('../ido/') and row.endswith('src/game_77AD0.c')
                and '-Wo,-loopunroll,0' not in row]
        with tempfile.TemporaryDirectory(dir=C / 'build') as tmp:
            src = Path(tmp) / 'motion.c'
            src.write_text(cls.source)
            obj = src.with_suffix('.o')
            subprocess.run([*cmd[:-2], obj.relative_to(C), src.relative_to(C)],
                           cwd=C, check=True, capture_output=True)
            raw, refs = payload(obj, FN)
        symbols = {n: r[1] for _, n, r, _ in symbol_rows(cls.elf) if n}
        cls.raw = struct.pack('>475I', *bound_blob(raw, refs, symbols))


    def test_schedule_and_calls(self):
        self.assertEqual(hashlib.sha256(self.raw).hexdigest(),
                         'bb6fd48977576722a19581f08c01c6e30ac4daba4ea38033a2fd39c0d987731f')
        self.assertEqual(schedule(self.raw)[0], self.gold)
        ledger = (self.project / 'retail_word_patches.us.csv').read_text()
        self.assertEqual(ledger.count(',' + FN + ','), 6)
        for pc, size in ((ENTRY, 1900), (0x1504C078, 64), (0x1504C0B8, 48)):
            off = elf_slot_offset(self.elf, pc, size)
            start = pc - 0x15000000 + 0x2D4B0
            self.assertEqual(self.elf[off:off + size], self.rom[start:start + size])
        jal = struct.pack('>I', 0x0C000000 | ((ENTRY >> 2) & 0x03FFFFFF))
        self.assertEqual([i + 0x15000000 - 0x2D4B0 for i in range(0x2D4B0, 0x21D1B0, 4)
                          if self.rom[i:i+4] == jal], [0x15051148])


    def test_guest_and_native(self):
        trace = bytearray()
        seen = set()
        for index, (gold, actual) in enumerate(zip(replay(self.gold, self.rom, seen),
                                                   replay(self.raw, self.rom, set()), strict=True)):
            self.assertEqual(gold, actual, index)
            trace.extend(gold[0])
        self.assertEqual(index + 1, 768)
        # IDO leaves duplicate loads and moves after unconditional branches.
        skipped = {i for i in range(475) if ENTRY + i*4 not in seen}
        self.assertEqual(skipped, {49, 196, 210, 254, 275, 298, 318, 424, 444})
        for i in skipped:
            self.assertEqual(self.gold[4*i-8:4*i-6], b'\x10\x00')
        body = self.source[self.source.index('void func_1504C0E8(struct127 *actor'):
                           self.source.index('void func_1504C854(')]
        for opt in ('-O0', '-O2'):
            self.assertTrue(native(body, opt) == trace, opt)
        for old, new in (('>= -29', '> -29'), ('speed > 14.0f', 'speed > 30.0f'),
                         ('rate = 1.5f', 'rate = 1.0f'), ('actor->disable_run = 8', 'actor->disable_run = 7')):
            self.assertTrue(native(body.replace(old, new), '-O2') != trace, old)
