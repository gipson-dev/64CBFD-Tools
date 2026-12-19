"""Exercise type-3 script queries with controlled actor and view lookups."""
import unittest
import struct
from pathlib import Path

ENTRY, SP, RECORD, DATA = 0x150A04D8, 0x210000, 0x180000, 0x190000
ACTORS = 0x800CC2D0
LOOKUP, CHECK, VIEW = 0x1505EEF4, 0x150A29C8, 0x150A2D84
OUTPUT, STATUS, ACTOR_VALUE, VIEW_VALUE = 0x150A3330, 0x150A2CA4, 0x150A2EE4, 0x150A2FA4


def words(*values):
    return struct.pack('>' + 'I'*len(values), *(v & 0xFFFFFFFF for v in values))


def cases():
    for cmd in range(5, 20):
        for i in range(64):
            identity = i % 5
            arg = (0x2000 if i & 1 else 0x9000) | 7
            if cmd == 17:
                arg = i % 6
            if cmd in (11, 12):
                arg = 123
            active, mode = (i >> 2) & 1, i % 3
            found = i % 7 != 0
            status = -1 if i & 1 else 2
            count, extra, argc = (i >> 1) % 5, (i >> 3) & 1, 2 if i & 16 else 4
            expected = 0
            if cmd == 6:
                expected = int((not (i & 1) or found) and (i & 2) == 0)
            elif cmd == 7:
                expected = 234
            elif cmd in (8, 9):
                expected = int(active and mode == cmd-8)
            elif cmd == 10:
                expected = 0xFFFDFFF9
            elif cmd in (11, 12) and found:
                expected = 0x2018 if cmd == 11 else 199
            elif cmd == 13:
                expected = 321 if i & 1 else -55
            elif cmd == 14:
                expected = -24
            elif cmd == 15:
                expected = int(status != -1)
            elif cmd == 16:
                expected = int(status != -1 or any(
                    k != 0 and (argc == 2 or not extra or (k != 1 and k != 2))
                    for k in range(count)))
            elif cmd == 17:
                expected = [220, -10, 33, -99, 0, 0][arg]
            elif cmd == 18:
                expected = -17
            yield cmd, identity, arg, active, mode, found, status, count, extra, argc, i, expected


class QueryTests(unittest.TestCase):
    def test_commands(self):
        try:
            from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE
            from unicorn.mips_const import UC_MIPS_REG_A0, UC_MIPS_REG_SP, UC_MIPS_REG_RA
            from unicorn.mips_const import UC_MIPS_REG_V0, UC_MIPS_REG_PC
        except ImportError:
            self.skipTest("Requires Unicorn")
        from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
        root = Path(__file__).resolve().parents[2] / 'conker'
        image, binary = root/'build/conker.us.elf', root/'conker.us.bin'
        if not image.exists() or not binary.exists():
            self.skipTest("Requires local build and retail image")
        elf, rom = image.read_bytes(), binary.read_bytes()

        def linked(addr, size):
            start = elf_slot_offset(elf, addr, size)
            return elf[start:start+size]

        self.assertEqual(linked(0x80088498+3*4, 4), words(ENTRY))
        code = linked(ENTRY, 1272)
        table = linked(0x8009F568, 52)
        self.assertEqual(code, rom[0xCD988:0xCDE80])
        self.assertEqual(table, rom[0x244028:0x24405C])
        cpu = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        cpu.mem_map(0, 0x220000)
        cpu.mem_map(0x15000000, 0x200000)
        cpu.mem_write(ENTRY, code)
        cpu.mem_write(0x9F568, table)
        cpu.mem_write(0xD3098, words(DATA))
        for k in range(4):
            cpu.mem_write(0xCC5EC+812*k, words(0x160000+256*k))
            cpu.mem_write(0x160078+256*k, bytes([3 if k == 1 else 0]))

        def observe(u, pc, size, data):
            a, b, c, d = [u.reg_read(UC_MIPS_REG_A0+j) for j in range(4)]
            result = 0
            if pc == LOOKUP:
                self.assertEqual(a, 7)
                result = ACTORS+24*812 if found or cmd == 13 else 0
            elif pc == OUTPUT:
                self.assertEqual(a, identity)
                u.mem_write(d, words(active))
            elif pc == STATUS:
                self.assertEqual(a, identity)
                result = status
            elif pc in (ACTOR_VALUE, VIEW_VALUE):
                self.assertEqual((a, b), (24 if pc == ACTOR_VALUE else 7, identity))
                result = 321 if pc == ACTOR_VALUE else -55
            elif cmd == 6:
                self.assertEqual((a, b), (24 if pc == CHECK else 7, identity))
                result = i & 2
            elif cmd == 16:
                self.assertLess(a, count)
                self.assertIn(b, (identity, 7))
                result = int(a == (0 if b == identity else 2))
            else:
                self.assertEqual((pc, b), (CHECK, identity))
                result = int(a != 24)
            u.reg_write(UC_MIPS_REG_V0, result & 0xFFFFFFFF)

        for addr in [LOOKUP, CHECK, VIEW, OUTPUT, STATUS, ACTOR_VALUE, VIEW_VALUE]:
            cpu.mem_write(addr, words(0x03E00008, 0))
            cpu.hook_add(UC_HOOK_CODE, observe, None, addr, addr)
        for cmd, identity, arg, active, mode, found, status, count, extra, argc, i, expected in cases():
            cpu.mem_write(RECORD, words(identity, cmd, arg, extra))
            cpu.mem_write(0xC35EA, bytes([mode]))
            cpu.mem_write(0x8FD90, bytes([count]))
            cpu.mem_write(0xD3840, words(argc))
            cpu.mem_write(0xCC2D0, words(123))
            actor = 0xCC2D0+24*812
            cpu.mem_write(actor, words(123 if found else 0))
            cpu.mem_write(actor+319, bytes([24]))
            cpu.mem_write(actor+59, bytes([199]))
            base = DATA+identity*52
            cpu.mem_write(base, struct.pack('>hhh', -3, -24, -7))
            cpu.mem_write(base+16, struct.pack('>f4Biii', -17.75, 234, 0, 0, 220, -10, 33, -99))
            for j, value in enumerate([identity, cmd, RECORD]):
                cpu.reg_write(UC_MIPS_REG_A0+j, value)
            cpu.reg_write(UC_MIPS_REG_SP, SP)
            cpu.reg_write(UC_MIPS_REG_RA, ENTRY+2048)
            cpu.emu_start(ENTRY, ENTRY+2048, count=1500)
            self.assertEqual(cpu.reg_read(UC_MIPS_REG_PC), ENTRY+2048)
            self.assertEqual(cpu.reg_read(UC_MIPS_REG_SP), SP)
            self.assertEqual(cpu.reg_read(UC_MIPS_REG_V0), expected & 0xFFFFFFFF, (cmd, i))

        # Unsupported tags read the preexisting result slot on retail hardware.
        # Exercise the linked MIPS behavior only, never an uninitialized native C read.
        for cmd, offset in [(6, 140), (13, 72)]:
            for value in [0, 42, 0xDEADBEEF]:
                cpu.mem_write(SP-152+offset, words(value))
                cpu.mem_write(RECORD, words(0, cmd, 0x5007, 0))
                for j, arg in enumerate([0, cmd, RECORD]):
                    cpu.reg_write(UC_MIPS_REG_A0+j, arg)
                cpu.reg_write(UC_MIPS_REG_SP, SP)
                cpu.reg_write(UC_MIPS_REG_RA, ENTRY+2048)
                cpu.emu_start(ENTRY, ENTRY+2048, count=200)
                self.assertEqual(cpu.reg_read(UC_MIPS_REG_PC), ENTRY+2048)
                self.assertEqual(cpu.reg_read(UC_MIPS_REG_V0), int(value == 0) if cmd == 6 else value)
