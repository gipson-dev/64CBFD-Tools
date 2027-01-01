"""Audit the IDO schedule and temporary registers of the paired emitter."""
import csv
import hashlib
from pathlib import Path
import struct
import shlex
import subprocess
import tempfile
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

    def test_compiler_input(self):
        from tools.experiments.game_paired_ground_constructor_match import payload

        root = Path(__file__).resolve().parents[2] / 'conker'
        owner = 'build/src/game/generated_128D70.c.o'
        if not (root / owner).exists():
            self.skipTest('Requires the production Game object')
        plan = subprocess.check_output(['make', '-Bn', owner], cwd=root, text=True)
        cmd, = [shlex.split(line) for line in plan.splitlines()
                if '/cc -c ' in line and f' -o {owner}.compact ' in line]
        with tempfile.TemporaryDirectory(dir=root / 'build') as tmp:
            obj = Path(tmp) / 'emitter.o'
            subprocess.run([*cmd[:-2], obj.relative_to(root), cmd[-1]], cwd=root, check=True)
            raw, bindings = payload(obj, SYMBOL)
        fitted, refs = payload(root / owner, SYMBOL)
        self.assertEqual(bindings, refs)
        self.assertEqual(len(raw), len(fitted))
        offsets = [i for i in range(0, len(raw), 4) if raw[i:i+4] != fitted[i:i+4]]
        with (root / 'retail_word_patches.us.csv').open(newline='') as stream:
            rows = [r for r in csv.DictReader(stream) if r['function'] == SYMBOL]
        self.assertEqual(offsets, [int(row['offset'], 0) for row in rows])
        for i, row in zip(offsets, rows):
            self.assertEqual(struct.unpack_from('>I', raw, i)[0], int(row['expected'], 0))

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
        self.assertEqual(len(rows), 250)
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
                         '70a0e73dd1b3bbde0e7068d9606ef1f5165e7488325866f065a026349024450d')

        # IDO now delays the aim flag load until the final ray component.
        # The projection loads through t8 and stores at sp+408. Neither
        # touches a3 or the aim flag at sp+451. The branch is unconditional.
        self.assertEqual(self.raw[249:253], [
            0x93A701C3,  # lbu a3,451(sp)
            0xC70A0138,  # lwc1 f10,312(t8)
            0x1000000E,  # b
            0xE7AA0198,  # swc1 f10,408(sp)
        ])
        self.raw[249:253] = [self.raw[i] for i in (250, 252, 251, 249)]
        # The mask at sp+224 and color bytes at sp+214..219 are disjoint
        # from the link load at sp+452. Check the exact schedule before
        # swapping the local t4 mask and t6 final color temporaries. The
        # load redefines t6 and word 649 redefines t4 before its next use.
        self.assertEqual(self.raw[628:643], [
            0x241800FF, 0xA3AD00D6, 0xA3B800D7, 0x3C0C0020, 0x240E00FF,
            0x241900FF, 0x240B00FF, 0x240F00FF, 0x358C0004, 0xA3AE00DB,
            0x8FAE01C4, 0xA3B900D8, 0xA3AB00D9, 0xA3AF00DA, 0xAFAC00E0,
        ])
        self.assertEqual(self.raw[649], 0x240C0007)
        for i in (631, 632, 636, 637, 642):
            self.raw[i] ^= (12 ^ 14) << 16
        self.raw[636] ^= (12 ^ 14) << 21
        self.raw[628:643] = [self.raw[i] for i in (
            631, 636, 629, 628, 633, 634, 635, 632, 642, 638, 630, 639, 640, 641, 637
        )]
        self.assertEqual(sum(a != b for a, b in zip(self.raw, self.retail)), 250)
        self.check_paths()
