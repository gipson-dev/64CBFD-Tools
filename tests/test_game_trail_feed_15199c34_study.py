"""Trail feed regression. Run test_owner under WSL before guest-only runs."""
import hashlib
from pathlib import Path
import struct
import unittest

ROOT = Path(__file__).resolve().parents[2]
CONKER = ROOT / 'conker'
OUT = CONKER / 'build/game-trail-feed-15199C34-study'
ENTRY = 0x15199C34
CALLER = 0x15147740
BOUND = '6c1e9b35fa3d5051b2e9f283b52d06cb99eff723e0e68df6e86e7f2b9ec65387'
FIXTURE_SHA256 = '1313e662878c28fbf8b7c9a7efc217fad286bc61e2e65dbecee6f8fcb7a91420'


def feed_source(source):
    first = source.rindex('typedef struct {', 0, source.index('} TrailFeed15199C34;'))
    last = source.index('\n}', source.index('s32 func_15199C34(', first)) + 2
    return source[first:last]


def before_feed(source):
    """Recreate the owner immediately before the second selector 12 adoption."""
    stub = 's32 func_15199C34() {\n    return 0;\n}'
    return source.replace(feed_source(source), stub)


def retail(rom, pc, size):
    offset = pc - 0x15000000 + 0x2D4B0
    return rom[offset:offset + size]


def retail_schedule(body):
    """Derive the retail slot from bound IDO output without reading the guard CSV."""
    words = list(struct.unpack('>859I', body))
    # Exchange the owner and source registers, leaving ABI save and restore offsets intact.
    for i, word in enumerate(words):
        op = word >> 26
        if op in (2, 3, 17) or i in (1, 4, 855, 856):
            continue
        fields = (21, 16, 11) if op == 0 else (21,) if op in (49, 57) else (21, 16)
        for shift in fields:
            if (word >> shift) & 31 in (17, 18):
                words[i] ^= 3 << shift
    words[1], words[4] = words[4], words[1]
    # Two branches span the duplicated constant. The third also moves one slot.
    words[19] += 1
    words[37] += 1
    words[65], words[66] = words[66], words[65] + 1
    words[72:74], words[75:77] = words[75:77], words[72:74]
    # Reload the cursor at loop entry and form the pointer in the likely delay slot.
    words[186:191] = [words[i] for i in (188, 186, 187, 190, 189)]
    words[291] = words[186]
    for i in (255, 256):
        words[i] ^= 1 << 16
    for i in (352, 833):
        words[i] |= 0xff00  # Only the low byte is stored.
    # Reorder independent vector copies and exchange sprite parameter temporaries.
    words[400:412] = [words[i] for i in (404, 401, 400, 407, 408, 409, 402, 403, 410, 411, 405, 406)]
    for i in (642, 644):
        words[i] ^= 3 << 16
    words[675:684] = [words[i] for i in (677, 676, 675, 680, 681, 682, 683, 678, 679)]
    words.insert(67, words[98])
    return struct.pack('>860I', *words)


class TrailFeedStudy(unittest.TestCase):
    def test_owner(self):
        from tools.experiments.game_remaining_donor_candidates import compile_owner
        from tools.experiments.game_actor_state_tick_integration import same_functions, elf_slot_offset
        from tools.pad_generated_object import parse_object

        elf = (CONKER / 'build/conker.us.elf').read_bytes()
        rom = (CONKER / 'conker.us.bin').read_bytes()
        for pc, expected in ((ENTRY, retail(rom, ENTRY, 860 * 4)),
                             (CALLER, retail(rom, CALLER, 400)),
                             (0x8008A26C, struct.pack('>I', ENTRY))):
            start = elf_slot_offset(elf, pc, len(expected))
            self.assertEqual(elf[start:start + len(expected)], expected)
        OUT.mkdir(exist_ok=True)
        source = (CONKER / 'src/game/generated_1C2C60.c').read_text()
        control, _ = compile_owner(ROOT, OUT, before_feed(source), 'control')
        obj, _ = compile_owner(ROOT, OUT, source, 'trial')
        name = 'func_15199C34'
        text, functions, relocs = parse_object(obj)
        self.assertEqual(same_functions(control, obj, (name,)), 68)
        start = functions[name]['value']
        size = functions[name]['size']
        self.assertEqual(size, 859 * 4)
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
        target = retail(rom, ENTRY, 860 * 4)
        self.assertEqual(retail_schedule(body), target)
        aligned = target[:67 * 4] + target[68 * 4:]
        self.assertEqual(sum(body[i:i+4] == aligned[i:i+4] for i in range(0, size, 4)), 771)
        for code in (body, target):
            self.assertEqual(code[:4], bytes.fromhex('27bdfd50'))

        def calls(code):
            return [(i, w) for i, (w,) in enumerate(struct.iter_unpack('>I', code)) if w >> 26 == 3]

        self.assertEqual(len(calls(body)), 30)
        for n, ((i, x), (j, y)) in enumerate(zip(calls(body), calls(target))):
            self.assertEqual(x, y)
            self.assertEqual(j - i, int(n != 0))
        # The only extra non-stack memory instruction is a second static
        # copy of the cursor load in the loop-back likely branch delay slot.
        # On the initial pass the first load executes, on repeats the second.
        from collections import Counter

        def accesses(code, actor, index):
            counts = Counter()
            for word, in struct.iter_unpack('>I', code):
                opcode, base = word >> 26, word >> 21 & 31
                if opcode >= 32 and base != 29:
                    base = {actor: 'owner', index: 'source'}.get(base, base)
                    counts[opcode, base, word & 65535] += 1
            return counts

        expected = accesses(target, 18, 17)
        expected[32, 'owner', 46] += 1
        self.assertEqual(accesses(body, 17, 18), expected)
        trial_words = struct.unpack('>859I', body)
        self.assertEqual(trial_words[186], trial_words[291])
        self.assertEqual(trial_words[290] & 65535, (187 - 291) & 65535)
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
        self.assertEqual(rom[0x22ED2C:0x22ED30], struct.pack('>I', ENTRY))
        owner, feed, points, actor = 0x12000, 0x13000, 0x14000, 0x15000
        matrix, player, counter = 0x16000, 0x17000, 0x18000
        cleanup = 0x1516972C
        helpers = (0x15145EA4, 0x15145740, 0x1519BE1C, 0x150ADA68, 0x150ADA20,
                   0x15146078, 0x15143874, 0x15147DA0, 0x15130280, 0x151D8868, cleanup)
        coverage = set()
        fixtures = bytearray()

        def native(fmt, data):
            # Swap typed fields without rounding floating-point payloads.
            return struct.pack('<' + fmt, *struct.unpack('>' + fmt, data))

        def state(obj, desc, ring):
            fixtures.extend(native('16s3I120s2I4s', obj))
            fixtures.extend(native('I4s11I92s7I2H7I4H5I4H7I2H14I10sH', desc))
            fixtures.extend(native('8I4sI' * (len(ring) // 40), ring))

        def record(pc, args):
            fixtures.extend(struct.pack('<I', pc))
            if pc == 0x15145EA4:
                fixtures.extend(native('12I', b''.join(args)))
            elif pc == 0x1519BE1C:
                fixtures.extend(struct.pack('<I', args[0] - points))
                fixtures.extend(native('8I4sI', args[1]))
                fixtures.extend(struct.pack('<II', *args[2:]))
            elif pc == 0x15146078:
                fixtures.extend(native('3I', args[0]))
                fixtures.append(args[1])
            elif pc == 0x15143874:
                fixtures.extend(struct.pack('<II', *args))
            elif pc == 0x15147DA0:
                fixtures.extend(native('3I2HI2s', args[0]))
                fixtures.extend(native('6I4s2H', args[1]))
                fixtures.extend(native('7I2s', args[2]))
            elif pc == 0x15130280:
                fixtures.extend(native('2I2H2I8s', args[0]))
                fixtures.extend(native('B3H14I', args[1]))
                fixtures.extend(args[2])
            elif pc == 0x151D8868:
                fixtures.extend(args[0] + native('H3s', args[1]))

        fixtures.extend(native('2I', rom[0x22ED64+0xA8AE0-0x8A2A4:0x22ED64+0xA8AE8-0x8A2A4]))

        def simulate(body):
            cpu = uc.Uc(uc.UC_ARCH_MIPS, uc.UC_MODE_BIG_ENDIAN | uc.UC_MODE_MIPS32)
            cpu.mem_map(0, 0x200000)
            cpu.mem_map(0x15000000, 0x200000)
            cpu.mem_write(CALLER, retail(rom, CALLER, 400))
            cpu.mem_write(ENTRY, body)
            cpu.mem_write(0x8A26C, struct.pack('>I', ENTRY))
            offset = 0x22ED64 + 0xA8AE0 - 0x8A2A4
            cpu.mem_write(0xA8AE0, rom[offset:offset+8])

            def read(addr, size):
                return bytes(cpu.mem_read(addr, size))

            def helper(machine, pc, size, user):
                nonlocal serial, attempts
                coverage.add(pc)
                a, b, c, d = (cpu.reg_read(reg.UC_MIPS_REG_A0 + j) for j in range(4))
                sp = cpu.reg_read(reg.UC_MIPS_REG_SP)
                result, fp = 0, None
                if pc == cleanup:
                    self.assertEqual(a, owner)
                    args = (a,)
                elif pc == 0x15145EA4:
                    self.assertEqual((c, d), (matrix + 128, 4))
                    src = struct.unpack('>4I', read(a, 16))
                    self.assertEqual(src, tuple(feed + n for n in (8, 20, 144, 212)))
                    args = tuple(read(x, 12) for x in src)
                    for j, addr in enumerate(struct.unpack('>4I', read(b, 16))):
                        x, y, z = struct.unpack('>3f', args[j])
                        cpu.mem_write(addr, struct.pack('>3f', x + 12, y - 6, z + 3))
                elif pc == 0x15145740:
                    self.assertEqual((a, d, read(sp + 16, 4)), (actor, 0, bytes(4)))
                    cpu.mem_write(b, struct.pack('>3f', 0.5, 0.25, -0.75))
                    cpu.mem_write(c, struct.pack('>3f', -0.5, 0, 0.5))
                    args = (a,)
                elif pc == 0x1519BE1C:
                    self.assertEqual(b, a + 12)
                    self.assertTrue(points <= a < points + 40 * capacity)
                    args = (a, read(a, 40), c, d)
                    gravity, elapsed = struct.unpack('>ff', struct.pack('>II', c, d))
                    x, y, z, vx, vy, vz = struct.unpack('>6f', read(a, 24))
                    vy += gravity * elapsed
                    cpu.mem_write(a, struct.pack('>6f', x + vx*elapsed, y + vy*elapsed, z + vz*elapsed, vx, vy, vz))
                elif pc in (0x150ADA68, 0x150ADA20):
                    serial += 1
                    result = (1664525 * i + serial * 1013904223) & 0xffffffff
                    if pc == 0x150ADA68:
                        fp = (result & 1023) / 1024
                    args = (serial,)
                elif pc == 0x15146078:
                    attempts += 1
                    result = int((i + attempts) % 3 != 0)
                    args = (read(a, 12), result)
                    cpu.mem_write(a, struct.pack('>3f', 0.25, -0.5, 1))
                    cpu.mem_write(b, struct.pack('>3f', 1, 0.125, 0))
                    cpu.mem_write(c, struct.pack('>3f', 0, 1, 0.375))
                    coverage.add(('basis', result))
                elif pc == 0x15143874:
                    args = (a, b)
                    scale, = struct.unpack('>f', struct.pack('>I', b))
                    cpu.mem_write(c, struct.pack('>f', scale * 0.5))
                    cpu.mem_write(d, struct.pack('>f', scale * -0.25))
                elif pc == 0x15147DA0:
                    tail = struct.unpack('>11I', read(sp + 16, 44))
                    self.assertEqual((c, d, *tail[:7], *tail[8:]), (0, 1, *([0]*8), 7, 9))
                    args = (read(a, 22), read(b, 32), read(tail[7], 30))
                elif pc == 0x15130280:
                    self.assertEqual((b, c, d, *struct.unpack('>2I', read(sp + 16, 8))), (1, 0, 0, 7, 9))
                    # Only compare bytes initialized by the retail packet writer.
                    args = (read(a, 28), read(a+29, 63), read(a+96, 6))
                else:
                    self.assertEqual((pc, b, c, d), (0x151D8868, 0, 7, 9))
                    args = (read(a, 1), read(a+2, 5))
                poison = b'\xA5' if body is trial else b'\x5A'
                if pc == 0x15147DA0:
                    self.assertEqual(tail[7] - sp, 392)
                    self.assertEqual(read(tail[7]+30, 2), poison*2)
                elif pc == 0x15130280:
                    self.assertEqual(a - sp, 232)
                    self.assertEqual(read(a+28, 1) + read(a+92, 4) + read(a+102, 10), poison*15)
                if body is not trial and pc != cleanup:
                    record(pc, args)
                calls.append((pc, args))
                for j in (*range(1, 16), 24, 25):
                    cpu.reg_write(reg.UC_MIPS_REG_0 + j, 0xA1000000 + j)
                for j in range(20):
                    cpu.reg_write(reg.UC_MIPS_REG_F0 + j, 0x41800000 + j)
                cpu.reg_write(reg.UC_MIPS_REG_V0, result)
                if fp is not None:
                    cpu.reg_write(reg.UC_MIPS_REG_F0, struct.unpack('>I', struct.pack('>f', fp))[0])
                cpu.reg_write(reg.UC_MIPS_REG_PC, cpu.reg_read(reg.UC_MIPS_REG_RA))

            for pc in helpers:
                cpu.hook_add(uc.UC_HOOK_CODE, helper, begin=pc, end=pc)
            for i in range(512):
                calls, serial, attempts = [], 0, 0
                capacity = 3 + i % 13
                count = i % capacity
                head = (i // 3) % capacity
                obj, desc, src = bytearray(160), bytearray(340), bytearray(800)
                obj[1], obj[12], obj[37], obj[48] = 9, 7, capacity, 12
                obj[44:47] = bytes((count, (head-count) % capacity, head))
                struct.pack_into('>II', obj, 148, points, feed)
                valid = i % 17 != 0 and i % 19 != 0
                attached = i % 4 != 0
                hidden = i % 5 == 0
                struct.pack_into('>I', src, 0, int(i % 17 != 0))
                struct.pack_into('>3f', src, 20, 10, 15, -12)
                src[59], src[116] = 23 if i % 19 else 22, 0x3F if hidden else 0x32
                struct.pack_into('>I', src, 468, matrix if attached else 0)
                struct.pack_into('>II', src, 792, player if i % 7 else 0, counter if i % 11 else 0)
                struct.pack_into('>IBB', desc, 0, actor, 23, 2)
                for j, pos in enumerate((8, 20, 144, 212, 272, 284)):
                    struct.pack_into('>3f', desc, pos, j+1, -j*2, j*0.5)
                struct.pack_into('>5f', desc, 32, -0.25, (i % 6)*0.5, 100, 7, -0.125)
                desc[58] = 213
                struct.pack_into('>2f2i2h7f4h', desc, 156, 1, 0.5, 3, 4, 10, 5,
                                 -1, 0.25, 2, 3, 0.75, 1, 0.125, 52, 72, -1, 12)
                struct.pack_into('>2f4h7f2h', desc, 224, 0.5, 1, 55, 15, 3, 6,
                                 6, 4, 5, 3, 0.25, -0.5, 0.375, 30, -21)
                struct.pack_into('>2f', desc, 296, 0.75, (i % 8)*0.5)
                struct.pack_into('>4f', desc, 312, (i % 4)*0.75, (i % 6)*0.5, 0, -17)
                struct.pack_into('>Bbh', desc, 336, i & 31, 58 + i % 5, i % 6 - 2)
                ticks = 1 + i % 3
                cpu.mem_write(0xBE9A4, struct.pack('>f', ticks * 0.5))
                cpu.mem_write(0xBE9E4, struct.pack('>i', ticks))
                if body is not trial:
                    fixtures.extend(bytes((ticks, valid)))
                    state(obj, desc, b'Q' * (40*capacity))
                    fixtures.extend(native('I16s3I436sI320s2I', src))
                cpu.mem_write(owner, bytes(obj))
                cpu.mem_write(actor, bytes(src))
                cpu.mem_write(feed, bytes(desc))
                cpu.mem_write(player + 573, bytes([i % 4]))
                cpu.mem_write(counter + 426, struct.pack('>h', 17))
                cpu.mem_write(points - 8, b'Q' * (40*capacity + 16))
                cpu.mem_write(0x6F000, (b'\xA5' if body is trial else b'\x5A') * 4096)
                cpu.reg_write(reg.UC_MIPS_REG_SP, 0x70000)
                cpu.reg_write(reg.UC_MIPS_REG_RA, 0x15001000)
                cpu.reg_write(reg.UC_MIPS_REG_A0, owner)
                saved = [reg.UC_MIPS_REG_0 + j for j in (*range(16, 24), 28, 30)]
                saved += [reg.UC_MIPS_REG_F0 + j for j in range(20, 32)]
                for j, register in enumerate(saved):
                    cpu.reg_write(register, 0x42200000 + j)
                cpu.emu_start(CALLER, 0x15001000, count=30000)
                self.assertEqual(cpu.reg_read(reg.UC_MIPS_REG_PC), 0x15001000)
                self.assertEqual(cpu.reg_read(reg.UC_MIPS_REG_SP), 0x70000)
                self.assertEqual([cpu.reg_read(r) for r in saved], [0x42200000 + j for j in range(len(saved))])
                sequence = [pc for pc, _ in calls]
                self.assertEqual(cleanup in sequence, not valid)
                if valid:
                    steps = max(0, (i % 8)*0.5 + (i % 6)*0.25*ticks - 1)
                    added = int(steps) + int(steps > int(steps))
                    self.assertEqual(sequence.count(0x1519BE1C), added)
                    kept = min(count + added, capacity - 1)
                    cursor = (head + added) % capacity
                    self.assertEqual(read(owner+44, 3), bytes((kept, (cursor-kept) % capacity, cursor)))
                    coverage.add(('overwrite', count + added >= capacity))
                    flags = (desc[336] & ~17) | (16 if hidden else 0) | int(not attached)
                    self.assertEqual(read(feed + 336, 1), bytes([flags]))
                    self.assertEqual(sequence[0], 0x15145EA4 if attached else 0x15145740)
                    self.assertEqual(read(owner + 16, 12), struct.pack('>3f', *((
                        13, -6, 3) if attached else (10, 48, -12))))
                    timer = desc[337] + ticks
                    self.assertEqual(read(feed + 337, 1), bytes([0 if timer > 60 else timer]))
                    enabled = bool(flags & 8 and i % 7)
                    remaining = i % 6 - 2 - (ticks if enabled else 0)
                    fired = enabled and remaining < 0
                    self.assertEqual(sequence.count(0x151D8868), int(fired))
                    countdown, = struct.unpack('>h', read(feed + 338, 2))
                    if fired:
                        self.assertTrue(120 <= countdown <= 140)
                        kind, event = next(args for pc, args in calls if pc == 0x151D8868)
                        duration, intensity, mask, index = struct.unpack('>hBBB', event)
                        self.assertEqual((kind, mask, index), (bytes([1]), 1 << (i % 4), 255))
                        self.assertTrue(20 <= duration <= 40 and 2 <= intensity <= 8)
                    else:
                        self.assertEqual(countdown, remaining)
                    coverage.add(('event', fired))
                    if hidden or not attached:
                        self.assertEqual(attempts, 0)
                    self.assertEqual(read(counter+426, 2), struct.pack('>h', 17 + int(i % 11 != 0 and desc[337]+ticks > 60)))
                self.assertEqual(read(points-8, 8) + read(points+40*capacity, 8), b'Q'*16)
                if body is not trial:
                    state(read(owner, 160), read(feed, 340), read(points, capacity*40))
                    fixtures.extend(native('H', read(counter+426, 2)))
                yield calls, read(owner, 160), read(feed, 340), read(points, capacity*40), read(counter+426, 2)

        for i, pair in enumerate(zip(simulate(retail(rom, ENTRY, 860*4)), simulate(trial), strict=True)):
            self.assertEqual(*pair, msg=i)
        self.assertEqual(i, 511)
        self.assertTrue(set(helpers) <= coverage)
        for key in ('basis', 'overwrite', 'event'):
            self.assertTrue({(key, False), (key, True)} <= coverage)
        self.assertEqual(hashlib.sha256(fixtures).hexdigest(), FIXTURE_SHA256)
        (OUT / 'feed.bin').write_bytes(fixtures)
