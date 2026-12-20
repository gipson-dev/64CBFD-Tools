"""Replay the US HUD model updater and compare optional private C/IDO candidates.

Run as a module with --source and --raw to check a full game_BC510.c candidate
and its relocated, big-endian function bytes. Add --build to verify an isolated
Make build against those bytes, or use --build alone with --source to replay
the padded slot. --patches adds headerless HUD-only rows to a temporary ledger.
A successful replay does not establish byte equality.
"""
import argparse
import csv
import hashlib
from pathlib import Path
import shlex
import struct
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
ROM = ROOT / 'conker/conker.us.bin'
FIXTURE = Path(__file__).with_name('fixtures') / 'hud_model_1509093c.c'
ENTRY = 0x1509093C
HELPERS = (0x150ADA20, 0x1502FE10, 0x10003C40, 0x10023A10, 0x1502B7F0)
STATE = 0xD24C8
MESH, COPY, BASE, TARGET = 0x10000, 0x12000, 0x14000, 0x16000


def cases():
    for idx, value in enumerate((0, 90, 91, 140, 479, 480, 719, 720, 721, 959, 960, 1199,
                                 1200, 1201, 1439, 1440, 1441, 65535)):
        for trial in range(24):
            j = trial % 12
            yield (value, int(j != 11), (j + trial // 12) % 2, int(trial < 12), int(j not in (0, 2)),
                   (0, 1, 2, 3)[(j + idx) % 4], (0, 1, 207, 208, 209, 219, 220, 221, 240, 255, 225, 12)[j],
                   (0, 1, 3, 42)[j % 4], (0, .25, .95, 1.0)[j % 4],
                   (-1.99, 1.99, -.1, .3)[(j // 2) % 4], (0, .2, -.7, .1)[j % 4])

    # Explicit zero crossing, timer expiration and both angular reflections.
    for angle, speed, delay in ((-.1, .2, 0), (1.9, .3, 0), (-1.9, -.3, 0), (.5, 0, 1)):
        for value in (1199, 1200, 1201, 1440, 1441):
            yield value, 1, 1, 1, 1, 1, 230, delay, .7, angle, speed


def replay(code, rom):
    from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE
    from unicorn import mips_const as r
    cpu = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
    cpu.mem_map(0, 0x200000)
    cpu.mem_map(0x15000000, 0x200000)
    cpu.mem_map(0x10000000, 0x30000)
    cpu.mem_write(ENTRY, code)
    cpu.mem_write(0x9DD28, rom[0x2427E8:0x242800])
    cpu.mem_write(0x9025A, rom[0x234D1A:0x234D34])

    def put(addr, val, fmt='I'):
        cpu.mem_write(addr & 0x1fffffff, struct.pack('>' + fmt, val))

    def get(addr):
        return int.from_bytes(cpu.mem_read(addr & 0x1fffffff, 4), 'big')

    def hook(u, pc, size, index):
        a, b, c, e = [u.reg_read(r.UC_MIPS_REG_A0 + j) for j in range(4)]
        calls.append(index)
        if index == 0:
            result = 0xD1
        elif index == 1:
            assert a == 185
            put(b, MESH + n * 16)
            put(c, 1, 'B')
            put(e, MESH)
            for off in (16, 20, 24):
                put(get(u.reg_read(r.UC_MIPS_REG_SP) + off), 0)
            result = 1
        elif index == 2:
            assert (a, b, c, e) in [(n * 16, 1, 2, 0), (n * 10, 1, 0, 0)]
            result = COPY if c else BASE
        elif index == 3:
            assert (a, b, c) == (MESH, COPY, n * 16)
            if c:
                u.mem_write(b, bytes(u.mem_read(a, c)))
            result = 0
        else:
            assert (a, b, c, e) == (0x800D2558, 2, 24, 0)
            put(a, TARGET)
            result = 1
        u.reg_write(r.UC_MIPS_REG_V0, result)

    for j, addr in enumerate(HELPERS):
        put(addr, 0x03E00008)
        cpu.hook_add(UC_HOOK_CODE, hook, begin=addr, end=addr, user_data=j)
    mesh = bytearray()
    base = bytearray()
    target = bytearray()
    for k in range(255):
        rgb = bytes([k, 255 - k, k ^ 91, 255])
        position = struct.pack('>hhh', k - 80, 50 - k, 2 * k)
        mesh.extend(position + bytes(range(6)) + rgb)
        base.extend(position + rgb)
        target.extend(struct.pack('>hhh', 27 - k, k - 90, -2 * k) + rgb)
    for value, active, frame, loaded, visible, delta, n, delay, morph, angle, speed in cases():
        calls = []
        cpu.mem_write(STATE, bytes(192))
        cpu.mem_write(0x10000, bytes(0x8000))
        put(0xCC37D, active, 'B')
        put(0xCC382, value, 'H')
        put(0xBE9C0, frame, 'B')
        put(0xBE9E4, delta)
        cpu.mem_write(MESH, bytes(mesh))
        put(MESH + n * 16, 0x12345678)
        cpu.mem_write(TARGET, bytes(target))
        if loaded:
            cpu.mem_write(STATE + 128, struct.pack('>5I', 0x12345678, MESH, COPY, BASE, TARGET))
            cpu.mem_write(COPY, bytes(mesh))
            cpu.mem_write(BASE, bytes(base))
            put(STATE + 187, n, 'B')
        cpu.mem_write(STATE + 148, struct.pack('>7f', morph, -.02, 0, -21, 1, angle, speed))
        put(STATE + 184, delay, 'H')
        put(STATE + 186, visible * 255, 'B')
        cpu.reg_write(r.UC_MIPS_REG_SP, 0x50000)
        cpu.reg_write(r.UC_MIPS_REG_RA, 0x15000000)
        cpu.emu_start(ENTRY, 0x15000000, count=100000)
        assert cpu.reg_read(r.UC_MIPS_REG_PC) == 0x15000000
        yield (bytes(calls), bytes(cpu.mem_read(STATE + 128, 60)),
               bytes(cpu.mem_read(MESH, 4096)), bytes(cpu.mem_read(COPY, 4096)),
               bytes(cpu.mem_read(BASE, 2560)))


def native(source, opt):
    from tools.tests.test_game_projected_packet_draw import native_command

    rows = ',\n'.join('{' + ','.join(map(str, row)) + '}' for row in cases())
    with tempfile.TemporaryDirectory() as tmp:
        c = Path(tmp) / 'hud.c'
        prefix = """#include <ultra64.h>
extern u8 D_800BE9C0;
extern s32 D_800BE9E4;
s32 func_150ADA20(void);
void *allocate_memory(s32,s32,s32,s32);
"""
        c.write_text(prefix + 'static const f32 rows[][11]={' + rows + '};\n' + source + FIXTURE.read_text())
        exe = c.with_suffix('')
        subprocess.run([*native_command(opt), '-Wno-unused-variable', '-fno-strict-aliasing',
                        c, '-o', exe], cwd=ROOT, check=True)
        return subprocess.check_output([exe])


def candidate_ledger(ledger, extra):
    """Permit one moved instruction if the original word and relocation survive."""
    if b',func_1509093C,' in ledger:
        raise ValueError('Production already has HUD updater patches')
    seen = set()
    omitted = None
    replacements = set()
    for line in extra.splitlines():
        row = next(csv.reader([line], strict=True))
        if (len(row) != 11 or row[:2] != ['game_BC510', 'func_1509093C']
                or row[8:10] != ['', ''] or row[10] not in ('true', 'false')):
            raise ValueError('Expected a HUD updater word replacement')
        offset = int(row[2], 0)
        if offset not in range(0, 0x8B8, 4) or offset in seen:
            raise ValueError('Invalid or repeated HUD updater offset')
        seen.add(offset)
        if row[10] == 'true':
            if omitted is not None or int(row[4], 0) != 0 or row[6] != '-':
                raise ValueError('Expected a single moved HUD instruction')
            omitted = (int(row[3], 0), row[5])
        elif row[5] != row[6] or int(row[3], 0) != int(row[4], 0):
            replacements.add((int(row[4], 0), row[6]))
    if omitted is not None and omitted not in replacements:
        raise ValueError('Missing destination for moved HUD instruction')
    if not seen:
        raise ValueError('Empty patch list')
    return ledger.rstrip(b'\r\n') + b'\n' + extra.rstrip().encode() + b'\n'


def build_slot(source, patches=None, *, check_raw=False):
    """Compile the owner in isolation and reject overflow or changed neighbors."""
    from tools.experiments.game_actor_state_tick_integration import same_functions, symbol_rows
    from tools.experiments.game_paired_ground_constructor_match import payload
    from tools.experiments.game_path_heading_turn_roles import bound_blob

    project = ROOT / 'conker'
    name = 'func_1509093C'
    target = 'build/src/game_BC510.c.o'
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        stage = root / 'conker'
        (stage / 'src').mkdir(parents=True)
        (stage / 'build/src').mkdir(parents=True)
        for item in ('include', 'tools', 'retail_layout.us.txt', 'asm', 'Makefile'):
            (stage / item).symlink_to(project / item)
        ledger = 'retail_word_patches.us.csv'
        data = (project / ledger).read_bytes()
        if patches is not None:
            data = candidate_ledger(data, patches.read_text())
        (stage / ledger).write_bytes(data)
        for item in ('ido', 'tools'):
            (root / item).symlink_to(ROOT / item)
        (stage / 'src/game_BC510.c').write_text(source)
        result = subprocess.run(['make', '--no-print-directory', target], cwd=stage,
                                capture_output=True, text=True)
        if result.returncode:
            raise RuntimeError(result.stdout + result.stderr)
        count = same_functions(project / target, stage / target, (name,))
        raw, refs = payload(stage / target, name)
        if any(symbol.startswith('__retail_overflow_') for rows in refs.values() for _, symbol in rows):
            raise ValueError('HUD updater requires an overflow trampoline')
        if len(raw) != 0x8B8:
            raise ValueError(f'Unexpected slot size {len(raw)}')
        elf = (project / 'build/conker.us.elf').read_bytes()
        symbols = {n: row[1] for _, n, row, _ in symbol_rows(elf) if n}
        if check_raw:
            # Make removes both compact objects. Replay only the main recipe,
            # since the no-unroll override belongs to func_1508F9F4.
            recipes = [shlex.split(line) for line in result.stdout.splitlines()
                       if line.startswith('../ido/ido5.3_recomp/cc ')]
            recipe, = [cmd for cmd in recipes if cmd[-2] == target + '.compact']
            subprocess.run(recipe, cwd=stage, check=True, capture_output=True)
            compact, relocs = payload(stage / recipe[-2], name)
            direct = struct.pack('>560I', *bound_blob(compact, relocs, symbols, elf_order=True))
            if hashlib.sha256(direct).hexdigest() != (
                    'f75424785cf9f13f7e96831099359e0270e1dc9c926d7e299af44b7fc0049947'):
                raise AssertionError('Unexpected unpatched HUD updater')
            verify_candidate(source, direct)
        words = bound_blob(raw, refs, symbols, elf_order=True)
        retail = struct.unpack_from('>558I', ROM.read_bytes(), 0xBDDEC)
        same = sum(a == b for a, b in zip(words, retail, strict=True))
        print(f'{count} unchanged neighbors, {same}/558 equal words in the padded slot')
        return struct.pack('>558I', *words)


def verify_candidate(source, raw):
    rom = ROM.read_bytes()
    gold = list(replay(rom[0xBDDEC:0xBE6A4], rom))
    observed = list(replay(raw, rom))
    for i, (expected, actual) in enumerate(zip(gold, observed, strict=True)):
        if expected != actual:
            raise AssertionError(f'Guest mismatch in case {i}')
    data = b''.join(b''.join(row) for row in gold)
    body = source[source.index('typedef struct { s16 x, y, z; u8 r, g, b, a; } HudShape;'):
                  source.index('extern Gfx D_80084160')]
    for opt in ('-O0', '-O2'):
        if native(body, opt) != data:
            raise AssertionError(f'Native mismatch at {opt}')
    print(f'{len(gold)} cases, {len(data)} trace bytes, {len(raw) // 4} words')


class HudModelReferenceTest(unittest.TestCase):
    def test_production_updater(self):
        source = (ROOT / 'conker/src/game_BC510.c').read_text()
        self.assertEqual(build_slot(source, check_raw=True), ROM.read_bytes()[0xBDDEC:0xBE6A4])

    def test_moved_address(self):
        source = 'game_BC510,func_1509093C,0x34C,0x3C040000,0,R_MIPS_HI16:D_800D2558,-,move,,,true'
        dest = 'game_BC510,func_1509093C,0x2B8,0x1825,0x3C040000,-,R_MIPS_HI16:D_800D2558,move,,,false'
        rows = source + '\n' + dest
        self.assertEqual(candidate_ledger(b'h', rows), b'h\n' + rows.encode() + b'\n')
        for invalid in (source, rows + '\n' + source.replace('34C', '350'),
                        rows.replace('2558', '2554', 1), rows.replace('3C04', '3C05', 1)):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                candidate_ledger(b'h', invalid)

    def test_private_ledger(self):
        row = 'game_BC510,func_1509093C,0x8B4,0x00000000,0x00000000,-,-,test,,,false'
        self.assertEqual(candidate_ledger(b'header\n', row), b'header\n' + row.encode() + b'\n')
        for invalid in ('', row + '\n' + row, row.replace('8B4', '8B8'), row.replace('8B4', '001'),
                        row.replace('9093C', '911F4'), row.replace('false', 'true')):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                candidate_ledger(b'header\n', invalid)
        with self.assertRaises(ValueError):
            candidate_ledger(row.encode(), row)

    def test_us_model(self):
        rom = ROM.read_bytes()
        code = rom[0xBDDEC:0xBE6A4]
        self.assertEqual(hashlib.sha256(code).hexdigest(),
                         '1e39bb023277e8f3642b5df661f8d9bc420aef8a20e78dbcddd3be95654b4206')
        call = struct.pack('>I', 0x0C000000 | ((ENTRY >> 2) & 0x3ffffff))
        self.assertEqual(rom.count(call), 1)
        self.assertEqual(rom[0xBC56C:0xBC570], call)
        rows = list(replay(code, rom))
        self.assertEqual(len(rows), 452)
        self.assertEqual(sum(1 in row[0] for row in rows), 176)
        for case, (calls, state, mesh, copy, base) in zip(cases(), rows, strict=True):
            value, active, frame, loaded, visible, delta, n, *_ = case
            enabled = active and value > 90
            self.assertEqual(state[58], 255 if enabled else 0)
            if not enabled:
                self.assertFalse(calls)
                continue
            self.assertEqual(state[59], n)
            if not loaded:
                self.assertTrue(calls.endswith(bytes([1, 2, 3, 2, 4])))
            first = 0x791 if value < 960 else 0x796 if value < 1200 else 0x79A
            second = 0xE41 if value < 480 else 0xE49
            self.assertEqual(struct.unpack_from('>4H', state, 48), (first, first, second, second))
            output = copy if frame else mesh
            for j in range(n):
                self.assertEqual(output[j * 16 + 15], base[j * 10 + 9])
        self.assertEqual(hashlib.sha256(b''.join(b''.join(row) for row in rows)).hexdigest(),
                         '1eb10f8b479e44542d1a48fcbcf19ea7e9faee38abb7099f6542a8c9671cd164')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--raw', type=Path)
    parser.add_argument('--build', action='store_true')
    parser.add_argument('--patches', type=Path, help='headerless local HUD word replacements for --build')
    args = parser.parse_args()
    if args.patches and not args.build:
        parser.error('--patches requires --build')
    if not args.build and not args.raw:
        parser.error('supply --build, --raw or both')
    source = args.source.read_text()
    raw = args.raw.read_bytes() if args.raw else None
    if args.build:
        slot = build_slot(source, args.patches)
        if raw is not None and raw != slot:
            raise ValueError('Supplied bytes differ from the isolated Make slot')
        raw = slot
    verify_candidate(source, raw)
