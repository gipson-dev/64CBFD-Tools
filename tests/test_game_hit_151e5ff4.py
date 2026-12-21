"""Compare multiplayer hit accounting and character voice selection to retail."""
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
ENTRY = 0x151E5FF4
SOURCE = 'src/game/generated_20AE20.c'
ROM = C / 'conker.us.bin'
PLAYERS = 0x800CC2D0
HELPERS = (0x150ADA20, 0x15085710, 0x1000F568, 0x10010558, 0x10010630)


def cases():
    import random
    rng = random.Random(0x151E5FF4)
    pick = rng.choice
    for k in range(4096):
        player = rng.randrange(4)
        target = rng.randrange(4)
        source = pick([player, player, 4])
        actor = pick([0x75, 0x80, 0x3B, 0x88, 0x3B, 0x80, 1])
        control = pick([0x20, 0x21, 0x22, 0x23])
        if k % 6 == 0:
            control |= 64
        if k % 17 == 0:
            control |= 128
        yield bytes([player, target, source, pick([1, 2, 4]), k % 2, rng.randrange(16),
                     rng.randrange(16), rng.randrange(2), pick([3, 4]), pick([1, 4, 4]),
                     pick([0, 6]) if k % 13 == 0 else player+1, pick([0, 2]), actor,
                     int(k % 10 != 0), pick([actor, 1, 2, 3]), pick([0, 0, 1, 2, 3]),
                     control, pick([0x20, 0x21, 0x25, 0x26, 0x2C, 0x2D, 0x2E, 0x2F, 0x31, 0x33, 0x34, 0])])


def replay(code):
    from unicorn import Uc, UC_ARCH_MIPS, UC_HOOK_CODE, UC_MODE_BIG_ENDIAN, UC_MODE_MIPS32
    from unicorn import mips_const as r

    u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
    u.mem_map(0, 0x200000)
    u.mem_map(0x10000000, 0x40000)
    u.mem_map(0x15000000, 0x200000)
    u.mem_write(ENTRY, code)
    sp, stats = 0x60000, 0x40000

    def put(addr, fmt, *values):
        u.mem_write(addr, struct.pack('>'+fmt, *values))

    def actor(i):
        return PLAYERS + i*0x32C

    def control(i):
        return 0x30000 + i*0x200

    def hook(cpu, pc, size, data):
        idx = HELPERS.index(pc)+1
        hits.add(idx)
        args = [cpu.reg_read(r.UC_MIPS_REG_A0+i) for i in range(4)]
        args.extend(struct.unpack('>II', cpu.mem_read(cpu.reg_read(r.UC_MIPS_REG_SP)+16, 8)))
        args = args[:(0, 3, 2, 6, 5)[idx-1]]
        if idx >= 4:
            assert args[1] in (actor(player), actor(target))
            args[1] = (args[1]-PLAYERS)//0x32C
        trace.extend([idx, *args])
        cpu.reg_write(r.UC_MIPS_REG_V0, args[0]+args[1]-1 if idx == 3 else v[5])

    hits = set()
    for pc in HELPERS:
        put(pc, 'II', 0x03E00008, 0)
        u.hook_add(UC_HOOK_CODE, hook, begin=pc, end=pc)
    put(0x8FDD4, 'I', stats)
    put(0x8FD8C, 'B', 4)
    for k, v in enumerate(cases()):
        trace = []
        player, target, source = v[:3]
        put(0x8FD90, 'B', v[3])
        put(0x8FDBC, 'H', v[4]*0x200)
        put(0xE0C00, '6B', *((v[6] >> i) & 1 for i in range(6)))
        u.mem_write(0xE0BB8, bytes([255])*16)
        put(stats, '80H', *(i % 7 for i in range(80)))
        put(stats+0x46+2*player, 'H', 9998+v[7])
        put(stats+0x70+12*target, 'H', v[8])
        for i in range(6):
            put(actor(i)+0x31C-0x80000000, 'I', control(i))
            put(control(i)+0xAF, 'B', 9)
        src, p, t = (actor(i)-0x80000000 for i in (source, player, target))
        put(src, 'I', v[9])
        put(src+0x124, 'B', v[10])
        put(src+0x278, 'H', v[11])
        put(p+4, 'B', v[12])
        put(p+0x1CA, 'B', v[13])
        put(control(player)+0x78, 'B', 0x23)
        put(t+4, 'B', v[14])
        put(t+0x1CA, 'B', v[15])
        put(control(target)+0x78, 'B', v[16] & 63)
        put(control(target)+0x1AC, 'B', bool(v[16] & 64))
        if v[16] & 128:
            put(t+0x31C, 'I', 0)
        for i, val in enumerate((actor(source), actor(target), v[17])):
            u.reg_write(r.UC_MIPS_REG_A0+i, val)
        u.reg_write(r.UC_MIPS_REG_SP, sp)
        u.reg_write(r.UC_MIPS_REG_RA, 0x15000000)
        u.emu_start(ENTRY, 0x15000000, count=900)
        assert u.reg_read(r.UC_MIPS_REG_SP) == sp and u.reg_read(r.UC_MIPS_REG_PC) == 0x15000000
        assert len(trace) <= 24
        trace.extend([0]*(24-len(trace)))
        trace.extend(struct.unpack('>80H', u.mem_read(stats, 160)))
        trace.extend(u.mem_read(0xE0BB8, 16))
        trace.extend(u.mem_read(control(i)+0xAF, 1)[0] for i in range(6))
        yield struct.pack('<128I', *trace, 0, 0)
    assert hits == {1, 2, 3, 4, 5}


def verify(source, direct):
    from itertools import islice
    ref = b''.join(replay(direct))
    broken = bytearray(direct)
    assert struct.unpack_from('>I', broken, 66*4)[0] >> 26 == 40
    struct.pack_into('>I', broken, 66*4, 0)
    assert b''.join(islice(replay(bytes(broken)), 8)) != ref[:8*512]
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        begin = source.index('#define HIT_STAT')
        end = source.index('#undef HIT_STAT', begin)
        (folder/'hit.h').write_text(source[begin:end])
        (folder/'cases.bin').write_bytes(b''.join(cases()))
        fixture = Path(__file__).parent/'fixtures/hit_151e5ff4.c'
        for opt in ('-O0', '-O2'):
            exe = folder/'test'
            subprocess.run(native_command(opt) + ['-Wno-unused-variable', '-fno-strict-aliasing',
                                                  '-I', tmp, '-Wa,-I,'+tmp, str(fixture), '-o', str(exe)],
                           check=True, cwd=ROOT)
            actual = subprocess.check_output([exe])
            assert len(actual) == len(ref)
            if actual != ref:
                pos = next(i for i, (a, b) in enumerate(zip(actual, ref)) if a != b)
                raise AssertionError((opt, pos//512, pos%512, actual[pos:pos+4].hex(), ref[pos:pos+4].hex()))
    return len(ref)


def audit(root=C):
    from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
    from tools.experiments.game_paired_ground_constructor_match import payload
    from tools.experiments.game_path_heading_turn_roles import bound_blob

    name = 'func_151E5FF4'
    target = 'build/' + SOURCE + '.o'
    owner = root / SOURCE
    elf = (root / 'build/conker.us.elf').read_bytes()
    symbols = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
    assert symbols[name] == ENTRY
    rom = ROM.read_bytes()
    at = elf_slot_offset(elf, 0x1505BDA0, 108)
    assert elf[at:at+108] == rom[0x89250:0x892BC]
    at = elf_slot_offset(elf, ENTRY, 2416)
    linked = elf[at:at+2416]
    body, bindings = payload(root / target, name)
    assert struct.pack('>604I', *bound_blob(body, bindings, symbols, elf_order=True)) == linked

    commands = subprocess.check_output(['make', '-n', '-W', SOURCE, target], cwd=root,
                                       text=True).splitlines()
    line, = [shlex.split(x) for x in commands if x.startswith('../ido/') and ' -c ' in x]
    assert line[-3] == '-o' and '-O2' in line and '-g3' in line
    with tempfile.TemporaryDirectory() as tmp:
        obj = Path(tmp) / 'trace.o'
        subprocess.run(line[:-3] + ['-o', str(obj), SOURCE], cwd=root, check=True)
        raw, refs = payload(obj, name)
    assert linked == rom[0x2134A4:0x213E14]
    ledger = (root / 'retail_word_patches.us.csv').read_text().splitlines()
    assert not any(f",{name}," in row for row in ledger)
    direct = struct.pack('>604I', *bound_blob(raw, refs, symbols, elf_order=True))
    assert direct == linked
    return verify(owner.read_text(), direct)


@unittest.skipUnless(sys.platform.startswith('linux') and find_spec('unicorn')
                     and ROM.is_file() and (C / 'build/conker.us.elf').is_file(),
                     'requires Linux, Unicorn and the built US checkout')
class HitAccounting(unittest.TestCase):
    def test_hit(self):
        self.assertEqual(audit(), 4096 * 128 * 4)


if __name__ == '__main__':
    unittest.main()
