"""Check the 27 script commands, table destinations and o32 helper arguments."""
import struct
import unittest
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.tests.test_game_two_vector_trace_match import EffectOracle, bits

ENTRY, TABLE, ARGS, CONTEXT = 0x1509DFC4, 0x8009F304, 0x80020000, 0x80030000
TARGETS = (
    0x15181E18, 0x1504332C, None, 0x15093818, 0x15089BC0, 0x1508A1BC,
    0x1508A6FC, 0x1508BF14, 0x1508C194, 0x1508CAD8, 0x1508DA1C, 0x1508DC24,
    0x1508DAEC, 0x1508B9BC, 0x1508D850, 0x1508E89C, 0x15086D48, 0x150870D0,
    0x15087350, 0x15087DCC, 0x15087FEC, 0x15087FC4, 0x150880F8, 0x1508B1D4,
    0x15083E90, 0x150495B0, 0x15049688,
)
COUNTS = (1, 4, 0, 1, 0, 0, 0, 0, 1, 6, 0, 0, 2, 0, 1, 2, 1, 3, 3, 2, 2, 2, 2, 1, 1, 6, 6)
RESULT = 0x13572468
XYZ = tuple(map(bits, (-3.0, 2.25, 45.0)))


class CommandOracle(EffectOracle):
    def execute(self, word):
        rs, rt, rd = word >> 21 & 31, word >> 16 & 31, word >> 11 & 31
        if word >> 26 == 0 and word & 63 == 26:
            value = self.r[rs]
            self.quotient = int((value - (1 << 32) if value >> 31 else value) / self.r[rt])
        elif word >> 26 == 0 and word & 63 == 18:
            self.r[rd] = self.quotient & 0xffffffff
        else:
            super().execute(word)

    def record_call(self, target):
        count = dict(zip(TARGETS, COUNTS))
        count.update({0x15042D94: 5, 0x15086CBC: 4, 0x1508B20C: 4, 0x15060F28: 2})
        args = tuple(self.arguments(count[target]))
        if target == 0x1508B20C:
            args = (self.f[12], self.f[14], *args[2:])
        self.calls.append((target, args))

    def hook(self, target):
        args = self.calls[-1][1]
        self.r[2] = RESULT
        if target == TARGETS[16]:
            self.r[2] = 255 if self.missing else 7
        elif target == 0x15086CBC:
            for addr, value in zip(args[1:], XYZ):
                self.put(addr, value, 4)
        elif target == TARGETS[24]:
            self.r[2] = 0 if self.missing else CONTEXT
        elif target in TARGETS[25:]:
            self.put(args[0], bits(-1.125 if self.missing else 2.75), 4)


def fixtures():
    for command in (*range(28), -1, 0x10000):
        for value in ((0, 1, 4) if command in (25, 26) else (-120, 0, 1, 59, 60, 61, 511)):
            for missing in (False, True):
                yield command, value, missing


def simulate(words, table, command, value, missing):
    memory = dict(enumerate(table, TABLE))
    params = (value, -98304, 32768, 131073)
    memory.update(enumerate(struct.pack(">4i", *params), ARGS+8))
    for addr in (0x800DBFF0, CONTEXT+0x7b4, 0x8008FDBC, 0x800D2450, 0x800D2FD8):
        memory.update(dict.fromkeys(range(addr, addr+20), 0))
    cpu = CommandOracle(words, memory, phase=0, entry=ENTRY,
                        arguments=(99, command & 0xffffffff, ARGS))
    cpu.missing = missing
    cpu.memory.update(dict.fromkeys(range(cpu.r[29]-128, cpu.r[29]+16), 0xa5))
    cpu.put(0x800DBFF0, CONTEXT, 4)
    cpu.put(CONTEXT+0x7b4, bits(0.5), 4)
    cpu.put(0x8008FDBC, 5, 2)
    cpu.put(0x800D2450, 42, 4)
    cpu.run()
    calls = []
    result = 0
    if 0 <= command <= 26 and command != 2:
        args = params[:COUNTS[command]]
        if command == 0:
            args = (0,)
        elif command == 1:
            args = (255,)*4
        elif command == 9:
            args += (0, 0)
        elif command == 18:
            args = (*params[:2], bits(0.1))
        elif command == 24:
            args = (value & 255,)
        elif command in (25, 26):
            args = (0x800D2FD8+4*value, bits(-1.5), 0x800D2FC0+4*value,
                    bits(0.5), bits(131073/65536), bits(0.5))
            result = -73728 if missing else 180224
        calls.append((TARGETS[command], args))
        if command == 1:
            calls.append((0x15042D94, (150, 86, 1, 0x8009F300, int((value+59)/60))))
        if command == 16 and not missing:
            sp = cpu.r[29] - 72
            calls.extend(((0x15086CBC, (7, sp+64, sp+60, sp+56)),
                          (0x1508B20C, (*XYZ, bits(params[1])))))
        if command == 24 and not missing:
            calls.append((0x15060F28, (CONTEXT, 0)))
        if 4 <= command <= 15 or command == 22:
            result = RESULT
    expected = [(t, tuple(v & 0xffffffff for v in a)) for t, a in calls]
    assert cpu.calls == expected, (command, cpu.calls, expected)
    assert cpu.r[2] == result & 0xffffffff, (command, cpu.r[2], result)
    assert cpu.get(0x8008FDBC, 2) == (133 if command == 1 else 5)
    assert cpu.get(0x800D2450, 4) == (value & 0xffffffff if command == 2 else 42)
    return cpu


class ScriptCommandTests(unittest.TestCase):
    def test_dispatch(self):
        root = Path(__file__).resolve().parents[2] / "conker"
        image = root / "build/conker.us.elf"
        binary = root / "conker.us.bin"
        if not image.exists() or not binary.exists():
            self.skipTest("Requires local production ELF and retail image")
        elf = image.read_bytes()
        rom = binary.read_bytes()

        def read(addr, size):
            pos = elf_slot_offset(elf, addr, size)
            return elf[pos:pos+size]

        self.assertEqual(read(0x8008850C, 4), struct.pack(">I", ENTRY))
        self.assertEqual(read(TABLE-4, 4), b"%d\0\0")
        table = read(TABLE, 108)
        self.assertEqual(table, rom[0x243DC4:0x243E30])
        # The extra switch shifts the neighboring query's compact table by 0x6c.
        self.assertEqual(read(0x1509E3DC, 612), rom[0xCB88C:0xCBAF0])
        self.assertEqual(read(0x8009F370, 88), rom[0x243E30:0x243E88])
        code = read(ENTRY, 1048)
        self.assertEqual(code, rom[0xCB474:0xCB88C])
        words = struct.unpack(">262I", code)
        visited = set()
        for case in fixtures():
            with self.subTest(case=case):
                visited.update(simulate(words, table, *case).visits)
        self.assertEqual(visited, set(range(ENTRY, ENTRY+1048, 4)))
