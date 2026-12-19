"""Verify the vertex job queue and the source of each transformed coordinate."""
import itertools
import struct
import unittest
from pathlib import Path
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
entry = 0x15177a94
lookup, mat, transform = (0x151149ac, 0x1511490c, 0x150a7960)
arity = {lookup: 1, mat: 2, transform: 7, 0x150a7360: 7, 0x150a71c8: 6, 0x150a6fa0: 6, 0x150a70c0: 5, 0x150a751c: 7}

def engine(code):
    """Record helper arguments and supply deterministic deformation and matrix results."""
    from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE
    from unicorn.mips_const import UC_MIPS_REG_A0, UC_MIPS_REG_SP, UC_MIPS_REG_RA, UC_MIPS_REG_PC, UC_MIPS_REG_V0
    u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
    u.mem_map(0, 0x400000)
    u.mem_map(0x15000000, 0x200000)
    u.mem_write(entry, code)

    def put(a, f, *v):
        u.mem_write(a, struct.pack('>' + f, *v))

    def helper(cpu, pc, size, data):
        n = arity[pc]
        args = [u.reg_read(UC_MIPS_REG_A0 + j) for j in range(min(n, 4))]
        for j in range(n - 4):
            args.append(int.from_bytes(u.mem_read(u.reg_read(UC_MIPS_REG_SP) + 16 + j * 4, 4), 'big'))
        if pc == lookup:
            u.reg_write(UC_MIPS_REG_V0, 0x110000 + 256 * args[0])
        elif pc == transform:
            for ptr, v in zip(args[4:], [-12.75, 24.25, 87.5]):
                put(ptr, 'f', v)
            args = args[1:4]
        elif pc == mat:
            args = args[1:]
        elif args[1]:
            put(args[0] + 2, 'h', -45)
        calls.append((pc, *args))
    for pc in arity:
        put(pc, 'II', 65011720, 0)
        u.hook_add(UC_HOOK_CODE, helper, begin=pc, end=pc)

    def execute(case):
        count, flags, place, buf, scenario, n = case
        calls.clear()
        put(0xdd418, 'B', count)
        put(0xbe9c0, 'B', buf)
        for i in range(2):
            job = 0x100000 + 64 * i
            obj = 0x110000 + 256 * i
            v = 0x140000 + 512 * i
            put(0xdd410 + i * 4, 'I', job)
            put(job, 'BBB', i, flags ^ i, place ^ i)
            put(job + 32, 'III', 81, 82, 83)
            put(obj, 'fff', 0, 0, scenario == 2)
            put(obj + 16, 'hhhH', -8, 17, 22, n)
            put(obj + 32, 'IIIfff', v, v + 128, v + 256, 1, 1, 2 if scenario == 3 else 1)
            put(obj + 111, 'B', 240 if scenario == 0 else 241)
            for j in range(3):
                for k in range(3):
                    put(v + j * 128 + k * 16, 'hhh', -100 + j, k + 7, 32765 - j)
        u.reg_write(UC_MIPS_REG_RA, entry + 2048)
        u.reg_write(UC_MIPS_REG_SP, 0x200000)
        u.emu_start(entry, entry + 2048, count=4000)
        assert u.reg_read(UC_MIPS_REG_PC) == entry + 2048 and u.reg_read(UC_MIPS_REG_SP) == 0x200000
        return (calls.copy(), bytes(u.mem_read(0x140000, 1024)))
    calls = []
    return execute

class VertexJobTests(unittest.TestCase):

    def test_vertex_jobs(self):
        root = Path(__file__).resolve().parents[2] / 'conker'
        image, binary = (root / 'build/conker.us.elf', root / 'conker.us.bin')
        if not image.exists() or not binary.exists():
            self.skipTest('Requires production ELF and retail binary')
        elf = image.read_bytes()
        at = elf_slot_offset(elf, entry, 1276)
        slot = elf[at:at + 1276]
        self.assertEqual(slot, binary.read_bytes()[0x1a4f44:0x1a5440])
        try:
            run = engine(slot)
        except ImportError:
            self.skipTest('Requires Unicorn')
        dispatch = {0: 0x150a70c0, 1: 0x150a71c8, 4: 0x150a6fa0, 5: 0x150a7360, 6: 0x150a751c}
        for case in itertools.product(range(3), range(8), range(2), range(2), range(4), (0, 1, 3)):
            count, flags, place, buf, scenario, n = case
            actual, vertices = run(case)
            # All dispatches precede the coordinate processing pass.
            expected = []
            for i in range(count):
                expected.append((lookup, i))
                mode = flags ^ i
                if scenario and mode in dispatch:
                    job = 0x100000 + 64 * i
                    v = 0x140000 + 512 * i
                    dest = v + buf * 128
                    args = [dest, n, job + 4]
                    if mode in (1, 5):
                        args.append(job + 24)
                    if mode == 6:
                        args.append(83)
                    args.append(82)
                    if mode & 4:
                        args.append(81)
                    args.append(dest if place ^ i else v + 256)
                    expected.append((dispatch[mode], *args))
            for i in range(count):
                expected.append((lookup, i))
                convert = scenario != 0 and place == i
                if convert:
                    expected.append((lookup, i))
                    if scenario >= 2:
                        expected.append((mat, 0x110000 + 256 * i))
                for j in range(n):
                    y = -45 if scenario and j == 0 and (flags ^ i in dispatch) else 7 + j
                    coords = (-100 + buf, y, 32765 - buf)
                    if convert and scenario == 1:
                        coords = (-106, y + 17, -32751)
                    if convert and scenario >= 2:
                        expected.append((transform, *struct.unpack('>III', struct.pack('>fff', -98, y, 32763))))
                        coords = (-12, 24, 87)
                    self.assertEqual(struct.unpack_from('>hhh', vertices, 512 * i + 128 * buf + 16 * j), coords, case)
            self.assertEqual(actual, expected, case)
