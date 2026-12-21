"""Replay the linked surface segment, including partial trios and optional children."""
from pathlib import Path
import shlex
import struct
import subprocess
import tempfile
import unittest
import sys
from importlib.util import find_spec

from tools.tests.test_game_projected_packet_draw import native_command

ROOT = Path(__file__).resolve().parents[2]
C = ROOT / 'conker'
ENTRY = 0x151C756C
SOURCE = 'src/game/generated_1F4650.c'
ROM = C / 'conker.us.bin'
POOL = 0xAAC40 + 0x1A4AC0


def replay(rom, code):
    from unicorn import Uc, UC_ARCH_MIPS, UC_HOOK_CODE, UC_MODE_BIG_ENDIAN, UC_MODE_MIPS32
    from unicorn import mips_const as r

    u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
    u.mem_map(0, 0x200000)
    u.mem_map(0x10000000, 0x40000)
    u.mem_map(0x15000000, 0x200000)
    u.mem_write(ENTRY, code)
    u.mem_write(0xAAC40, rom[POOL:POOL+16])
    actor, sp = 0x40000, 0x60000
    live = actor + 0x110

    def put(addr, fmt, *vals):
        u.mem_write(addr, struct.pack('>' + fmt, *vals))

    def get(addr, fmt):
        return struct.unpack('>' + fmt, u.mem_read(addr, struct.calcsize('>' + fmt)))

    def hook(cpu, pc, size, data):
        nonlocal leaf, rng, surface, child
        a, b, c, d = (u.reg_read(r.UC_MIPS_REG_A0 + i) for i in range(4))
        stack = get(u.reg_read(r.UC_MIPS_REG_SP) + 16, '8I')
        result = 0
        if pc == 0x1510F800:
            output.append(a)
        elif pc == 0x1510FD20:
            output.extend((a, b))
            result = 0 if k == leaf else 0x30000 + leaf * 256
            leaf += 1
        elif pc == 0x150ADA68:
            value = ((k + rng * 7) % 32) / 32
            rng += 1
            u.reg_write(r.UC_MIPS_REG_F0, struct.unpack('>I', struct.pack('>f', value))[0])
        elif pc == 0x151C9198:
            output.extend((*get(b, '3I'), *get(d, '3I'), *get(c, 'h'), *stack[:5]))
            for j in range(3):
                miss = k < 66 and (k - 2) & (1 << surface)
                put(a + j*4, 'I', 0 if miss else 0x31000 + surface * 256)
                surface += 1
        elif pc == 0x1516972C:
            output.append(a)
        elif pc == 0x1516284C:
            output.extend((*get(a, 'BBhB'), *get(b, '3I'), c, d, *stack[:7]))
            result = 0x32000 if k % 5 else 0
        elif pc == 0x1513D4B8:
            output.extend((b == 0x800A4AA0, c, d, *stack[:6], *get(a, 'BBhh'),
                           *get(a+8, '2I4B12I4B')))
            result = actor if k % 11 else 0
        elif pc == 0x10022EC0:
            output.extend((a == live, c))
            u.mem_write(a, bytes(u.mem_read(b, c)))
            result = a
        elif pc == 0x15145128:
            output.extend((*get(a, '3I'), a == b))
            put(b, '3f', 0.25, -0.5, 0.75)
            put(c, 'f', 4)
            put(d, 'f', 0.25)
            result = int(k % 7 != 0)
        elif pc == 0x151C8FCC:
            output.extend((a == actor, *get(b, '3I'), *get(c, '3I'), d, *stack[:6]))
            result = 0x33000 + child * 256
            child += 1
        elif pc == 0x150ADA20:
            result = 0xAD00 + k
        elif pc == 0x1000FA64:
            output.extend((a, b, c, d, *stack[:3], stack[3] == 0x151C87AC,
                           stack[4] == live, *stack[5:]))
        else:
            raise AssertionError(hex(pc))
        cpu.reg_write(r.UC_MIPS_REG_V0, result)

    for pc in (0x1510F800, 0x1510FD20, 0x150ADA68, 0x151C9198, 0x1516972C,
               0x1516284C, 0x1513D4B8, 0x10022EC0, 0x15145128, 0x151C8FCC,
               0x150ADA20, 0x1000FA64):
        put(pc, 'II', 0x03e00008, 0)
        u.hook_add(UC_HOOK_CODE, hook, begin=pc, end=pc)
    put(0x10000, '3f', -11.5, 25.75, -32.25)
    put(0x11000, '9h', *range(-4, 5))
    put(0x12000, '3f', 54.25, -66.5, 9)
    put(0x13000, '9h', *range(100, 109))
    for k in range(256):
        output = []
        leaf = rng = surface = child = 0
        put(0x14014, 'B', 4)
        put(0xBE9F0, 'I', 0x36 if k % 3 else 9)
        for i in range(4):
            u.reg_write(r.UC_MIPS_REG_A0 + i, 0x10000 + i * 4096)
        put(sp+16, '15i2f3i', 0x14000, 0x15000, k, 42, 255-k, k & 1, 32760, 28, -10,
            *((k >> i) & 1 for i in range(1, 7)), 0.75, 1.25, k >> 7, 201, 3)
        u.reg_write(r.UC_MIPS_REG_SP, sp)
        u.reg_write(r.UC_MIPS_REG_RA, 0x15000000)
        u.emu_start(ENTRY, 0x15000000, count=2000)
        assert u.reg_read(r.UC_MIPS_REG_SP) == sp and u.reg_read(r.UC_MIPS_REG_PC) == 0x15000000
        result = u.reg_read(r.UC_MIPS_REG_V0)
        assert result in (0, actor)
        output.extend((result == actor, *get(0x14014, 'B'), rng))
        if result:
            output.extend((*get(live, '10I'), get(live+40, 'I')[0] == 0x15000,
                           *get(live+44, 'I'), *get(live+52, '9IB'), *get(live+90, '22hB'),
                           get(live+136, 'I')[0] == 0x14000, *get(live+140, '2IB'),
                           *get(live+152, '2I')))
        assert len(output) <= 192
        yield struct.pack('<192I', *(v & 0xffffffff for v in output), *([0]*(192-len(output))))


def verify(source, raw, scheduled):
    rom = ROM.read_bytes()
    retail = rom[0x1F4A1C:0x1F5348]
    assert scheduled == retail
    ref = b''.join(replay(rom, retail))
    assert b''.join(replay(rom, raw)) == ref
    # Skip the first release. A partial trio with a live first item must differ.
    broken = bytearray(raw)
    assert struct.unpack_from('>I', raw, 267*4)[0] == 0x0C000000 | (0x1516972C >> 2)
    struct.pack_into('>I', broken, 267*4, 0)
    from itertools import islice
    assert b''.join(islice(replay(rom, bytes(broken)), 5)) != ref[:5*768]
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        begin = source.index('typedef struct {\n    s16 x, y, z, pad6')
        end = source.index('/* Trace in both directions', begin)
        body = source[begin:end]
        constants = struct.unpack_from('>4f', rom, POOL)
        (folder / 'segment.h').write_text(body)
        fixture = Path(__file__).parent / 'fixtures/trace_segment_151c756c.c'
        (folder / 'constants.h').write_text(''.join(
            f'f32 D_800AAC{64+4*i:02X} = {v.hex()}f;\n' for i, v in enumerate(constants)))
        for opt in ('-O0', '-O2'):
            exe = folder / 'test'
            subprocess.run(native_command(opt) + ['-fno-strict-aliasing', '-I', tmp, str(fixture), '-o', str(exe)],
                           check=True, cwd=ROOT)
            actual = subprocess.check_output([exe])
            assert len(actual) == len(ref)
            if actual != ref:
                pos = next(i for i, (a,b) in enumerate(zip(actual,ref)) if a != b) & ~3
                raise AssertionError((opt, pos//768, pos%768//4, actual[pos:pos+4].hex(),
                                      ref[pos:pos+4].hex()))
    return len(ref)


def guard_rows(raw, refs):
    """Schedule IDO's loads, retaining the duplicated mode in the branch delay."""
    words = struct.unpack('>586I', raw)
    order = list(range(586))
    # Finish the second phase rate, fetch the endpoints and then compare colors.
    order[193:214] = [203, 195, 199, 206, 208, 207, 193, 194, 209, 196, 197,
                      198, 210, 211, 212, 200, 201, 213, 202, 204, 205]
    # Independent light midpoint loads, conversion and argument setup.
    order[305:310] = [306, 305, 309, 307, 308]
    order[315:318] = [317, 315, 316]
    order[319:322] = [321, 319, 320]
    # Store the light before branching and issue the same mode load on both paths.
    order[353:355] = [354, 353]
    assert words[356] == 0x24180006 and 356 * 4 not in refs
    # Original indices before the mode insertion.
    order[438:441] = [440, 438, 439]
    order[442:445] = [444, 442, 443]
    assert sorted(order) == list(range(586))
    rows = []
    for i, j in enumerate(order):
        new = words[j]
        if j in (33, 294, 301, 353):
            assert new >> 26 == 4
            new += 1
        if i == j and words[i] == new:
            continue
        assert i*4 not in refs and j*4 not in refs
        insert = f'0x{words[356]:08X},-' if i == 354 else ','
        rows.append(f'generated_1F4650,func_151C756C,0x{i*4:X},0x{words[i]:08X},0x{new:08X},'
                    f'-,-,Schedule trace endpoints and optional light branch,{insert},false')
    return rows


def audit(root=C):
    from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
    from tools.experiments.game_paired_ground_constructor_match import payload
    from tools.experiments.game_path_heading_turn_roles import bound_blob

    name = 'func_151C756C'
    target = 'build/' + SOURCE + '.o'
    owner = root / SOURCE
    elf = (root / 'build/conker.us.elf').read_bytes()
    symbols = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
    assert symbols[name] == ENTRY
    rom = ROM.read_bytes()
    at = elf_slot_offset(elf, 0x1513D4B8, 108)
    assert elf[at:at+108] == rom[0x16A968:0x16A9D4]
    at = elf_slot_offset(elf, ENTRY, 2348)
    linked = elf[at:at+2348]
    body, bindings = payload(root / target, name)
    assert struct.pack('>587I', *bound_blob(body, bindings, symbols, elf_order=True)) == linked

    commands = subprocess.check_output(['make', '-n', '-W', SOURCE, target], cwd=root,
                                       text=True).splitlines()
    line, = [shlex.split(x) for x in commands if x.startswith('../ido/') and ' -c ' in x]
    assert line[-3] == '-o' and '-O2' in line and '-g3' in line
    with tempfile.TemporaryDirectory() as tmp:
        obj = Path(tmp) / 'trace.o'
        subprocess.run(line[:-3] + ['-o', str(obj), SOURCE], cwd=root, check=True)
        raw, refs = payload(obj, name)
    derived = guard_rows(raw, refs)
    ledger = (root / 'retail_word_patches.us.csv').read_text().splitlines()
    assert len(derived) == 43
    assert derived == [row for row in ledger if f',{name},' in row]
    direct = struct.pack('>586I', *bound_blob(raw, refs, symbols, elf_order=True))
    return verify(owner.read_text(), direct, linked)


@unittest.skipUnless(sys.platform.startswith('linux') and find_spec('unicorn')
                     and ROM.is_file() and (C / 'build/conker.us.elf').is_file(),
                     'requires Linux, Unicorn and the built US checkout')
class TraceSegment(unittest.TestCase):
    def test_constructor(self):
        self.assertEqual(audit(), 256 * 192 * 4)


if __name__ == '__main__':
    unittest.main()
