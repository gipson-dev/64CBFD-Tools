"""Selector 2 attachment strip regression. Run test_owner under WSL before guest-only runs."""
import hashlib
import itertools
from pathlib import Path
import struct
import unittest

ROOT = Path(__file__).resolve().parents[2]
CONKER = ROOT / 'conker'
OUT = CONKER / 'build/game-attachment-strip-15197148-study'
ENTRY = 0x15197148
CALLER = 0x15147C4C
BOUND = '089c68bce317deacdcd85c91be9185f54d26243d393553c74ec2344dad5759e1'


def retail(rom, pc, size):
    offset = pc - 0x15000000 + 0x2D4B0
    return rom[offset:offset + size]


class AttachmentStripStudy(unittest.TestCase):
    def test_owner(self):
        from tools.experiments.game_remaining_donor_candidates import compile_owner
        from tools.experiments.game_actor_state_tick_integration import same_functions, elf_slot_offset
        from tools.pad_generated_object import parse_object

        elf = (CONKER / 'build/conker.us.elf').read_bytes()
        rom = (CONKER / 'conker.us.bin').read_bytes()
        for pc, expected in ((ENTRY, retail(rom, ENTRY, 2224)),
                             (CALLER, retail(rom, CALLER, 208)),
                             (0x8008A2A4 + 2 * 4, struct.pack('>I', ENTRY))):
            start = elf_slot_offset(elf, pc, len(expected))
            self.assertEqual(elf[start:start + len(expected)], expected)
        OUT.mkdir(exist_ok=True)
        source = (CONKER / 'src/game/generated_1C2C60.c').read_text()
        stub = 's32 func_15197148() {\n    return 0;\n}'
        first = source.rindex('typedef struct {', 0, source.index('} EffectTexture15197148;'))
        last = source.index('\n}', source.index('Gfx *func_15197148(', first)) + 2
        control, _ = compile_owner(ROOT, OUT, source[:first] + stub + source[last:], 'control')
        obj, _ = compile_owner(ROOT, OUT, source, 'trial')
        name = 'func_15197148'
        text, functions, relocs = parse_object(obj)
        self.assertEqual(same_functions(control, obj, (name,)), 68)
        start = functions[name]['value']
        size = functions[name]['size']
        self.assertEqual(size, 556 * 4)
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
        target = retail(rom, ENTRY, 556 * 4)
        self.assertEqual(sum(body[i:i+4] == target[i:i+4] for i in range(0, size, 4)), 157)
        self.assertEqual(body[:29 * 4], target[:29 * 4])
        for code in (target, body):
            words = struct.unpack('>556I', code)
            self.assertEqual([i for i, word in enumerate(words) if word >> 26 == 3],
                             [34, 84, 92, 97, 101, 111, 490])
            for i, offset in ((128, 280), (129, 292), (147, 216), (160, 280),
                              (161, 292), (182, 216), (517, 280), (518, 292)):
                self.assertEqual(words[i] & 0xffff, offset, i)
        for i in (34, 84, 92, 97, 101, 111, 490):
            self.assertEqual(body[i*4:i*4+4], target[i*4:i*4+4])
        self.assertEqual(compare_paths(target, body), ([14, 16], [{148}, {148}]))
        # Reject mutations in gates, helper targets, phase loads, zero comparisons,
        # the seam branch, loop target, delay load and saved register restore.
        raw_words = struct.unpack('>556I', body)
        for index, mask in ((27, 1 << 16), (34, 1), (84, 1), (143, 1),
                            (223, 1 << 16), (365, 1 << 16), (486, 1 << 21),
                            (490, 1), (534, 1), (535, 1), (536, 4), (553, 4)):
            changed = bytearray(body)
            changed[4*index:4*index+4] = struct.pack('>I', raw_words[index] ^ mask)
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
        self.assertEqual(rom[0x22ED6C:0x22ED70], struct.pack('>I', ENTRY))
        actor, samples, vertices, dl, eye, profile = 0x12000, 0x13000, 0x14000, 0x15000, 0x16000, 0x18000
        helpers = (0x151462C8, 0x151D5D60, 0x15142E24, 0x15142C10, 0x15142B7C,
                   0x1513F4E4, 0x15142FBC, 0x10022EC0)

        def simulate(body):
            cpu = uc.Uc(uc.UC_ARCH_MIPS, uc.UC_MODE_BIG_ENDIAN | uc.UC_MODE_MIPS32)
            cpu.mem_map(0, 0x200000)
            cpu.mem_map(0x15000000, 0x200000)
            cpu.mem_map(0x10022000, 0x1000)
            cpu.mem_write(CALLER, retail(rom, CALLER, 208))
            cpu.mem_write(ENTRY, bytes(body))
            cpu.mem_write(0x8A2AC, struct.pack('>I', ENTRY))
            cpu.mem_write(0xD2C9C, struct.pack('>I', 0x50))

            def helper(machine, pc, size, data):
                a, b, c, d = [machine.reg_read(reg.UC_MIPS_REG_A0 + j) for j in range(4)]
                # Compare arguments, including the stack tail of the material call.
                arity = (9, 5, 11, 6, 3, 3, 4, 3)[helpers.index(pc)]
                sp = machine.reg_read(reg.UC_MIPS_REG_SP)
                tail = bytes(machine.mem_read(sp + 16, max(0, arity - 4) * 4))
                args = list((a, b, c, d)[:arity] + struct.unpack('>' + 'I' * (len(tail) // 4), tail))
                if pc != 0x151462C8:
                    self.assertEqual(sp, 0x70000 - 56 - 312)
                if pc == 0x15142E24:
                    pointer, = struct.unpack('>I', machine.mem_read(b, 4))
                    self.assertEqual((pointer, b), (sp + 196, sp + 200))
                    args[1] = bytes(machine.mem_read(pointer, 4) + machine.mem_read(b + 4, 1)
                                    + machine.mem_read(b + 6, 6))
                    self.assertEqual(args[1], texture[:4] + texture[10:11] + texture[4:10])
                if pc in (0x15142E24, 0x15142C10, 0x1513F4E4, 0x15142FBC):
                    j = 9 if pc == 0x15142E24 else arity - 1
                    self.assertEqual(args[j], sp + 221)
                    self.assertEqual(machine.mem_read(args[j], 1), bytes([1]))
                    args[j] = 'sync'
                calls.append((pc, args))
                result = a + 8
                if pc == 0x151D5D60:
                    self.assertEqual(d, sp + 308)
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
                capacity, live, view = 3 + i % 7, i // 7 % 2, i % 9 - 4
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
                obj[49], obj[37], obj[44] = 2, capacity, count
                obj[45], obj[46] = (head - steps - 1 + live) % capacity, head
                struct.pack_into('>H', obj, 30, live * 2 + i % 2 * 32)
                struct.pack_into('>II', obj, 148, samples, profile)
                struct.pack_into('>3f', obj, 16, *(0 if i % 5 == 0 else (k * 47 - i) / 4 for k in range(3)))
                cpu.mem_write(actor, bytes(obj))
                cpu.mem_write(0xDBFF0, struct.pack('>I', eye - 760 - view * 2464))
                cpu.mem_write(eye, struct.pack('>3f', *((k * 31 - i) / 2 for k in range(3))))
                texture = bytes((k * 73 + i * 11) % 256 for k in range(12))
                cpu.mem_write(0x915B0, texture)
                cpu.mem_write(profile + 81, bytes([i & 255]))
                cpu.mem_write(profile + 92, struct.pack('>f', (i % 15 - 4) * 1.75))
                for j in range(capacity):
                    xyz = [0 if i % 5 == 0 else ((j * 37 + k * 43 + i * 17) % 89 - 41) * 2.25 for k in range(3)]
                    cpu.mem_write(samples + 36 * j, struct.pack(
                        '>3f12xfhxBB3x', *xyz, (j + 2) * 1.75,
                        lifetime if edge else (i + j * 17) % 513 - 128,
                        mark if edge else (i * 71 + j * 11) % 256,
                        phase if edge else (j * 47 + i * 13) % 256))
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
                if edge:
                    for vertex in range(4):
                        data = cpu.mem_read(vertices + vertex * 16, 16)
                        self.assertEqual(data[15], ((mark * lifetime) >> 8) & 255)
                        self.assertEqual(struct.unpack_from('>HH', data, 8),
                                         ((phase + 256) << 6, 0x4000 if vertex & 1 else 0x47C0))
                yield calls, cpu.mem_read(samples, capacity * 36), cpu.mem_read(vertices, 640), cpu.mem_read(dl, 320)

        for i, (original, candidate) in enumerate(zip(simulate(retail(rom, ENTRY, 2224)), simulate(trial))):
            self.assertEqual(original, candidate, i)


# Compare setup and an arbitrary iteration separately on disjoint game buffers.
# Keep floating expressions ordered and model helpers by their arguments and results.
# Exclude timing, exceptions and uninitialized padding.
# Retail keeps 0x4000 in s8. IDO keeps 0x47c0 there instead.
SAVED = (*range(16, 24), 30, 31, *range(52, 64, 2))
ARITY = {34: 5, 84: 11, 92: 6, 97: 3, 101: 3, 111: 4, 490: 3}


def add(x, y):
    if isinstance(x, int) and isinstance(y, int):
        return (x + y) & 0xffffffff
    if isinstance(x, int):
        x, y = y, x
    if isinstance(y, int):
        if not y:
            return x
        if x[0] == 'offset':
            return add(x[1], x[2] + y)
        return ('offset', x, y)
    return ('add', *sorted([x, y], key=repr))


def trace(code, retail, decisions, loop=False, visited=None):
    start = 325 if retail else 324
    state = (16, 17, 8, 9) if retail else (17, 16, 7, 8)
    roles = (*state, 18, 19, 20, 21, 22, 23)
    r = {0: 0, 29: ('sp',) if loop else ('offset', ('sp',), 312)}
    stack = {}
    events, reads = [], []

    def invariant():
        assert r[30] == (16384 if retail else 18368)
        assert r[29] == ('sp',)
        return tuple(r[i] for i in roles), tuple((k, stack[k]) for k in sorted(stack)
                                               if k >= 280 or 56 <= k <= 140)

    if loop:
        r.update({reg: ('role', i) for i, reg in enumerate(roles)})
        r[30] = 16384 if retail else 18368
        stack.update({off: ('entry', off) for off in [*range(56, 104, 8), *range(104, 144, 4),
                                                      *range(280, 304, 4), 308, 320]})
    else:
        r.update({reg: ('incoming', reg) for reg in (*SAVED, 4, 5, 6)})
    pc = start if loop else 0
    choices = iter(decisions)

    def step(i):
        if visited is not None:
            visited.add(i)
        w = code[i]
        op, s, t, d, h, f = w >> 26, w >> 21 & 31, w >> 16 & 31, w >> 11 & 31, w >> 6 & 31, w & 63
        u = w & 65535
        n = u if u < 32768 else u - 65536
        if not w:
            return
        if op in (32, 33, 35, 36, 37, 49, 53, 40, 41, 43, 57, 61):
            reg = t + (32 if op >= 49 else 0)
            addr = add(r[s], n)
            local = not isinstance(addr, int) and addr[:2] == ('offset', ('sp',))
            store = op in (40, 41, 43, 57, 61)
            if local:
                off = addr[2]
                width = {40: 1, 41: 2, 61: 8, 53: 8}.get(op, 4)
                assert width == (8 if 56 <= off < 104 else 1 if off in (204, 210, 211, 221) else 2 if off in (206, 208) else 4)
                if store:
                    stack[off] = r[reg]
                else:
                    r[reg] = stack[off]
            elif store:
                events.append(('store', op, addr, r[reg]))
            else:
                epoch = sum(e[0] in ('call', 'store') for e in events)
                reads.append((op, addr, epoch))
                r[reg] = ('load', op, addr, epoch)
        elif op == 0:
            if f == 33:
                r[d] = add(r[s], r[t])
            elif f == 37 and t == 0:
                r[d] = r[s]
            elif f in (0, 3):
                r[d] = (f, r[t], h)
            elif f == 25:
                r['lo'] = ('mul', r[s], r[t])
            elif f == 18:
                r[d] = r['lo']
            elif f in (35, 37, 42):
                r[d] = (f, r[s], r[t])
            else:
                raise ValueError((i, f))
        elif op == 17:
            if s == 0:
                r[t] = r[32+d]
            elif s == 4:
                r[32+d] = r[t]
            elif s == 16 and f == 6:
                r[32+h] = r[32+d]
            elif s == 16 and f in (0, 1, 2, 3, 50):
                r['cc' if f == 50 else 32+h] = ('float', f, r[32+d], r[32+t])
            elif s == 16 and f in (4, 13):
                r[32+h] = ('float', f, r[32+d])
            else:
                raise ValueError((i, w))
        elif op == 9:
            r[t] = add(r[s], n)
        elif op == 15:
            r[t] = u << 16
        elif op == 13 and isinstance(r[s], int):
            r[t] = r[s] | u
        elif op in (10, 12, 13):
            r[t] = (op, r[s], u)
        else:
            raise ValueError((i, w))
        assert r[0] == 0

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
            extra = tuple(sorted((k, v) for k, v in stack.items()
                                 if 196 <= k <= 221)) if pc < 112 else ()
            events.append(('call', w, args, extra))
            for reg in (*range(1, 16), 24, 25, 31, *range(32, 52), 'lo', 'cc'):
                r.pop(reg, None)
            r[2] = ('return', pc)
            if pc == 34:
                stack[308] = ('allocated',)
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
            # The taken likely branch replays the first loop load in its delay slot.
            if pc == 535 and take:
                if visited is not None:
                    visited.add(536)
                assert code[536] == code[start] and pc + 1 + (w & 65535) - 65536 == start + 1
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
    ref, raw = (struct.unpack('>556I', code) for code in (target, body))
    visited = set(), set()
    counts = []
    for loop in (False, True):
        paths = set()
        for bits in itertools.product((False, True), repeat=4 if loop else 7):
            left = trace(ref, True, bits, loop, visited[0])
            right = trace(raw, False, bits, loop, visited[1])
            assert left == right, (loop, bits)
            paths.add(bits[:sum(event[0] == 'branch' for event in left[0])])
        counts.append(len(paths))
    return counts, [set(range(556)) - seen for seen in visited]
