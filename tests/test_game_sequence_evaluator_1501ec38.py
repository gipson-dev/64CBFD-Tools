"""Check sequence interpolation, path requests and output tracks against retail."""
import unittest
import sys
import shlex
from importlib.util import find_spec
import struct
import subprocess
import tempfile
from pathlib import Path

from tools.tests.test_game_projected_packet_draw import native_command

ENTRY = 0x1501EC38
ROOT = Path(__file__).resolve().parents[2]


C = ROOT / 'conker'
ROM = C / 'conker.us.bin'
SOURCE = 'src/game/generated_49D30.c'
NAME = 'func_1501EC38'


def sequence_schedule(raw, refs):
    words = list(struct.unpack('>700I', raw))
    out = words.copy()
    bindings = [':'.join(refs[4*i][0]) if 4*i in refs else '-' for i in range(700)]
    after = bindings.copy()
    # This owner's earlier routines already have literal pool offsets in use.
    for i, kind in [(51, 'HI16'), (53, 'LO16')]:
        assert bindings[i] == 'R_MIPS_'+kind+':.rodata'
        after[i] = 'R_MIPS_'+kind+':D_800969CC'
    assert words[53] & 65535 == 0x34
    out[53] -= 0x34

    def rename(start, end, mapping):
        for i in range(start, end):
            op = out[i] >> 26
            if op not in (0, 4, 5, 9, 15, 20, 21, 33, 35, 36, 40, 43, 49, 57):
                continue
            shifts = (21, 16, 11) if op == 0 else (21,) if op in (49, 57) else (21, 16)
            for shift in shifts:
                reg = (out[i] >> shift) & 31
                out[i] += (mapping.get(reg, reg) - reg) << shift

    rename(303, 345, {2:3, 3:2})
    # Move the shared increment into the spline exit delay slot and skip its original copy.
    assert words[461] == 0x1000002C and words[462] == 0x27BF0268
    assert 462 + (words[461] & 65535) == 506 and words[506] == 0x26100001
    out[461], out[462] = words[462], words[461]+1
    for i in (23, 33, 263, 361, 367, 376, 393):
        assert i + 1 + (words[i] & 65535) > 462
        out[i] += 1
    for i in (510, 680):
        assert i + 1 + (words[i] & 65535) - 65536 < 461
        out[i] -= 1
    # Recompute prior + 1 in the delay slot instead of copying the comparison temporary.
    rename(469, 479, {14:2, 25:14, 2:25})
    assert words[477] == 0x24820001 and words[483] == 0x00402025
    out[483] = words[477] + (4-2)*(1 << 16)
    rename(490, 685, {15:25, 25:15})
    rows = []
    for i, w in enumerate(words):
        if w != out[i] or bindings[i] != after[i]:
            extra = f'0x{words[506]:08X},-' if i == 462 else ','
            rows.append(f'generated_49D30,func_1501EC38,0x{i*4:X},0x{w:08X},0x{out[i]:08X},'
                        f'{bindings[i]},{after[i]},Normalize sequence key registers and spline exit scheduling,'
                        f'{extra},false')
    out.insert(463, words[506])
    return rows, out


def replay(code, seed, cases = None):
    from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE
    from unicorn.mips_const import UC_MIPS_REG_A0, UC_MIPS_REG_RA, UC_MIPS_REG_SP, UC_MIPS_REG_PC, UC_MIPS_REG_V0
    import random

    u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
    u.mem_map(0, 0x200000)
    u.mem_map(0x15000000, 0x200000)
    start = 0x1501ec38
    stop = 0x15000100
    put = u.mem_write

    def pack(addr, fmt, *vals):put(addr, struct.pack('>'+fmt, *vals))

    def word(p):return struct.unpack('>I', u.mem_read(p, 4))[0]
    put(start, code)
    events = []

    def call(cpu, pc, size, user):
        a, b, c, e = [cpu.reg_read(UC_MIPS_REG_A0+i) for i in range(4)]
        sp = cpu.reg_read(UC_MIPS_REG_SP)
        if pc==0x150497e0:
            events.append((pc, bytes(cpu.mem_read(a, 16)), b, c))
            cpu.reg_write(UC_MIPS_REG_V0, word(a+4)^0x80000000)
        elif pc==0x1501fe68:
            events.append((pc, a, b, c, e))
            pack(c, 'f', 77.5)
        else:
            events.append((pc, a, b, c, e, word(sp+16), word(sp+20)))
            pack(c, '3f', -4.5, 7.25, 8)
    for pc in [0x150497e0, 0x1501fe68, 0x1501fc8c]:
        put(pc, (bytes.fromhex('44820000') if pc==0x150497e0 else b'')+bytes.fromhex('03e0000800000000'))
        u.hook_add(UC_HOOK_CODE, call, begin = pc, end = pc)
    pack(0x969cc, 'f', -9999)
    # The same seeded scene is packed for the freestanding 32-bit fixture.
    rng = random.Random(seed)
    group = seed%2
    n = 0 if seed in (2, 3) else rng.randrange(1, 8)
    pack(0xc35ea+group, 'B', 1 if seed>1 else 2)
    pack(0xc3638, 'B', 0x88)
    pack(0xc363a+group, 'B', n)
    pack(0xc35a4, 'f', 9.25)
    pack(0xc35b0+group*4, 'i', rng.choice([-20, 0, 1, 2, 5, 9, 10, 15, 29, 30, 35, 40, 60]))
    for addr, v in [(0xc35c8, 0x30000), (0xc35d0, 0x31000), (0xc35f0, 0x32000), (0xc3958, 0x33000)]:
        pack(addr+group*4, 'I', v)
    put(0x33000, b'\x55'*0x1000)
    for i in range(n):
        ix = (group*30+i)*4
        pack(0x30000+2*i, 'H', rng.randrange(2))
        pack(0x32000+8*i, 'H', rng.randrange(1, 7))
        pack(0xc3868+ix, 'I', 0x35000+8*i)
        pack(0x35000+8*i, '3h', -7, 120, i)
        pack(0xc3960+ix, 'I', 0x36000+i)
        pack(0x36000+i, 'B', rng.choice([0, 255]))
        keys = 0x40000+i*0x1000
        pack(0xc3778+ix, 'I', keys if rng.randrange(5) else 0)
        count = 0
        for frame in range(0, 50, 10):
            channels = list(range(15))
            rng.shuffle(channels)
            for ch in channels:
                if rng.randrange(3)==0:continue
                pack(keys+8*count, 'fBBh', rng.randrange(-80, 80)*0.125, rng.randrange(2), ch, frame)
                count += 1
        pack(0x31000+2*i, 'H', 0 if rng.randrange(10)==0 else count)
    if cases is not None:

        def read(p, fmt):
            return struct.unpack('>'+fmt, u.mem_read(p, struct.calcsize('>'+fmt)))
        cases.extend(struct.pack('<4I', group, *read(0xc35ea+group, 'B'), n, word(0xc35b0+4*group)))
        for i in range(7):
            ix = (group*30+i)*4
            cases.extend(struct.pack('<4H3hBx', *read(0x30000+i*2, 'H'), *read(0x32000+i*8, 'H'), *read(0x31000+i*2, 'H'), bool(word(0xc3778+ix)), *read(0x35000+i*8, '3h'), *read(0x36000+i, 'B')))
            for j in range(75):cases.extend(struct.pack('<IBBh', *read(0x40000+i*4096+j*8, 'IBBh')))
    u.reg_write(UC_MIPS_REG_A0, group)
    u.reg_write(UC_MIPS_REG_SP, 0x180000)
    u.reg_write(UC_MIPS_REG_RA, stop)
    u.emu_start(start, stop, count = 500000)
    assert u.reg_read(UC_MIPS_REG_PC)==stop and u.reg_read(UC_MIPS_REG_SP)==0x180000
    return events, bytes(u.mem_read(0x33000, 0x1000)), word(0xc3638)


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
             if line.startswith('../ido/') and ' -Wo,-loopunroll,0 ' in line]
    assert args[-3] == '-o' and '-O2' in args and '-g3' in args
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp)/'sequence.c'
        obj = src.with_suffix('.o')
        src.write_text(text)
        subprocess.run(args[:-3]+['-o', str(obj), str(src)], cwd=C, check=True)
        raw, refs = payload(obj, NAME)
    elf = (C/'build/conker.us.elf').read_bytes()
    symbols = {n: row[1] for _, n, row, _ in symbol_rows(elf) if n}
    assert symbols[NAME] == ENTRY
    symbols['.rodata'] = symbols['D_800969CC'] - 0x34
    words = bound_blob(raw, refs, symbols, elf_order=True)
    if not original:
        from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
        rows, adjusted = sequence_schedule(raw, refs)
        ledger = (C/'retail_word_patches.us.csv').read_text().splitlines()
        assert [line for line in ledger if f',{NAME},' in line] == rows
        reloc = {pos + (4 if pos > 462*4 else 0):
                 [(kind, 'D_800969CC' if sym == '.rodata' else sym) for kind, sym in values]
                 for pos, values in refs.items()}
        adjusted = bound_blob(struct.pack('>701I', *adjusted), reloc, symbols, elf_order=True)
        retail = ROM.read_bytes()[0x4C0E8:0x4CBDC]
        assert struct.pack('>701I', *adjusted) == retail
        padded, bindings = payload(C/('build/'+SOURCE+'.o'), NAME)
        assert struct.pack('>701I', *bound_blob(padded, bindings, symbols, elf_order=True)) == retail
        at = elf_slot_offset(elf, ENTRY, len(retail))
        assert elf[at:at+len(retail)] == retail
    return struct.pack('>%dI' % len(words), *words)


@unittest.skipUnless(sys.platform.startswith('linux') and find_spec('unicorn')
                     and ROM.is_file() and (C/'build/conker.us.elf').is_file(),
                     'requires Linux, Unicorn and the built US checkout')
class SequenceEvaluator(unittest.TestCase):
    def test_tracks(self):
        rom = ROM.read_bytes()
        slot = rom[0x4C0E8:0x4CBDC]
        for offset in (0x46684, 0x4AEFC, 0x4B31C, 0x4B85C):
            self.assertEqual(struct.unpack_from('>I', rom, offset)[0], 0x0D407B0E)
        text = (C/SOURCE).read_text()
        start = text.rindex('typedef struct {', 0, text.index('} SequenceKey49D30;'))
        body = text[start:text.index('#undef UNSET', start)+len('#undef UNSET')]
        direct = compile_candidate(body)
        negative = compile_candidate(body.replace('TRACK[14] = 0.0f;', 'if (KIND != 4) TRACK[14] = 0.0f;'), body)
        self.assertNotEqual(replay(slot, 6), replay(negative, 6))
        cases = bytearray()
        refs = []
        calls = 0
        for seed in range(256):
            events, data, ready = replay(slot, seed, cases)
            self.assertEqual(replay(direct, seed), (events, data, ready), seed)
            calls += len(events)
            words = []
            for event in events:
                for v in event:
                    words.extend(struct.unpack('>4I', v) if isinstance(v, bytes) else (v,))
            self.assertLessEqual(len(words), 1024)
            refs.append((ready >> 24, *struct.unpack_from('>119I', data), len(words), *words))
        self.assertEqual(calls, 4165)
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder/'cases.bin').write_bytes(cases)
            (folder/'candidate.h').write_text(body)
            fixture = Path(__file__).parent/'fixtures/sequence_evaluator_1501ec38.c'
            for opt in ('-O0', '-O2'):
                exe = folder/'test'
                subprocess.run(native_command(opt) + ['-I', tmp, '-Wa,-I,'+tmp,
                                                      str(fixture), '-o', str(exe)], check=True, cwd=ROOT)
                data = subprocess.check_output([exe])
                self.assertEqual(len(data), 256*1145*4)
                for seed, ref in enumerate(refs):
                    result = struct.unpack_from('<%dI'%len(ref), data, seed*1145*4)
                    self.assertEqual(result, ref, (opt, seed))
