"""Verify the single-frame handwritten ray query and its interior jump labels."""
import re
import struct
import unittest
from importlib.util import find_spec
from pathlib import Path

C = Path(__file__).resolve().parents[2] / 'conker'
ROM = C / 'conker.us.bin'
ENTRY = 0x150AC9C0
END = 0x150AD364
NAME = 'func_150AC9C0'
BASE = 0xD9E70


def bind(raw, refs, syms):
    from tools.experiments.game_path_heading_turn_roles import bound_blob
    data = bytearray(raw)
    other = {}
    for at, rows in refs.items():
        (kind, symbol), = rows
        if kind != 'R_MIPS_PC16':
            other[at] = rows
            continue
        assert data[at+2:at+4] == b'\xff\xff'
        delta = syms[symbol] - (0x150AC9C0 + at + 4)
        assert delta % 4 == 0
        struct.pack_into('>h', data, at+2, delta//4)
    return struct.pack('>617I', *bound_blob(data, other, syms, elf_order=True))


def replay(code):
    """Run the actual triangle helper with a synthetic static leaf and no dynamic objects."""
    from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN, UC_MODE_MIPS32, UC_HOOK_CODE
    from unicorn import mips_const as r
    from math import isclose, sqrt

    u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
    u.mem_map(0, 0x200000)
    u.mem_map(0x15000000, 0x200000)
    u.mem_write(ENTRY, code)
    sp, out, leaf = 0x60000, 0x50000, 0x30000

    def put(p, fmt, *args):
        u.mem_write(p, struct.pack('>'+fmt, *args))

    def bits(x):
        return struct.unpack('>I', struct.pack('>f', x))[0]

    put(0x1510F800, 'II', 0x03E00008, 0)
    u.hook_add(UC_HOOK_CODE, lambda cpu, *args: events.append(cpu.reg_read(r.UC_MIPS_REG_A0)),
               begin=0x1510F800, end=0x1510F800)
    put(0xDBE08, 'I', leaf)
    put(0xDBE3C, 'III', 0x31000, 0x32000, 0x33000)
    put(0xDBE5C, 'I', 0x34000)
    put(leaf+4, 'hHhhh', 0, 128, 0, 0, 0)
    for i, y in enumerate((-12, 0)):
        put(0x31000+i*12, 'III', *(0x35000+i*32+j*6 for j in range(3)))
        put(0x32000+i*8, 'hhhh', -100, -100, 100, 100)
        put(0x33000+i*4, 'hh', y, y)
        put(0x34000+i*4, 'I', 0xCC0000+i)
        put(0x35000+i*32, '9h', -100, y, -100, 100, y, -100, 0, y, 100)
    saved = [r.UC_MIPS_REG_S0+i for i in range(8)] + [r.UC_MIPS_REG_GP, r.UC_MIPS_REG_FP]
    saved += [r.UC_MIPS_REG_F0+i for i in range(20, 32)]
    for k in range(512):
        events = []
        # Absolute index 0 followed by a delta to index 1.
        put(leaf+14, '4B', 0x80, 0, 1, 0)
        x = ((k % 7)-3)*2
        y = 4 + k % 17
        dx = (1, -1, 0, 0)[k % 4]
        dz = (0, 0, 1, -1)[k % 4]
        dy = -4
        limit = 0 if k % 3 == 0 else (2 if k % 3 == 1 else 100)
        if k % 11 == 0:
            dx = dy = dz = 0
        if k % 13 == 0:
            x = 256
        if k % 5 == 0:
            put(leaf+14, 'B', 0)
        hit = bool(dy and x != 256 and k % 5 and limit != 2)
        mask = k % 256
        offsets = [4, 12, 36, 44, 52, 60, 68, 76]
        ptrs = [out+v if mask & (1 << i) else 0 for i, v in enumerate(offsets)]
        put(sp+16, 'ff8If', dy, dz, *ptrs, limit)
        expected = bytearray([0xA5]*84)
        u.mem_write(out, bytes(expected))
        for i, reg in enumerate(saved):
            u.reg_write(reg, 0x40000000+i)
        for reg, val in ((r.UC_MIPS_REG_SP, sp), (r.UC_MIPS_REG_RA, 0x15000000),
                         (r.UC_MIPS_REG_F12, bits(x)), (r.UC_MIPS_REG_F14, bits(y)),
                         (r.UC_MIPS_REG_A2, 0), (r.UC_MIPS_REG_A3, bits(dx))):
            u.reg_write(reg, val)
        u.emu_start(ENTRY, 0x15000000, count=4000)
        assert u.reg_read(r.UC_MIPS_REG_PC) == 0x15000000, k
        assert u.reg_read(r.UC_MIPS_REG_SP) == sp
        assert all(u.reg_read(reg) == 0x40000000+i for i, reg in enumerate(saved))
        assert events == ([0, 2] if dy else [0]), (k, events)
        assert u.reg_read(r.UC_MIPS_REG_V0) == hit, k
        actual = bytes(u.mem_read(out, len(expected)))
        if hit:
            for i, value in enumerate((0x3100C, None, x+dx*y/4, 0, dz*y/4,
                                       sqrt(17)*y/4, 0xFFFFFFFF, 0xCC0001)):
                if not ptrs[i]:
                    continue
                at = offsets[i]
                if i == 1:
                    expected[at:at+18] = u.mem_read(0x35020, 18)
                elif 2 <= i <= 5:
                    got, = struct.unpack_from('>f', actual, at)
                    assert isclose(got, value, abs_tol=0.00002), (k, i, got, value)
                    expected[at:at+4] = actual[at:at+4]
                else:
                    struct.pack_into('>I', expected, at, value)
        assert actual == expected, k


def audit(root=C):
    from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
    from tools.experiments.game_paired_ground_constructor_match import payload

    rom = ROM.read_bytes()
    expected = rom[BASE:BASE+END-ENTRY]
    owner = 'generated_D86A0'
    master = (root / 'asm/D86A0.s').read_text()
    start = master.index('glabel ' + NAME)
    assert master[:start].rstrip().endswith('/* Handwritten function */')
    body = master[start:master.index('endlabel ' + NAME)] + 'endlabel ' + NAME
    assert body == (root / 'asm/nonmatchings' / owner / (NAME+'.s')).read_text().strip()
    assert bytes.fromhex(''.join(re.findall(r' ([0-9A-F]{8}) \*/', body))) == expected
    labels = re.findall(r'  glabel (func_\w+)', body)
    assert len(set(labels)) == len(labels) == 8
    obj = root / 'build/src/game/generated_D86A0.c.o'
    elf = (root / 'build/conker.us.elf').read_bytes()
    symbols = {n: row for _, n, row, _ in symbol_rows(elf) if n}
    assert symbols[NAME][1:3] == (ENTRY, END-ENTRY)
    assert all(symbols[n][1:3] == (int(n[5:], 16), 0) for n in labels)
    raw, refs = payload(obj, NAME)
    assert len(refs) == 53
    assert bind(raw, refs, {n: row[1] for n, row in symbols.items()}) == expected
    ledger = (root / 'retail_word_patches.us.csv').read_text()
    assert not any(','+n+',' in ledger for n in [NAME]+labels)
    # Include the private triangle helper and both of its continuations.
    size = 0x150AD764 - ENTRY
    pos = elf_slot_offset(elf, ENTRY, size)
    code = elf[pos:pos+size]
    assert code == rom[BASE:BASE+size]
    addresses = {ENTRY} | {int(n[5:], 16) for n in labels}
    calls = []
    for addr in addresses:
        jal = struct.pack('>I', 0x0C000000 | ((addr >> 2) & 0x03FFFFFF))
        sites = [m.start() for m in re.finditer(re.escape(jal), rom) if m.start() % 4 == 0]
        if addr != ENTRY:
            assert not sites
        calls.extend(sites)
    assert len(calls) == 28
    replay(code)
    # Losing the success result must fail the analytic hit cases.
    broken = bytearray(code)
    assert struct.unpack_from('>I', code, 590*4)[0] == 0x24020001
    struct.pack_into('>I', broken, 590*4, 0x24020000)
    try:
        replay(bytes(broken))
    except AssertionError as error:
        assert error.args == (2,)
    else:
        raise AssertionError('undetected missing hit flag')


@unittest.skipUnless(find_spec('unicorn') and ROM.is_file() and (C/'build/conker.us.elf').is_file(),
                     'requires Unicorn and the built US checkout')
class RayQuery(unittest.TestCase):
    def test_handwritten_ray(self):
        audit()
