"""Compare the three script effect presets with the original US callbacks."""
import re
import shlex
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.experiments.game_actor_classifier_candidates import sections
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.test_game_channel_dispatch import array
from tools.tests.test_game_image_grid import GridGuest
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_random_curve_record import START

ROOT = Path(__file__).resolve().parents[2]
C = ROOT/'conker'
PRESETS = ((9, 0x1506F1A8, 223, 12), (12, 0x1506F54C, 221, 13), (73, 0x15070898, 224, 9))
ACTOR, TABLE, CREATE = 0x201000, 0x80086150, 0x151994B8
POOL, END = 0x80099DAC, 0x80099F2C
IDS = (0, 1, 63, 127, 128, 199, 254, 255)


def offset(addr):
    return addr-0x15000000+0x2D4B0


class PresetGuest(GridGuest):
    def simulate(self, code, pool, command, entry, owner_id, result):
        self.memory.update(enumerate(pool, POOL))
        self.put(0x800D154C, ACTOR, 4)
        self.put(ACTOR+0x3B, owner_id, 1)
        self.r[4] = command
        self.writes.clear()
        sp = self.STACK-312
        start = sp+28
        pc = 0
        while pc < len(code):
            w = code[pc]
            if w >> 26 == 3:
                assert 0x10000000 | (w & 0x3FFFFFF)*4 == CREATE
                self.r[31] = entry+pc*4+8
                self.execute(code[pc+1])
                assert self.r[29] == sp and self.r[4:8] == [0, start, 255, 0]
                assert self.get(self.STACK, 4) == command
                fields = sorted((a-start, n, self.get(a, n)) for a, n in self.writes
                                if start <= a < self.STACK)
                assert len(fields) == len(set(x for x, _, _ in fields)) == 89
                self.events.append(fields)
                for i in (*range(1, 16), 24, 25):
                    self.r[i] = 0xBAAD0000+i
                self.r[2] = result
                pc += 2
            elif w == 0x03E00008:
                assert pc+2 == len(code)
                self.execute(code[pc+1])
                break
            else:
                self.execute(w)
                pc += 1
        else:
            raise AssertionError('missing return')
        assert len(self.events) == 1 and self.r[2] == result
        assert all((a, n) in ((sp+20, 4), (self.STACK, 4)) or start <= a <= self.STACK-n
                   for a, n in self.writes)
        assert self.r[16:24]+self.r[28:] == self.before[16:24]+self.before[28:]
        assert self.f[20:] == self.saved
        return self.events[0]


class ScriptPresetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.elf = (C/'build/conker.us.elf').read_bytes()
        cls.rom = (C/'conker.us.bin').read_bytes()
        pos = elf_slot_offset(cls.elf, POOL, END-POOL)
        cls.pool = cls.elf[pos:pos+END-POOL]
        src = (C/'src/game_981E0.c').read_text()
        start = src.index('extern f32 D_80099DAC')
        end = src.index('\n}', src.index('void func_1506F1A8(s32 unusedOpcode)')) + 2
        parts = [(C/'include/game/script_effect_preset.h').read_text(), src[start:end]]
        for matrix in (13, 9):
            unit = (C/f'src/game/script_effect_matrix{matrix}.c').read_text()
            parts.append(unit[unit.index('extern f32 '):])
        cls.fragment = '\n'.join(parts)

    def test_literal_bindings(self):
        obj = Path('build/src/game_981E0.c.o')
        dry = subprocess.check_output(['make', '-nB', obj], cwd=C, text=True)
        with tempfile.TemporaryDirectory(dir=C/'build') as temp:
            for matrix, name, base, size, count in (
                    (13, 'func_1506F54C', 0x80099E24, 8, 61),
                    (9, 'func_15070898', 0x80099EAC, 16, 67)):
                unit = f'script_effect_matrix{matrix}.c'
                cmd, = [shlex.split(part) for line in dry.splitlines() for part in line.split(' && ')
                        if part.startswith('../ido/') and unit in part]
                raw = Path(temp)/'preset.o'
                cmd[cmd.index('-o')+1] = raw.relative_to(C).as_posix()
                subprocess.run(cmd, cwd=C, check=True)
                body, refs = payload(raw, name)
                padded, bindings = payload(C/obj, name)
                self.assertEqual(body, padded)
                self.assertEqual(len(refs), count)
                translated = {i: [(k, f'D_{base:08X}' if s == '.rodata' else s) for k, s in rows]
                              for i, rows in refs.items()}
                self.assertEqual(list(translated.items()), list(bindings.items()))
                pool = sections(raw)['.rodata'][1][:size]
                self.assertEqual(pool, self.pool[base-POOL:base-POOL+size])
                off = base-0x7FE5B540
                self.assertEqual(pool, self.rom[off:off+size])

    def test_linked(self):
        syms = {n: r[1] for _, n, r, _ in symbol_rows(self.elf) if n}
        self.assertEqual(syms['D_80086150'], TABLE)
        base = 0x22AC10+POOL-TABLE
        self.assertEqual(self.pool, self.rom[base:base+END-POOL])
        for command, entry, count, _ in PRESETS:
            pos = elf_slot_offset(self.elf, TABLE+4*command, 4)
            self.assertEqual(struct.unpack_from('>I', self.elf, pos)[0], entry)
            self.assertEqual(struct.unpack_from('>I', self.rom, 0x22AC10+4*command)[0], entry)
            name = 'func_%08X' % entry
            raw, refs = payload(C/'build/src/game_981E0.c.o', name)
            self.assertEqual(syms[name], entry)
            self.assertEqual(bound_blob(raw, refs, syms), self.words(entry, count))
        for entry, count in [(e, n) for _, e, n, _ in PRESETS]+[
                (0x15071D38, 16), (0x1507B884, 28), (CREATE, 223)]:
            pos = elf_slot_offset(self.elf, entry, count*4)
            self.assertEqual(self.elf[pos:pos+4*count], self.rom[offset(entry):offset(entry)+4*count])

    @classmethod
    def words(cls, entry, count):
        return list(struct.unpack_from('>%dI' % count, cls.rom, offset(entry)))

    def test_guest(self):
        for command, entry, count, matrix in PRESETS:
            for uid in IDS:
                for result in (0, 0x83456780):
                    fields = PresetGuest([0., 0., 0.]).simulate(
                        self.words(entry, count), self.pool, command, entry, uid, result)
                    values = {k: v for k, _, v in fields}
                    self.assertEqual([values[k] for k in (0, 4, 8, 9)], [15, ACTOR, uid, matrix])
                    self.assertEqual([values[k] for k in range(80, 84)], [60, 255, 235, 82])
                    self.assertEqual(values[84], 17 if command == 73 else 1)
                    self.assertEqual(fields[-1][0:2], (282, 2))

    def test_dispatch(self):
        for address, size in ((0x15071D38, 16), (0x1507B884, 28)):
            for command, entry, count, _ in PRESETS:
                guest = PresetGuest([0., 0., 0.])
                guest.put(0x800D1580, command, 4)
                guest.put(0x800D1890, command, 1)
                guest.put(0x800D154C, ACTOR, 4)
                guest.put(0x800C3E78, 123, 1)
                guest.put(TABLE+4*command, struct.unpack_from('>I', self.rom, 0x22AC10+4*command)[0], 4)
                code = self.words(address, size)
                pc = 0
                while pc < size:
                    w = code[pc]
                    if w >> 26 == 20:
                        self.assertNotEqual(guest.r[w >> 21 & 31], 0)
                        pc += 2  # Untaken BEQL annuls its delay slot.
                    elif w & 0xFC00003F == 9:
                        self.assertEqual(guest.r[w >> 21 & 31], entry)
                        guest.r[31] = address+pc*4+8
                        guest.execute(code[pc+1])
                        self.assertEqual(guest.r[4], command)
                        guest.STACK = guest.r[29]
                        saved = guest.before
                        guest.before = guest.r[:]
                        guest.simulate(self.words(entry, count), self.pool, command, entry, 254, 0)
                        guest.before = saved
                        if address == 0x1507B884:
                            guest.put(0x800D154C, 0, 4)
                            guest.put(0x800C3E78, 0, 1)
                        pc += 2
                    elif w == 0x03E00008:
                        guest.execute(code[pc+1])
                        break
                    else:
                        guest.execute(w)
                        pc += 1
                self.assertEqual(len(guest.events), 1)
                self.assertEqual(guest.r[29:], guest.before[29:])
                self.assertEqual(guest.get(0x800D154C, 4), ACTOR)
                self.assertEqual(guest.get(0x800C3E78, 1), 123)

    def test_native(self):
        rows = []
        for command, entry, count, _ in PRESETS:
            for uid in IDS:
                for success in (0, 1):
                    fields = PresetGuest([0., 0., 0.]).simulate(
                        self.words(entry, count), self.pool, command, entry, uid, success)
                    rows.append((command, uid, success, fields))
        constants = []
        for symbol in sorted(set(re.findall(r'\bD_80099[DEF][0-9A-F]{2}\b', self.fragment))):
            addr = int(symbol[2:], 16)
            value = struct.unpack_from('>f', self.pool, addr-POOL)[0]
            constants.append('f32 %s = %sf;' % (symbol, value.hex()))
        source = '#include <ultra64.h>\n#include "structs.h"\nstruct127 *D_800D154C;\n'
        source += self.fragment+'\n'+'\n'.join(constants)+"""
static const struct Fixture {
    u32 command, id, success, fields[89][3];
} fixtures[] = """+array(rows)+""";
static const struct Fixture *row;
static struct127 actor;
static int calls, failed;
static u8 handle;
u8 *func_151994B8(s32 extra, void *data, u8 priority, s32 context) {
    const u8 *bytes=data;
    if (++calls!=1 || extra!=0 || priority!=255 || context!=0 ||
        ((ScriptEffectPreset *)data)->owner!=&actor) failed=1;
    for(int j=0;j<89;j++) {
        const u32 *field=row->fields[j];
        u32 value=0;
        if(field[0]==4) continue;
        for(u32 k=0;k<field[1];k++) value|=(u32)bytes[field[0]+k]<<(8*k);
        if(value!=field[2]) failed=2;
    }
    return row->success?&handle:NULL;
}
static int run(void) {
    static void (*const callbacks[74])(s32) = {
        [9]=func_1506F1A8, [12]=func_1506F54C, [73]=func_15070898
    };
    if(sizeof(ScriptEffectPreset)!=284) return 1;
    D_800D154C=&actor;
    for(row=fixtures;row<fixtures+sizeof(fixtures)/sizeof(*fixtures);row++) {
        calls=failed=0;
        actor.unique_id=row->id;
        callbacks[row->command](row->command);
        if(calls!=1 || failed || actor.unique_id!=row->id || D_800D154C!=&actor) return 2;
    }
    return 0;
}
"""
        with tempfile.TemporaryDirectory() as temp:
            src, exe = Path(temp)/'presets.c', Path(temp)/'presets'
            src.write_text(source+START)
            for opt in ('-O0', '-O2', '-O3'):
                proc = subprocess.run([*native_command(opt), '-mstackrealign', str(src), '-o', str(exe)],
                                      cwd=ROOT, capture_output=True, text=True)
                self.assertEqual(proc.returncode, 0, proc.stderr[:1400])
                self.assertEqual(subprocess.run([str(exe)], timeout=5).returncode, 0,
                                 'native script preset fixture failed')
