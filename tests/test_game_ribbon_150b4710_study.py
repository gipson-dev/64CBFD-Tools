"""Selector 7 ribbon. Run test_owner under WSL before guest-only runs."""
import hashlib
import re
import subprocess
from pathlib import Path
import struct
import unittest

ROOT = Path(__file__).resolve().parents[2]
CONKER = ROOT / 'conker'
OUT = CONKER / 'build/game-ribbon-150b4710-color'
ENTRY = 0x150B4710
CALLER = 0x15147C4C
BOUND = '5154238007cc82173a3e69febb5e2e391ad3deada3fe14b8030cfdb0a0deda6c'


def retail(rom, pc, size):
    offset = pc - 0x15000000 + 0x2D4B0
    return rom[offset:offset + size]


class RibbonStudy(unittest.TestCase):
    def test_owner(self):
        from tools.experiments.game_remaining_donor_candidates import compile_owner
        from tools.experiments.game_actor_state_tick_integration import same_functions, elf_slot_offset
        from tools.pad_generated_object import parse_object

        elf = (CONKER / 'build/conker.us.elf').read_bytes()
        rom = (CONKER / 'conker.us.bin').read_bytes()
        for pc, expected in ((ENTRY, retail(rom, ENTRY, 2384)),
                             (CALLER, retail(rom, CALLER, 208)),
                             (0x8008A2A4 + 7 * 4, struct.pack('>I', ENTRY))):
            start = elf_slot_offset(elf, pc, len(expected))
            self.assertEqual(elf[start:start + len(expected)], expected)
        OUT.mkdir(exist_ok=True)
        source = (CONKER / 'src/game/generated_E1280.c').read_text()
        start = source.index('Gfx *func_150B4710(')
        stop = source.index('\n}', start) + 2
        baseline = source[:start] + 's32 func_150B4710() { return 0; }' + source[stop:]
        control, _ = compile_owner(ROOT, OUT, baseline, 'control')
        obj, _ = compile_owner(ROOT, OUT, source, 'trial')
        name = 'func_150B4710'
        text, functions, relocs = parse_object(obj)
        self.assertGreater(same_functions(control, obj, (name,)), 0)
        start = functions[name]['value']
        size = functions[name]['size']
        self.assertEqual(size, 596 * 4)
        body = bytearray(text[start:start + size])
        for offset, refs in relocs.items():
            if start <= offset < start + size:
                ((kind, symbol),) = refs
                addr = 0x10022EC0 if symbol == 'memcpy' else int(symbol.split('_')[1], 16)
                add = {'R_MIPS_HI16': (addr + 32768) >> 16, 'R_MIPS_LO16': addr & 65535,
                       'R_MIPS_26': (addr >> 2) & 0x3FFFFFF}[kind]
                word, = struct.unpack_from('>I', body, offset - start)
                struct.pack_into('>I', body, offset - start, word + add)
        digest = hashlib.sha256(body).hexdigest()
        self.assertEqual(digest, BOUND)
        target = retail(rom, ENTRY, 596 * 4)
        self.assertEqual(sum(body[i:i+4] == target[i:i+4] for i in range(0, size, 4)), 404)
        # Keep the retail frame, both endpoint slots, and the sync byte passed to helpers.
        self.assertEqual(body[:4], target[:4])
        for index, offset in ((166, 256), (217, 268)):
            self.assertEqual(struct.unpack_from('>H', body, 4 * index + 2)[0], offset)
        # The sync byte now uses the retail temporary. Only three temporary
        # lifetimes in the opening still differ, each with a single consumer.
        self.assertEqual(body[46*4:50*4], target[46*4:50*4])
        for index in (275, 405, 409, 412):
            self.assertEqual(body[index*4:index*4+4], target[index*4:index*4+4])
        (OUT / 'bound.bin').write_bytes(body)
        (OUT / 'retail.bin').write_bytes(target)
        self.check_draw_registers()

    def check_draw_registers(self):
        def instructions(name):
            data = subprocess.check_output([
                'mips-linux-gnu-objdump', '-D', '-z', '-bbinary', '-mmips:4300', '-EB', str(OUT / name)])
            return [line.split('\t', 2)[2] for line in data.decode().splitlines() if line.count('\t') >= 2]

        # After the final setup call the temporary GPRs rotate as a group.
        raw = instructions('bound.bin')
        target = instructions('retail.bin')
        self.assertEqual((len(raw), len(target)), (596, 596))
        # The cursor points to a separate vertex buffer. The red byte at
        # +12 and the V halfword at +10 do not overlap. Both reloads read
        # the same stack slot. Match each store with its cursor reload.
        self.assertEqual(raw[310:314], [
            'lw\tt5,284(sp)', 'sb\tt0,12(t5)', 'lw\tt7,284(sp)', 'sh\tt6,10(t7)'])
        self.assertEqual(raw[307], 'li\tt6,17344')
        # Move V setup above the Z conversion using t5. The conversion
        # still owns t6 until its halfword store at word 304.
        self.assertFalse(any('t5' in op for op in raw[300:310]))
        raw.insert(300, raw.pop(307).replace('t6', 't5'))
        raw[310:314] = [raw[312].replace('t7', 't6'),
                        raw[313].replace('t6', 't5').replace('t7', 't6'),
                        raw[310].replace('t5', 't7'), raw[311].replace('t5', 't7')]
        # Map the temporary registers back to the schedule checked below.
        # The two initial sample paths use different register assignments.
        for start, stop, order in ((166, 195, '9345678'), (195, 596, '7839546')):
            for i in range(start, stop):
                raw[i] = re.sub(r'\bt([3-9])\b', lambda m: 't' + order[int(m[1])-3], raw[i])
        # Carry the mapped V constant in the retail temporary through
        # the existing register permutation below.
        self.assertEqual(raw[300], 'li\tt3,17344')
        raw[300] = raw[300].replace('t3', 't7')
        # The angle loaded at 306 is consumed at 308 in the original t4.
        # Only the destination of that shift participates in the rename.
        self.assertEqual(raw[308], 'sll\tt8,t4,0x6')
        raw[308] = raw[308].replace('t8', 't6')
        inverse = dict(zip('3456789', '7594863'))
        for i in (307, *range(309, 580)):
            raw[i] = re.sub(r'\bt([3-9])\b', lambda m: 't' + inverse[m[1]], raw[i])
        self.assertEqual(raw[286], target[286])
        for start, end, actual, expected in ((62, 64, 't5', 't6'),
                                             (69, 72, 't7', 't5'),
                                             (147, 148, 't7', 't3')):
            for i in (start, end):
                self.assertIn(actual, raw[i])
                raw[i] = raw[i].replace(actual, expected)
        self.assertEqual(raw[:153], target[:153])
        # The zero-normal moves must already be in retail order.
        for i in (270, 273, 407, 410):
            self.assertEqual(raw[i], target[i])
        for i in range(153, 596):
            raw[i] = re.sub(r'\bt[3-9]\b', lambda m: 't' + str(int(m[0][1]) % 7 + 3), raw[i])
        # The previous angle load already precedes the next record address.
        # Restore the retail interleave of the independent alpha and vector
        # chains after the position copy. No stores cross any other stores.
        order = (237, *range(218, 223), 231, 232, 234, 233, 235, 236, 223,
                 238, 239, 224, 225, 240, 241, 226, *range(242, 248),
                 227, 248, 228, 229, 230)
        self.assertEqual(sorted(order), list(range(218, 249)))
        raw[218:249] = [raw[i] for i in order]
        for i in (173, 197, 211, 551):
            self.assertTrue(raw[i].startswith('addu\t') and raw[i].endswith(',s2'))
            op, left, right = raw[i].split(',')
            raw[i] = ','.join((op, right, left))
        # The saved a3 slot now matches without adjusting the disassembly.
        for i, op in ((521, 'sw'), (526, 'lw')):
            self.assertEqual(raw[i], op + '\ta3,156(sp)')
        self.assertEqual(raw[153:], target[153:])

    def test_native_edge(self):
        """Check both starting vertices at every phase, with and without a live head."""
        import tempfile
        fixture = Path(__file__).with_name('fixtures') / 'ribbon_edge_150b4710.c'
        with tempfile.TemporaryDirectory() as folder:
            tmp = Path(folder)
            (tmp / 'string.h').write_text('void *memcpy(void *, const void *, unsigned int);\n')
            (tmp / 'math.h').write_text('float sqrtf(float);\n')
            text = (CONKER / 'src/game/generated_E1280.c').read_text()
            owner = tmp / 'generated_E1280.c'
            owner.write_text(text)
            exe = tmp / 'edge'
            for opt in ('-O0', '-O2', '-O3', 'wrong-phase', 'wrong-red'):
                negative = opt.startswith('wrong-')
                if negative:
                    start = text.index('Gfx *func_150B4710(')
                    edit = ('entry->angle << 6', 'entry->angle << 5') if opt == 'wrong-phase' else (
                        'cursor->v.cn[0] = 255;', 'cursor->v.cn[0] = 254;')
                    owner.write_text(text[:start] + text[start:].replace(*edit, 1))
                subprocess.run([
                    'gcc', '-m32', '-O2' if negative else opt, '-ffunction-sections',
                    '-fdata-sections', '-fno-strict-aliasing', '-Wl,--gc-sections',
                    '-DF3DEX_GBI_2', '-D_LANGUAGE_C', '-D_FINALROM', '-Iinclude',
                    '-Iinclude/2.0L', '-Iinclude/2.0L/PR', '-I' + folder,
                    '-nostdlib', '-static', '-fno-pie', '-ffreestanding',
                    str(fixture), '-o', str(exe)], cwd=CONKER, check=True, capture_output=True)
                self.assertEqual(subprocess.run([exe], timeout=10).returncode, 3 if opt == 'wrong-red' else int(negative), opt)

    def test_z_dispatch(self):
        try:
            import unicorn as uc
            from unicorn import mips_const as reg
        except ImportError:
            self.skipTest('Requires Unicorn MIPS')
        rom = (CONKER / 'conker.us.bin').read_bytes()
        trial = (OUT / 'bound.bin').read_bytes()
        self.assertEqual(hashlib.sha256(trial).hexdigest(), BOUND)
        self.assertEqual(rom[0x22ED80:0x22ED84], struct.pack('>I', ENTRY))
        actor, samples, vertices, dl, eye, profile = 0x12000, 0x13000, 0x14000, 0x15000, 0x16000, 0x18000
        helpers = (0x151462C8, 0x151D5D60, 0x15142E24, 0x15142B7C, 0x1513F4E4,
                   0x15142C10, 0x15142FBC, 0x10022EC0)

        def simulate(body):
            cpu = uc.Uc(uc.UC_ARCH_MIPS, uc.UC_MODE_BIG_ENDIAN | uc.UC_MODE_MIPS32)
            cpu.mem_map(0, 0x200000)
            cpu.mem_map(0x15000000, 0x200000)
            cpu.mem_map(0x10022000, 0x1000)
            cpu.mem_write(CALLER, retail(rom, CALLER, 208))
            cpu.mem_write(ENTRY, bytes(body))
            cpu.mem_write(0x8A2C0, struct.pack('>I', ENTRY))
            cpu.mem_write(0xD2C9C, struct.pack('>I', 0x50))

            def helper(machine, pc, size, data):
                a, b, c, d = [machine.reg_read(reg.UC_MIPS_REG_A0 + j) for j in range(4)]
                # Compare arguments, including the stack tail of the material call.
                arity = (9, 5, 11, 3, 3, 6, 4, 3)[helpers.index(pc)]
                sp = machine.reg_read(reg.UC_MIPS_REG_SP)
                tail = bytes(machine.mem_read(sp + 16, max(0, arity - 4) * 4))
                calls.append((pc, (a, b, c, d)[:arity], tail))
                result = a + 8
                if pc == 0x151D5D60:
                    self.assertEqual((a, b, c), (actor + 132, view & 0xFFFFFFFF, 32 * capacity + 160))
                    machine.mem_write(d, struct.pack('>I', vertices if available else 0))
                elif pc == 0x10022EC0:
                    self.assertEqual((b, c), (a - 32, 32))
                    machine.mem_write(a, bytes(machine.mem_read(b, c)))
                    result = a
                machine.reg_write(reg.UC_MIPS_REG_V0, result)
                machine.reg_write(reg.UC_MIPS_REG_PC, machine.reg_read(reg.UC_MIPS_REG_RA))

            for pc in helpers:
                cpu.hook_add(uc.UC_HOOK_CODE, helper, begin=pc, end=pc)
            for i in range(256):
                calls = []
                capacity, live, view = 3 + i % 7, i // 7 % 2, i % 9 - 4
                head, steps = i // 4 % capacity, 1 + i // 3 % (capacity - 1)
                count = (0, 1, 255)[i % 11] if i % 11 < 3 else capacity
                available = i % 13 != 0
                obj = bytearray(160)
                obj[49], obj[37], obj[44] = 7, capacity, count
                obj[45], obj[46] = (head - steps - 1 + live) % capacity, head
                struct.pack_into('>H', obj, 30, live * 2 + i % 2 * 32)
                struct.pack_into('>II', obj, 148, samples, profile)
                struct.pack_into('>3f', obj, 16, *(0 if i % 5 == 0 else (k * 47 - i) / 4 for k in range(3)))
                cpu.mem_write(actor, bytes(obj))
                cpu.mem_write(0xDBFF0, struct.pack('>I', eye - 760 - view * 2464))
                cpu.mem_write(eye, struct.pack('>3f', *((k * 31 - i) / 2 for k in range(3))))
                cpu.mem_write(profile + 28, bytes([2 * (i % 4)]))
                cpu.mem_write(profile + 36, struct.pack('>Bxh', i, -81 if i % 6 == 0 else 231))
                cpu.mem_write(profile + 50, bytes([i % capacity, 77, (i + 1) % capacity, 89]))
                for j in range(capacity):
                    xyz = [0 if i % 5 == 0 else ((j * 37 + k * 43 + i * 17) % 89 - 41) * 2.25 for k in range(3)]
                    cpu.mem_write(samples + 36 * j, struct.pack(
                        '>3f12xfH2xB3x', *xyz, (j + 2) * 1.75, (i + j * 17) % 256, (j * 47 + i * 13) % 256))
                cpu.mem_write(vertices, b'X' * 640)
                cpu.mem_write(dl, b'X' * 320)
                cpu.reg_write(reg.UC_MIPS_REG_SP, 0x70000)
                cpu.reg_write(reg.UC_MIPS_REG_RA, 0x15001000)
                cpu.reg_write(reg.UC_MIPS_REG_A0, dl - 8)
                cpu.reg_write(reg.UC_MIPS_REG_A1, actor)
                cpu.reg_write(reg.UC_MIPS_REG_A2, view & 0xFFFFFFFF)
                cpu.emu_start(CALLER, 0x15001000, count=8000)
                self.assertEqual(cpu.reg_read(reg.UC_MIPS_REG_PC), 0x15001000)
                self.assertEqual(cpu.reg_read(reg.UC_MIPS_REG_SP), 0x70000)
                drawn = 2 <= count < 128 and available
                end = cpu.reg_read(reg.UC_MIPS_REG_V0)
                self.assertEqual(end, dl + (40 + steps * 24 if drawn else 0))
                expected = helpers[:7 if drawn else 2 if 2 <= count < 128 else 1]
                self.assertEqual(tuple(call[0] for call in calls[:len(expected)]), expected)
                self.assertTrue(all(call[0] == helpers[-1] for call in calls[len(expected):]))
                yield calls, cpu.mem_read(samples, capacity * 36), cpu.mem_read(vertices, 640), cpu.mem_read(dl, 320)

        for i, (original, candidate) in enumerate(zip(simulate(retail(rom, ENTRY, 2384)), simulate(trial))):
            self.assertEqual(original, candidate, i)
