"""Check the unguarded scene-node update and the derived US schedule."""
import hashlib
from pathlib import Path
import struct
import sys
import unittest

from tools.tests.game_private_owner_link import PrivateOwnerLink
from tools.tests.game_scene_node_update_15030468_guest import replay
from tools.tests.game_scene_node_update_15030468_schedule import schedule


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'conker/src/game/generated_5D2C0.c'
OUT = ROOT / 'conker/build/game-scene-node-update-15030468-study'
NAME = 'func_15030468'
ENTRY = 0x15030468
BOUND_HASH = 'a054337404b5b3fa69c7705cd2bf20cad91dbf8ac8a24de0c95f94ad1a243f92'
STUB = 's32 func_15030468() {\n    return 0;\n}'
CANDIDATE = r"""extern s32 (*D_800841C0[])(u8 *, u8 *);
s32 func_15031070(u8 *, u8 *, Mtx **, Mtx **);
void func_150A8050(f32 [4][4], f32, f32, f32);
void func_1503F4B0(u8 *);
f32 sqrtf(f32);

/* Update roots before dependent nodes. Save the next link before any
 * callback or removal because those calls can unlink the current node. */
void func_15030468(void) {
    u8 *node;
    u8 *next;
    u8 *actor;
    u8 *parent;
    s32 rejected;
    s32 i, j;
    f32 basis[4][4];
    f32 local[4][4];
    f32 product[4][4];
    f32 (*source)[4];
    Mtx *output;
    f32 converted[4][4];
    s32 pass;
    s32 deferred;
    Mtx *primary;
    Mtx *secondary;
    f32 spin[4][4];
    f32 spun[4][4];
    f32 rotation[4][4];
    f32 rotated[4][4];
    f32 length, factor;

    deferred = 0;
    pass = 0;
    do {
        if (pass == 1 && !deferred) {
            return;
        }
        node = D_800C3EE0;
        if (node == NULL) goto next_pass;
        do {
            next = *(u8 **)(node + 0x54);
            rejected = 0;
            if (pass == 0) {
                if (*(u16 *)(node + 0x1E)) {
                    deferred = 1;
                    node = next;
                    continue;
                }
            } else if (!*(u16 *)(node + 0x1E)) {
                node = next;
                continue;
            }
            actor = func_15083E90(node[0]);
            node[5] = 1;
            if (actor == NULL) {
                func_15030158(node, 0);
                node = next;
                continue;
            }
            if (node[7] != 0) {
                rejected = D_800841C0[node[7]](node, actor);
            }
            if (rejected) {
                func_15030158(node, 0);
                node = next;
                continue;
            }
            if (*(Mtx **)(node + 0x34) || *(u8 **)(node + 0x48)) {
                if (*(Mtx **)(actor + 0x1D4)) {
                    if (*(u16 *)(node + 0x1E)) {
                        parent = (u8 *)func_1503195C(actor, *(u16 *)(node + 0x1E), 0);
                        if (!parent) {
                            func_15030158(node, 0);
                            node = next;
                            continue;
                        }
                        if (!func_15031070(parent, actor, &primary, &secondary)) {
                            func_15030158(node, 0);
                            node = next;
                            continue;
                        }
                        source = converted;
                        if (*(u8 **)(parent + 0x48)) {
                            primary += *(u16 *)(node + 0x20);
                            output = (Mtx *)converted;
                            guMtxL2F(converted, primary);
                        } else {
                            guMtxL2F(converted, primary);
                        }
                    } else {
                        source = (f32 (*)[4])(*(Mtx **)(actor + 0x1D4) + node[2]);
                    }
                    if (*(Mtx **)(node + 0x34)) {
                        output = *(Mtx **)(node + 0x34) + D_800BE9C0;
                        if (*(f32 **)(node + 0x44)) {
                            for (i = 0; i < 3; i++) {
                                length = sqrtf(source[i][0] * source[i][0] + source[i][1] * source[i][1] + source[i][2] * source[i][2]);
                                factor = 1.0f / length;
                                for (j = 0; j < 3; j++) {
                                    basis[i][j] = source[i][j] * factor;
                                }
                                basis[i][3] = 0.0f;
                                basis[3][i] = source[3][i];
                            }
                            basis[3][3] = 1.0f;
                            func_150A9B0C(local, (*(f32 **)(node + 0x44))[3],
                                (*(f32 **)(node + 0x44))[4], (*(f32 **)(node + 0x44))[5],
                                *(f32 *)(node + 0x40), *(f32 *)(node + 0x40), *(f32 *)(node + 0x40));
                            local[3][0] = (*(f32 **)(node + 0x44))[0];
                            local[3][1] = (*(f32 **)(node + 0x44))[1];
                            local[3][2] = (*(f32 **)(node + 0x44))[2];
                            local[0][3] = 0.0f;
                            local[1][3] = 0.0f;
                            local[2][3] = 0.0f;
                            local[3][3] = 1.0f;
                            func_150A7A48(local, basis, product);
                            guMtxF2L(product, output);
                        } else if (node[0x16] == 4) {
                            for (i = 0; i < 3; i++) {
                                length = sqrtf(source[i][0] * source[i][0] + source[i][1] * source[i][1] + source[i][2] * source[i][2]);
                                /* Retail branches on the middle row even though both scales agree. */
                                if (i == 1) {
                                    factor = *(f32 *)(node + 0x40) / length;
                                } else {
                                    factor = *(f32 *)(node + 0x40) / length;
                                }
                                for (j = 0; j < 3; j++) {
                                    basis[i][j] = source[i][j] * factor;
                                }
                                basis[i][3] = 0.0f;
                                basis[3][i] = source[3][i];
                            }
                            basis[3][3] = 1.0f;
                            if (*(s16 *)(node + 0x22)) {
                                func_150A8050(spin, 0.0f, 0.0f, *(s16 *)(node + 0x22) * (180.0f / 32768.0f));
                                func_150A7A48(spin, basis, spun);
                                guMtxF2L(spun, output);
                            } else {
                                guMtxF2L(basis, output);
                            }
                        } else {
                            source[0][3] = 0.0f;
                            source[1][3] = 0.0f;
                            source[2][3] = 0.0f;
                            source[3][3] = 1.0f;
                            if (*(s16 *)(node + 0x22)) {
                                func_150A8050(rotation, 0.0f, 0.0f, *(s16 *)(node + 0x22) * (180.0f / 32768.0f));
                                func_150A7A48(rotation, source, rotated);
                                guMtxF2L(rotated, output);
                            } else {
                                guMtxF2L(source, output);
                            }
                        }
                    }
                } else {
                    source = NULL;
                    output = NULL;
                }
                if (*(u8 **)(node + 0x48)) {
                    if (*(Mtx **)(node + 0x34)) {
                        ((Mtx **)(*(u8 **)(node + 0x48) + 0x3E0))[D_800BE9C0] = output;
                    } else {
                        ((f32 (**)[4])(*(u8 **)(node + 0x48) + 0x3E0))[D_800BE9C0] = source;
                    }
                    func_1503F4B0(*(u8 **)(node + 0x48));
                }
            }
            if (*(u16 *)(node + 0xA)) {
                rejected = 1;
                for (i = 0; i < 3; i++) {
                    if (((u16 *)(node + 0xA))[i] &&
                        *(u16 *)(actor + 0x84) == ((u16 *)(node + 0xA))[i]) {
                        rejected = 0;
                        break;
                    }
                }
                if (rejected) {
                    func_15030158(node, 0);
                    node = next;
                    continue;
                }
            }
            if (*(u16 *)(node + 0x1C) != 0xFFFF) {
                if (*(u16 *)(node + 0x1C)) {
                    if (*(u16 *)(node + 0x1C) > D_800BE9E4) {
                        *(u16 *)(node + 0x1C) -= D_800BE9E4;
                    } else {
                        *(u16 *)(node + 0x1C) = 0;
                    }
                } else {
                    func_15030158(node, 0);
                }
            }
            node = next;
        } while (node);
next_pass:
        pass++;
    } while (pass < 2);
}"""


def proposed(source):
    if source.count(CANDIDATE) == 1 and STUB not in source:
        return source
    if source.count(STUB) != 1:
        raise ValueError('Unexpected node update definition')
    return source.replace(STUB, CANDIDATE)


def calls(code):
    for word, in struct.iter_unpack('>I', code):
        if word >> 26 == 3:
            yield 0x10000000 | (word & 0x3FFFFFF) << 2
        elif word == 0x0320F809:
            yield 'callback'


class SceneNodeUpdate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from tools.experiments.game_remaining_donor_candidates import compile_owner
        from tools.experiments.game_actor_state_tick_integration import same_functions
        from tools.pad_generated_object import parse_object

        OUT.mkdir(exist_ok=True, parents=True)
        source = SOURCE.read_text()
        before, _ = compile_owner(ROOT, OUT, source, 'control')
        trial, _ = compile_owner(ROOT, OUT, proposed(source), 'trial')
        cls.neighbors = same_functions(before, trial, (NAME,))
        text, funcs, refs = parse_object(trial)
        start = funcs[NAME]['value']
        body = bytearray(text[start:start + funcs[NAME]['size']])
        addresses = {'guMtxL2F': 0x151EFEB8, 'guMtxF2L': 0x150A7790}
        for pos, relocations in refs.items():
            if not start <= pos < start + len(body):
                continue
            (kind, symbol), = relocations
            addr = addresses[symbol] if symbol in addresses else int(symbol.split('_')[1], 16)
            addend = {'R_MIPS_HI16': (addr + 0x8000) >> 16, 'R_MIPS_LO16': addr & 65535,
                      'R_MIPS_26': (addr >> 2) & 0x3FFFFFF}[kind]
            word, = struct.unpack_from('>I', body, pos - start)
            struct.pack_into('>I', body, pos - start, word + addend)
        cls.raw = bytes(body)
        cls.rom = (ROOT / 'conker/conker.us.bin').read_bytes()
        cls.retail = cls.rom[0x5D918:0x5DFA4]
        (OUT / 'bound.bin').write_bytes(cls.raw)

    def test_typed_caller_and_callbacks(self):
        from tools.experiments.game_remaining_donor_candidates import compile_owner
        from tools.pad_generated_object import parse_object
        from tools.tests.game_scene_node_update_15030468_callers import caller_replay

        caller = (SOURCE.parent / 'generated_58F80.c').read_text()
        old, new = 's32 func_15030468();', 'void func_15030468(void);'
        self.assertEqual(caller.count(old) + caller.count(new), 1)
        if STUB not in SOURCE.read_text():
            self.assertIn(new, caller)
        before, _ = compile_owner(ROOT, OUT, caller.replace(new, old), 'caller-before')
        typed, _ = compile_owner(ROOT, OUT, caller.replace(old, new), 'caller-typed')
        self.assertEqual(parse_object(before), parse_object(typed))
        # The next symbol is at 0x8008422C. Slots 0, 25 and 26 are null.
        table = struct.unpack_from('>27I', self.rom, 0x2275E0 + 0x841C0 - 0x82B20)
        self.assertEqual([i for i, pc in enumerate(table) if not pc], [0, 25, 26])
        self.assertEqual(len(set(table[1:25])), 24)
        self.assertEqual((table[2], table[15], table[20]),
                         (0x15031E2C, 0x150337E4, 0x15033E00))
        for code in (self.retail, self.raw):
            caller_replay(self, self.rom, code)

    def test_native(self):
        from tools.tests.game_scene_node_update_15030468_native import native, record

        cases, _ = replay(self.retail)
        expected = b''.join(map(record, cases))
        self.assertEqual(len(expected), 246200)
        for opt in ('-O0', '-O2'):
            with self.subTest(optimization=opt):
                self.assertEqual(native(CANDIDATE, opt), expected)
        for old, new in (('node[5] = 1;', 'node[5] = 0;'),
                         ('deferred = 1;', 'deferred = 0;'),
                         ('180.0f / 32768.0f', '90.0f / 32768.0f'),
                         ('-= D_800BE9E4;', '-= 1;')):
            with self.subTest(mutation=old):
                self.assertIn(old, CANDIDATE)
                self.assertNotEqual(native(CANDIDATE.replace(old, new), '-O2'), expected)

    def test_owner_and_caller(self):
        self.assertEqual(self.neighbors, 39)
        self.assertIn(CANDIDATE, proposed(SOURCE.read_text()))
        self.assertEqual(hashlib.sha256(self.raw).hexdigest(), BOUND_HASH)
        self.assertEqual(len(self.raw), 416 * 4)
        self.assertEqual(self.raw[:4], self.retail[:4])
        self.assertEqual(self.raw[:4], bytes.fromhex('27bdfd30'))
        self.assertEqual(sum(a == b for a, b in zip(struct.iter_unpack('>I', self.raw),
                                                   struct.iter_unpack('>I', self.retail))), 135)
        expected = list(calls(self.retail))
        self.assertEqual((len(expected), expected.count('callback')), (24, 1))
        self.assertEqual(list(calls(self.raw)), expected)
        scheduled, origins = schedule(self.raw)
        self.assertEqual(scheduled, self.retail)
        self.assertEqual([origins[i] for i, (word,) in enumerate(struct.iter_unpack('>I', scheduled))
                          if word >> 26 == 3],
                         [i for i, (word,) in enumerate(struct.iter_unpack('>I', self.raw))
                          if word >> 26 == 3])
        if STUB not in SOURCE.read_text():
            from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
            elf = (ROOT / 'conker/build/conker.us.elf').read_bytes()
            pos = elf_slot_offset(elf, ENTRY, len(scheduled))
            self.assertEqual(elf[pos:pos + len(scheduled)], scheduled)
        jal = struct.pack('>I', 0x0C000000 | ((ENTRY >> 2) & 0x3FFFFFF))
        self.assertEqual([0x15000000 + i for i in range(0, 0x200000, 4)
                          if self.rom.startswith(jal, 0x2D4B0 + i)], [0x1502C164])

    def test_scene_nodes(self):
        retail, visited = replay(self.retail)
        trial, executed = replay(self.raw)
        # Both skipped instructions duplicate work already in branch delay slots.
        self.assertEqual(set(range(419)) - visited, {51, 334})
        self.assertEqual(set(range(416)) - executed, {50, 333})
        self.assertEqual(len(retail), 512)
        for i, (left, right) in enumerate(zip(retail, trial, strict=True)):
            self.assertEqual(left, right, i)
        self.assertEqual([v[1] for v in trial[16][0] if v[0] == 'actor'], [2, 3, 1])
        self.assertEqual([v[1] for v in trial[64][0] if v[0] == 'actor'], [1, 2, 3])
        self.assertEqual(trial[3][1][28:30], b'\x00\x07')
        self.assertEqual(trial[4][1][28:30], b'\xff\xff')
        self.assertEqual(trial[2][1][28:30], bytes(2))
        self.assertNotIn('remove', [v[0] for v in trial[2][0]])
        self.assertIn('remove', [v[0] for v in trial[5][0]])
        for index, desc in ((45, 'skip dependent pass'), (61, 'omit active flag'),
                            (388, 'omit timer subtraction'), (14, 'halve rotation scaling')):
            with self.subTest(mutation=desc):
                changed = bytearray(self.raw)
                struct.pack_into('>I', changed, index * 4, 0x3C013B34 if index == 14 else 0)
                altered, _ = replay(bytes(changed))
                self.assertTrue(any(x != y for x, y in zip(retail, altered, strict=True)))


class SceneNodeUpdateLink(PrivateOwnerLink, unittest.TestCase):
    study = sys.modules[__name__]
    entry = ENTRY
    neighbors = 39
    slot_size = 419 * 4
    old_size = 12
    body_size = 416 * 4
    body_hash = BOUND_HASH
    make_args = ()
    recipe_marker = '--rodata-symbol jtbl_80096F40_game'

    def private_ledger(self, ledger):
        key = 'generated_5D2C0,' + NAME + ','
        rows = ledger.splitlines(keepends=True)
        if STUB not in SOURCE.read_text():
            self.assertEqual(sum(row.startswith(key) for row in rows), 148)
            self.old_size = self.slot_size
            ledger = ''.join(row for row in rows if not row.startswith(key))
        return super().private_ledger(ledger)

    def check_extra(self, linked):
        from tools.experiments.game_actor_state_tick_integration import elf_slot_offset

        pos = elf_slot_offset(linked, 0x1502C164, 8)
        rom = (ROOT / 'conker/conker.us.bin').read_bytes()
        self.assertEqual(linked[pos:pos + 8], rom[0x59614:0x5961C])
