"""Compare US multiplayer ranking, a linked MIPS candidate and its C body."""
from pathlib import Path
import random
import unittest
import sys
from importlib.util import find_spec
import struct
import subprocess
import tempfile

from tools.tests.test_game_projected_packet_draw import native_command

ROOT = Path(__file__).resolve().parents[2]
ENTRY = 0x151E565C
TABLE = 0xABA38


def cases():
    rng = random.Random(0x151E565C)
    for k in range(512):
        n = k % 5 if k < 50 else 4
        teams = 1 + rng.randrange(4)
        yield [k % 2, n, teams, (k // 2) % 12 if k < 480 else 255,
               rng.randrange(5), rng.choice([-1, 0, 1, 60]), rng.choice([-1, 0, 3, 8]),
               rng.randrange(10), rng.randrange(10), rng.randrange(16), rng.randrange(16),
               rng.randrange(3), rng.choice([-1, 4]), rng.choice([2, 4]),
               (k // 24) % 2, int(k % 31 == 0), rng.randrange(-1, 4)] + [
                   v for i in range(4) for v in (
                       rng.randrange(teams), rng.choice([0, 0, 10]),
                       rng.choice([-32768, -2, 0, 3, 3, 32767]), rng.choice([0, 0, 2]),
                       rng.choice([-2, 0, 0, 1]), rng.choice([-1, -1, -1, 2]),
                       rng.choice([127, -3, 4]), rng.randrange(5))]


def replay(code, table, rows):
    from unicorn import Uc, UC_ARCH_MIPS, UC_HOOK_CODE, UC_MODE_BIG_ENDIAN, UC_MODE_MIPS32
    from unicorn import mips_const as r

    cpu = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
    cpu.mem_map(0, 0x200000)
    cpu.mem_map(0x15000000, 0x200000)
    cpu.mem_write(ENTRY, code)
    cpu.mem_write(TABLE, table)

    def put(addr, fmt, *values):
        cpu.mem_write(addr, struct.pack('>' + fmt, *values))

    def hook(u, pc, size, data):
        a, b = (u.reg_read(reg) for reg in (r.UC_MIPS_REG_A0, r.UC_MIPS_REG_A1))
        calls.extend((a, b))
        if pc == 0x150859AC:
            u.reg_write(r.UC_MIPS_REG_V0, (k + a * b) % 11)

    for pc in (0x150859AC, 0x150432FC):
        put(pc, 'II', 0x03e00008, 0)
        cpu.hook_add(UC_HOOK_CODE, hook, begin=pc, end=pc)
    put(0x8FDD4, 'I', 0x10000)
    put(0x872A0, 'I', 0x11000)
    for k, row in enumerate(rows):
        for addr, val in zip((0x8FDC8, 0x8FD8C, 0xE0BB0, 0x10042, 0xE0BE3,
                              0x8FD78, 0xE0BE6, 0xE0BE4, 0xE0BF2, 0xE0AA8,
                              0xD18A0, 0x8FD70, 0xBE618, 0x8FD94, 0x8FDC0,
                              0xE0C20, 0x82FA0), row):
            if addr in (0x8FD78, 0x82FA0):
                put(addr, 'i', val)
            elif addr in (0xD18A0, 0x8FDC0):
                put(addr, 'H', val * 128 if addr == 0x8FDC0 else val)
            else:
                put(addr, 'B', val & 255)
        put(0x8FD90, 'b', row[1])
        put(0xE0AA9, 'bb', 4, 3)
        cpu.mem_write(0xE0AB0, bytes([255] * 16 + [99] * 16))
        for i in range(4):
            team, state, pts, penalty, tie, place, rank, alt = row[17+i*8:25+i*8]
            actor = 0xCC2D0 + i * 0x32C
            put(actor + 0x128, 'b', team)
            put(actor + 0x31C, 'I', 0x14000 + i * 512)
            put(0x141AA + i * 512, 'h', tie)
            put(0x87270 + i, 'b', state)
            put(0x10046 + i * 2, 'h', pts)
            put(0xE0AD0 + i * 2, 'h', penalty)
            put(0xE0AB0 + i, 'b', place)
            put(0x11029 + i * 132, 'bb', alt, rank)
        for frame in range(2):
            calls = bytearray()
            cpu.reg_write(r.UC_MIPS_REG_SP, 0x50000)
            cpu.reg_write(r.UC_MIPS_REG_RA, 0x15000000)
            cpu.emu_start(ENTRY, 0x15000000, count=20000)
            assert cpu.reg_read(r.UC_MIPS_REG_PC) == 0x15000000
            assert cpu.reg_read(r.UC_MIPS_REG_SP) == 0x50000
            yield (bytes([cpu.reg_read(r.UC_MIPS_REG_V0)]) + cpu.mem_read(0xE0C20, 1)
                   + cpu.mem_read(0xE0AA8, 3) + cpu.mem_read(0xE0AB0, 32)
                   + bytes([len(calls)]) + bytes(calls).ljust(26, b'\0'))


def verify(source, code, table):
    rom = (ROOT / 'conker/conker.us.bin').read_bytes()
    rows = list(cases())
    ref = list(replay(rom[0x212B0C:0x213414], rom[0x2504F8:0x250524], rows))

    def check(label, actual):
        assert len(actual) == len(ref)
        for i, (a, b) in enumerate(zip(ref, actual)):
            if a != b:
                raise AssertionError((label, i, rows[i//2], a.hex(), b.hex()))

    if code is not None:
        assert len(table) == 44
        check('MIPS', list(replay(code, table, rows)))
    with tempfile.TemporaryDirectory() as directory:
        temp = Path(directory)
        start = source.index('extern s8 D_800E0BB0, D_800E0BE6;')
        end = source.index('#undef ROUND_TIE', start) + len('#undef ROUND_TIE')
        (temp / 'candidate.h').write_text(source[start:end] + '\n')
        (temp / 'cases.h').write_text(''.join(
            '{' + ','.join(map(str, row)) + '},\n' for row in rows))
        fixture = Path(__file__).parent / 'fixtures/round_151e565c.c'
        for opt in ('-O0', '-O2'):
            exe = temp / 'run'
            subprocess.run(native_command(opt) + ['-I', directory, str(fixture), '-o', str(exe)],
                           cwd=ROOT, check=True)
            trace = subprocess.check_output([exe])
            check(opt, [trace[i:i+64] for i in range(0, len(trace), 64)])
    return len(ref)


@unittest.skipUnless(sys.platform.startswith('linux') and find_spec('unicorn')
                     and (ROOT / 'conker/conker.us.bin').is_file(),
                     'requires Linux, Unicorn and the private US image')
class RoundRanking(unittest.TestCase):
    def test_native_rounds(self):
        candidate = Path(__file__).parent / 'fixtures/round_151e565c_candidate.inc'
        self.assertEqual(verify(candidate.read_text(), None, None), 1024)


if __name__ == '__main__':
    src, binary, dispatch = map(Path, sys.argv[1:])
    count = verify(src.read_text(), binary.read_bytes(), dispatch.read_bytes())
    print(count, 'round frames matched retail in MIPS and native -O0/-O2')
