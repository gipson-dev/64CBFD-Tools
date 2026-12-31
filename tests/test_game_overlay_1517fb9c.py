"""Check all twelve Gfx entries for the reflected viewport corners."""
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

ENTRY = 0x1517FB9C
ROOT = Path(__file__).resolve().parents[2]


def cases():
    rng = random.Random(0xFB9C)
    for k in range(1024):
        ex, ey = rng.choice([(160, 120), (80, 60), (80, 120), (160, 60)])
        dx, dy = [rng.randint(-7680, 7680)/32 for _ in range(2)]
        gapx, gapy = rng.choice([(0, 0), (30, 0), (0, 30), (2.25, -5.125)])
        tex = rng.choice([32, 64])
        size = rng.choice([1, 2, 7, 16, 31, 32, 49, 64, 76, 128, 167, 200])
        yield ex, ey, dx, dy, gapx, gapy, tex, size, k % 4


def axis(center, gap, size, tex, reflected):
    low = center + gap if reflected else center - gap - size
    high = low + size
    fraction = int(low * 32) & 31
    origin = tex * 32 + fraction if reflected else 31 - fraction
    step = (tex * 1024 // size) * (-1 if reflected else 1)
    step = (step + 32768) % 65536 - 32768
    start = int(low) * 4
    if start < 0:
        origin -= start * step >> 7
    return max(start, 0) & 4095, max(int(high)*4, 0) & 4095, origin & 65535, step & 65535


def model(ex, ey, dx, dy, gapx, gapy, tex, size, view):
    words = []
    for flip_x, flip_y in ((True, True), (False, False), (True, False), (False, True)):
        l, r, s, ds = axis(ex+dx, gapx, size, tex, flip_x)
        top, bottom, t, dt = axis(ey+dy, gapy, size, tex, flip_y)
        words.extend((0xE4000000 | r << 12 | bottom, l << 12 | top,
                      0xE1000000, s << 16 | t, 0xF1000000, ds << 16 | dt))
    return struct.pack('>24I', *words)


def replay(code):
    from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN, UC_MODE_MIPS32
    from unicorn import mips_const as r

    u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
    u.mem_map(0, 0x200000)
    u.mem_map(0x15000000, 0x200000)
    u.mem_write(ENTRY, code)
    out, sp, views = 0x50000, 0x70000, 0x40000

    def put(p, fmt, *args):
        u.mem_write(p, struct.pack('>'+fmt, *args))

    put(0xBE628, 'I', views)
    for ex, ey, dx, dy, gapx, gapy, tex, size, i in cases():
        put(views+i*384+12, 'ff', ex, ey)
        put(0xDDDE8+i*8, 'ff', dx, dy)
        put(sp+16, 'fI', gapy, i)
        u.mem_write(out-4, b'\xa5'*104)
        for j, n in enumerate([out, size, tex, struct.unpack('>I', struct.pack('>f', gapx))[0]]):
            u.reg_write(r.UC_MIPS_REG_A0+j, n)
        u.reg_write(r.UC_MIPS_REG_SP, sp)
        u.reg_write(r.UC_MIPS_REG_RA, 0x15000000)
        u.emu_start(ENTRY, 0x15000000, count=1100)
        assert u.reg_read(r.UC_MIPS_REG_PC) == 0x15000000 and u.reg_read(r.UC_MIPS_REG_SP) == sp
        assert u.reg_read(r.UC_MIPS_REG_V0) == out+96
        row = u.mem_read(out-4, 104)
        assert row[:4] == row[-4:] == b'\xa5'*4
        yield bytes(row[4:-4])


def verify(body, direct, retail):
    ref = list(replay(retail))
    for k, (case, got) in enumerate(zip(cases(), replay(direct))):
        assert ref[k] == got == model(*case), (k, case, got.hex(), model(*case).hex())
    assert len(ref) == k+1 == 1024
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        (folder/'overlay.h').write_text(body)
        (folder/'cases.bin').write_bytes(b''.join(struct.pack('<6f3i', *case) for case in cases()))
        fixture = Path(__file__).parent/'fixtures/overlay_1517fb9c.c'
        expected = b''.join(struct.pack('<28I', 0, 0x12345678, *struct.unpack('>24I', row),
                                        0x12345678, 0) for row in ref)
        for opt in ('-O0', '-O2'):
            exe = folder/'test'
            subprocess.run(native_command(opt) + ['-Wno-unused-variable', '-I', tmp, '-Wa,-I,'+tmp,
                                                  str(fixture), '-o', str(exe)], check=True, cwd=ROOT)
            assert subprocess.check_output([exe]) == expected, opt
    return len(ref)


C = ROOT / 'conker'
ROM = C / 'conker.us.bin'
SOURCE = 'src/game/generated_1AC2F0.c'
NAME = 'func_1517FB9C'


def guard_rows(raw, refs):
    # IDO assigns five spill slots differently. Move every access, including
    # both stores on alternate branches, and keep all instruction fields intact.
    slots = {0: 4, 4: 8, 8: 64, 64: 68, 68: 76}
    rows = []
    direct = []
    for i, word in enumerate(struct.unpack('>633I', raw)):
        if (word >> 21 & 31) != 29 or word >> 26 not in (35, 43, 49, 57):
            continue
        offset = word & 65535
        assert offset != 76
        if offset == 80:
            direct.append((i, word))
        if offset in slots:
            assert i*4 not in refs
            new = word - offset + slots[offset]
            rows.append(f'generated_1AC2F0,func_1517FB9C,0x{i*4:X},0x{word:08X},0x{new:08X},'
                        '-,-,Normalize reflected overlay stack spill locations,,,false')
    # The compiler now emits this spill pair at its retail offset.
    assert direct == [(255, 0xAFB90050), (435, 0x8FAF0050)]
    assert len(rows) == 11
    return rows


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
        src = Path(tmp)/'overlay.c'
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
        rows = guard_rows(raw, refs)
        ledger = (C/'retail_word_patches.us.csv').read_text().splitlines()
        assert [line for line in ledger if f',{NAME},' in line] == rows
        adjusted = bytearray(struct.pack('>633I', *words))
        for line in rows:
            _, _, offset, before, after, *_ = line.split(',')
            assert words[int(offset, 16)//4] == int(before, 16)
            struct.pack_into('>I', adjusted, int(offset, 16), int(after, 16))
        retail = ROM.read_bytes()[0x1AD04C:0x1ADA30]
        assert adjusted == retail
        padded, bindings = payload(C/('build/'+SOURCE+'.o'), NAME)
        assert struct.pack('>633I', *bound_blob(padded, bindings, symbols, elf_order=True)) == retail
        at = elf_slot_offset(elf, ENTRY, len(retail))
        assert elf[at:at+len(retail)] == retail
    return struct.pack('>%dI' % len(words), *words)


@unittest.skipUnless(sys.platform.startswith('linux') and find_spec('unicorn')
                     and ROM.is_file() and (C/'build/conker.us.elf').is_file(),
                     'requires Linux, Unicorn and the built US checkout')
class OverlayCorners(unittest.TestCase):
    def test_overlay_commands(self):
        # All four calls are in func_15180580. Check the retail call sites directly.
        rom = ROM.read_bytes()
        call = struct.pack('>I', 0x0C000000 | (ENTRY >> 2))
        expected = [0x1AE4F4, 0x1AE5A8, 0x1AE6A8, 0x1AE6C4]
        self.assertEqual([i for i in range(0x1ADA30, 0x1AE9AC, 4) if rom[i:i+4] == call], expected)
        retail = rom[0x1AD04C:0x1ADA30]
        self.assertEqual(len(retail), 633*4)
        text = (C/SOURCE).read_text()
        start = text.index('Gfx *func_1517FB9C(')
        body = text[start:text.index('\n}', start)+2]
        direct = compile_candidate(body)
        self.assertEqual(verify(body, direct, retail), 1024)
        # Changing a real SDK argument must change the emitted packets.
        altered = body.replace('-step, -step);', 'step, -step);', 1)
        self.assertNotEqual(altered, body)
        wrong = compile_candidate(altered, body)
        self.assertNotEqual(next(replay(wrong)), model(*next(cases())))
