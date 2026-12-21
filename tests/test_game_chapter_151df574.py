"""Chapter selector. Compare retail actions and drawing traces."""
from pathlib import Path
import random
import re
import shlex
import struct
import subprocess
import tempfile
import unittest
import sys
from importlib.util import find_spec

from tools.tests.test_game_projected_packet_draw import native_command

ROOT = Path(__file__).resolve().parents[2]
FIX = Path(__file__).parent / 'fixtures'
ENTRY = 0x151DF574
ROM = ROOT / 'conker/conker.us.bin'
HELPERS = (0x1509CF28, 0x1509D08C, 0x1509D054, 0x1504332C, 0x15042D94, 0x10010F30)
FIELDS = (0x8FF00, 0x8FF2C, 0xE0A94, 0xE0A95, 0xE0A96, 0xBE3DE, 0x8FF24, 0x8FF28, 0x8FDB0, 0xBE91B, 0x8FF30, 0x8FF04, 0xE0B94, 0x8FD74)
LENGTHS = bytes([4, 9, 10, 9, 5, 10, 5, 14, 5])


def cases():
    rng = random.Random(ENTRY)
    pick = rng.choice
    for k in range(1024):
        yield [k % 9, pick([1, 255]), pick([0, 128, 254, 255]), pick([0, 32, 127, 224, 255]),
               pick([255, 0, 1, 2, 3, 4]), k % 2, pick([0, 0, 2, 10, 246, 254]),
               rng.randrange(14), pick([255, 0, 1, 5, 12]), pick([206, 207, 0, 49, 50]),
               rng.randrange(256), 255, 2, 0, pick([0, 0x8000, 0x7005006, 0, 0]),
               pick([1, 2, 3]), pick([0, 4, 8, 12, 16, 20, 24]), 123,
               pick([k % 9, 10, 10])] + [pick([0, 0, rng.randrange(8192)]) for _ in LENGTHS]


def replay(code):
    from unicorn import Uc, UC_ARCH_MIPS, UC_HOOK_CODE, UC_MODE_BIG_ENDIAN, UC_MODE_MIPS32
    from unicorn import mips_const as r

    u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
    u.mem_map(0, 0x200000)
    u.mem_map(0x10000000, 0x40000)
    u.mem_map(0x15000000, 0x200000)
    u.mem_write(ENTRY, code)
    sp, stats = 0x60000, 0x30000

    def put(addr, fmt, *values):
        u.mem_write(addr, struct.pack('>'+fmt, *values))

    def hook(cpu, pc, size, data):
        idx = HELPERS.index(pc)+1
        hits.add(idx)
        a, b, c, d = [cpu.reg_read(r.UC_MIPS_REG_A0+i) for i in range(4)]
        extra, = struct.unpack('>I', cpu.mem_read(cpu.reg_read(r.UC_MIPS_REG_SP)+16, 4))
        trace.append(idx)
        if idx == 1:
            trace.append(a)
            put(b, 'I', 0)
            cpu.reg_write(r.UC_MIPS_REG_V0, int(a != v[18]))
        elif idx == 2:
            assert d == 0
            trace.extend([a, b])
            put(c, 'I', b)
            cpu.reg_write(r.UC_MIPS_REG_V0, (v[19+a] >> b) & 1)
        elif idx >= 4:
            trace.extend([a, b, c, d])
            if idx == 6 or (idx == 5 and d == 0x800AB810):
                trace.append(extra)

    hits = set()
    for pc in HELPERS:
        put(pc, 'II', 0x03E00008, 0)
        u.hook_add(UC_HOOK_CODE, hook, begin=pc, end=pc)
    put(0x8FDD4, 'I', stats)
    put(0xE0B88, 'I', 0x50000)
    put(0x50000, '80I', *(0x40000+i*16 for i in range(80)))
    u.mem_write(0xAB804, LENGTHS)
    u.mem_write(0x8FF08, bytes((37*i+17) % 256 for i in range(27)))
    for v in cases():
        trace = []
        for addr, val in zip(FIELDS, v):
            put(addr, 'B', val)
        put(0xE9D00, 'I', v[14])
        put(0xBE9E4, 'I', v[15])
        put(stats+32, 'H', v[16])
        put(0xE0A88, 'I', v[17])
        u.reg_write(r.UC_MIPS_REG_SP, sp)
        u.reg_write(r.UC_MIPS_REG_RA, 0x15000000)
        u.emu_start(ENTRY, 0x15000000, count=30000)
        assert u.reg_read(r.UC_MIPS_REG_SP) == sp and u.reg_read(r.UC_MIPS_REG_PC) == 0x15000000
        assert len(trace) <= 496
        trace.extend([0]*(496-len(trace)))
        trace.extend(u.mem_read(addr, 1)[0] for addr in FIELDS)
        trace.extend(struct.unpack('>I', u.mem_read(0xE0A88, 4)))
        yield struct.pack('<512I', *trace, 0)
    assert hits == set(range(1, 7))


C = ROOT / 'conker'
SOURCE = 'src/game/generated_20AE20.c'
NAME = 'func_151DF574'


def guard_rows(raw, refs):
    # The two saved registers exchange roles after their prologue saves.
    rows = []
    for i, word in enumerate(struct.unpack('>625I', raw)):
        new = word
        op = word >> 26
        if 11 <= i < 613 and op not in (2, 3):
            for shift in ((21, 16, 11) if not op else (21, 16)):
                if (word >> shift & 31) in (20, 21):
                    new ^= 1 << shift
        rel = refs.get(4*i, [])
        old = ':'.join(rel[0]) if rel else '-'
        assert len(rel) <= 1
        bound = old.replace(':.data', ':D_8008FF24')
        if new != word or old != bound:
            note = ('Bind chapter selector local state to retail data' if old != bound
                    else 'Exchange chapter selector saved registers s4 and s5')
            rows.append(f'generated_20AE20,func_151DF574,0x{i*4:X},0x{word:08X},0x{new:08X},'
                        f'{old},{bound},{note},,,false')
    return rows


def compile_candidate():
    from tools.experiments.game_actor_state_tick_integration import symbol_rows
    from tools.experiments.game_paired_ground_constructor_match import payload
    from tools.experiments.game_path_heading_turn_roles import bound_blob

    text = (C/SOURCE).read_text()
    begin = text.index('/* Chapter selector.')
    body = text[begin:text.index('\n}', begin)+2]
    make = subprocess.check_output(['make', '-n', '-W', SOURCE, 'build/'+SOURCE+'.o'],
                                   cwd=C, text=True)
    args, = [shlex.split(line) for line in make.splitlines()
             if line.startswith('../ido/') and ' -c ' in line]
    assert args[-3] == '-o' and '-O2' in args and '-g3' in args
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp)/'chapter.c'
        obj = src.with_suffix('.o')
        src.write_text(text)
        subprocess.run(args[:-3]+['-o', str(obj), str(src)], cwd=C, check=True)
        raw, refs = payload(obj, NAME)
        data = Path(tmp)/'state.bin'
        subprocess.run(['mips-linux-gnu-objcopy', '-O', 'binary', '-j', '.data', obj, data], check=True)
        assert data.read_bytes() == ROM.read_bytes()[0x2349E4:0x2349F4]
    elf = (C/'build/conker.us.elf').read_bytes()
    symbols = {n: row[1] for _, n, row, _ in symbol_rows(elf) if n}
    assert symbols[NAME] == ENTRY
    assert symbols['D_8008FF24'] == 0x8008FF24
    symbols['.data'] = symbols['D_8008FF24']
    guards = [r for r in (C/'retail_word_patches.us.csv').read_text().splitlines() if f',{NAME},' in r]
    assert guard_rows(raw, refs) == guards and len(guards) == 72
    from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
    linked = elf_slot_offset(elf, ENTRY, 2500)
    retail = ROM.read_bytes()[0x20CA24:0x20D3E8]
    assert elf[linked:linked+2500] == retail
    padded, bindings = payload(C/('build/'+SOURCE+'.o'), NAME)
    assert struct.pack('>625I', *bound_blob(padded, bindings, symbols, elf_order=True)) == retail
    words = bound_blob(raw, refs, symbols, elf_order=True)
    # Independently verify the closed register exchange on the bound instructions.
    compact = struct.pack('>625I', *words)
    expected = bytearray(compact)
    for line in guards:
        _, _, offset, before, after, *_ = line.split(',')
        at = int(offset, 16)
        delta = int(before, 16) ^ int(after, 16)
        struct.pack_into('>I', expected, at, words[at//4] ^ delta)
    assert expected == retail
    return compact, body


@unittest.skipUnless(sys.platform.startswith('linux') and find_spec('unicorn') and ROM.is_file()
                     and (C/'build/conker.us.elf').is_file(),
                     'requires Linux, Unicorn and the US image')
class ChapterSelector(unittest.TestCase):
    def test_selector(self):
        rom = ROM.read_bytes()
        self.assertEqual(rom[0x2502C4:0x2502CD], LENGTHS)
        code = rom[0x20CA24:0x20D3E8]
        self.assertEqual(rom[0x20C518:0x20C51C], struct.pack('>I', 0x0C000000 | (ENTRY >> 2)))
        ref = b''.join(replay(code))
        candidate, body = compile_candidate()
        self.assertEqual(candidate[:4], code[:4])
        for i, row in enumerate(replay(candidate)):
            self.assertEqual(row, ref[i*2048:(i+1)*2048], i)
        # Removing the selected-scene write must be observable.
        broken = bytearray(code)
        struct.pack_into('>I', broken, 474*4, 0)
        self.assertNotEqual(next(replay(bytes(broken))), ref[:2048])
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder/'cases.bin').write_bytes(b''.join(struct.pack('<28I', *v) for v in cases()))
            # Expose the four statics to the native harness for per-case seeding and readback.
            locals_ = re.findall(r'^    static [su]8 .*?;', body, re.M)
            self.assertEqual(len(locals_), 2)
            for decl in locals_:
                body = body.replace(decl, '')
            (folder/'chapter.h').write_text('\n'.join(locals_+[body]))
            fixture = FIX / 'chapter_151df574.c'
            for opt in ('-O0', '-O2'):
                exe = folder/'test'
                subprocess.run(native_command(opt) + ['-Wno-unused-variable', '-fno-strict-aliasing',
                                                      '-I', tmp, '-Wa,-I,'+tmp, str(fixture), '-o', str(exe)],
                               check=True, cwd=ROOT)
                actual = subprocess.check_output([exe])
                self.assertEqual(len(actual), len(ref))
                if actual != ref:
                    pos = next(i for i, (a, b) in enumerate(zip(actual, ref)) if a != b)
                    self.fail((opt, pos//2048, pos%2048, actual[pos:pos+4].hex(), ref[pos:pos+4].hex()))


if __name__ == '__main__':
    unittest.main()
