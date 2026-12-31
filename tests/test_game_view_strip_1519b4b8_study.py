"""Selector 12 view strip regression. Run test_owner under WSL before guest-only runs."""
import hashlib
from pathlib import Path
import struct
import unittest

from tools.tests.strip_mips import execute

ROOT = Path(__file__).resolve().parents[2]
CONKER = ROOT / 'conker'
OUT = CONKER / 'build/game-view-strip-1519B4B8-vectors'
ENTRY = 0x1519B4B8
CALLER = 0x15147C4C
BOUND = 'fd6605f8a6a67277c44b055218de060699dd41b688c8b025418d38cca169aefc'


def retail(rom, pc, size):
    offset = pc - 0x15000000 + 0x2D4B0
    return rom[offset:offset + size]


class ViewStripStudy(unittest.TestCase):
    def test_owner(self):
        from tools.experiments.game_remaining_donor_candidates import compile_owner
        from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
        from tools.pad_generated_object import parse_object
        from tools.check_actor_ring_proximity_151987cc_pool import verify

        elf = (CONKER / 'build/conker.us.elf').read_bytes()
        rom = (CONKER / 'conker.us.bin').read_bytes()
        for pc, expected in ((ENTRY, retail(rom, ENTRY, 601 * 4)),
                             (CALLER, retail(rom, CALLER, 208)),
                             (0x8008A2D4, struct.pack('>I', ENTRY))):
            start = elf_slot_offset(elf, pc, len(expected))
            self.assertEqual(elf[start:start + len(expected)], expected)
        OUT.mkdir(exist_ok=True)
        source = (CONKER / 'src/game/generated_1C2C60.c').read_text()
        # Removing this renderer changes how IDO schedules func_1519C56C.
        # Check all 69 live definitions and relocations against the build manifest.
        obj, _ = compile_owner(ROOT, OUT, source, 'trial')
        name = 'func_1519B4B8'
        text, functions, relocs = parse_object(obj)
        self.assertEqual(len(functions), 69)
        verify(obj, CONKER / 'game_flamethrower_15198570_owner.json')
        start = functions[name]['value']
        size = functions[name]['size']
        self.assertEqual(size, 601 * 4)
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
        target = retail(rom, ENTRY, 601 * 4)
        self.assertEqual(sum(body[i:i+4] == target[i:i+4] for i in range(0, size, 4)), 365)
        # Visibility, allocation and the first material calls are direct.
        self.assertEqual(body[:157*4], target[:157*4])
        for first, end in ((185, 204), (210, 217), (228, 237), (314, 318),
                           (329, 334), (451, 455), (517, 523), (559, 562),
                           (575, 576), (577, 579), (584, 586)):
            self.assertEqual(body[first*4:end*4], target[first*4:end*4])
        # Direction and eye vector calculations now match at these sites.
        for index in (243, 245, 249, 382, 384, 388):
            self.assertEqual(body[index*4:index*4+4], target[index*4:index*4+4])
        # The position copy uses t3 as its stack base and t5 for the middle word.
        for index, expected in ((565, 0x27ab0128), (567, 0x8c4d0004),
                                (572, 0xad610000), (576, 0xad610008)):
            self.assertEqual(struct.unpack_from('>I', body, index * 4)[0], expected)
        for code in (body, target):
            self.assertEqual(code[:4], bytes.fromhex('27bdfec8'))
            self.assertEqual([i for i, (word,) in enumerate(struct.iter_unpack('>I', code)) if word >> 26 == 3],
                             [100, 114, 121, 140, 147, 151, 164, 530])
        (OUT / 'bound.bin').write_bytes(body)

    def test_paths(self):
        target = retail((CONKER / 'conker.us.bin').read_bytes(), ENTRY, 601 * 4)
        body = (OUT / 'bound.bin').read_bytes()
        self.assertEqual(hashlib.sha256(body).hexdigest(), BOUND)
        self.assertEqual(compare_paths(target, body), [125, 16])
        # Each case changes one gate, helper, floating operation, delay slot or restore.
        for index, mask in ((24, 4), (84, 1), (90, 1), (91, 1), (100, 1), (110, 16), (114, 1), (121, 1),
                            (191, 1), (268, 14), (273, 1), (407, 14), (412, 1), (525, 14),
                            (530, 1), (585, 1), (586, 4), (589, 8)):
            changed = bytearray(body)
            word, = struct.unpack_from('>I', body, index * 4)
            struct.pack_into('>I', changed, index * 4, word ^ mask)
            with self.subTest(index=index), self.assertRaises(AssertionError):
                compare_paths(target, changed)

    def test_z_dispatch(self):
        try:
            import unicorn as uc
            from unicorn import mips_const as reg
        except ImportError:
            self.skipTest('Requires Unicorn MIPS')
        rom = (CONKER / 'conker.us.bin').read_bytes()
        trial = (OUT / 'bound.bin').read_bytes()
        self.assertEqual(hashlib.sha256(trial).hexdigest(), BOUND)
        self.assertEqual(rom[0x22ED94:0x22ED98], struct.pack('>I', ENTRY))
        actor, samples, vertices, dl, eye, profile = 0x12000, 0x13000, 0x14000, 0x15000, 0x16000, 0x18000
        helpers = (0x151462C8, 0x150A6360, 0x151D5D60, 0x15144B34, 0x15142E24,
                   0x15142B7C, 0x1513F4E4, 0x15142FBC, 0x10022EC0)

        def simulate(body):
            cpu = uc.Uc(uc.UC_ARCH_MIPS, uc.UC_MODE_BIG_ENDIAN | uc.UC_MODE_MIPS32)
            cpu.mem_map(0, 0x200000)
            cpu.mem_map(0x15000000, 0x200000)
            cpu.mem_map(0x10022000, 0x1000)
            cpu.mem_write(CALLER, retail(rom, CALLER, 208))
            cpu.mem_write(ENTRY, bytes(body))
            cpu.mem_write(0x8A2D4, struct.pack('>I', ENTRY))
            cpu.mem_write(0xD2C9C, struct.pack('>I', 0x50))

            def helper(machine, pc, size, data):
                a, b, c, d = [machine.reg_read(reg.UC_MIPS_REG_A0 + j) for j in range(4)]
                # Compare arguments, including the stack tail of the material call.
                arity = (9, 8, 5, 1, 11, 3, 3, 4, 3)[helpers.index(pc)]
                sp = machine.reg_read(reg.UC_MIPS_REG_SP)
                tail = bytes(machine.mem_read(sp + 16, max(0, arity - 4) * 4))
                args = list((a, b, c, d)[:arity] + struct.unpack('>' + 'I' * (len(tail) // 4), tail))
                if pc != 0x151462C8:
                    self.assertEqual(sp, 0x70000 - 56 - 312)
                if pc == 0x151D5D60:
                    self.assertTrue(sp + 48 <= d <= sp + 308)
                    args[3] = 'cursor'
                if pc in (0x15142E24, 0x1513F4E4, 0x15142FBC):
                    j = 9 if pc == 0x15142E24 else arity - 1
                    self.assertTrue(sp + 48 <= args[j] < sp + 312)
                    self.assertEqual(machine.mem_read(args[j], 1), bytes([1]))
                    args[j] = 'sync'
                calls.append((pc, args))
                result = a + 8
                if pc == 0x151D5D60:
                    self.assertEqual((a, b, c), (actor + 132, view & 0xFFFFFFFF, 32 * capacity + 160))
                    machine.mem_write(d, struct.pack('>I', vertices if available else 0))
                elif pc == 0x150A6360:
                    self.assertEqual((a, b), (0x90000 + view * 384, 0x800D9C10 + view * 64))
                    result = int(visible)
                elif pc == 0x15144B34:
                    self.assertEqual(a, view)
                    result = eye
                elif pc == 0x10022EC0:
                    self.assertEqual((b, c), (a - 32, 32))
                    machine.mem_write(a, bytes(machine.mem_read(b, c)))
                    result = a
                machine.reg_write(reg.UC_MIPS_REG_V0, result)
                machine.reg_write(reg.UC_MIPS_REG_PC, machine.reg_read(reg.UC_MIPS_REG_RA))

            for pc in helpers:
                cpu.hook_add(uc.UC_HOOK_CODE, helper, begin=pc, end=pc)
            cpu.mem_write(0xBE628, struct.pack('>I', 0x90000))
            cpu.mem_write(0xA4AE0, struct.pack('>II', 0x30, 0x84))
            off = 0x22ED64 + 0xA8AF4 - 0x8A2A4
            cpu.mem_write(0xA8AF4, rom[off:off + 4])
            for i in range(288):
                calls = []
                capacity, live, view = 3 + i // 2 % 7, i // 7 % 2, i % 4
                head, steps = i // 4 % capacity, 1 + i // 3 % (capacity - 1)
                count = (0, 1, 255)[i % 11] if i % 11 < 3 else capacity
                available = i % 13 != 0
                # Exercise the minimum drawable count with both history sources.
                edge = i >= 256
                if edge:
                    count, steps, live, available = 2, 1, i & 1, True
                flags = 0 if edge else (0, 1, 0x10, 0x20, 0x30, 0x31, 0x21)[i % 7]
                enabled, visible = i // 3 % 2, i % 5 != 1
                cpu.mem_write(0xBE616, bytes([enabled]))
                cpu.mem_write(profile + 336, bytes([flags]))
                obj = bytearray(160)
                obj[49], obj[37], obj[44] = 12, capacity, count
                obj[45], obj[46] = (head - steps - 1 + live) % capacity, head
                struct.pack_into('>H', obj, 30, live * 2 + i % 2 * 32)
                struct.pack_into('>II', obj, 148, samples, profile)
                struct.pack_into('>3f', obj, 16, *(0 if i % 5 == 0 else (k * 47 - i) / 4 for k in range(3)))
                cpu.mem_write(actor, bytes(obj))
                cpu.mem_write(eye, struct.pack('>3f', *((k * 31 - i) / 2 for k in range(3))))
                cpu.mem_write(profile + 58, bytes([i & 255]))
                cpu.mem_write(profile + 44, struct.pack('>f', (i % 15 - 4) * 1.75))
                # Keep at most one wrap within the allocated history.
                origin = (i * 331) % 32768
                cpu.mem_write(profile + 324, struct.pack('>f', 10.75 if edge else origin))
                for j in range(capacity):
                    xyz = [0 if i % 5 == 0 else ((j * 37 + k * 43 + i * 17) % 89 - 41) * 2.25 for k in range(3)]
                    age = (head - 1 - j) % capacity
                    phase = (origin + (age + 1) * 3011) % 32768
                    if edge:
                        # Both truncate to 10. Only the live starting point wraps.
                        phase = 10.25 if age == 0 else 10.75
                    cpu.mem_write(samples + j * 40, struct.pack(
                        '>3f12xf4xB3xf', *xyz, (j + 2) * 1.75, (i + j * 17) % 256, phase))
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
                allowed = 2 <= count < 128 and (enabled or flags & 0x30 != 0x30)
                checked = allowed and flags & 1
                allocate = allowed and (not checked or visible)
                drawn = allocate and available
                end = cpu.reg_read(reg.UC_MIPS_REG_V0)
                self.assertEqual(end, dl + (32 + steps * 24 if drawn else 0), i)
                expected = helpers[:1] + (helpers[1:2] if checked else ())
                expected += helpers[2:8 if drawn else 3 if allocate else 2]
                self.assertEqual(tuple(call[0] for call in calls[:len(expected)]), expected)
                self.assertTrue(all(call[0] == helpers[-1] for call in calls[len(expected):]))
                limit = capacity * 32 + 160
                self.assertEqual(cpu.mem_read(vertices + limit, 640 - limit), b'X' * (640 - limit))
                if edge:
                    self.assertEqual(len(calls) - len(expected), live)
                    if live:
                        self.assertEqual(struct.unpack('>H', cpu.mem_read(vertices + 40, 2))[0], 0x800A)
                        self.assertEqual(struct.unpack('>H', cpu.mem_read(vertices + 72, 2))[0], 10)
                yield calls, cpu.mem_read(samples, capacity * 40), cpu.mem_read(vertices, 640), cpu.mem_read(dl, 320)

        for i, (original, candidate) in enumerate(zip(simulate(retail(rom, ENTRY, 2404)), simulate(trial))):
            self.assertEqual(original, candidate, i)


# Compare setup and one arbitrary iteration with separate input and output buffers.
# Check the shared stack layout at the helper boundaries and at the loop header.
# Timing, floating exceptions and unused stack padding are outside this model.
SAVED = (16, 17, 18, 19, 31, *range(52, 64, 2))
ARITY = {100: 8, 114: 5, 121: 1, 140: 11, 147: 3, 151: 3, 164: 4, 530: 3}


def trace(code, decisions, loop=False, visited=None):
    start, back = (369, 585)
    cursor, sync = (200, 227)
    roles = (4, 7, 8, 9, 16, 17, 18, 19)
    slots = (*range(48, 96, 8), *range(100, 120, 4), *range(284, 308, 4), cursor,
             204, 208, 220)
    r = {0: 0, 29: ('sp',) if loop else ('offset', ('sp',), 312)}
    stack = {}
    events, reads = [], []

    def invariant():
        assert r[29] == ('sp',)
        return tuple(r[i] for i in roles), tuple(stack[k] for k in slots)

    if loop:
        r.update({reg: ('role', i) for i, reg in enumerate(roles)})
        stack.update({off: ('entry', i) for i, off in enumerate(slots)})
    else:
        r.update({reg: ('incoming', reg) for reg in (*SAVED, 4, 5, 6)})
    pc = start if loop else 0
    choices = iter(decisions)

    def check_stack(off, width, op, reg):
        assert width == (8 if 48 <= off < 96 else 1 if off == sync else 4)
        assert 16 <= off <= 320 and off % width == 0
        assert off in (sync, cursor) or off + width <= sync or off > sync

    def step(i):
        if visited is not None:
            visited.add(i)
        execute(code[i], r, stack, events, reads, check_stack)

    while True:
        if pc == start and not loop:
            events.append(('enter', invariant()))
            break
        if visited is not None:
            visited.add(pc)
        w = code[pc]
        op, s, t = w >> 26, w >> 21 & 31, w >> 16 & 31
        if op == 3:
            step(pc+1)
            count = ARITY[pc]
            args = tuple(r[4+j] if j < 4 else stack[4*j] for j in range(count))
            if pc == 114:
                assert args[3] == ('offset', ('sp',), cursor)
                args = (*args[:3], 'cursor', args[4])
            if pc in (140, 151, 164):
                j = 9 if pc == 140 else count - 1
                assert args[j] == ('offset', ('sp',), sync)
                args = (*args[:j], ('sync', stack[sync]), *args[j+1:])
                stack[sync] = ('sync-result', pc)
            events.append(('call', w, args))
            for reg in (*range(1, 16), 24, 25, 31, *range(32, 52), 'lo', 'cc'):
                r.pop(reg, None)
            r[2] = ('return', pc)
            if pc == 114:
                stack[cursor] = ('allocated',)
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
                # Equality with zero is symmetric. Keep ordered comparisons intact.
                if op == 17 and pred[1] == 50 and pred[3] == 0:
                    pred = (pred[0], pred[1], 0, pred[2])
                events.append(('branch', op, t if op in (1,17) else None, pred))
                take = next(choices)
            # The taken likely branch replays the first loop load in its delay slot.
            if pc == back and take:
                if visited is not None:
                    visited.add(back + 1)
                assert code[back + 1] == code[start] and pc + 1 + (w & 65535) - 65536 == start + 1
                events.append(('repeat', invariant()))
                break
            if take or not (op in (20,21) or op == 1 and t == 3):
                step(pc+1)
            pc = pc + 1 + (w & 65535) if take else pc + 2
        else:
            step(pc)
            pc += 1
    return events, sorted(reads, key=repr)


def compare_paths(target, body):
    if not __debug__:
        raise RuntimeError('Path checks require enabled assertions')
    ref, raw = (tuple(w for w, in struct.iter_unpack('>I', code)) for code in (target, body))
    visited = set(), set()
    counts = []
    for loop in (False, True):
        paths = set()
        pending = [()]
        while pending:
            bits = pending.pop()
            try:
                left = trace(ref, bits, loop, visited[0])
            except StopIteration:
                assert len(bits) < 16
                pending.extend([bits + (False,), bits + (True,)])
                continue
            right = trace(raw, bits, loop, visited[1])
            assert left == right, (loop, bits)
            paths.add(bits[:sum(event[0] == 'branch' for event in left[0])])
        counts.append(len(paths))
    # Branch-likely gates replay these two loads in their delay slots.
    for code, seen in zip((ref, raw), visited):
        assert set(range(len(code))) - seen == {24, 191}
        assert code[24] == code[21] and code[191] == code[170]
    return counts
