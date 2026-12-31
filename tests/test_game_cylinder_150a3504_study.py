"""Cylinder segment regression. Run test_owner under WSL before guest-only runs."""
import csv
import hashlib
from pathlib import Path
import random
import struct
import unittest

ROOT = Path(__file__).resolve().parents[2]
CONKER = ROOT / 'conker'
OUT = CONKER / 'build/game-cylinder-150A3504-regression'
ENTRY = 0x150A3504
CALLER = 0x150A34B0
BOUND = '8a0ec7294d883ac92e9d25dbb618ad5a451809da431a4c40d27aff8fc02a3038'


def cylinder_source(source):
    first = source.index('extern f32 D_8009F674, D_8009F678;')
    last = source.index('\n}', source.index('s32 func_150A3504(u8 *record', first)) + 2
    return source[first:last]


def retail(rom, pc, size):
    offset = pc - 0x15000000 + 0x2D4B0
    return rom[offset:offset + size]


class CylinderStudy(unittest.TestCase):
    def test_owner(self):
        from tools.experiments.game_remaining_donor_candidates import compile_owner
        from tools.experiments.game_actor_state_tick_integration import same_functions, elf_slot_offset
        from tools.pad_generated_object import parse_object

        elf = (CONKER / 'build/conker.us.elf').read_bytes()
        rom = (CONKER / 'conker.us.bin').read_bytes()
        for pc, size in ((ENTRY, 347 * 4), (CALLER, 84), (0x150A0D14, 120), (0x150AD780, 0x130)):
            start = elf_slot_offset(elf, pc, size)
            self.assertEqual(elf[start:start+size], retail(rom, pc, size))
        OUT.mkdir(exist_ok=True)
        source = (CONKER / 'src/game/generated_CDE80.c').read_text()
        stub = 's32 func_150A3504(u8 *record, f32 *start, f32 *end, f32 *output) {\n    return 0;\n}'
        previous = source.replace(cylinder_source(source), stub)
        self.assertEqual(previous.count(stub), 1)
        control, _ = compile_owner(ROOT, OUT, previous, 'control')
        obj, _ = compile_owner(ROOT, OUT, source, 'trial')
        name = 'func_150A3504'
        text, functions, relocs = parse_object(obj)
        self.assertEqual(same_functions(control, obj, (name,)), 27)
        start = functions[name]['value']
        size = functions[name]['size']
        self.assertEqual(size, 346 * 4)
        from tools.experiments.game_paired_ground_constructor_match import payload
        raw, sites = payload(obj, name)
        fitted, bindings = payload(CONKER / "build/src/game/generated_CDE80.c.o", name)
        self.assertEqual((len(raw), len(fitted), len(sites), len(bindings)), (1384, 1384, 8, 8))
        self.assertEqual(retail(rom, ENTRY + size, 4), bytes(4))
        with (CONKER / "retail_word_patches.us.csv").open() as stream:
            rows = [row for row in csv.DictReader(stream) if row["function"] == name]
        changes = [i for i in range(0, size, 4)
                   if raw[i:i+4] != fitted[i:i+4] or sites.get(i) != bindings.get(i)]
        self.assertEqual(len(rows), 208)
        self.assertEqual([int(row["offset"], 0) for row in rows], changes)
        for i, row in zip(changes, rows):
            self.assertEqual(row["omit"], "false")
            self.assertFalse(row["insert_after"] or row["insert_after_relocations"])
            for key, buf, rel in (("expected", raw, sites), ("replacement", fitted, bindings)):
                self.assertEqual(int(row[key], 0), struct.unpack_from(">I", buf, i)[0])
                refs = "|".join(":".join(pair) for pair in rel.get(i, [])) or "-"
                self.assertEqual(row[key + "_relocations"], refs)
        body = bytearray(text[start:start + size])
        for offset, refs in relocs.items():
            if start <= offset < start + size:
                ((kind, symbol),) = refs
                addr = int(symbol.split('_')[1], 16)
                add = {'R_MIPS_HI16': (addr + 32768) >> 16, 'R_MIPS_LO16': addr & 65535,
                       'R_MIPS_26': (addr >> 2) & 0x3FFFFFF}[kind]
                word, = struct.unpack_from('>I', body, offset - start)
                struct.pack_into('>I', body, offset - start, word + add)
        self.assertEqual(hashlib.sha256(body).hexdigest(), BOUND)
        target = retail(rom, ENTRY, 346 * 4)
        self.assertEqual(sum(body[i:i+4] == target[i:i+4] for i in range(0, size, 4)), 138)
        for code in (body, target):
            self.assertEqual(code[:4], bytes.fromhex('27bdff50'))

        def calls(code):
            return [(i, w) for i, (w,) in enumerate(struct.iter_unpack('>I', code)) if w >> 26 == 3]

        self.assertEqual(len(calls(body)), 4)
        self.assertEqual(calls(body), calls(target))
        (OUT / 'bound.bin').write_bytes(body)

    def test_z_segments(self):
        try:
            import unicorn as uc
            from unicorn import mips_const as reg
        except ImportError:
            self.skipTest('Requires Unicorn MIPS')
        rom = (CONKER / 'conker.us.bin').read_bytes()
        trial = (OUT / 'bound.bin').read_bytes()
        self.assertEqual(hashlib.sha256(trial).hexdigest(), BOUND)
        setup = 0x150A0D14
        record, start, end, output = 0x12000, 0x13000, 0x14000, 0x15000
        stop = 0x15001000

        fixtures = bytearray()
        constants = 0x22ED64 + 0x9F674 - 0x8A2A4
        for pos in (constants, constants+4):
            fixtures.extend(rom[pos:pos+4][::-1])

        def simulate(body):
            cpu = uc.Uc(uc.UC_ARCH_MIPS, uc.UC_MODE_BIG_ENDIAN | uc.UC_MODE_MIPS32)
            cpu.mem_map(0, 0x100000)
            cpu.mem_map(0x15000000, 0x100000)
            cpu.mem_write(CALLER, retail(rom, CALLER, ENTRY-CALLER))
            cpu.mem_write(ENTRY, body)
            cpu.mem_write(setup, retail(rom, setup, 120))
            cpu.mem_write(0x150AD780, retail(rom, 0x150AD780, 0x130))
            offset = 0x22ED64 + 0x9F5A0 - 0x8A2A4
            cpu.mem_write(0x9F5A0, rom[offset:offset+0x200])
            calls = []

            def entry(machine, pc, size, user):
                calls.append((pc, cpu.reg_read(reg.UC_MIPS_REG_F12) & 0xffffffff))

            def returned(machine, pc, size, user):
                calls[-1] += (cpu.reg_read(reg.UC_MIPS_REG_F0) & 0xffffffff,)

            # The cosine entry falls through to sine. Observe the four call
            # instructions themselves to avoid counting internal fallthrough.
            for index in (278, 281, 301, 304):
                pc = ENTRY + 4 * index
                cpu.hook_add(uc.UC_HOOK_CODE, entry, begin=pc, end=pc)
                cpu.hook_add(uc.UC_HOOK_CODE, returned, begin=pc+8, end=pc+8)

            def run(pc):
                cpu.reg_write(reg.UC_MIPS_REG_RA, stop)
                cpu.reg_write(reg.UC_MIPS_REG_SP, 0x70000)
                for j, addr in enumerate((record, start, end, output)):
                    cpu.reg_write(reg.UC_MIPS_REG_A0 + j, addr)
                cpu.emu_start(pc, stop, count=1500)
                self.assertEqual(cpu.reg_read(reg.UC_MIPS_REG_PC), stop)
                self.assertEqual(cpu.reg_read(reg.UC_MIPS_REG_SP), 0x70000)

            cases = [
                ((-10, 3, 0), (10, 3, 0), 1),
                ((0, 3, 0), (10, 3, 0), 1),
                ((0, -3, 0), (0, 12, 0), 0),
                ((-10, 3, 5), (10, 3, 5), 1),
                ((-10, 3, 6), (10, 3, 6), 0),
                ((-10, 12, 0), (10, 12, 0), 0),
                ((-10, -1, 0), (10, -1, 0), 0),
                ((-10, 0, 0), (-5, 0, 0), 1),
                ((-10, 10, 0), (10, 10, 0), 1),
                ((9, 3, 0), (10, 3, 0), 0),
                ((-10, 3, 0), (-9, 3, 0), 0),
                ((-10, 20, 0), (10, -10, 0), 1),
            ]
            rng = random.Random(0x150A3504)
            for i in range(1024):
                data = bytearray(52)
                expected = None
                if i < len(cases):
                    p, q, expected = cases[i]
                    struct.pack_into('>5h', data, 0, 0, 0, 0, 5, 10)
                else:
                    center = [rng.randint(-1000, 1000) for _ in range(3)]
                    struct.pack_into('>5h', data, 0, *center, i % 40, i % 55)
                    struct.pack_into('>ff', data, 12, rng.randint(-180, 180), rng.randint(-360, 360))
                    p, q = ([x + rng.randint(-64, 64) for x in center] for _ in range(2))
                    data[20] = int(i % 17 == 0)
                    data[21] = i % 256 if i % 11 == 0 else 0
                cpu.mem_write(record, bytes(data))
                cpu.mem_write(start, struct.pack('>3f', *p))
                cpu.mem_write(end, struct.pack('>3f', *q))
                cpu.mem_write(output-4, b'Q'*20)
                cpu.mem_write(0x6FC00, (b'\xA5' if body is trial else b'\x5A')*1024)
                run(setup)
                initial = bytes(cpu.mem_read(record, 52))
                calls.clear()
                run(CALLER)
                result = cpu.reg_read(reg.UC_MIPS_REG_V0)
                self.assertIn(result, (0, 1))
                if expected is not None:
                    self.assertEqual(result, expected, i)
                if data[20] == 1 or data[21] & 3:
                    self.assertEqual(result, 0)
                self.assertEqual(len(calls), 4 * result)
                self.assertEqual(cpu.mem_read(record, 52), initial)
                self.assertEqual(cpu.mem_read(start, 12), struct.pack('>3f', *p))
                self.assertEqual(cpu.mem_read(end, 12), struct.pack('>3f', *q))
                buf = bytes(cpu.mem_read(output-4, 20))
                self.assertEqual(buf[:4] + buf[-4:], b'Q'*8)
                if not result:
                    self.assertEqual(buf, b'Q'*20)
                if body is not trial:
                    fmt = '6h2f4B3I4f'
                    fixtures.extend(struct.pack('<'+fmt, *struct.unpack('>'+fmt, initial)))
                    fixtures.extend(struct.pack('<6fB', *p, *q, result))
                    for pc, angle, value in calls:
                        fixtures.extend(struct.pack('<II', angle, value))
                    fixtures.extend(struct.pack('<5I', *struct.unpack('>5I', buf)))
                yield result, buf, tuple(calls)

        hits = 0
        for i, (a, b) in enumerate(zip(simulate(retail(rom, ENTRY, 347*4)), simulate(trial), strict=True)):
            self.assertEqual(a, b, i)
            hits += a[0]
        self.assertEqual(i, 1023)
        self.assertEqual(hits, 151)
        (OUT / 'segments.bin').write_bytes(fixtures)
