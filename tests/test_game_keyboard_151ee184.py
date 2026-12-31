"""Compare the cheat keyboard state, feedback and draw commands to retail."""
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

ENTRY = 0x151EE184
ROOT = Path(__file__).resolve().parents[2]


def cases():
    rng = random.Random(0x151EE184)
    for k in range(512):
        row = rng.randrange(6)
        col = rng.randrange([6, 6, 6, 6, 5, 1][row])
        buttons = rng.randrange(32)
        text = b'Z'*rng.randrange(20)
        prev = b''
        codes = bytearray(b'?'*608)
        if k < 192:
            row, col, buttons = 4, 4, 16
            text = [b'CODE', b'BAD', b'OTHER BAD END', b'BADLY', b'NO', b'', b'REPEAT', b'CODE'][k % 8]
            if k % 8 in (5, 6):
                prev = text
            for i, ch in enumerate(b'CODE'.ljust(19)):
                codes[32*i+(10 if k % 8 == 0 else 11)] = ch
        elif k < 222:
            row, col = divmod(k-192, 6)
            if col == 5 and row == 4:
                row, col = 5, 0
            buttons = 16
        data = text.ljust(32, b'\0') + prev.ljust(32, b'\0')
        yield ((buttons, rng.choice([0, 32768]), col, row, rng.randrange(13),
                len(text), k//8 % 3, 0xC00, k, rng.randrange(300), int(k < 500), (k//8) % 2),
               data, bytes(codes))


def replay(code):
    from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_BIG_ENDIAN, UC_MODE_MIPS32, UC_HOOK_CODE
    from unicorn import mips_const as r

    u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
    u.mem_map(0, 0x200000)
    u.mem_map(0x10000000, 0x20000)
    u.mem_map(0x15000000, 0x200000)
    u.mem_write(ENTRY, code)
    actor = 0xCC2D0 + 3*0x32C

    def put(p, fmt, *args):
        u.mem_write(p, struct.pack('>'+fmt, *args))

    def read(p, fmt):
        return struct.unpack('>'+fmt, u.mem_read(p, struct.calcsize('>'+fmt)))[0]

    def hook(cpu, pc, size, context):
        a, b, c, d = (cpu.reg_read(r.UC_MIPS_REG_A0+i) for i in range(4))
        result = 0
        if pc == 0x10003C40:
            assert (a, b, c, d) == (128, 4, 2, 0)
            result = 0x30000
        elif pc == 0x10010F30:
            events.extend((a, b))
        elif pc == 0x1001263C:
            events.append(a)
        elif pc == 0x150ADA20:
            result = frame
        elif pc == 0x15083E90:
            result = actor | 0x80000000 if present else 0
        elif pc == 0x1507BB28:
            events.append(b)
            result = 0x1234
        elif pc == 0x150A7D00:
            events.append(int(struct.unpack('>f', struct.pack('>I', d))[0]) & 0xFFFFFFFF)
        elif pc == 0x15048134:
            put(b, 'H', 77)
        elif pc == 0x1504332C:
            events.append(a<<24 | b<<16 | c<<8 | d)
        elif pc == 0x150428D4:
            put(b, 'I', width)
            put(c, 'I', 0)
            put(d, 'I', 0)
        elif pc == 0x15042D94:
            events.extend((a, int(d == 0x800ABAD4)))
        else:
            assert pc == 0x15043E68
        calls.append((pc, a, b, c, d))
        cpu.reg_write(r.UC_MIPS_REG_V0, result)

    for addr in (0x10003C40, 0x10010F30, 0x1001263C, 0x150ADA20, 0x15083E90, 0x1507BB28,
                 0x150A7D00, 0x15048134, 0x1504332C, 0x150428D4, 0x15042D94, 0x15043E68):
        put(addr, 'II', 0x03E00008, 0)
        u.hook_add(UC_HOOK_CODE, hook, begin=addr, end=addr)
    put(0x8FDD4, 'I', 0x20000)
    put(0xE0C7C, 'I', 0x21000)
    put(0xE0BD8, 'I', 0x22000)
    put(0xABB04, 'ff', -530, 20000)
    for i in range(19):
        put(0x22000+4*(144+i), 'I', 0x24000+i*32)
    put(0x22000+4*165, 'I', 0x25000)
    u.mem_write(0x25000, b'BAD\0')
    for i in range(30):
        put(0x26000+12*i, 'I', 0x6000000+i*16)
    for args, data, codes in cases():
        buttons, held, col, row, depth, length, repeats, flags, frame, width, enabled, present = args
        events, calls = [], []
        put(0x90138, 'I', 0x26000 if enabled else 0)
        put(0x20020, 'H', buttons)
        put(0xBE748, 'H', held)
        put(0xE0C80, '5B', col, row, depth, length, repeats)
        put(0xE9D00, 'I', flags)
        put(0xBE9AC, 'I', frame)
        put(0xE0A95, 'B', frame & 255)
        put(0xC3E78, 'B', 0)
        put(0xD154C, 'I', 0)
        put(actor+0x218, 'IH', 0, 1)
        put(actor+0x232, 'B', 0)
        u.mem_write(0x21000, data)
        u.mem_write(0x24000, codes)
        u.mem_write(0x50000, bytes(784))
        u.reg_write(r.UC_MIPS_REG_A0, 0x50000)
        u.reg_write(r.UC_MIPS_REG_SP, 0x70000)
        u.reg_write(r.UC_MIPS_REG_RA, 0x15000000)
        u.emu_start(ENTRY, 0x15000000, count=50000)
        assert u.reg_read(r.UC_MIPS_REG_PC) == 0x15000000
        count = 97 if enabled else 0
        assert u.reg_read(r.UC_MIPS_REG_V0) == 0x50000 + count*8
        assert not any(u.mem_read(0x50000+count*8, 784-count*8))
        values = [count, read(0xE0C80, 'I'), read(0xE0C84, 'B'), read(0xE9D00, 'I'),
                  read(0xC3E78, 'B'), read(actor+0x232, 'B')<<16 | read(actor+0x21C, 'H'),
                  read(actor+0x218, 'I'), int(read(0xD154C, 'I') == actor | 0x80000000)]
        row = struct.pack('<22I', *values, *events, *([0]*(14-len(events))))
        row += u.mem_read(0x21000, 64)
        row += struct.pack('<194I', *struct.unpack('>194I', u.mem_read(0x50000, 776)))
        yield row, calls


C = ROOT / 'conker'
ROM = C / 'conker.us.bin'
SOURCE = 'src/game/generated_215960.c'
NAME = 'func_151EE184'


def keyboard_schedule(raw, refs):
    words = list(struct.unpack('>665I', raw))
    new = words.copy()
    bindings = {i: ':'.join(refs[4*i][0]) if 4*i in refs else '-' for i in range(665)}
    after = bindings.copy()

    def move(dst, src):
        new[dst], after[dst] = words[src], bindings[src]

    # Keep the menu pointer's address in s0 across the sound and allocation calls.
    assert bindings[13] == bindings[135] == 'R_MIPS_HI16:D_8008FDD4'
    assert bindings[18] == bindings[144] == 'R_MIPS_LO16:D_8008FDD4'
    assert words[13] & 65535 == words[135] & 65535
    assert words[18] & 65535 == words[144] & 65535
    move(12, 13)
    new[12] = (15 << 26) | (16 << 16) | (words[13] & 65535)
    move(13, 12)
    new[15] = (9 << 26) | (16 << 21) | (16 << 16) | (words[18] & 65535)
    after[15] = bindings[18]
    for i in (18, 144):
        new[i] = (35 << 26) | (16 << 21) | (words[i] & 0x1F0000)
        after[i] = '-'
    # IDO emits both row-clamp branches directly with empty delay slots.
    assert list(words[42:44]) == [0x16790006, 0]
    assert list(words[46:48]) == [0x14200002, 0]
    for dst, src in ((135, 137), (137, 142), (142, 146), (146, 152)):
        move(dst, src)
    # Take the first matrix constant into the no-key branch delay slot.
    assert 152 + (words[151] & 65535) == 472
    new[151] += (16 << 26) + 1
    move(152, 472)
    # IDO now finishes the sound ID before reloading the input buffer.
    assert words[256] == 0x26D600C3
    assert [w >> 16 for w in words[257:259]] == [0x3C05, 0x8CA5]
    assert bindings[256] == '-'
    assert bindings[257] == 'R_MIPS_HI16:D_800E0C7C'
    assert bindings[258] == 'R_MIPS_LO16:D_800E0C7C'
    # a1 is the copy of a0 made on entry and each loop iteration.
    assert words[279] == words[294] == 0x00802825
    for i in (282, 295, 305):
        assert (words[i] >> 21) & 31 == 4
        new[i] += 1 << 21
    rows = [f'generated_215960,func_151EE184,0x{i*4:X},0x{w:08X},0x{new[i]:08X},'
            f'{bindings[i]},{after[i]},Normalize keyboard menu address and branch scheduling,,,false'
            for i, w in enumerate(words) if w != new[i] or bindings[i] != after[i]]
    return rows, new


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
        src = Path(tmp)/'keyboard.c'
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
        assert raw[1024:1036] == bytes.fromhex("26d600c3 3c050000 8ca50000")
        rows, _ = keyboard_schedule(raw, refs)
        ledger = (C/'retail_word_patches.us.csv').read_text().splitlines()
        assert [line for line in ledger if f',{NAME},' in line] == rows
        _, adjusted = keyboard_schedule(struct.pack('>665I', *words), refs)
        retail = ROM.read_bytes()[0x21B634:0x21C098]
        assert struct.pack('>3I', *words[256:259]) == retail[1024:1036]
        assert struct.pack('>665I', *adjusted) == retail
        padded, bindings = payload(C/('build/'+SOURCE+'.o'), NAME)
        assert struct.pack('>665I', *bound_blob(padded, bindings, symbols, elf_order=True)) == retail
        at = elf_slot_offset(elf, ENTRY, len(retail))
        assert elf[at:at+len(retail)] == retail
    return struct.pack('>%dI' % len(words), *words)


@unittest.skipUnless(sys.platform.startswith('linux') and find_spec('unicorn')
                     and ROM.is_file() and (C/'build/conker.us.elf').is_file(),
                     'requires Linux, Unicorn and the built US checkout')
class Keyboard(unittest.TestCase):
    def test_keyboard(self):
        rom = ROM.read_bytes()
        self.assertEqual(rom[0x219960:0x219964], struct.pack('>I', 0x0C000000 | (ENTRY >> 2)))
        text = (C/SOURCE).read_text()
        start = text.index('extern f32 D_800ABB04')
        body = text[start:text.index('\n}', start)+2]
        direct = compile_candidate(body)
        ref = list(replay(rom[0x21B634:0x21C098]))
        self.assertEqual(len(ref), 512)
        for k, result in enumerate(replay(direct)):
            self.assertEqual(result, ref[k], k)
        bad = compile_candidate(body.replace('D_800E0C84 == 1', 'D_800E0C84 == 2'), body)
        self.assertTrue(any(res != ref[k] for k, res in enumerate(replay(bad))))
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder/'keyboard.h').write_text(body)
            (folder/'cases.bin').write_bytes(b''.join(struct.pack('<12I', *args)+data+codes
                                                      for args, data, codes in cases()))
            fixture = Path(__file__).parent/'fixtures/keyboard_151ee184.c'
            for opt in ('-O0', '-O2'):
                exe = folder/'test'
                subprocess.run(native_command(opt) + ['-I', tmp, '-Wa,-I,'+tmp,
                                                      str(fixture), '-o', str(exe)], check=True, cwd=ROOT)
                actual = subprocess.check_output([exe])
                self.assertEqual(len(actual), 928*512)
                for k, (row, _) in enumerate(ref):
                    self.assertEqual(actual[k*928:(k+1)*928], row, (opt, k))
