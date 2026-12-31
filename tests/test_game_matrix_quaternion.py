"""Verify the matrix-to-quaternion conversion and its retail call sites."""
from pathlib import Path
import csv
import math
import random
import shlex
import subprocess
import tempfile
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob


class MatrixQuaternionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        with (cls.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x77168)
            cls.words = struct.unpack('>137I', rom.read(548))

    def test_quaternion_words(self):
        start = elf_slot_offset(self.image, 0x15049CB8, 548)
        self.assertEqual(struct.unpack_from('>137I', self.image, start), self.words)
        obj = self.root / 'build/src/game/generated_770F0.c.o'
        data, refs = payload(obj, 'func_15049CB8')
        symbols = {n: row[1] for _, n, row, _ in symbol_rows(self.image) if n}
        self.assertEqual(len(refs), 6)
        self.assertEqual(tuple(bound_blob(data, refs, symbols)), self.words)

    def test_quaternion_inputs(self):
        symbols = {n: row[1] for _, n, row, _ in symbol_rows(self.image) if n}
        table = elf_slot_offset(self.image, symbols['D_80085FF0'], 12)
        threshold = elf_slot_offset(self.image, symbols['D_80099090'], 4)
        self.assertEqual(struct.unpack_from('>3I', self.image, table), (1, 2, 0))
        self.assertEqual(struct.unpack_from('>I', self.image, threshold)[0], 0x3C23D70A)
        self.assertEqual([i for i, w in enumerate(self.words) if w >> 26 == 3], [21, 95])
        for i in (21, 95):
            self.assertEqual(self.words[i], 0x0C00994C)

    def test_retail_caller(self):
        # Pin the two calls in the live rotation interpolation window.
        with (self.root / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x66C58)
            setup = rom.read(40)
            offset = elf_slot_offset(self.image, 0x150397A8, 40)
            self.assertEqual(self.image[offset:offset+40], setup)
            self.assertEqual(struct.unpack('>10I', setup), (
                0x27A40130, 0x27A500B8, 0x0D41272E, 0xAFAB0068, 0x27A40170,
                0x0D41272E, 0x27A500A8, 0x27A400B8, 0x0D412710, 0x27A500A8))

    def test_direct_compilation(self):
        target = 'build/src/game/generated_770F0.c.o'
        unit = 'src/game/generated_770F0.c'
        plan = subprocess.check_output(['make', '-n', '-W', unit, target],
                                       cwd=self.root, text=True)
        cmd, = [shlex.split(line) for line in plan.splitlines()
                if '/cc -c ' in line and f' -o {target}.compact ' in line]
        with tempfile.TemporaryDirectory() as folder:
            raw = Path(folder) / 'matrix.o'
            subprocess.run([*cmd[:-2], raw, cmd[-1]], cwd=self.root, check=True)
            self.assertEqual(payload(raw, 'func_15049CB8'),
                             payload(self.root / target, 'func_15049CB8'))
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as ledger:
            self.assertFalse(any(r['function'] == 'func_15049CB8' for r in csv.DictReader(ledger)))

    def test_rotation_and_overlap(self):
        from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN, UC_MODE_MIPS32, UC_HOOK_CODE
        from unicorn.mips_const import (UC_MIPS_REG_A0, UC_MIPS_REG_A1, UC_MIPS_REG_PC,
                                       UC_MIPS_REG_RA, UC_MIPS_REG_SP, UC_MIPS_REG_S0)

        entry, stack, data = 0x15049CB8, 0x220000, 0x180000
        cpu = Uc(UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN | UC_MODE_MIPS32)
        cpu.mem_map(0, 0x300000)
        cpu.mem_map(entry & ~4095, 4096)
        cpu.mem_map(0x10026000, 4096)
        for addr, size in [(entry, 548), (0x10026530, 8), (0x80085FF0, 12), (0x80099090, 4)]:
            offset = elf_slot_offset(self.image, addr, size)
            cpu.mem_write(addr & 0x1FFFFFFF, self.image[offset:offset+size])
        visited = set()
        cpu.hook_add(UC_HOOK_CODE, lambda u, pc, n, ctx: visited.add(pc),
                     begin=entry, end=entry+544)
        rows = bytearray()
        for matrix in matrices():
            for row in range(5):
                # Rows 0..3 alias the matrix. Row 4 is a separate output array.
                before = matrix + [-12.0] * 4
                after = expected(before, 4*row)
                cpu.mem_write(data, struct.pack('>20f', *before))
                for reg, value in [(UC_MIPS_REG_A0, data), (UC_MIPS_REG_A1, data+16*row),
                                   (UC_MIPS_REG_SP, stack), (UC_MIPS_REG_RA, entry+548),
                                   (UC_MIPS_REG_S0, 0x12345678)]:
                    cpu.reg_write(reg, value)
                cpu.emu_start(entry, entry+548, count=256)
                self.assertEqual(cpu.reg_read(UC_MIPS_REG_PC), entry+548)
                self.assertEqual(cpu.reg_read(UC_MIPS_REG_SP), stack)
                self.assertEqual(cpu.reg_read(UC_MIPS_REG_S0), 0x12345678)
                self.assertEqual(bytes(cpu.mem_read(data, 80)), struct.pack('>20f', *after),
                                 (matrix, row))
                rows.extend(struct.pack('<I40f', row, *before, *after))
        self.assertEqual(visited, set(range(entry, entry+548, 4)))
        with tempfile.TemporaryDirectory() as folder:
            self.check_native(Path(folder), rows)

    def check_native(self, tmp, rows):
        from tools.tests.test_game_projected_packet_draw import native_command

        unit = (self.root / 'src/game/generated_770F0.c').read_text()
        start = unit.index('typedef struct { s32 v[3]; } QuaternionNext770F0;')
        end = unit.index('\n}', unit.index('void func_15049CB8('))+2
        fixture = tmp / 'rows.bin'
        fixture.write_bytes(rows)
        asm = tmp / 'rows.S'
        asm.write_text('.section .rodata\n.balign 4\n.global rows\nrows:\n'
                       f'.incbin "{fixture}"\n.section .note.GNU-stack,"",@progbits\n')
        source = tmp / 'test.c'
        source.write_text('#include <ultra64.h>\n' + unit[start:end] +
                          f'\n#define COUNT {len(rows)//164}\n' + HARNESS)
        exe = tmp / 'test'
        for opt in ('-O0', '-O2', '-O3'):
            subprocess.run(native_command(opt) + ['-fstrict-aliasing', '-flto', source,
                           asm, '-o', exe], cwd=self.root.parent, check=True)
            subprocess.run([exe], check=True)


def f32(value):
    return struct.unpack('>f', struct.pack('>f', value))[0]


def matrices():
    # Cover all dominant axes, exact diagonal ties and both sides of the trace gate.
    for diagonal in [(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1),
                     (0, 0, -1), (0, -1, 0), (-1, 0, 0), (-1/3,)*3,
                     (1, -.995, -.995), (1, -.9949, -.9949), (1, -.9951, -.9951)]:
        m = [f32((i-4)/16) for i in range(16)]
        m[0], m[5], m[10] = map(f32, diagonal)
        yield m
    rng = random.Random(0x15049CB8)
    for i in range(128):
        q = [rng.uniform(-1, 1) for _ in range(4)]
        if i % 2:
            q[0] = 0
        norm = math.sqrt(sum(x*x for x in q))
        w, x, y, z = [a/norm for a in q]
        yield list(map(f32, [
            1-2*(y*y+z*z), 2*(x*y+w*z), 2*(x*z-w*y), 0,
            2*(x*y-w*z), 1-2*(x*x+z*z), 2*(y*z+w*x), 0,
            2*(x*z+w*y), 2*(y*z-w*x), 1-2*(x*x+y*y), 0,
            0, 0, 0, 1]))


def expected(before, output):
    # Round each operation and read from the evolving buffer in retail store order.
    m = before.copy()
    diagonal = m[0], m[5], m[10]
    trace = f32(f32(f32(m[0]+m[5])+m[10])+1)
    if trace > f32(.01):
        first = 0
        radicand = trace
        pairs = [(i+1, (i+1) % 3, (i+2) % 3, -1) for i in range(3)]
    else:
        i = max(range(3), key=diagonal.__getitem__)
        j, k = (i+1) % 3, (i+2) % 3
        first = i+1
        radicand = f32(f32(f32(diagonal[i]-diagonal[j])-diagonal[k])+1)
        pairs = [(0, j, k, -1), (j+1, i, j, 1), (k+1, i, k, 1)]
    root = f32(math.sqrt(radicand))
    scale = f32(.5/root)
    m[output+first] = f32(.5*root)
    for component, a, b, sign in pairs:
        m[output+component] = f32(f32(m[4*a+b]+sign*m[4*b+a])*scale)
    return m


HARNESS = r"""
const QuaternionNext770F0 D_80085FF0 = {{1, 2, 0}};
const f32 D_80099090 = .01f;
f32 sqrtf(f32 x) { __asm__("sqrtss %1, %0" : "=x"(x) : "x"(x)); return x; }

typedef struct { u32 row; f32 input[20], expected[20]; } Case;
extern const Case rows[];
static u32 bits(f32 x) { union { f32 f; u32 u; } b = {x}; return b.u; }

static int run(void) {
    for (int n = 0; n < COUNT; n++) {
        const Case *c = &rows[n];
        f32 m[4][4], out[4];
        for (int i = 0; i < 16; i++) m[i/4][i%4] = c->input[i];
        for (int i = 0; i < 4; i++) out[i] = c->input[16+i];
        func_15049CB8(m, c->row == 4 ? out : m[c->row]);
        for (int i = 0; i < 16; i++)
            if (bits(m[i/4][i%4]) != bits(c->expected[i])) return 1;
        for (int i = 0; i < 4; i++)
            if (bits(out[i]) != bits(c->expected[16+i])) return 2;
    }
    return 0;
}

__attribute__((force_align_arg_pointer)) void _start(void) {
    int status = run();
    __asm__ volatile("int $0x80" : : "a"(1), "b"(status) : "memory");
}
"""
