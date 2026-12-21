"""Validate the viewport mask against retail with both clipping helpers active."""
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

ENTRY = 0x15180580
ROOT = Path(__file__).resolve().parents[2]


def cases():
    rng = random.Random(0x15180580)
    for k in range(512):
        yield (rng.randrange(-160, 160)+0.25, rng.randrange(-120, 120)-0.5,
               rng.choice([0, .125, .5, .75, .98, 1]), rng.choice([-5, 0, 25, 81, 98, 100, 120]),
               rng.randrange(-40, 41), rng.randrange(-30, 31), k % 4, k % 3,
               k//3 % 3, int(k % 5 < 2), k % 2)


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
    from unicorn import UC_HOOK_CODE

    def texture(cpu, pc, size, context):
        assert [cpu.reg_read(r.UC_MIPS_REG_A1+j) for j in range(3)] == [0, 3, 0]
        cpu.reg_write(r.UC_MIPS_REG_V0, 0x06000000+16*cpu.reg_read(r.UC_MIPS_REG_A0))

    rom = ROM.read_bytes()
    u.mem_write(0x1517F9F4, rom[0x1ACEA4:0x1ADA30])
    u.mem_write(0xA7280, rom[0x24BD40:0x24BD6C])
    u.mem_write(0x90298, rom[0x234D58:0x234D70])
    put(0x1510D0EC, 'II', 0x03E00008, 0)
    u.hook_add(UC_HOOK_CODE, texture, begin=0x1510D0EC, end=0x1510D0EC)
    put(0xDDE44, 'III', 0x41000, 0x41004, 0x41008)
    put(views+4, 'ff', 320, 240)
    for dx, dy, amount, percent, x, y, i, mode, frame, override, state in cases():
        ex, ey = (80, 60) if i else (160, 120)
        put(views+i*384+12, 'ff', ex, ey)
        put(views+i*384+36, '4f', 0, 2*ey-1, 0, 2*ex-1)
        put(0xDDDE8+i*8, 'ff', dx, dy)
        put(0xDDDC8+i*4, 'f', amount)
        put(0x41000, 'fff', percent, x, y)
        for p, v in [(0xDDE40, override), (0xC35EA, state), (0xDDE1C+i, mode), (0xDDD78+i, frame)]:
            put(p, 'B', v)
        u.mem_write(out-8, bytes(1040))
        u.reg_write(r.UC_MIPS_REG_A0, out)
        u.reg_write(r.UC_MIPS_REG_A1, i)
        u.reg_write(r.UC_MIPS_REG_SP, sp)
        u.reg_write(r.UC_MIPS_REG_RA, 0x15000000)
        u.emu_start(ENTRY, 0x15000000, count=12000)
        assert u.reg_read(r.UC_MIPS_REG_PC) == 0x15000000
        n, rem = divmod(u.reg_read(r.UC_MIPS_REG_V0)-out, 8)
        assert not rem and 0 <= n <= 128
        buf = u.mem_read(out-8, 1040)
        assert not any(buf[:8]+buf[8+n*8:])
        yield struct.pack('<264I', n, u.mem_read(0xDDD78+i, 1)[0],
                          *struct.unpack('>2I', u.mem_read(0xDDDE8+i*8, 8)),
                          *struct.unpack('>260I', buf))


C = ROOT / 'conker'
ROM = C / 'conker.us.bin'
SOURCE = 'src/game/generated_1AC2F0.c'
NAME = 'func_15180580'


def mask_schedule(raw, refs):
    words = list(struct.unpack('>989I', raw))
    order = list(range(len(words)))

    def reorder(start, perm):
        assert sorted(perm) == list(range(len(perm)))
        chunk = order[start:start+len(perm)]
        order[start:start+len(perm)] = [chunk[i] for i in perm]

    # Schedule the percentage load before the pointer dereference. The first
    # branch skips the zero setup, so its delay slot copies the target's mtc1.
    reorder(26, [1, 2, 4, 5, 0, 3])
    reorder(66, [1, 0])
    for i, delta in ((18, 2), (24, 2), (66, 1)):
        words[i] += delta
    assert words[76] == 0x44804000
    insert = {29: 0, 67: words[76]}

    # The clipping bounds and center array occupy different local frame slots.
    assert words[0] & 65535 == 65536-312 and words[-1] & 65535 == 312
    words[0] += 8
    words[-1] -= 8
    slots = {256: 242, 258: 244, 262: 248, 232: 216, 236: 220}
    for i, w in enumerate(words):
        if (w >> 21 & 31) == 29 and (w >> 26) in (33, 35, 41, 43, 49, 57):
            off = w & 65535
            assert off not in slots.values()
            if off in slots:
                words[i] += slots[off] - off

    # Swap the horizontal and vertical endpoint pairs only for the outer bands.
    for dst, use in ((198, 200), (220, 222), (242, 244), (247, 249),
                     (252, 254), (275, 278), (277, 281), (283, 285)):
        i, j = dst - 2, use - 2
        assert words[i] >> 21 == 0x220 and words[j] >> 26 == 0
        reg = words[i] >> 16 & 31
        assert reg == (words[j] >> 16 & 31) and 17 <= reg <= 20
        shift = (1 if reg in (17, 19) else -1) << 16
        words[i] += shift
        words[j] += shift

    # Loads of the sight center, followed by the repeated bracket schedule.
    reorder(384, [1, 0, 5, 6, 3, 4, 2])
    reorder(410, [1, 0, 3, 2, 5, 4, 7, 6])
    for start in range(421, 554, 22):
        reorder(start+5, [1, 0, 2, 3, 6, 5, 7, 4, 9, 10, 8, 13, 11, 12])
    assert sorted(order) == list(range(len(words)))

    def binding(i):
        reloc = refs.get(i*4, [])
        assert len(reloc) <= 1
        return ':'.join(reloc[0]) if reloc else '-'

    rows, result = [], []
    for i, source in enumerate(order):
        old, = struct.unpack_from('>I', raw, 4*i)
        new = words[source]
        result.append(new)
        extra = ','
        if i in insert:
            result.append(insert[i])
            extra = f'0x{insert[i]:08X},-'
        if old != new or binding(i) != binding(source) or i in insert:
            rows.append(f'generated_1AC2F0,func_15180580,0x{i*4:X},0x{old:08X},0x{new:08X},'
                        f'{binding(i)},{binding(source)},Normalize viewport mask spills and instruction schedule,{extra},false')
    return rows, result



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
    symbols['.rodata'] = 0x800A7280
    words = bound_blob(raw, refs, symbols, elf_order=True)
    if not original:
        from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
        rows, _ = mask_schedule(raw, refs)
        ledger = (C/'retail_word_patches.us.csv').read_text().splitlines()
        assert [line for line in ledger if f',{NAME},' in line] == rows
        assert not any(',func_151814FC,' in line and 'Bind overlay literals' in line for line in ledger)
        _, adjusted = mask_schedule(struct.pack('>989I', *words), refs)
        retail = ROM.read_bytes()[0x1ADA30:0x1AE9AC]
        assert struct.pack('>991I', *adjusted) == retail
        padded, bindings = payload(C/('build/'+SOURCE+'.o'), NAME)
        assert struct.pack('>991I', *bound_blob(padded, bindings, symbols, elf_order=True)) == retail
        at = elf_slot_offset(elf, ENTRY, len(retail))
        assert elf[at:at+len(retail)] == retail
    return struct.pack('>%dI' % len(words), *words)


@unittest.skipUnless(sys.platform.startswith('linux') and find_spec('unicorn')
                     and ROM.is_file() and (C/'build/conker.us.elf').is_file(),
                     'requires Linux, Unicorn and the built US checkout')
class ViewportMask(unittest.TestCase):
    def test_mask(self):
        rom = ROM.read_bytes()
        call = struct.pack('>I', 0x0C000000 | (ENTRY >> 2))
        self.assertEqual(rom[0x470FC:0x47100], call)
        text = (C/SOURCE).read_text()
        body = text[text.index('Gfx *func_1517F9F4('):text.index('#undef MASK_VIEW')+16]
        direct = compile_candidate(body)
        ref = list(replay(rom[0x1ADA30:0x1AE9AC]))
        self.assertEqual(len(ref), 512)
        for k, row in enumerate(replay(direct)):
            self.assertEqual(row, ref[k], k)
        wrong = compile_candidate(body.replace('D_800DDD78[view] < 2', 'D_800DDD78[view] < 1'), body)
        self.assertTrue(any(row != ref[k] for k, row in enumerate(replay(wrong))))
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder/'viewport.h').write_text(text[text.index('typedef struct'):text.index('extern u8 *D_800BE628')])
            (folder/'overlay.h').write_text(body)
            (folder/'cases.bin').write_bytes(b''.join(struct.pack('<6f5i', *c) for c in cases()))
            fixture = Path(__file__).parent/'fixtures/mask_15180580.c'
            for opt in ('-O0', '-O2'):
                exe = folder/'test'
                subprocess.run(native_command(opt) + ['-Wno-unused-variable', '-I', tmp, '-Wa,-I,'+tmp,
                                                      str(fixture), '-o', str(exe)], check=True, cwd=ROOT)
                actual = subprocess.check_output([exe])
                self.assertEqual(len(actual), len(ref)*1056)
                for k, row in enumerate(ref):
                    self.assertEqual(actual[k*1056:(k+1)*1056], row, (opt, k))
