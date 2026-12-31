"""Replay the US per-view billboard callback and optional unpatched IDO bytes."""
import argparse
import hashlib
from pathlib import Path
import struct
import unittest

ROM = Path(__file__).resolve().parents[2] / 'conker/conker.us.bin'
ENTRY = 0x151408A4
ACTOR, CAMERA, EYE, MESH, ATTACHED = 0x10000, 0x12000, 0x14000, 0x16000, 0x18000
HELPERS = (0x15144CEC, 0x15144B34, 0x151D5D60, 0x10022EC0, 0x151028AC, 0x151C96DC, 0x15141818)


def case_group(i):
    if i < 512:
        return i % 32, i // 32
    return 32 + (i - 512) // 128 * 8 + i % 8, (i % 128) // 8


def replay(rom, code):
    from unicorn import Uc, UC_ARCH_MIPS, UC_HOOK_CODE, UC_MODE_BIG_ENDIAN, UC_MODE_MIPS32
    from unicorn import mips_const as r

    cpu = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
    cpu.mem_map(0, 0x200000)
    cpu.mem_map(0x15000000, 0x200000)
    cpu.mem_map(0x10000000, 0x30000)
    cpu.mem_write(ENTRY, code)
    for addr, size in ((0x89630, 64), (0x89F90, 12), (0xA51F8, 8)):
        start = addr + 0x1A4AC0
        cpu.mem_write(addr, rom[start:start + size])

    def put(addr, fmt, *values):
        cpu.mem_write(addr, struct.pack('>' + fmt, *values))

    def hook(u, pc, size, index):
        calls.append(index)
        a, b, c, e = (u.reg_read(r.UC_MIPS_REG_A0 + j) for j in range(4))
        sp = u.reg_read(r.UC_MIPS_REG_SP)
        fifth, sixth = struct.unpack('>II', u.mem_read(sp + 16, 8))
        if index == 0:
            assert a == ACTOR + 0x34 and sixth == view
            put(b, 'ff', px, py)
            put(c, 'f', {12: 30 / 32, 13: 31 / 32}.get(case, 1.0))
            put(e, 'f', 0.0)
            put(fifth, 'f', 0.5)
            result = int(case != 2)
        elif index == 1:
            assert a == view
            result = EYE
        elif index == 2:
            assert (a, b, c) == (ACTOR + 0x100, view, 64)
            put(e, 'I', 0 if case == 7 else MESH + 64 * frame)
            put(fifth, 'B', fresh)
            result = 0
        elif index == 3:
            assert (a, b, c) == (MESH + 64 * (calls.count(3) - 1), ACTOR + 0xC0, 64)
            u.mem_write(a, bytes(u.mem_read(b, c)))
            result = a
        else:
            assert (index, a, b) == (4 + selector, ACTOR, view)
            result = int(case != 0)
        u.reg_write(r.UC_MIPS_REG_V0, result)

    for j, address in enumerate(HELPERS):
        put(address, 'I', 0x03E00008)
        cpu.hook_add(UC_HOOK_CODE, hook, begin=address, end=address, user_data=j)

    for i in range(768):
        case, group = case_group(i)
        view, frame, fresh = group % 4, (group >> 2) & 1, group >> 3
        selector = (i % 3) if case == 0 else (i + group) % 4 - 1
        calls = []
        cpu.mem_write(ACTOR, bytes(0x200))
        cpu.mem_write(MESH, bytes([0xAB]) * 128)
        cpu.mem_write(ATTACHED, bytes([0xCD]) * 64)
        cpu.mem_write(ACTOR + 0xC0, bytes(range(64)))
        put(ACTOR + 0x100 + 4 * view, 'I', MESH)
        put(ACTOR + 0x169, 'b', selector)
        put(ACTOR + 0x2B, 'B', (i * 13) & 255)
        flags = 0 if case == 1 else 2
        if case >= 16:
            flags |= 4
        if case >= 12:
            flags |= 0x10
        if case in (15, 22, 39):
            flags |= 0x10000
        put(ACTOR + 0x58, 'I', flags)
        put(ACTOR + 0x34, 'fff', 4, 5, 6)
        end = (4, 5, 6) if case == 8 else (4, 5, 506) if case >= 16 else (7, 6, 10)
        put(ACTOR + 0x40, 'fff', *end)
        eye = (4, 45, 6) if case == 9 else (24, 16, -100 if case in (10, 15, 22) else 100 + i)
        if case >= 40:
            # Force first-use normalization for signed, vertical and degenerate axes.
            direction = ((-3, 0, -4), (-1, 0, 0), (0, 1, 0), (0, -1, 0),
                         (0, 0, -1), (3, -4, 0), (0, 0, 0), (0, 0, -1))[case - 40]
            put(ACTOR + 0x58, 'I', flags & ~4)
            put(ACTOR + 0x34, '6f', -8, 16, -32, direction[0] - 8, direction[1] + 16, direction[2] - 32)
            eye = (-48, 96 if case == 42 else -64, 40 if case in (46, 47) else -104)
        elif case >= 32:
            # Use an origin of zero so the single-precision threshold survives subtraction.
            put(ACTOR + 0x34, '6f', 0, 0, 0, 0, 0, 500)
            eye = ((0, 5, 0.0001), (0, 5, 0.000101), (0.0001, 5, 0.0001),
                   (0.000101, 5, 0.0001), (0, 0, 64), (0, 0, 63),
                   (1, 0, 0), (1, 0, 0))[case - 32]
        put(EYE, 'fff', *eye)
        put(ACTOR + 0x110, '9f', 15, 20, 6, 7, 0.1, 0.02, 1, 0.4, 1 if case == 11 else 0.0005)
        if case in (36, 37):
            put(ACTOR + 0x130, 'f', 1 / 64)
        put(ACTOR + 0x154, 'If', ATTACHED if case % 3 else 0, 1.25)
        put(ACTOR + 0x15C + view * 2, 'H', 0 if case in (12, 13) else (i * 373) & 65535)
        put(ACTOR + 0x164 + view, 'B', 128)
        put(0xBE628, 'I', CAMERA)
        put(0xBE9C0, 'B', frame)
        cam = CAMERA + 0x180 * view
        put(cam + 0x24, '4f', 0, 240, 0, 320)
        put(cam + 0x44 + frame * 16, 'h', 2)
        put(cam + 0x4C + frame * 16, 'h', 0)
        px = {3: -1, 4: 321, 16: 0, 17: 320}.get(case, 180.75)
        py = {5: -1, 6: 241, 16: 0, 17: 240}.get(case, 96.5)
        for reg, val in ((r.UC_MIPS_REG_A0, ACTOR), (r.UC_MIPS_REG_A1, view),
                         (r.UC_MIPS_REG_SP, 0x50000), (r.UC_MIPS_REG_RA, 0x15000000),
                         (r.UC_MIPS_REG_S0, 0x12345678)):
            cpu.reg_write(reg, val)
        cpu.emu_start(ENTRY, 0x15000000, count=2000)
        assert cpu.reg_read(r.UC_MIPS_REG_PC) == 0x15000000
        assert cpu.reg_read(r.UC_MIPS_REG_SP) == 0x50000
        assert cpu.reg_read(r.UC_MIPS_REG_S0) == 0x12345678
        yield (cpu.reg_read(r.UC_MIPS_REG_V0), bytes(calls), bytes(cpu.mem_read(ACTOR, 0x170)),
               bytes(cpu.mem_read(MESH, 128)), bytes(cpu.mem_read(ATTACHED, 64)))


def compare(rom, candidate):
    count = 0
    for i, (a, b) in enumerate(zip(replay(rom, rom[0x16DD54:0x16E654]), replay(rom, candidate), strict=True)):
        if a != b:
            raise AssertionError(f'Case {i} differs in fields {[j for j in range(5) if a[j] != b[j]]}')
        count += bool(a[0])
    print(f'768 cases, {count} quads, {len(candidate) // 4} words')


def make_candidate(source, *, check_raw=False):
    """Require a complete in-slot function and unchanged neighboring relocations."""
    import subprocess
    import tempfile
    from tools.experiments.game_actor_state_tick_integration import same_functions, symbol_rows
    from tools.experiments.game_paired_ground_constructor_match import payload
    from tools.experiments.game_path_heading_turn_roles import bound_blob

    project = ROM.parent
    name = 'func_151408A4'
    target = 'build/src/game_16DC80.c.o'
    with tempfile.TemporaryDirectory() as tmp:
        stage = Path(tmp) / 'conker'
        (stage / 'src').mkdir(parents=True)
        (stage / 'build/src').mkdir(parents=True)
        for item in ('include', 'tools', 'retail_layout.us.txt', 'asm', 'Makefile', 'retail_word_patches.us.csv'):
            (stage / item).symlink_to(project / item)
        for item in ('ido', 'tools', 'scripts'):
            (stage.parent / item).symlink_to(project.parent / item)
        (stage / 'src/game_16DC80.c').write_text(source)
        result = subprocess.run(['make', '--no-print-directory', target], cwd=stage,
                                capture_output=True, text=True)
        if result.returncode:
            raise RuntimeError(result.stdout + result.stderr)
        count = same_functions(project / target, stage / target, (name,))
        raw, refs = payload(stage / target, name)
        if len(raw) != 2304 or any(sym.startswith('__retail_overflow_')
                                   for rows in refs.values() for _, sym in rows):
            raise ValueError('Billboard candidate does not fit the original slot')
        elf = (project / 'build/conker.us.elf').read_bytes()
        symbols = {n: row[1] for _, n, row, _ in symbol_rows(elf) if n}
        if check_raw:
            import csv
            import shlex
            from tools.experiments.game_billboard_schedule import guards

            if count != 15:
                raise AssertionError('Unexpected neighbor count')
            recipe = shlex.split(result.stdout.splitlines()[0])
            if recipe[-3:] != ['-o', target + '.compact', 'src/game_16DC80.c']:
                raise AssertionError('Unexpected IDO recipe')
            compiled = subprocess.run(recipe, cwd=stage, capture_output=True, text=True)
            if compiled.returncode:
                raise RuntimeError(compiled.stdout + compiled.stderr)
            body, bindings = payload(stage / (target + '.compact'), name)
            with (stage / 'retail_word_patches.us.csv').open(newline='') as ledger:
                rows = [row[2:7] for row in csv.reader(ledger) if row[1:2] == [name]]
            if bindings[884] != [('R_MIPS_HI16', '.rodata')] or bindings[888] != [('R_MIPS_LO16', '.rodata')]:
                raise AssertionError('Unexpected horizontal tolerance binding')
            for i in (884, 888):
                bindings[i] = [(bindings[i][0][0], 'D_800A51F8')]
            if len(rows) != 398 or rows != list(guards(body, bindings)):
                raise AssertionError('Unexpected billboard guard fields')
            before = struct.pack('>576I', *bound_blob(body, bindings, symbols, elf_order=True))
            if hashlib.sha256(before).hexdigest() != '213474bfd8575b56a2f39c1f5985ec8b6f6cf347d2e774e00c5434bc9c43a2ad':
                raise AssertionError('Unexpected unpatched billboard code')
            compare(ROM.read_bytes(), before)
        words = bound_blob(raw, refs, symbols, elf_order=True)
        retail = struct.unpack_from('>576I', ROM.read_bytes(), 0x16DD54)
        same = sum(a == b for a, b in zip(words, retail, strict=True))
        print(f'{count} unchanged neighbors, {same}/576 equal words')
        return struct.pack('>576I', *words)


def native_check(source, rom):
    import subprocess
    import tempfile
    from tools.tests.test_game_projected_packet_draw import native_command
    data = bytearray()
    for result, calls, actor, mesh, attachment in replay(rom, rom[0x16DD54:0x16E654]):
        data.extend(calls + struct.pack('>I', result) + actor[64:76] + actor[88:93] + attachment[48:49])
        data.extend(actor[0x134:0x154] + actor[0x164:0x168] + mesh)
    body = source[source.index('typedef struct {\n    f32 width, height, farWidth, farHeight;'):
                  source.index('void func_151411A4(')]
    prefix = """#include <ultra64.h>
typedef struct { f32 x, y, z; } struct17;
extern s32 D_800BE628;
extern u8 D_800BE9C0;
extern void *memcpy(void *, const void *, unsigned);
extern f32 fabsf(f32);
"""
    fixture = Path(__file__).with_name('fixtures') / 'billboard_151408a4.c'
    with tempfile.TemporaryDirectory() as tmp:
        c = Path(tmp) / 'billboard.c'
        c.write_text(prefix + body + fixture.read_text())
        exe = c.with_suffix('')
        for opt in ('-O0', '-O2'):
            subprocess.run([*native_command(opt), '-Wno-unused-variable', '-fno-strict-aliasing',
                            c, '-o', exe], cwd=ROM.parents[1], check=True)
            result = subprocess.check_output([exe])
            if result != data:
                raise AssertionError(f'Native mismatch at {opt}')
    print(f'Native -O0 and -O2 matched {len(data)} trace bytes')


class BillboardTest(unittest.TestCase):
    def test_production(self):
        source = (ROM.parent / 'src/game_16DC80.c').read_text()
        rom = ROM.read_bytes()
        slot = make_candidate(source, check_raw=True)
        self.assertEqual(slot, rom[0x16DD54:0x16E654])
        compare(rom, slot)
        native_check(source, rom)

    def test_strict_cutoffs(self):
        rom = ROM.read_bytes()
        # Change one c.lt.s to c.le.s at a time. Equality must reject the draw.
        for word, case in ((225, 514), (230, 512), (255, 516)):
            with self.subTest(word=word):
                altered = bytearray(rom[0x16DD54:0x16E654])
                self.assertEqual(altered[word * 4 + 3], 0x3C)
                altered[word * 4 + 3] = 0x3E
                with self.assertRaisesRegex(AssertionError, f'Case {case} differs'):
                    compare(rom, bytes(altered))

    def test_threshold_mutation(self):
        rom = ROM.read_bytes()
        altered = bytearray(rom[0x16DD54:0x16E654])
        self.assertEqual(altered[324 * 4 + 3], 31)
        altered[324 * 4 + 3] = 32
        with self.assertRaisesRegex(AssertionError, 'Case 13 differs'):
            compare(rom, bytes(altered))

    def test_retail(self):
        rom = ROM.read_bytes()
        self.assertEqual(rom[0x22E8E0:0x22E8E4], struct.pack('>I', ENTRY))
        rows = list(replay(rom, rom[0x16DD54:0x16E654]))
        self.assertEqual(len(rows), 768)
        for i, (result, calls, actor, mesh, attachment) in enumerate(rows):
            case, group = case_group(i)
            view = group % 4
            frame = group // 4 % 2
            expected = case not in (*range(8), 9, 10, 11, 32, 34, 36, 38, 47)
            if case >= 40:
                self.assertTrue(actor[0x5B] & 4)
                x, y, z = struct.unpack_from('>3f', actor, 0x40)
                self.assertAlmostEqual((x + 8)**2 + (y - 16)**2 + (z + 32)**2, 500**2, delta=0.1)
                if case == 46:
                    self.assertEqual((x, y, z), (-8, 16, 468))
            self.assertEqual(result, MESH + frame * 64 if expected else 0, i)
            self.assertEqual(calls.count(3), 2 if group >= 8 and case >= 8 else 0)
            if expected:
                if case in (12, 13):
                    self.assertEqual(actor[0x164 + view], 143 if case == 12 else 112)
                if case % 3:
                    self.assertEqual(attachment[48], actor[92] * actor[43] >> 8)
                for j in range(frame * 64, frame * 64 + 64, 16):
                    self.assertEqual(mesh[j + 6:j + 8], bytes(2))
        def pack(row):
            return struct.pack('>I', row[0]) + b''.join(row[1:])

        trace = b''.join(map(pack, rows[:512]))
        edges = b''.join(map(pack, rows[512:640]))
        self.assertEqual(hashlib.sha256(edges).hexdigest(), 'e9de5e97d5b57f29dab42a1d5623a6a503f15624d539688f81a212cfa3114461')
        self.assertEqual(hashlib.sha256(trace).hexdigest(), 'ad1c506db924bacf2c70dec2946b4a9c533ce9a6d5be3510721f4ddaabed6a42')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('candidate', type=Path)
    parser.add_argument('--source', type=Path)
    parser.add_argument('--build', action='store_true', help='compare source and bytes via isolated Make')
    args = parser.parse_args()
    candidate = args.candidate.read_bytes()
    if args.build:
        if not args.source:
            parser.error('--build requires --source')
        if make_candidate(args.source.read_text()) != candidate:
            raise ValueError('Supplied bytes differ from the isolated Make slot')
    compare(ROM.read_bytes(), candidate)
    if args.source:
        native_check(args.source.read_text(), ROM.read_bytes())
