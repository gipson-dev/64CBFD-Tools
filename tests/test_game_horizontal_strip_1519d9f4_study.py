"""Selector 3 horizontal strip regression. Run test_owner under WSL before guest-only runs."""
import csv
import hashlib
import itertools
from pathlib import Path
import struct
import unittest

from tools.tests.strip_mips import add, execute

ROOT = Path(__file__).resolve().parents[2]
CONKER = ROOT / 'conker'
OUT = CONKER / 'build/game-horizontal-strip-1519D9F4-vertex'
ENTRY = 0x1519D9F4
CALLER = 0x15147C4C
BOUND = '14db3b6139b9987eaac3de898db1de3b7617ab2fe36904e2f04e166a8b866dc4'


def retail(rom, pc, size):
    offset = pc - 0x15000000 + 0x2D4B0
    return rom[offset:offset + size]


class HorizontalStripStudy(unittest.TestCase):
    def test_owner(self):
        from tools.experiments.game_remaining_donor_candidates import compile_owner
        from tools.experiments.game_actor_state_tick_integration import same_functions, elf_slot_offset
        from tools.pad_generated_object import parse_object

        elf = (CONKER / 'build/conker.us.elf').read_bytes()
        rom = (CONKER / 'conker.us.bin').read_bytes()
        for pc, expected in ((ENTRY, retail(rom, ENTRY, 2048)),
                             (CALLER, retail(rom, CALLER, 208)),
                             (0x8008A2A4 + 3 * 4, struct.pack('>I', ENTRY))):
            start = elf_slot_offset(elf, pc, len(expected))
            self.assertEqual(elf[start:start + len(expected)], expected)
        OUT.mkdir(exist_ok=True)
        source = (CONKER / 'src/game/generated_1CA420.c').read_text()
        stub = 's32 func_1519D9F4() {\n    return 0;\n}'
        first = source.index('extern u8 D_80090CD4[];')
        last = source.index('\n}', source.index('Gfx *func_1519D9F4(', first)) + 2
        control, _ = compile_owner(ROOT, OUT, source[:first] + stub + source[last:], 'control')
        obj, _ = compile_owner(ROOT, OUT, source, 'trial')
        name = 'func_1519D9F4'
        text, functions, relocs = parse_object(obj)
        self.assertEqual(same_functions(control, obj, (name,)), len(functions) - 1)
        start = functions[name]['value']
        size = functions[name]['size']
        self.assertEqual(size, 512 * 4)
        from tools.experiments.game_paired_ground_constructor_match import payload

        raw, refs = payload(obj, name)
        fitted, bindings = payload(CONKER / 'build/src/game/generated_1CA420.c.o', name)
        self.assertEqual((len(fitted), len(refs), len(bindings)), (2048, 19, 19))
        offsets = [i for i in range(0, size, 4)
                   if raw[i:i+4] != fitted[i:i+4] or refs.get(i) != bindings.get(i)]
        with (CONKER / 'retail_word_patches.us.csv').open(newline='') as stream:
            rows = [r for r in csv.DictReader(stream) if r['function'] == name]
        self.assertEqual(len(rows), 144)
        self.assertEqual([int(r['offset'], 0) for r in rows], offsets)
        for i, row in zip(offsets, rows):
            self.assertFalse(row['insert_after'] or row['insert_after_relocations'])
            self.assertEqual(row['omit'], 'false')
            for key, data, table in (('expected', raw, refs), ('replacement', fitted, bindings)):
                self.assertEqual(int(row[key], 0), struct.unpack_from('>I', data, i)[0])
                label = '|'.join(':'.join(pair) for pair in table.get(i, []))
                self.assertEqual(row[key + '_relocations'], label or '-')
        body = bytearray(text[start:start + size])
        for offset, refs in relocs.items():
            if start <= offset < start + size:
                ((kind, symbol),) = refs
                addr = 0x10022EC0 if symbol == 'memcpy' else int(symbol.split('_')[1], 16)
                add = {'R_MIPS_HI16': (addr + 32768) >> 16, 'R_MIPS_LO16': addr & 65535,
                       'R_MIPS_26': (addr >> 2) & 0x3FFFFFF}[kind]
                word, = struct.unpack_from('>I', body, offset - start)
                struct.pack_into('>I', body, offset - start, word + add)
        self.assertEqual(hashlib.sha256(body).hexdigest(), BOUND)
        target = retail(rom, ENTRY, 512 * 4)
        self.assertEqual(sum(body[i:i+4] == target[i:i+4] for i in range(0, size, 4)), 368)
        self.assertEqual(body[:15 * 4], target[:15 * 4])
        # Second vertex instructions now match at these sites.
        for index in (292, 302, 306, 307, 308, 310, 312):
            self.assertEqual(body[index*4:index*4+4], target[index*4:index*4+4])
        calls = [19, 107, 117, 121, 126, 136, 434]
        for code in (target, body):
            words = struct.unpack('>512I', code)
            self.assertEqual([i for i, word in enumerate(words) if word >> 26 == 3], calls)
            for i, offset in ((17, 196), (95, 149), (110, 149), (150, 164),
                              (194, 164), (230, 176), (468, 164), (482, 176)):
                self.assertEqual(words[i] & 0xffff, offset, i)
        for i in calls:
            self.assertEqual(body[i*4:i*4+4], target[i*4:i*4+4])
        self.assertEqual(compare_paths(target, body), ([6, 14, 6, 6, 16], [{182}, {182}]))
        for index, mask in ((19, 1), (42, 1), (43, 1), (78, 1), (79, 1), (107, 1),
                            (140, 1), (293, 2), (295, 2), (297, 2), (299, 1),
                            (307, 2), (309, 1), (311, 1), (313, 1), (320, 2),
                            (299, 1 << 16), (320, 1 << 16), (434, 1), (446, 1), (502, 1), (503, 4)):
            changed = bytearray(body)
            word, = struct.unpack_from('>I', body, index * 4)
            struct.pack_into('>I', changed, index * 4, word ^ mask)
            with self.subTest(index=index), self.assertRaises(AssertionError):
                compare_paths(target, changed)
        (OUT / 'bound.bin').write_bytes(body)

    def test_z_dispatch(self):
        try:
            import unicorn as uc
            from unicorn import mips_const as reg
        except ImportError:
            self.skipTest('Requires Unicorn MIPS')
        rom = (CONKER / 'conker.us.bin').read_bytes()
        trial = (OUT / 'bound.bin').read_bytes()
        self.assertEqual(hashlib.sha256(trial).hexdigest(), BOUND)
        self.assertEqual(rom[0x22ED70:0x22ED74], struct.pack('>I', ENTRY))
        actor, samples, vertices, dl, profile = 0x12000, 0x13000, 0x14000, 0x15000, 0x18000
        helpers = (0x151462C8, 0x151D5D60, 0x15142E24, 0x15142C10, 0x1513F4E4,
                   0x15142B7C, 0x15142FBC, 0x10022EC0)

        def simulate(body):
            cpu = uc.Uc(uc.UC_ARCH_MIPS, uc.UC_MODE_BIG_ENDIAN | uc.UC_MODE_MIPS32)
            cpu.mem_map(0, 0x200000)
            cpu.mem_map(0x15000000, 0x200000)
            cpu.mem_map(0x10022000, 0x1000)
            cpu.mem_write(CALLER, retail(rom, CALLER, 208))
            cpu.mem_write(ENTRY, bytes(body))
            cpu.mem_write(0x8A2B0, struct.pack('>I', ENTRY))
            cpu.mem_write(0xD2C9C, struct.pack('>I', 0x50))

            def helper(machine, pc, size, data):
                a, b, c, d = [machine.reg_read(reg.UC_MIPS_REG_A0 + j) for j in range(4)]
                # Compare arguments, including the stack tail of the material call.
                arity = (9, 5, 11, 6, 3, 3, 4, 3)[helpers.index(pc)]
                sp = machine.reg_read(reg.UC_MIPS_REG_SP)
                tail = bytes(machine.mem_read(sp + 16, max(0, arity - 4) * 4))
                args = list((a, b, c, d)[:arity] + struct.unpack('>' + 'I' * (len(tail) // 4), tail))
                if pc != 0x151462C8:
                    self.assertEqual(sp, 0x70000 - 56 - 200)
                if pc == 0x15142E24:
                    self.assertEqual(args[1:], [0x80090CD4, 0, 0, 0, 0, 31, 0, 0, sp + 149, 3])
                if pc in (0x15142E24, 0x15142C10, 0x1513F4E4, 0x15142FBC):
                    j = 9 if pc == 0x15142E24 else arity - 1
                    self.assertEqual(args[j], sp + 149)
                    self.assertEqual(machine.mem_read(args[j], 1), bytes([1]))
                    args[j] = 'sync'
                calls.append((pc, args))
                result = a + 8
                if pc == 0x151D5D60:
                    self.assertEqual(d, sp + 196)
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
            for i in range(288):
                calls = []
                capacity, live, view = 3 + i % 7, i // 7 % 2, i % 4
                head, steps = i // 4 % capacity, 1 + i // 3 % (capacity - 1)
                count = (0, 1, 255)[i % 11] if i % 11 < 3 else capacity
                available = i % 13 != 0
                # Exercise the minimum drawable count with both history sources.
                edge = i >= 256
                if edge:
                    count, steps, live, available = 2, 1, i & 1, True
                    lifetime = (-32768, -1, 1, 32767)[(i >> 1) & 3]
                    mark = 255 if i & 8 else 0
                    phase = 255 if i & 16 else 0
                obj = bytearray(160)
                obj[49], obj[37], obj[44] = 3, capacity, count
                obj[45], obj[46] = (head - steps - 1 + live) % capacity, head
                struct.pack_into('>H', obj, 30, live * 2 + i % 2 * 32)
                struct.pack_into('>II', obj, 148, samples, profile)
                struct.pack_into('>3f', obj, 16, *(0 if i % 5 == 0 else (k * 47 - i) / 4 for k in range(3)))
                cpu.mem_write(actor, bytes(obj))
                xscale, zscale = (i % 9 - 4) * 0.25, (i % 7 - 3) * 0.25
                cpu.mem_write(0xDD1E8 + 4 * view, struct.pack('>f', xscale))
                cpu.mem_write(0xDD1D8 + 4 * view, struct.pack('>f', zscale))
                flags = 0 if edge else 2 * (i % 4)
                fade = (i % capacity, 77, (i + 1) % capacity, 89)
                cpu.mem_write(profile + 6, bytes([flags]))
                cpu.mem_write(profile + 64, bytes([i & 255]))
                cpu.mem_write(profile + 92, bytes(fade))
                for j in range(capacity):
                    xyz = [0 if i % 5 == 0 else ((j * 37 + k * 43 + i * 17) % 89 - 41) * 2.25 for k in range(3)]
                    cpu.mem_write(samples + 36 * j, struct.pack(
                        '>3f12xfh2xBB2x', *xyz, (j + 2) * 1.75,
                        lifetime if edge else (i + j * 17) % 513 - 128,
                        mark if edge else (i * 71 + j * 11) % 256,
                        phase if edge else (j * 47 + i * 13) % 256))
                records = bytearray(cpu.mem_read(samples, 36 * capacity))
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
                expected_vertices = bytearray()
                if drawn:
                    # Work in ring order. A zero fade count runs until the head is reached.
                    for bit, start, direction, (length, delta) in (
                            (2, obj[45], 1, fade[:2]), (4, head - 1, -1, fade[2:])):
                        if flags & bit:
                            for n in range(length or capacity):
                                idx = (start + n * direction) % capacity
                                address = 36 * idx + 32
                                factor = n * delta & 255
                                records[address] = factor if bit == 2 else (records[address] * factor) >> 8
                                if (idx + direction) % capacity == head:
                                    break
                    prev = None
                    for pair in range(steps + 1):
                        idx = (head - 1 - pair + (live if pair else 0)) % capacity
                        x, y, z, scale, life, opacity, u = struct.unpack_from('>3f12xfh2xBB2x', records, idx * 36)
                        if not pair and live:
                            x, y, z = struct.unpack_from('>3f', obj, 16)
                        # Inputs are small multiples of powers of two, exact through these operations.
                        offsets = (-256, 0) if prev is not None and prev < u else (0,)
                        for offset in offsets:
                            for side in (1, -1):
                                expected_vertices.extend(struct.pack(
                                    '>hhhHhh4B', int(x + side * xscale * scale), int(y),
                                    int(z - side * zscale * scale), 0, (u + offset) * 64,
                                    1984 if side > 0 else 0, 255, 255, 255, (opacity * life >> 8) & 255))
                        prev = u
                self.assertEqual(cpu.mem_read(samples, 36 * capacity), records, i)
                self.assertEqual(cpu.mem_read(vertices, 640), expected_vertices.ljust(640, b'X'), i)
                yield calls, cpu.mem_read(samples, capacity * 36), cpu.mem_read(vertices, 640), cpu.mem_read(dl, 320)

        for i, (original, candidate) in enumerate(zip(simulate(retail(rom, ENTRY, 2048)), simulate(trial))):
            self.assertEqual(original, candidate, i)


SAVED = (16, 17, 18, 19, 31)
ARITY = {19: 5, 107: 11, 117: 6, 121: 3, 126: 3, 136: 4, 434: 3}

def trace(code, retail, decisions, loop=False, visited=None):
    # Compare arbitrary entries to the two fade loops, material setup and drawing.
    # The sample base, stride and both width floats now use the retail registers.
    # Pair live registers by role. The likely back edge replays the first position load.
    start = 325 if retail else 326
    common = (16, 17, 18, 19)
    roles = {
        37: common + (8, 7) + ((2, 3, 4) if retail else (2, 6, 5)),
        69: common + (8, 7) + ((2, 6, 5) if retail else (4, 6, 5)),
        93: common + (8, 7),
        start: common + (8, 9, 12, 13, 7) + (10, 11, 34, 44),
    }
    base = (16, 52, 56, 60, 64, 68, 149, 196, 208)

    def offsets(at):
        return base + ((176, 180, 184) if at == start else ())
    r = {0: 0, 29: ('sp',) if loop else ('offset', ('sp',), 200)}
    stack = {}
    events, reads = [], []

    def invariant(at):
        assert r[29] == ('sp',)
        return tuple(r[i] for i in roles[at]), tuple(stack[k] for k in offsets(at))

    if loop:
        r.update({reg: ('role', i) for i, reg in enumerate(roles[loop])})
        stack.update({off: ('entry', off) for off in offsets(loop)})
        stack[210] = ('low16', stack[208])

    else:
        r.update({reg: ('incoming', reg) for reg in (*SAVED, 4, 5, 6)})
    pc = loop
    first = True
    choices = iter(decisions)

    def check_stack(off, width, op, reg):
        expected = 1 if off in (149, 154, 155) else 2 if off in (152, 210) else 4
        assert width == expected, (off, op, width)
        if off == 208 and op == 43:
            stack[210] = ('low16', r[reg])
        if off == 210:
            assert op == 33

    # Only the second vertex changes store order. The allocator supplies
    # a writable vertex array separate from the frame. Check each stream's
    # exact order and prove the nine disjoint fields carry the same values.
    # Keep every other event ordered, including the final flag store.
    first_store, last_store = (293, 319) if retail else (293, 320)
    fields = (0, 2, 4, 8, 10, 12, 13, 14, 15)
    order = fields if retail else (2, 8, 10, 12, 4, 13, 14, 15, 0)
    window = None

    def step(i):
        nonlocal window
        if i == first_store:
            window = len(events), len(reads), stack[196]
        if visited is not None:
            visited.add(i)
        execute(code[i], r, stack, events, reads, check_stack)
        if i == last_store:
            begin, loads, cursor = window
            assert len(reads) == loads and stack[196] == cursor
            writes = events[begin:]
            assert len(writes) == len(order)
            by_offset = {}
            for off, event in zip(order, writes):
                assert event[:3] == ('store', 41 if off < 12 else 40, add(cursor, off))
                by_offset[off] = event
            events[begin:] = [by_offset[off] for off in fields]
            window = None

    while True:
        if pc in roles and not first:
            events.append(('enter', 325 if pc == start else pc, invariant(pc)))
            break
        first = False
        if visited is not None:
            visited.add(pc)
        w = code[pc]
        op, s, t = w >> 26, w >> 21 & 31, w >> 16 & 31
        if op == 3:
            step(pc+1)
            count = ARITY[pc]
            args = tuple(r[4+j] if j < 4 else stack[4*j] for j in range(count))
            extra = stack[149] if pc in (107,117,121,136) else None
            events.append(('call', w, args, extra))
            for reg in (*range(1, 16), 24, 25, 31, *range(32, 52), 'lo', 'cc'):
                r.pop(reg, None)
            r[2] = ('return', pc)
            if pc == 19:
                stack[196] = ('allocated',)
            pc += 2
        elif w == 0x03e00008:
            step(pc+1)
            events.append(('return', r[2], r[29], tuple(r[i] for i in SAVED)))
            break
        elif op in (1, 4, 5, 17, 20, 21) and (op != 17 or s == 8):
            if op == 4 and s == t == 0:
                take = True
            else:
                pred = r['cc'] if op == 17 else (r[s], None if op == 1 else r[t])
                events.append(('branch', op, t if op in (1,17) else None, pred))
                take = next(choices)
            if pc == 502 and take:
                if visited is not None:
                    visited.add(503)
                assert code[503] == code[start] and pc + 1 + (w & 65535) - 65536 == start + 1
                events.append(('repeat', invariant(start)))
                break
            if take or not (op in (20,21) or op == 1 and t == 3):
                step(pc+1)
            pc = pc + 1 + ((w & 65535) - (65536 if w & 32768 else 0)) if take else pc + 2
        else:
            step(pc)
            pc += 1
    assert window is None
    return events, sorted(reads, key=repr)


def compare_paths(target, body):
    if not __debug__:
        raise RuntimeError('Path checks require enabled assertions')
    ref, raw = (struct.unpack('>512I', code) for code in (target, body))
    visited = set(), set()
    counts = []
    for loop in (0, 37, 69, 93, 325):
        paths = set()
        for bits in itertools.product((False, True), repeat=5):
            left = trace(ref, True, bits, loop, visited[0])
            right = trace(raw, False, bits, 326 if loop == 325 else loop, visited[1])
            assert left == right, (loop, bits)
            paths.add(bits[:sum(event[0] == 'branch' for event in left[0])])
        counts.append(len(paths))
    return counts, [set(range(512)) - seen for seen in visited]
