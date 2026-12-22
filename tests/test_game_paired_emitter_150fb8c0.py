"""Audit the IDO schedule and temporary registers of the paired emitter."""
import csv
import hashlib
from pathlib import Path
import struct
import unittest

from tools.pad_generated_object import parse_object


TEMPORARIES = {11, 12, 13, 14, 15, 24, 25}  # t3 through t9
SYMBOL = 'func_150FB8C0'


def fields(word):
    """Return integer source and destination bit positions for this slot."""
    op = word >> 26
    if op == 0:
        return {
            0: ([16], [11]),  # sll
            4: ([21, 16], [11]),
            8: ([21], []),  # jr
            16: ([], [11]),  # mfhi
            27: ([21, 16], []),  # divu
            33: ([21, 16], [11]),
            35: ([21, 16], [11]),
            37: ([21, 16], [11]),
            39: ([21, 16], [11]),
        }[word & 63]
    if op == 17:
        return {0: ([], [16]), 4: ([16], [])}.get((word >> 21) & 31, ([], []))
    if op in (1, 49, 57):
        return [21], []
    if op in (4, 5, 20, 21, 40, 41, 43):
        return [21, 16], []
    if op == 3:
        return [], []
    if op == 15:
        return [], [16]
    if op in (9, 10, 12, 13, 32, 35, 36):
        return [21], [16]
    raise ValueError(hex(word))


class PairedEmitterTests(unittest.TestCase):
    def transfer(self, index, live):
        """Track equal register values and kill both sides of each write."""
        raw, retail = self.raw[index], self.retail[index]
        reads, writes = fields(raw)
        mask = 0
        for shift in reads + writes:
            pair = (raw >> shift & 31, retail >> shift & 31)
            if pair[0] != pair[1]:
                self.assertTrue(set(pair) <= TEMPORARIES, index)
                mask |= 31 << shift
            if shift in reads and pair[0] in TEMPORARIES:
                self.assertIn(pair, live, index)
        self.assertEqual((raw ^ retail) & ~mask, 0, index)
        for shift in writes:
            left, right = raw >> shift & 31, retail >> shift & 31
            if left in TEMPORARIES:
                live = {(a, b) for a, b in live if a != left and b != right}
                live.add((left, right))
        return live

    def check_paths(self):
        incoming = {0: set()}
        work = [0]
        visited = set()

        def push(index, values):
            # At joins keep only equalities established along every path.
            common = incoming.get(index, values) & values
            if incoming.get(index) != common:
                incoming[index] = common
                work.append(index)

        while work:
            i = work.pop()
            visited.add(i)
            live = self.transfer(i, incoming[i])
            word = self.raw[i]
            op = word >> 26
            if op not in (1, 3, 4, 5, 20, 21) and word != 0x03E00008:
                push(i + 1, live)
                continue
            visited.add(i + 1)
            delay = self.transfer(i + 1, live)
            if op == 3:
                push(i + 2, set())  # JAL clobbers the temporaries.
            elif op:
                dest = i + 1 + ((word & 65535) ^ 32768) - 32768
                self.assertFalse(217 <= dest <= 252)
                push(dest, delay)
                if not (op == 4 and (word >> 16) & 1023 == 0):
                    push(i + 2, live if op in (20, 21) else delay)

        copies = {34: 31, 253: 166, 293: 290, 480: 477}
        self.assertEqual(set(range(682)) - visited, set(copies))
        for i, source in copies.items():
            self.assertEqual(self.raw[i], self.raw[source])
            self.assertEqual(self.retail[i], self.retail[source])

    def test_schedule_and_bindings(self):
        root = Path(__file__).resolve().parents[2] / 'conker'
        obj = root / 'build/src/game/generated_128D70.c.o'
        if not obj.exists():
            self.skipTest('Requires the production Game object')
        text, symbols, refs = parse_object(obj)
        self.assertEqual(symbols[SYMBOL]['value'], 0)
        self.assertEqual(sum(len(v) for k, v in refs.items() if k < 2728), 73)
        bindings = sorted((k, v) for k, v in refs.items() if k < 2728)
        self.assertEqual(hashlib.sha256(repr(bindings).encode()).hexdigest(),
                         '56d1872cd78b4bd510143250befe760d3d9f85284fc7c8434993cdd82eaa3850')
        self.retail = list(struct.unpack_from('>682I', text))
        self.raw = self.retail.copy()
        with (root / 'retail_word_patches.us.csv').open(newline='') as stream:
            rows = [r for r in csv.DictReader(stream) if r['function'] == SYMBOL]
        self.assertEqual(len(rows), 335)
        for row in rows:
            offset = int(row['offset'], 0)
            self.assertEqual(offset % 4, 0)
            self.assertFalse(row['insert_after'])
            self.assertEqual(row['omit'], 'false')
            binding = ';'.join(':'.join(x) for x in refs.get(offset, [])) or '-'
            self.assertEqual(row['expected_relocations'], binding)
            self.assertEqual(row['replacement_relocations'], binding)
            self.assertEqual(self.raw[offset // 4], int(row['replacement'], 0))
            self.raw[offset // 4] = int(row['expected'], 0)
        # Independently recorded from the unpadded IDO object.
        self.assertEqual(hashlib.sha256(struct.pack('>682I', *self.raw)).hexdigest(),
                         '688534be3cc9df2e6fcbc59d93665d2aa09695856a66d7ad0a2e789b31116cf4')

        # Move lbu a3,451(sp) past the projection into the branch delay slot.
        self.assertEqual(self.raw[216], 0x93A701C3)
        self.assertEqual(self.raw[251], 0x1000000E)
        self.assertEqual(self.raw[252], 0xE7AA0198)
        for word in self.raw[217:251] + [self.raw[252]]:
            self.assertIn(word >> 26, (17, 35, 49, 57))
            for shift in sum(fields(word), []):
                self.assertNotEqual(word >> shift & 31, 7)
            if word >> 26 == 57:
                self.assertEqual(word >> 21 & 31, 29)
                self.assertLess(word & 65535, 448)
        self.raw[216:253] = self.raw[217:251] + [self.raw[252], self.raw[251], self.raw[216]]
        self.assertEqual(sum(a != b for a, b in zip(self.raw, self.retail)), 309)
        self.check_paths()
