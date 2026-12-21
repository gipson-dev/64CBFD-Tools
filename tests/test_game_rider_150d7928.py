"""Replay the rider callback against unpatched IDO and native C."""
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
ENTRY = 0x150D7928
SOURCE = 'src/game/generated_1048D0.c'
ROM = C / 'conker.us.bin'
POOL = 0xA0AF0 + 0x1A4AC0
SIZE = 0x32C
ROW = 64 * 4 + SIZE * 3 + 4
HELPERS = (0x15033E84, 0x1505C7D8, 0x1505A3A8, 0x15059140, 0x15052F9C,
           0x1505327C, 0x15058EA4, 0x1506B100, 0x100109D0, 0x10010FFC,
           0x100107F8, 0x10010154, 0x1001091C, 0x15052490, 0x150535F4)


def swap(state):
    data = bytearray(state)
    for off in (0, 20, 24, 28, 32, 36, 40, 60, 64, 68, 84, 188, 192, 196,
                200, 248, 336, 384, 388):
        data[off:off+4] = data[off:off+4][::-1]
    for off in (118, 122, 144, 204, 228, *range(396, 414, 2), 540):
        data[off:off+2] = data[off:off+2][::-1]
    return bytes(data)


def cases():
    import random
    rng = random.Random(7928)
    pick = rng.choice
    for k in range(512):
        members = []
        for i in range(3):
            p = bytearray(SIZE)

            def put(at, fmt, *values):
                struct.pack_into('>' + fmt, p, at, *values)

            put(0, 'IB', pick([0, 1, 1, 1]), pick([0x48, 0x7F, 0x12]))
            put(20, '6f', 10*i, pick([3, 6, 13, 79, 110]), -20*i, pick([-3, -1, 4]), 8, pick([0, 10]))
            put(60, '3f', pick([0.2, 0.25, 13, 27]), 3, pick([1, 20, -7]))
            put(84, 'f', -0.625)
            put(122, 'H', rng.randrange(65536))
            put(144, 'h', 76)
            put(188, '4fh', 6, pick([0, -22, 50]), pick([0, -40, 354]), 5, 16)
            put(228, 'h', pick([0, -32]))
            put(248, 'I', 7)
            put(336, 'f', pick([0.5, 1, 1.1]))
            put(384, 'fI', 3, 0x802F)
            put(396, '9h', *(i*20-j for j in range(9)))
            put(540, 'H', rng.randrange(65536))
            for off in (0xAD, 0xD0, 0x104, 0x124, 0x13C, 0x1CA):
                p[off] = rng.randrange(2)
            p[0x65] = 4
            p[0x102] = pick([0, 9, 10, 11, 30])
            p[0x232] = pick([0, 1, 4])
            members.append(bytes(p))
        args = [v for _ in range(2) for v in (rng.randrange(2), pick([1, 2]), k % 7 == 0, k % 11 == 0)]
        yield members, bytes(args + [rng.randrange(2), int(k % 5 == 0), pick([0, 1, 2, 3, 3]), pick([122, 120])])


def replay(rom, code):
    from unicorn import Uc, UC_ARCH_MIPS, UC_HOOK_CODE, UC_MODE_BIG_ENDIAN, UC_MODE_MIPS32
    from unicorn import mips_const as r

    u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
    u.mem_map(0, 0x200000)
    u.mem_map(0x10000000, 0x40000)
    u.mem_map(0x15000000, 0x200000)
    u.mem_write(ENTRY, code)
    u.mem_write(0xA0AF0, rom[POOL:POOL+28])
    actor, sp = 0x40000, 0x60000
    players = 0xCC2D0

    def put(addr, fmt, *vals):
        u.mem_write(addr, struct.pack('>' + fmt, *vals))

    def get(addr, fmt):
        return struct.unpack('>' + fmt, u.mem_read(addr, struct.calcsize('>' + fmt)))

    def hook(cpu, pc, size, data):
        n = HELPERS.index(pc) + 1
        seen.add(n)
        regs = [cpu.reg_read(r.UC_MIPS_REG_A0+i) for i in range(4)]
        regs += list(get(cpu.reg_read(r.UC_MIPS_REG_SP)+16, '6I'))
        args = regs[:(1, 2, 5, 1, 10, 5, 7, 3, 1, 6, 1, 5, 2, 4, 1)[n-1]]
        if n != 8:
            assert args.pop({3: 1, 10: 5, 12: 1}.get(n, 0)) == actor
        result = 0
        if n == 1:
            result = 0x31000 if k % 5 else 0
        if n == 3:
            args[0] = cpu.reg_read(r.UC_MIPS_REG_F12)
        if n == 4:
            put(actor+60, 'f', -12)
        if n in (5, 11):
            result = k % 2
        if n == 6:
            args.extend(get(actor+0x124, 'B'))
        output.extend([n, *args])
        cpu.reg_write(r.UC_MIPS_REG_V0, result)

    seen = set()
    for pc in HELPERS:
        put(pc, 'II', 0x03E00008, 0)
        u.hook_add(UC_HOOK_CODE, hook, begin=pc, end=pc)
    for k, (members, flags) in enumerate(cases()):
        output = []
        u.mem_write(actor, members[0])
        for i, base in enumerate((0x20000, 0x21000)):
            u.mem_write(players+i*SIZE, members[i+1])
            put(players+i*SIZE+0x31C, 'I', base)
            for j, off in enumerate((78, 79, 120, 282)):
                put(base+off, 'B', flags[4*i+j])
        put(0xC3E78, 'B', flags[8])
        put(0xC35EA, 'B', flags[9])
        put(0xCC268, 'I', flags[10])
        put(0x31006, 'B', flags[11])
        u.reg_write(r.UC_MIPS_REG_A0, actor)
        u.reg_write(r.UC_MIPS_REG_SP, sp)
        u.reg_write(r.UC_MIPS_REG_RA, 0x15000000)
        u.emu_start(ENTRY, 0x15000000, count=2000)
        assert u.reg_read(r.UC_MIPS_REG_SP) == sp and u.reg_read(r.UC_MIPS_REG_PC) == 0x15000000
        tail = bytes(u.mem_read(p, 1)[0] for p in (0x2004E, 0x2104E, 0xCC4B4)) + bytes(1)
        put(0xCC4B4, 'B', 0)
        for i in range(2):
            put(players+i*SIZE+0x31C, 'I', 0)
        states = b''.join(swap(u.mem_read(p, SIZE)) for p in (actor, players, players+SIZE))
        yield struct.pack('<64I', *output, *([0]*(64-len(output)))) + states + tail
    assert seen == set(range(1, 16)), seen


def verify(source, raw, scheduled):
    rom = ROM.read_bytes()
    retail = rom[0x104DD8:0x105754]
    assert scheduled == retail
    ref = b''.join(replay(rom, retail))
    assert b''.join(replay(rom, raw)) == ref
    broken = bytearray(raw)
    assert struct.unpack_from('>I', raw, 599*4)[0] == 0x0C000000 | (0x150535F4 >> 2)
    struct.pack_into('>I', broken, 599*4, 0)
    assert next(replay(rom, bytes(broken))) != ref[:ROW]
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        body = source[source.index('typedef struct {\n    s32 state;'):]
        (folder / 'ride.h').write_text(body)
        fixture = Path(__file__).parent / 'fixtures/rider_150d7928.c'
        (folder / 'cases.bin').write_bytes(b''.join(
            b''.join(map(swap, members))+flags for members, flags in cases()))
        constants = struct.unpack_from('>7f', rom, POOL)
        (folder / 'constants.h').write_text(''.join(
            f'f32 D_{0x800A0AF0+4*i:08X} = {v.hex()}f;\n' for i, v in enumerate(constants)))
        for opt in ('-O0', '-O2'):
            exe = folder / 'test'
            subprocess.run(native_command(opt) + ['-Wno-unused-variable', '-I', tmp, '-Wa,-I,'+tmp,
                                                  str(fixture), '-o', str(exe)], check=True, cwd=ROOT)
            actual = subprocess.check_output([exe])
            assert len(actual) == len(ref)
            if actual != ref:
                pos = next(i for i, (a, b) in enumerate(zip(actual, ref)) if a != b)
                raise AssertionError((opt, pos//ROW, pos%ROW, actual[pos:pos+4].hex(), ref[pos:pos+4].hex()))
    return len(ref)


def schedule(raw):
    """Reschedule IDO's ride callback using only its own instructions."""
    src = struct.unpack('>606I', raw)
    order = list(range(606))
    order[9:12] = [10, 11, 9]
    # Hoist the actor argument, defer the global address until dismount.
    order[24] = 185
    order[179:186] = [24, *range(179, 185)]
    order[186:190] = [189, 186, 188, 187]
    # Commit the angle before the branch. Its delay slot is now empty.
    order[352:354] = [353, 352, 605]
    words = [src[i] for i in order]

    def rename(start, stop, mapping):
        for i in range(start, stop):
            word = words[i]
            op = word >> 26
            if op in (2, 3, 17):
                continue
            fields = (21, 16, 11) if op == 0 else (21,) if op in (49, 57) else (21, 16)
            for shift in fields:
                reg = word >> shift & 31
                words[i] += (mapping.get(reg, reg) - reg) << shift

    rotate = {24: 25, 25: 9, 9: 10, 10: 11, 11: 12, 12: 13, 13: 14, 14: 15, 15: 24}
    rename(18, 45, rotate)
    rename(46, 79, rotate)
    rename(79, 80, {14: 13})
    rename(84, 86, rotate)
    rename(87, 95, {12: 14, 13: 15, 14: 13, 24: 25})
    rename(102, 130, rotate)
    rename(130, 146, {25: 2, 12: 13, 13: 14, 14: 15, 15: 24, 24: 25})
    for i in (232, 292, 294):
        words[i] += 1
    return words, order


def guard_rows(raw, refs):
    words, order = schedule(raw)

    def spec(i):
        if 4*i not in refs:
            return '-'
        row, = refs[4*i]
        return ':'.join(row)

    rows = []
    j = 0
    for i, a in enumerate(struct.unpack('>606I', raw)):
        b = words[j]
        old, new = spec(i), spec(order[j])
        insert = ''
        if j == 353:
            j += 1
            insert = f'0x{words[j]:08X},{spec(order[j])}'
        if a != b or old != new or insert:
            rows.append(f'generated_1048D0,func_150D7928,0x{i*4:X},0x{a:08X},0x{b:08X},'
                        f'{old},{new},Normalize rider register allocation and delay slots,{insert or ","},false')
        j += 1
    assert j == len(words)
    return rows


def audit(root=C):
    from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
    from tools.experiments.game_paired_ground_constructor_match import payload
    from tools.experiments.game_path_heading_turn_roles import bound_blob

    name = 'func_150D7928'
    target = 'build/' + SOURCE + '.o'
    owner = root / SOURCE
    elf = (root / 'build/conker.us.elf').read_bytes()
    symbols = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
    assert symbols[name] == ENTRY
    rom = ROM.read_bytes()
    assert rom[0x22AB54:0x22AB58] == struct.pack('>I', ENTRY)
    at = elf_slot_offset(elf, ENTRY, 2440)
    assert elf[at+2428:at+2440] == rom[0x105754:0x105760] == bytes(12)
    linked = elf[at:at+2428]
    body, bindings = payload(root / target, name)
    assert struct.pack('>607I', *bound_blob(body, bindings, symbols, elf_order=True)) == linked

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
    assert len(derived) == 79
    assert derived == [row for row in ledger if f',{name},' in row]
    direct = struct.pack('>606I', *bound_blob(raw, refs, symbols, elf_order=True))
    return verify(owner.read_text(), direct, linked)


@unittest.skipUnless(sys.platform.startswith('linux') and find_spec('unicorn')
                     and ROM.is_file() and (C / 'build/conker.us.elf').is_file(),
                     'requires Linux, Unicorn and the built US checkout')
class Rider(unittest.TestCase):
    def test_callback(self):
        self.assertEqual(audit(), 512 * ROW)


if __name__ == '__main__':
    unittest.main()
