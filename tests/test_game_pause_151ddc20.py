"""Verify the pause callback with simulated controller and DMA services."""
import random
import unittest
import sys
import shlex
from importlib.util import find_spec
import struct
import subprocess
import tempfile
from pathlib import Path

from tools.tests.test_game_projected_packet_draw import native_command

ENTRY = 0x151DDC20
ROOT = Path(__file__).resolve().parents[2]


FIELDS = {
    's32': 'BE9F0 82FA0 D2E48 BE3E8 8FD78 BEA08 BE9E4 E0A88',
    'u8': '8FDB8 C35E8 C3683 BEAC3 E0A98 8FDCD BEAC0 E0B96 C35EA BEAC1 BE616 E0B94 8FD74',
    's8': '8FEEC 8FE2C 8FEF4 E0A99 E0BE3 8FEF0 E0A85 8FD98 8FD9C 8FDA8',
    'u16': 'D18A0',
    's16': 'E0B9A',
}
STATE = [(n, kind) for kind, names in FIELDS.items() for n in names.split()]


def cases():
    rng = random.Random(0x151DDC20)
    pick = rng.choice
    for k in range(1024):
        mode = k % 2
        count = 2 + mode
        player = rng.randrange(4)
        axis = [-90, -31, -30, 0, 30, 31, 90]
        active = int(k >= 256)
        state = {
            'BE9F0': pick([24, 34, 11]), '82FA0': rng.randrange(-1, 4), 'D2E48': pick([199, 0]),
            '8FD78': pick([-1, 0, 1, 180, 7200]), 'BEA08': 2, 'BE9E4': 2,
            '8FDB8': rng.randrange(2), 'C35E8': rng.randrange(2), 'C3683': rng.randrange(2),
            'E0A98': player, '8FDCD': k & 255, 'BEAC0': active, 'E0B96': 1,
            'C35EA': rng.randrange(2), 'BEAC1': int(k >= 384), 'BE616': mode,
            '8FEEC': pick([0, 1, 2]), '8FE2C': rng.randrange(count+2),
            '8FEF4': pick(axis), 'E0A99': pick([0, 59, 60]), 'E0BE3': pick([2, 3]),
            '8FEF0': pick([0, 0, 0, 1, 3]), 'E0A85': pick(axis), '8FD98': rng.randrange(2),
            '8FDA8': pick([-1, 2]), 'D18A0': rng.randrange(16),
        }
        buttons = [pick([0, 0x1000, 0x8000, 0x4000, 0xC000]) for _ in range(4)]
        sticks = [pick(axis) for _ in range(8)]
        if k >= 640:
            state.update({'BE9F0': 11, '8FDB8': 0, '8FEF0': 0, '8FEEC': 0,
                          '8FE2C': count+(k//2 % 2) if k >= 768 else k//2 % count,
                          '8FD98': k//4 % 2})
            buttons[player] = 0x8000 if k < 992 else 0x4000
            sticks[player] = sticks[4+player] = 0
        row = [state.get(n, 0) & 0xFFFFFFFF for n, _ in STATE]
        row += [0]*(48-len(row)) + buttons + [v & 255 for v in sticks] + [0, 0, k//2 % 2, k//8 % 2]
        yield row


def state_header():
    decl, load, save = [], [], []
    for i, (n, kind) in enumerate(STATE):
        name = 'D_800'+n
        decl.append(f'{kind} {name};')
        load.append(f'{name} = c[{i}];')
        save.append(f'out[{i}] = (u{kind[1:]}){name};')
    return '\n'.join(decl + ['static void load_state(const u32 *c) {'] + load +
                     ['}', 'static void save_state(u32 *out) {'] + save + ['}'])


def replay(code):
    from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN, UC_MODE_MIPS32, UC_HOOK_CODE
    from unicorn import mips_const as r

    u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
    u.mem_map(0, 0x200000)
    u.mem_map(0x10000000, 0x30000)
    u.mem_map(0x15000000, 0x200000)
    u.mem_write(ENTRY, code)

    def put(p, n, v):
        u.mem_write(p, (v % (1 << (8*n))).to_bytes(n, 'big'))

    def read(p, n=4):
        return int.from_bytes(u.mem_read(p, n), 'big')

    def hook(cpu, pc, size, context):
        a, b, c, d = (cpu.reg_read(r.UC_MIPS_REG_A0+i) for i in range(4))
        stack = cpu.reg_read(r.UC_MIPS_REG_SP)
        x, y, z = [read(stack+j) for j in (16, 20, 24)]
        result = 0
        if pc == 0x1517EFDC:
            events.append(1)
            result = case[62]
        elif pc == 0x15007718:
            events.extend([2, a])
        elif pc == 0x150ADA20:
            events.append(3)
            result = 0x1234567
        elif pc == 0x10010F30:
            events.extend([4, a, b, c, d, x])
        elif pc == 0x1504332C:
            events.extend([5, a, b, c, d])
        elif pc == 0x150432FC:
            events.extend([6, a, b])
        elif pc == 0x15042E3C:
            events.extend([7, a & 65535, b])
        elif pc == 0x15042D94:
            events.extend([8, a, b, c, d & 65535, x])
            if d == 0x800AB7D4:
                events.append(y)
        elif pc == 0x151DDB94:
            result = ~a & 0xFFFFFFFF
        elif pc == 0x10023D20:
            events.extend([9, b])
        elif pc == 0x10022D10:
            events.extend([10, b])
        elif pc == 0x10023440:
            assert (a, b, c) == (0x80038908, 0, 1)
            events.append(11)
        else:
            assert (pc, a, b, c, z) == (0x10024920, 0x800388E0, 0, 0, 0x80038908)
            events.extend([12, d, y])
            if y == 16:
                assert stack <= x <= stack+136 and not x % 16
                put(x, 4, 0x6E5F923A+case[63])
                put(x+4, 4, 0xFB0BE5F6)
            else:
                events.append(x)
        cpu.reg_write(r.UC_MIPS_REG_V0, result)

    for addr in (0x1517EFDC, 0x15007718, 0x150ADA20, 0x10010F30, 0x1504332C,
                 0x150432FC, 0x15042E3C, 0x15042D94, 0x151DDB94, 0x10023D20,
                 0x10022D10, 0x10023440, 0x10024920):
        u.mem_write(addr, struct.pack('>II', 0x03E00008, 0))
        u.hook_add(UC_HOOK_CODE, hook, begin=addr, end=addr)
    put(0x8FDD4, 4, 0x20000)
    fields = [(int(n, 16), int(kind[1:])//8) for n, kind in STATE]
    for case in cases():
        events = []
        for (address, n), value in zip(fields, case):
            put(address, n, value)
        for i in range(4):
            put(0xBE930+2*i, 2, case[48+i])
            put(0xBE918+6*i+2, 1, case[52+i])
            put(0xBE918+6*i+3, 1, case[56+i])
        put(0x87270, 1, 1)
        put(0x2003F, 1, 0)
        u.reg_write(r.UC_MIPS_REG_SP, 0x70000)
        u.reg_write(r.UC_MIPS_REG_RA, 0x15000000)
        u.emu_start(ENTRY, 0x15000000, count=3000)
        assert u.reg_read(r.UC_MIPS_REG_PC) == 0x15000000
        assert u.reg_read(r.UC_MIPS_REG_SP) == 0x70000
        values = [read(address, n) for address, n in fields] + [0]*(46-len(fields))
        values.extend([read(0x87270, 1), read(0x2003F, 1)])
        yield values+events+[0]*(80-len(events))


C = ROOT / 'conker'
ROM = C / 'conker.us.bin'
SOURCE = 'src/game/generated_20AE20.c'
NAME = 'func_151DDC20'


def pause_schedule(raw, refs):
    w = list(struct.unpack('>681I', raw))
    # Rematerialize the previous-axis address at each use. The compiler hid
    # this address in t4 across the input scan, the timer and both menus.
    order = [*range(70), *range(71,81), 82, 96, *range(83,96), *range(97,101),
             70, 101, 102, 103, 105, 104, *range(106,116), 117, 118,
             *range(120,186), 189, 187, 190, 191, 186, 193, 194, 195, 188,
             *range(197,220), 221, 222, *range(224,278),
             116, 278, 116, 279, 280, 281, 282, 287, 278,
             *range(283,321), 220, 321, 220, *range(322,326), None, 321,
             *range(326,338), 220, 338, 339, 340, 343, 342, 341, *range(344,681),
             679, 680]
    assert len(order) == 685
    assert set(range(681))-set(order) == {81,119,192,196,223}
    assert w[679:] == [0x03E00008, 0]
    for i in (70,116,192,220):
        assert refs[i*4] == [('R_MIPS_HI16', 'D_8008FEF4')]
    for i in (81,119,196,223):
        assert refs[i*4] == [('R_MIPS_LO16', 'D_8008FEF4')]
    out = [w[k] if k is not None else 0 for k in order]
    names = [refs.get(k*4, []) if k is not None else [] for k in order]
    for i, reg in ((99,1), (271,15), (273,14), (318,14), (320,24), (339,1)):
        out[i] = (out[i] & 0xFFE0FFFF) | (reg << 16)
    for i, base, rt in ((103,1,24), (272,15,15), (279,14,14), (319,14,14), (326,24,24), (340,1,8)):
        assert (out[i] >> 21 & 31) == 12
        out[i] = (out[i] & 0xFC000000) | (base << 21) | (rt << 16) | (w[81] & 65535)
        names[i] = refs[81*4]
    # A branch-likely copies the comparison setup into its taken delay slot.
    out[277] += 16 << 26
    targets = {113:112, 227:220, 321:318, 287:285, 283:279, 326:326, 338:339}
    for i, k in enumerate(order):
        word = out[i]
        if word >> 26 in (1,4,5,6,7,20,21,22,23):
            target = k + 1 + ((word & 65535) ^ 32768) - 32768
            dst = targets[target] if target in targets else order.index(target)
            out[i] = word & 0xFFFF0000 | ((dst-i-1) & 65535)
    # With the cached address gone, IDO's temporaries form three closed
    # register permutations. Restrict the remap to real register fields.
    for i, word in enumerate(out):
        op = word >> 26
        if op in (2, 3):
            continue
        remap = {}
        if 35 <= i <= 493 and i != 230:
            remap[31] = 13
        if 44 <= i <= 119:
            remap[13] = 12
        if i in (81, 104):
            remap[25] = 31
        if 109 <= i <= 270 or 331 <= i <= 338:
            remap.update({15:25, 14:15, 25:24, 24:14})
        if i == 111:
            remap.pop(24)
        if 220 <= i <= 227:
            remap[5] = 12
        if 253 <= i <= 260:
            remap[13] = 31
        if i in (274, 280, 321, 327):
            remap[2] = {274:15, 280:14, 321:14, 327:24}[i]
        if 286 <= i <= 317:
            remap.update({25:15, 14:24, 24:25, 15:14})
        if 346 <= i <= 674:
            remap.update({25:15, 15:14, 14:25})
        for shift in ([21, 16, 11] if op == 0 else [21] if op == 1 else [21, 16]):
            old = word >> shift & 31
            out[i] += (remap.get(old, old)-old) << shift
    # Drop the redundant address setup and spread the loads across the
    # two analog-stick checks. Preserve the unused return at 0x151DE6CC.
    omit = {70, 116, 119, 192, 196, 220, 223}
    insert = {277, 278, 280, 283, 320, 321, 322, 324, 337, 679, 680}

    def binding(entries):
        assert len(entries) <= 1
        return ':'.join(entries[0]) if entries else '-'

    rows = []
    j = 0
    for i, old in enumerate(w):
        before = binding(refs.get(4*i, []))
        after = before if i in omit else binding(names[j])
        value = old if i in omit else out[j]
        extra = ','
        if i in insert:
            extra = f'0x{out[j+1]:08X},{binding(names[j+1])}'
        if i in omit or i in insert or old != value or before != after:
            reason = 'Normalize pause input address reuse and register allocation'
            if i >= 679:
                reason = 'Retain second unused pause return'
            rows.append(f'generated_20AE20,func_151DDC20,0x{i*4:X},0x{old:08X},0x{value:08X},'
                        f'{before},{after},{reason},{extra},{str(i in omit).lower()}')
        j += 1 + (i in insert) - (i in omit)
    assert j == len(out)
    return rows, out


def compile_candidate(body, original=None):
    from tools.experiments.game_paired_ground_constructor_match import payload
    from tools.experiments.game_path_heading_turn_roles import bound_blob
    from tools.experiments.game_actor_state_tick_integration import symbol_rows

    text = (C/SOURCE).read_text()
    assert text.count(original or body) == 1
    if original:
        text = text.replace(original, body, 1)
    make = subprocess.check_output(['make', '-n', '-W', SOURCE, 'build/'+SOURCE+'.o'],
                                   cwd=C, text=True)
    args, = [shlex.split(line) for line in make.splitlines()
             if line.startswith('../ido/') and ' -c ' in line]
    assert args[-3] == '-o' and '-O2' in args and '-g3' in args
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp)/'pause.c'
        obj = src.with_suffix('.o')
        src.write_text(text)
        subprocess.run(args[:-3]+['-o', str(obj), str(src)], cwd=C, check=True)
        raw, refs = payload(obj, NAME)
    elf = (C/'build/conker.us.elf').read_bytes()
    symbols = {n: row[1] for _, n, row, _ in symbol_rows(elf) if n}
    assert symbols[NAME] == ENTRY
    words = bound_blob(raw, refs, symbols, elf_order=True)
    if not original:
        from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
        rows, _ = pause_schedule(raw, refs)
        ledger = (C/'retail_word_patches.us.csv').read_text().splitlines()
        assert [line for line in ledger if f',{NAME},' in line] == rows
        _, adjusted = pause_schedule(struct.pack('>681I', *words), refs)
        retail = ROM.read_bytes()[0x20B0D0:0x20BB84]
        assert struct.pack('>685I', *adjusted) == retail
        padded, bindings = payload(C/('build/'+SOURCE+'.o'), NAME)
        assert struct.pack('>685I', *bound_blob(padded, bindings, symbols, elf_order=True)) == retail
        at = elf_slot_offset(elf, ENTRY, len(retail))
        assert elf[at:at+len(retail)] == retail
        assert sum(w[0] for w in struct.iter_unpack('>I', elf[at:at+0xBB4])) % 2**32 == 0xBFC924E3
    return struct.pack('>%dI' % len(words), *words)


@unittest.skipUnless(sys.platform.startswith('linux') and find_spec('unicorn')
                     and ROM.is_file() and (C/'build/conker.us.elf').is_file(),
                     'requires Linux, Unicorn and the built US checkout')
class PauseMenu(unittest.TestCase):
    def test_pause(self):
        rom = ROM.read_bytes()
        self.assertEqual(rom[0x2348AC:0x2348B0], struct.pack('>I', ENTRY))
        text = (C/SOURCE).read_text()
        start = text.index('extern s32 D_800BE9F0, D_80082FA0')
        body = text[start:text.index('\n}', start)+2]
        direct = compile_candidate(body)
        ref = list(replay(rom[0x20B0D0:0x20BB84]))
        self.assertEqual(len(ref), 1024)
        self.assertTrue(any(0x80334566 in row[48:] for row in ref))
        self.assertTrue(any(0xF80 in row[48:] and 0x80334566 not in row[48:] for row in ref))
        for k, result in enumerate(replay(direct)):
            self.assertEqual(result, ref[k], k)
        bad = compile_candidate(body.replace('stickX > 30', 'stickX >= 30'), body)
        self.assertTrue(any(res != ref[k] for k, res in enumerate(replay(bad))))
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder/'pause.h').write_text(body)
            (folder/'pause_state.h').write_text(state_header())
            (folder/'cases.bin').write_bytes(b''.join(struct.pack('<64I', *case) for case in cases()))
            fixture = Path(__file__).parent/'fixtures/pause_151ddc20.c'
            for opt in ('-O0', '-O2'):
                exe = folder/'test'
                subprocess.run(native_command(opt) + ['-Wno-unused-variable', '-I', tmp, '-Wa,-I,'+tmp,
                                                      str(fixture), '-o', str(exe)], check=True, cwd=ROOT)
                actual = subprocess.check_output([exe])
                self.assertEqual(len(actual), 512*1024)
                for k, row in enumerate(ref):
                    self.assertEqual(list(struct.unpack_from('<128I', actual, k*512)), row, (opt, k))
