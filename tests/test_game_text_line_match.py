"""Exercise text line assembly with controlled allocator and formatting calls."""
import csv
import shlex
import subprocess
import tempfile
from tools.pad_generated_object import parse_object
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import symbol_rows
import struct
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
import unittest
from pathlib import Path

from tools.tests.test_game_actor_triangle_transform_match import TriangleOracle

ENTRY = 0x15042ECC
BASE = 0x800CBD60
POOL = 0x80040000
FMT = 0x80030000
ARGS = FMT + 128
SCRATCH = 0x80085CC0
CASES = [(b'', []), (b'abc', []), (b'\n\n', []), (b'alpha\nbeta\n', []),
         (b'#xA\n#bB', [1, 0]), (b'%02X %x %d %%', [13, 255, -8]),
         (b'[%s] %F %.2f', [ARGS+80, ARGS+96, ARGS+96]),
         (b'#x%s\n%d\n%%', [255, ARGS+80, 42])]


class LineOracle(TriangleOracle):
    def execute(self, word):
        if word >> 26 == 32:
            addr = self.r[word >> 21 & 31] + ((word & 65535) ^ 32768) - 32768
            self.r[word >> 16 & 31] = ((self.get(addr, 1) ^ 128) - 128) & 0xffffffff
        elif word >> 21 == 0x230 and word & 63 == 33:
            fd = word >> 6 & 31
            x, = struct.unpack('>f', struct.pack('>I', self.f[word >> 11 & 31]))
            self.f[fd+1], self.f[fd] = struct.unpack('>II', struct.pack('>d', x))
        elif word >> 26 == 61:
            addr = self.r[word >> 21 & 31] + ((word & 65535) ^ 32768) - 32768
            ft = word >> 16 & 31
            self.put(addr, self.f[ft+1], 4)
            self.put(addr+4, self.f[ft], 4)
        else:
            super().execute(word)

    def string(self, addr):
        out = bytearray()
        while self.get(addr+len(out), 1):
            out.append(self.get(addr+len(out), 1))
        return bytes(out)

    def record_call(self, target):
        a, b, c, d = self.r[4:8]
        if target == 0x10003C40:
            assert (a, b, c, d) == (92, 1, 0, 1)
            self.calls.append((target, self.used))
        else:
            assert target == 0x151EFF94
            fmt = self.string(b)
            if b == SCRATCH:
                assert (c, d) == (0x80098B90, 0x80098B94)
                value, = struct.unpack('>d', self.get(self.r[29]+16, 8).to_bytes(8, 'big'))
                assert value == -1.25 and fmt.startswith(b'%s%s')
                fmt = fmt[4:]
            elif fmt.endswith(b's'):
                value = self.string(c)
            else:
                value = c if c < 2**31 else c - 2**32
            self.calls.append((target, a, fmt, value))

    def hook(self, target):
        if target == 0x10003C40:
            result = 0 if self.used == self.fail else POOL + self.used*92
            self.used += bool(result)
        else:
            _, addr, fmt, value = self.calls[-1]
            data = fmt % value
            self.memory.update(enumerate(data+b'\0', addr))
            result = len(data)
        for reg in (*range(2, 16), 24, 25):
            self.r[reg] = 0xdead0000 + reg
        self.r[2] = result
        self.f[:20] = [0x7fc00000]*20


def simulate(words, table, case, flags):
    fmt, args = CASES[case]
    mem = dict.fromkeys(range(BASE, BASE+36), 0)
    mem.update(dict.fromkeys(range(POOL-92, POOL+368), 0xa5))
    mem.update(enumerate(fmt+b'\0', FMT))
    mem.update(enumerate(b'%s%s        \0', SCRATCH))
    mem.update(enumerate(bytes(8)+table, 0x80098B90))
    mem.update(enumerate(b'test\0', ARGS+80))
    mem.update(enumerate(struct.pack('>f', -1.25), ARGS+96))
    mem.update(enumerate(bytes(range(11, 15)), BASE))
    mem.update(enumerate(bytes(range(21, 25)), BASE+12))
    mem[0x8008FD90] = [255, 1, 2, 3][flags % 4]
    for i, arg in enumerate(args):
        mem.update(enumerate(struct.pack('>I', arg & 0xffffffff), ARGS+i*4))
    for off, value in [(4, POOL-92 if flags & 4 else 0), (8, POOL-92 if flags & 4 else 0),
                       (16, 0xfffb0018), (20, 0x42000000), (24, 77 if flags & 1 else 0),
                       (28, 0xffec0000), (32, 0x3fc00000)]:
        mem.update(enumerate(struct.pack('>I', value), BASE+off))
    cpu = LineOracle(words, mem, phase=flags % 2 * 8, entry=ENTRY, arguments=(FMT, ARGS))
    cpu.memory.update(dict.fromkeys(range(cpu.r[29]-512, cpu.r[29]+16), 0xa5))
    cpu.used, cpu.fail = 0, flags // 8 - 1
    cpu.run()
    cpu.result = (cpu.calls, bytes(cpu.memory[k] for k in sorted(mem)), cpu.used)
    return cpu


def text_line_slot(path):
    data, functions, relocations = parse_object(path)
    symbol = functions['func_15042ECC']
    start = symbol['value']
    end = start + symbol['size']
    return data[start:end], {pos-start: rows for pos, rows in relocations.items()
                             if start <= pos < end}


class TextLineTests(unittest.TestCase):
    def test_text_lines(self):
        root = Path(__file__).resolve().parents[2] / 'conker'
        image = root / 'build/conker.us.elf'
        binary = root / 'conker.us.bin'
        if not image.exists() or not binary.exists():
            self.skipTest('Requires the private US binary and production build')
        elf = image.read_bytes()
        start = elf_slot_offset(elf, ENTRY, 1008)
        code = elf[start:start + 1008]
        self.assertEqual(code, binary.read_bytes()[0x7037C:0x7076C])
        offset = elf_slot_offset(elf, 0x80098B98, 204)
        table = elf[offset:offset+204]
        self.assertEqual(table, binary.read_bytes()[2348632:2348836])
        installed = struct.unpack('>252I', code)
        with (root / 'retail_word_patches.us.csv').open(newline='') as stream:
            self.assertFalse(any(row['function'] == 'func_15042ECC'
                                 for row in csv.DictReader(stream)))

        obj = 'build/src/game_70200.c.o'
        plan = subprocess.check_output(['make', '-Bn', obj], cwd=root, text=True)
        cmd, = [shlex.split(line) for line in plan.splitlines()
                if f' -o {obj}.compact ' in line]
        with tempfile.TemporaryDirectory(dir=root / 'build') as temp:
            raw = Path(temp).relative_to(root) / 'text.o'
            subprocess.run([*cmd[:-2], raw, cmd[-1]], cwd=root, check=True)
            data, refs = text_line_slot(root / raw)
        self.assertEqual(len(refs), 62)
        # The layout pass names the compiler's switch table.
        for pos, kind in [(0xFC, 'R_MIPS_HI16'), (0x104, 'R_MIPS_LO16')]:
            self.assertEqual(refs[pos], [(kind, '.rodata')])
            refs[pos] = [(kind, 'jtbl_80098B98_game')]
        self.assertEqual((data, refs), text_line_slot(root / obj))
        symbols = {name: row[1] for _, name, row, _ in symbol_rows(elf) if name}
        self.assertEqual(symbols['jtbl_80098B98_game'], 0x80098B98)
        original = bound_blob(data, refs, symbols, elf_order=True)
        self.assertEqual(tuple(original), installed)
        visited = set()
        for case in range(len(CASES)):
            for flags in range(32):
                with self.subTest(case=case, flags=flags):
                    retail = simulate(installed, table, case, flags)
                    raw = simulate(original, table, case, flags)
                    self.assertEqual(raw.result, retail.result)
                    visited.update(retail.visits)
        self.assertGreaterEqual(len(visited), 249)
