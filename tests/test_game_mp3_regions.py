"""Check MP3 region boundaries, coefficient cursors and tail clearing."""

import struct
import unittest
from pathlib import Path

from tools.tests.test_game_region_emission import words

ENTRY = 0x151F63C4
LSF, MPEG1, PAIR, QUAD, ZERO = (
    0x151F578C,
    0x151F4F38,
    0x151F8994,
    0x151F8B4C,
    0x100226F0,
)


def cases(long_bands, short_bands):
    for index in range(768):
        rate = index % 6
        version, freq = divmod(rate, 3)
        channel = (index // 6) % 2
        granule = (index // 12) % 2
        block = (index // 24) % 4
        half = (0, 4, 18, 27, 52, 112, 255, 288)[index // 96]
        first = (index * 3) % 11
        second = (index * 7) % 8
        tables = [
            v if (index // 3) & (1 << i) else 0 for i, v in enumerate((1, 17, 31))
        ]
        length = 2 * half
        if block == 0:
            ends = [
                min(length, long_bands[22 * rate + k] + 1)
                for k in (first, first + second + 1)
            ]
        else:
            edge = (
                3 * (short_bands[13 * rate + 2] + 1)
                if block == 1
                else long_bands[22 * rate + 7] + 1
            )
            ends = [min(edge, length), length]
        ends.append(length)
        final = (length, 576, 578, max(length, 574))[index % 4]
        yield (
            granule,
            channel,
            version,
            freq,
            int(block != 0),
            (0, 2, 2, 1)[block],
            int(block == 2),
            first,
            second,
            half,
            index & 1,
            *tables,
            *ends,
            final,
        )


class Mp3RegionsTest(unittest.TestCase):
    def test_decode(self):
        try:
            from unicorn import (
                UC_ARCH_MIPS,
                UC_HOOK_CODE,
                UC_MODE_BIG_ENDIAN,
                UC_MODE_MIPS32,
                Uc,
            )
            from unicorn.mips_const import (
                UC_MIPS_REG_A0,
                UC_MIPS_REG_PC,
                UC_MIPS_REG_RA,
                UC_MIPS_REG_SP,
                UC_MIPS_REG_V0,
            )
        except ImportError:
            self.skipTest("Requires Unicorn")
        from tools.experiments.game_actor_state_tick_integration import elf_slot_offset

        root = Path(__file__).resolve().parents[2] / "conker"
        path = root / "build/conker.us.elf"
        rom = root / "conker.us.bin"
        if not path.exists() or not rom.exists():
            self.skipTest("Requires local build and retail image")
        elf = path.read_bytes()

        def linked(addr, n):
            p = elf_slot_offset(elf, addr, n)
            return elf[p : p + n]

        code = linked(ENTRY, 1452)
        self.assertEqual(code, rom.read_bytes()[0x223874:0x223E20])
        cpu = Uc(UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN | UC_MODE_MIPS32)
        cpu.mem_map(0, 0x200000)
        cpu.mem_map(0x15000000, 0x200000)
        cpu.mem_map(0x10022000, 0x1000)
        cpu.mem_write(ENTRY, code)
        for addr, n in ((0x800AE840, 264), (0x800AE948, 78), (0x800AE7B8, 136)):
            cpu.mem_write(addr & 0xFFFFFF, linked(addr, n))
        cpu.mem_write(0xE0E20, words(0x120000))
        cpu.mem_write(0x120000, words(0, *range(1, 32)))
        sp, base = 0x180000, 0x100000

        def read(addr):
            return int.from_bytes(cpu.mem_read(addr, 4), "big")

        def observe(c, pc, size, data):
            event = next(expected)
            self.assertEqual(pc, event[0])
            self.assertEqual(c.reg_read(UC_MIPS_REG_SP), sp - 104)
            a, b, d, e = [c.reg_read(UC_MIPS_REG_A0 + j) for j in range(4)]
            if pc in (MPEG1, LSF):
                self.assertEqual((a, b, d), (base, gr, ch))
                c.mem_write(base + 8224, words(137))
            elif pc == ZERO:
                self.assertEqual((a, b), event[1:])
                if b:
                    c.mem_write(a, bytes(b))
            else:
                self.assertEqual((a, b), (base + 28, base + 8224))
                self.assertEqual((d, e), event[1:3])
                stack = struct.unpack(">4I", c.mem_read(sp - 104 + 16, 16))
                if pc == PAIR:
                    self.assertEqual(stack[:2], ({1: 0, 17: 2, 31: 13}[d], event[3]))
                    p, q = stack[2:]
                else:
                    self.assertEqual(stack[0], 421)
                    p, q = stack[1:3]
                self.assertEqual((read(p), read(q)), (samples + 2 * e, signs + e))
                stop = event[3]
                c.mem_write(p, words(samples + 2 * stop))
                c.mem_write(q, words(signs + stop))
                c.mem_write(b, words(429))
                c.reg_write(UC_MIPS_REG_V0, stop)

        for addr in (MPEG1, LSF, PAIR, QUAD, ZERO):
            cpu.mem_write(addr, words(0x03E00008, 0))
            cpu.hook_add(UC_HOOK_CODE, observe, None, addr, addr)
        for row in cases(
            struct.unpack(">132h", linked(0x800AE840, 264)), linked(0x800AE948, 78)
        ):
            gr, ch, version, freq, sw, kind, mixed, first, second, half, quad = row[:11]
            tables, ends, final = row[11:14], row[14:17], row[17]
            cpu.mem_write(base, b"\xcc" * 19000)
            for offset, value in ((8224, 121), (15268, version), (15284, freq)):
                cpu.mem_write(base + offset, words(value))
            for offset, value in (
                (15480, 300),
                (15488, half),
                (15512, sw),
                (15520, kind),
                (15528, mixed),
                (15584, first),
                (15592, second),
                (15616, quad),
            ):
                cpu.mem_write(base + offset + 4 * (gr + ch), words(value))
            cpu.mem_write(base + 15536 + 12 * (gr + ch), words(*tables))
            samples = base + 16276 + 1156 * ch
            signs = base + 17432 + 578 * ch
            events = [(MPEG1 if version else LSF,)]
            contents = bytearray(b"\xcc" * 1156)

            def clear(start, stop, events=events, samples=samples, contents=contents):
                events.append((ZERO, samples + start * 2, (stop - start) * 2))
                contents[start * 2 : stop * 2] = bytes((stop - start) * 2)

            current = 0
            for table, limit in zip(tables, ends):
                if table:
                    events.append((PAIR, table, current, limit))
                else:
                    clear(current, limit)
                current = limit
            events.append((QUAD, 32 + quad, current, final))
            # On a synthetic second channel, the count fields alias the coefficient window.
            # Retail writes both counts before clearing the tail.
            counts = words(min(576, final), max(0, 576 - final))
            if ch:
                contents[584:592] = counts
            if final < 576:
                clear(final, 576)
            expected = iter(events)
            for j, v in enumerate((base, gr, ch)):
                cpu.reg_write(UC_MIPS_REG_A0 + j, v)
            cpu.reg_write(UC_MIPS_REG_SP, sp)
            cpu.reg_write(UC_MIPS_REG_RA, ENTRY + 2048)
            cpu.emu_start(ENTRY, ENTRY + 2048, count=1000)
            self.assertEqual(cpu.reg_read(UC_MIPS_REG_PC), ENTRY + 2048)
            self.assertEqual(cpu.reg_read(UC_MIPS_REG_SP), sp)
            self.assertEqual(cpu.reg_read(UC_MIPS_REG_V0), 1)
            self.assertIsNone(next(expected, None))
            self.assertEqual(read(base + 8224), 421)
            self.assertEqual(cpu.mem_read(samples, 1156), contents)
            self.assertEqual(
                cpu.mem_read(base + 18012 + 4 * ch, 8),
                contents[584:592] if ch else counts,
            )
