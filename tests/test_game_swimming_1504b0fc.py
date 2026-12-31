"""Verify the swimming update against US code and controlled native traces."""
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
    words = struct.unpack('>591I', raw)
    order = list(range(591))
    order[53], order[59] = 59, 53
    order[58], order[60] = 60, 58
    order[84:115] = [*range(85, 115), 84]
    order[461:465] = [463, 461, 464, 462]
    order[564:566] = [565, 564]
    out = []
    for i, j in enumerate(order):
        w = words[j]
        if i == 91:
            w += 1
        if i == 8:
            w -= 1 << 11
        if i in (26, 33, 65):
            w -= 1 << 16
        if i in (61, 93, 104):
            w -= 1 << (16 if i == 104 else 21)
        if i in (58, 60):
            w ^= (6 ^ 8) << (11 if i == 58 else 16)
        if i in (120, 125):
            w ^= (12 ^ 14) << 16
        if i < 401 and w >> 21 == 0x230:
            for shift in (6, 11, 16):
                if (w >> shift) & 31 in (12, 14):
                    w ^= 2 << shift
        if i in (256, 258, 299):
            w += 1 << (16 if i == 256 else 21)
        if i == 468:
            w ^= (10 ^ 12) * 0x10800
        if i in (514, 518):
            w -= 1 << 16
        if i in (518, 521):
            w -= 1 << 21
        out.append(w)
    return struct.pack('>591I', *out), order


ENTRY, END = 0x1504B0FC, 0x151FFFF0
FN = 'func_1504B0FC'
ACTOR, STATE, PAD, SP = 0x100000, 0x101000, 0x102000, 0x180000


def cases():
    import random
    pick = random.Random(0x1504B0FC).choice
    for i in range(1024):
        yield [pick([1]*10+[0, 100]), pick([1, 3, 8]), pick([0, 1, 2, 3, 4, 5]),
               pick([0, 0, 0, 1]), pick([0, 0, 34, 40, 610]), pick([0]*14+[-10000]),
               pick([-300, -236, -234, -135, -100, -50, -39, 10]), pick([3, 11, 40]),
               pick([0, 31, 721, 1440, 1499, 1501, 1560, 65535]), pick([-100, 5]),
               pick([0, 0, 1]), pick([0, 0, 0, 1]), pick([-1, 0, 101]), pick([0, 1]),
               pick([-80, -25, 0, 10, 80]), pick([-80, 0, 11, 80]), pick([-92, 0, 15, 92]),
               pick([0, 2, 3]), pick([0, 1]), pick([-1, 1, 65]), pick([-2, 0, 2]),
               pick([0, 0, 1]), pick([-90, 7]), pick([6, 19]), pick([0, 1])]


def replay(code, rom, seed_pitch=True):
    from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE
    from unicorn import mips_const as r
    cpu = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
    cpu.mem_map(0, 0x200000)
    cpu.mem_map(0x15000000, 0x200000)
    cpu.mem_write(ENTRY, code)
    pos = 0x2275E0 + 0x991B4 - 0x82B20
    cpu.mem_write(0x991B4, rom[pos:pos+32])

    def put(addr, val, fmt='I'):
        cpu.mem_write(addr, struct.pack('>'+fmt, val))

    def get(addr, width=4):
        return int.from_bytes(cpu.mem_read(addr, width), 'big')

    def hook(u, pc, size, data):
        a, b, c, e = (u.reg_read(r.UC_MIPS_REG_A0+j) for j in range(4))
        if pc == 0x15060A30:
            assert b == ACTOR
            trace.append(a)
        elif pc == 0x1510F820:
            assert (a, b) == (0x1234, ACTOR+396)
            for ptr in (c, e, get(SP-104)):
                put(ptr, 0)
            put(get(SP-100), 12, 'f')
            put(get(SP-96), -13, 'f')
            trace.append(10)
        else:
            assert a == ACTOR
            if pc == 0x1505210C:
                assert (b, c, get(SP-104)) == (0x41400000, 0xc1500000, 0x43340000)
                put(e, v[22], 'f')
                trace.append(11)
            elif pc == 0x1507CD64:
                trace.append(b)
            else:
                trace.append(1 if pc == 0x15052408 else 2)

    for pc in (0x15052408, 0x15059444, 0x15060A30, 0x1507CD64, 0x1510F820, 0x1505210C):
        put(pc, 0x03E00008)
        cpu.hook_add(UC_HOOK_CODE, hook, begin=pc, end=pc)
    put(END, 0xE7A00000)  # swc1 f0,0(sp)
    put(END+4, 0x10000001)
    for v in cases():
        trace = []
        cpu.mem_write(ACTOR, bytes(0x3000))
        put(0xCC284, PAD)
        put(0xCC264, 130, 'h')
        put(0xBE9E4, v[1])
        put(0xD1550, v[1], 'f')
        put(ACTOR+0x31C, STATE)
        put(ACTOR+0x188, 0x1234)
        for off, val in [(0xAD, v[0]), (0x1CA, v[2]), (0x104, v[3]), (0x110, 8)]:
            put(ACTOR+off, val, 'B')
        for off, val in [(0x84, v[4]), (0xB2, v[8]), (0x1A6, v[9]), (0x76, 200)]:
            put(ACTOR+off, val & 65535, 'H')
        for off, val in [(0x118, v[5]), (24, v[6]), (40, v[7]), (184, v[16]), (32, v[19]),
                         (36, v[20]), (60, v[23]), (192, 9), (48, -55)]:
            put(ACTOR+off, val, 'f')
        put(STATE+28, v[17], 'f')
        put(STATE+104, 9, 'H')
        for off, j in [(32, 10), (33, 11), (34, 12), (0x120, 13), (0x95, 18), (0x198, 21)]:
            put(STATE+off, v[j], 'b')
        put(PAD+2, v[14], 'b')
        put(PAD+3, v[15], 'b')
        # Retail leaves this slot untouched on non-swim entry. Model the host fallback.
        put(SP-8, v[16] if seed_pitch else -19, 'f')
        cpu.reg_write(r.UC_MIPS_REG_A0, ACTOR)
        cpu.reg_write(r.UC_MIPS_REG_A1, 0x3F000000)
        cpu.reg_write(r.UC_MIPS_REG_RA, END)
        cpu.reg_write(r.UC_MIPS_REG_SP, SP)
        cpu.emu_start(ENTRY, END+12, count=1200)
        assert cpu.reg_read(r.UC_MIPS_REG_PC) == END+12 and cpu.reg_read(r.UC_MIPS_REG_SP) == SP
        trace.extend([get(SP), get(STATE+28), get(STATE+104, 2)])
        trace.extend(get(ACTOR+j) for j in (24, 32, 36, 60, 184, 188, 0x1CC))
        trace.extend(get(ACTOR+j, 2) for j in (0x76, 0xB2))
        trace.extend(get(ACTOR+j, 1) for j in (0x7E, 0x80, 0xAD, 0x110, 0x1CA))
        yield struct.pack('<%dI' % len(trace), *trace)


HARNESS = r"""
static struct127 actor;
static struct126 state;
static s8 pad[6];
static int limit;
static u32 trace[1024*32], n;
static void put(u32 v) { trace[n++]=v; }
static void putf(float v) { union {float f; u32 w;} x={v}; put(x.w); }
f32 D_800991B4=-10000, D_800991B8=.002997f, D_800991BC=.05f, D_800991C0=.65f;
f32 D_800991C4=.2f, D_800991C8=2.7f, D_800991CC=-2.7f, D_800991D0=-10000;
f32 D_800D1550[1];
s16 D_800CC264=130;
s32 D_800CC284=(s32)pad, D_800BE9E4;
void func_15052408(struct127 *p) { put(1); }
void func_15059444(struct127 *p) { put(2); }
void func_15060A30(s32 id, struct127 *p) { put(id); }
s32 func_1507CD64(struct127 *p,s32 id) { put(id); return 0; }
void func_1510F820(void *a,void *b,float *x,float *y,float *z,float *yaw,float *pitch) {
    put(10); *x=*y=*z=0; *yaw=12; *pitch=-13;
}
f32 func_1505210C(struct127 *p,f32 yaw,f32 pitch,f32 *out,f32 max) {
    put(11); *out=limit; return 0;
}
void _start(void) {
    for (unsigned i=0;i<sizeof(rows)/sizeof(rows[0]);i++) {
        const int *v=rows[i];
        for(unsigned j=0;j<sizeof(actor);j++) ((u8 *)&actor)[j]=0;
        for(unsigned j=0;j<sizeof(state);j++) ((u8 *)&state)[j]=0;
        actor.unk31C=&state; actor.pad188=0x1234; actor.unk110=8; actor.unk76=200;
        actor.target_speed=9; actor.old_y_position=-55; state.unk68=9;
        actor.in_water=v[0]; D_800BE9E4=v[1]; D_800D1550[0]=v[1];
        actor.health=v[2]; actor.stunned=v[3]; actor.unk84.uh=v[4]; actor.unk118=v[5];
        actor.y_position=v[6]; actor.unk28=v[7]; actor.unkB2=v[8]; actor.unk1A6=v[9];
        state.pad20[0]=v[10]; state.pad20[1]=v[11]; state.pad20[2]=v[12]; state.unk120=v[13];
        pad[2]=v[14]; pad[3]=v[15]; actor.unkB8=v[16]; state.unk1C=v[17]; state.unk95=v[18];
        actor.y_velocity=v[19]; actor.gravity=v[20]; state.unk198=v[21]; limit=v[22];
        actor.xz_velocity=v[23];
        putf(func_1504B0FC(&actor,.5f));
        putf(state.unk1C); put(state.unk68); putf(actor.y_position);
        putf(actor.y_velocity); putf(actor.gravity); putf(actor.xz_velocity);
        putf(actor.unkB8); putf(actor.swimPitchDelta); putf(actor.unk1CC);
        put(actor.unk76); put(actor.unkB2); put(actor.unk7E); put(actor.unk80);
        put(actor.in_water); put(actor.unk110); put(actor.health);
    }
    int written;
    asm volatile("int $0x80":"=a"(written):"a"(4),"b"(1),"c"(trace),"d"(4*n):"memory");
    asm volatile("int $0x80"::"a"(1),"b"((u32)written!=4*n));
    __builtin_unreachable();
}
"""


def native(source, project, opt):
    from tools.tests.test_game_projected_packet_draw import native_command
    data = ',\n'.join('{' + ','.join(map(str, v)) + '}' for v in cases())
    with tempfile.TemporaryDirectory() as tmp:
        c = Path(tmp) / 'swim.c'
        prefix = '#include <ultra64.h>\n#include "structs.h"\n'
        prefix += 'static const int rows[][25]={' + data + '};\n'
        prefix += 'f32 func_1504B0FC(struct127 *, f32);\n'
        body = source[source.index('/* Update swimming'):source.index(
            '\n}', source.index('/* Update swimming'))+2]
        c.write_text(prefix + HARNESS + body.replace('fabsf(', '__builtin_fabsf('))
        exe = c.with_suffix('')
        subprocess.run([*native_command(opt), '-iquote', project / 'include', c, '-o', exe],
                       cwd=ROOT, check=True)
        return subprocess.check_output([exe])


ROOT = Path(__file__).resolve().parents[2]

C = ROOT / 'conker'


class SwimmingTest(unittest.TestCase):
    project = C
    image = C / 'build/conker.us.elf'

    @classmethod
    def setUpClass(cls):
        cls.source = (cls.project / 'src/game_77AD0.c').read_text()
        cls.rom = (C / 'conker.us.bin').read_bytes()
        cls.gold = cls.rom[0x785AC:0x78EE8]
        cls.elf = cls.image.read_bytes()
        recipe = subprocess.check_output(
            ['make', '--no-print-directory', '-Bn', 'build/src/game_77AD0.c.o'],
            cwd=C, text=True)
        target = 'build/src/game_77AD0.c.o'
        selected = target + '.input.compact'
        actor = 'func_1504BE2C'
        symbols = {n: r[1] for _, n, r, _ in symbol_rows(cls.elf) if n}
        commands = [shlex.split(row) for row in recipe.splitlines() if row.startswith('../ido/')]
        with (C / 'retail_word_patches.us.csv').open(newline='') as ledger:
            rows = list(csv.DictReader(ledger))
        with tempfile.TemporaryDirectory() as tmp:
            preprocess, = [row.split(' > ')[0] for row in recipe.splitlines()
                           if row.endswith(' > build/src/game_77AD0.c')]
            source = Path(tmp) / 'game_77AD0.c'
            source.write_bytes(subprocess.check_output(shlex.split(preprocess), cwd=C))

            def compile_unit(output):
                cmd, = [cmd for cmd in commands if cmd[-2] == output]
                assert ('-Wo,-noprecolor,-nordstore' in cmd) == (output == selected)
                obj = Path(tmp) / Path(output).name
                subprocess.run([*cmd[:-2], obj, source], cwd=C, check=True, capture_output=True)
                return obj

            primary = compile_unit(target + '.compact')
            cls.primary = struct.pack('>591I', *bound_blob(*payload(primary, FN), symbols))
            obj = compile_unit(selected)
            cls.streams = {}
            for name, words, sites, count in [(FN, 591, 41, 40), (actor, 147, 14, 55)]:
                assert f'--function-object {name}={selected}' in recipe
                raw, refs = payload(obj, name)
                fitted, bindings = payload(C / target, name)
                assert len(raw) == len(fitted) == words * 4
                assert len(refs) == len(bindings) == sites
                def reloc(table, offset):
                    return '|'.join(f'{kind}:{label}' for kind, label in table.get(offset, ())) or '-'

                changes = []
                for offset in range(0, len(raw), 4):
                    before = struct.unpack_from('>I', raw, offset)[0]
                    after = struct.unpack_from('>I', fitted, offset)[0]
                    old, new = reloc(refs, offset), reloc(bindings, offset)
                    if before != after or old != new:
                        changes.append((offset, before, after, old, new))
                guards = [r for r in rows if r['function'] == name]
                assert len(guards) == count
                assert all(not r['insert_after'] and r['omit'] == 'false' for r in guards)
                assert changes == [(int(r['offset'], 0), int(r['expected'], 0),
                                    int(r['replacement'], 0), r['expected_relocations'],
                                    r['replacement_relocations']) for r in guards]
                addr = int(name[5:], 16)
                assert symbols[name] == addr
                start = elf_slot_offset(cls.elf, addr, len(raw))
                off = addr - 0x15000000 + 0x2D4B0
                gold = cls.rom[off:off+len(raw)]
                assert gold == cls.elf[start:start+len(raw)]
                assert gold == struct.pack(f'>{words}I', *bound_blob(fitted, bindings, symbols))
                cls.streams[name] = (bound_blob(raw, refs, symbols), struct.unpack(f'>{words}I', gold))
        cls.raw = struct.pack('>591I', *cls.streams[FN][0])

    def test_actor_input_phase(self):
        from tools.tests import game_actor_state_1504be2c_oracle as guest

        selected, retail = self.streams['func_1504BE2C']
        at = elf_slot_offset(self.elf, 0x1504E000, 120)
        self.assertEqual(self.elf[at:at+120], self.rom[0x7B4B0:0x7B528])
        self.assertEqual(struct.unpack_from('>I', self.rom, 0x7B510)[0], 0x0C000000 | (guest.ENTRY >> 2 & 0x3FFFFFF))
        fitted, refs = payload(C / 'build/src/game_77AD0.c.o', 'func_1504BE2C')
        linked = bound_blob(fitted, refs, guest.SYMS)
        for words in (selected, retail):
            for count, case in enumerate(guest.cases(), 1):
                machine = guest.Oracle(words, guest.fixture(case), case)
                machine.run()
                guest.check(machine, case)
            self.assertEqual(count, 909)

        # The real caller uses separate slots. Deliberately alias the magnitude
        # with the incoming a1 home to expose the raw argument-save timing.
        case = guest.replace(guest.Case(), magptr=guest.STACK + 4)
        initial = guest.fixture(case)
        guest.put(initial, guest.STACK + 4, guest.bits(9.0))
        def alias_result(words):
            machine = guest.Oracle(words, dict(initial), case)
            machine.run()
            return guest.public(machine.memory)

        self.assertEqual(alias_result(linked), alias_result(retail))
        self.assertNotEqual(alias_result(selected), alias_result(retail))

    def test_schedule_and_callers(self):
        self.assertEqual(hashlib.sha256(self.primary).hexdigest(),
                         '7d1472addea8c90cb974d206ef3b83e4398eec5008f17a16f8654d421cda6e71')
        self.assertEqual(schedule(self.primary)[0], self.gold)
        start = elf_slot_offset(self.elf, ENTRY, 2364)
        self.assertEqual(self.elf[start:start+2364], self.gold)
        jal = 0x0C000000 | ((ENTRY >> 2) & 0x3ffffff)
        self.assertEqual(self.rom.count(struct.pack('>I', jal)), 2)
        for pc in (0x7B630, 0x7C400):
            self.assertEqual(struct.unpack_from('>3I', self.rom, pc-4),
                             (0x44056000, jal, 0x02002025))

    def test_pitch_slot(self):
        normal = list(replay(self.gold, self.rom))
        alternate = list(replay(self.gold, self.rom, False))
        self.assertEqual(alternate, list(replay(self.raw, self.rom, False)))
        changed = [v[0] for v, a, b in zip(cases(), normal, alternate) if a != b]
        self.assertEqual(set(changed), {0, 100})

    def test_traces(self):
        gold = b''.join(replay(self.gold, self.rom))
        self.assertEqual(b''.join(replay(self.raw, self.rom)), gold)
        for opt in ('-O0', '-O2'):
            result = native(self.source, self.project, opt)
            self.assertEqual(hashlib.sha256(result).digest(), hashlib.sha256(gold).digest())
        for old, new in [('value - 60', 'value - 59'), ('2.25f', '2.0f'),
                         ('+= D_800991BC', '+= 0.0f')]:
            self.assertNotEqual(native(self.source.replace(old, new), self.project, '-O2'), gold)
