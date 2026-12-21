"""Compare the actor effect's service calls, defined fields and child links."""
import unittest
import sys
import shlex
from importlib.util import find_spec
import struct
import subprocess
import tempfile
from pathlib import Path

from tools.tests.test_game_projected_packet_draw import native_command

ENTRY = 0x15100600
ROOT = Path(__file__).resolve().parents[2]


C = ROOT / 'conker'
ROM = C / 'conker.us.bin'
SOURCE = 'src/game/generated_12DAB0.c'
NAME = 'func_15100600'


def colored_schedule(raw, refs):
    w = list(struct.unpack('>676I', raw))
    order = list(range(676))
    bindings = [':'.join(refs[4*i][0]) if 4*i in refs else '-' for i in order]
    # Retail rematerializes the table pointer after the call instead of spilling a1.
    assert w[176] == 0xAFA50044 and w[252] == 0x8FA50044
    assert bindings[161] == 'R_MIPS_HI16:D_800A4AA0'
    assert bindings[166] == 'R_MIPS_LO16:D_800A4AA0'
    order[161:242] = [162,163,164,165,167,161,*range(168,175),166,175,*range(177,192),
                      193,194,192,*range(195,242),161]
    order[211:213] = [213,212]
    order[251:253] = [166,251]
    order[426:428] = [427,426]
    order[458:461] = [459,460,458]
    order[480:487] = [485,486,*range(480,485)]
    order[499:512] = [508,509,510,511,500,499,*range(501,508)]
    order[528:544] = [543,*range(528,543)]
    order[562:567] = [564,565,566,562,563]
    order[598:613] = [611,612,*range(598,611)]
    assert set(range(676))-set(order) == {176,252}
    out = [w[k] for k in order]
    assert 186 + (out[184] & 65535) == 670
    out[184] += 1
    for i in (187,260,263,305,308,447,450,553,556,661,664):
        assert out[i] & 65535 == 64
        out[i] += 4
    for i in (415,419,628,632):
        assert out[i] & 65535 == 72
        out[i] += 4
    for i in (417,421,630,634):
        assert out[i] & 65535 == 80
        out[i] -= 8
    out[459] -= 2 << 11
    out[502] -= 10 << 11
    for i in (487,488,489,534):
        out[i] -= 2 << 16
    for i in (546,547):
        out[i] -= 10 << 16

    def rename(start, end, mapping):
        for i in range(start, end):
            op = out[i] >> 26
            if op in (0,4,5,9,12,13,15,33,35,36,40,41,43):
                for shift in ((21,16,11) if not op else (21,16)):
                    reg = (out[i] >> shift) & 31
                    out[i] += (mapping.get(reg, reg) - reg) << shift

    first = {11:14,13:12,14:15,15:9,9:25,25:24,24:10,10:13}
    second = {15:24,9:10,25:13,24:12,10:11,13:14,12:15,11:9,14:25}
    rename(426,447,first)
    rename(447,499,{**first,12:11})
    rename(499,553,second)
    rename(553,560,{25:13,24:12})
    rename(562,584,{13:14,10:11,11:25,12:15,14:9,15:24,25:13})
    rename(584,638,second)
    rename(638,640,{12:15,11:25})
    rename(640,668,{12:9,11:25,14:24,15:10,9:13,25:12,24:11,10:14,13:15})
    rows = []
    for i, word in enumerate(w):
        j = i - (176 < i <= 241)
        after = bindings[order[j]]
        if i in (176,241) or word != out[j] or bindings[i] != after:
            extra = f'0x{out[241]:08X},{bindings[161]}' if i == 241 else ','
            rows.append(f'generated_12DAB0,func_15100600,0x{i*4:X},0x{word:08X},0x{out[j]:08X},'
                        f'{bindings[i]},{after},Normalize colored effect spills and instruction scheduling,'
                        f'{extra},{str(i == 176).lower()}')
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
             if line.startswith('../ido/') and ' -DCBFD_COLORED_PRIMARY ' in line]
    assert args[-3] == '-o' and '-O2' in args and '-g3' in args
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp)/'colored.c'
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
        rows, _ = colored_schedule(raw, refs)
        ledger = (C/'retail_word_patches.us.csv').read_text().splitlines()
        assert [line for line in ledger if f',{NAME},' in line] == rows
        _, adjusted = colored_schedule(struct.pack('>676I', *words), refs)
        retail = ROM.read_bytes()[0x12DAB0:0x12E540]
        assert struct.pack('>676I', *adjusted) == retail
        padded, bindings = payload(C/('build/'+SOURCE+'.o'), NAME)
        assert struct.pack('>676I', *bound_blob(padded, bindings, symbols, elf_order=True)) == retail
        at = elf_slot_offset(elf, ENTRY, len(retail))
        assert elf[at:at+len(retail)] == retail
    return struct.pack('>%dI' % len(words), *words)


@unittest.skipUnless(sys.platform.startswith('linux') and find_spec('unicorn')
                     and ROM.is_file() and (C/'build/conker.us.elf').is_file(),
                     'requires Linux, Unicorn and the built US checkout')
class ColoredEffect(unittest.TestCase):
    def test_constructor(self):
        rom = ROM.read_bytes()
        self.assertEqual(struct.unpack_from('>I', rom, 0x12FC80)[0], 0x0D440180)
        text = (C/SOURCE).read_text()
        start = text.index('extern struct127 D_800CC2D0[];')
        body = text[start:text.index('\n}', text.index('s32 func_15100600(', start))+2]
        direct = compile_candidate(body)
        ref = list(replay(rom[0x12DAB0:0x12E540]))
        self.assertEqual(len(ref), 256)
        for k, row in enumerate(replay(direct)):
            self.assertEqual(row, ref[k], k)
        bad = compile_candidate(body.replace('lifetime = 300;', 'lifetime = 301;'), body)
        self.assertNotEqual(next(replay(bad)), ref[0])
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp)/'effect.h').write_text(body)
            fixture = Path(__file__).parent/'fixtures/colored_effect_15100600.c'
            for opt in ('-O0', '-O2'):
                exe = Path(tmp)/'test'
                subprocess.run(native_command(opt) + ['-I', tmp, str(fixture), '-o', str(exe)],
                               check=True, cwd=ROOT)
                data = subprocess.check_output([exe])
                pos = 0
                for k, row in enumerate(ref):
                    owner, pool = struct.unpack_from('<II', data, pos)
                    pos += 8
                    for fmt, n, expected in row:
                        vals = list(struct.unpack_from('<'+fmt, data, pos))
                        pos += (n+3) & ~3
                        if fmt == STATE:
                            self.assertEqual(vals[0], owner)
                            vals[0] = 0x800CC2D0 + ((k>>3)&3)*0x32C
                        elif fmt in LINKS:
                            idx = LINKS[fmt]
                            self.assertEqual(vals[idx], pool)
                            vals[idx] = 0x50000
                        self.assertEqual(tuple(vals), expected, (opt,k,fmt))
                self.assertEqual(pos, len(data))


# Ignore untouched padding and the five links written after the initial state copy.
STATE = 'IB3x6f4B20x3f4x18fH2x'
LINKS = {'B19xI': 1, '1I': 0, '10fIB3x': 10, 'IB3x': 0}
COPIES = {148: STATE, 24: 'B19xI', 4: '1I', 48: '10fIB3x', 8: 'IB3x'}
DESC = 'BBHH2xII4B11fI4B'
SERVICES = {
    0x10010F30: (5, {}),
    0x10022EC0: (3, {}),
    0x150ADA20: (0, {}),
    0x150ADA68: (0, {}),
    0x1513D4B8: (10, {0: (DESC, 88)}),
    0x151602C0: (11, {0: ('BbHB', 5), 1: ('3f', 12)}),
    0x15130374: (5, {0: ('IIHHII10B3H13fI4x6B', 112)}),
    0x151407D0: (10, {0: ('9f36xf8x5B', 92), 2: (DESC, 88)}),
}


def replay(code):
    from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE
    from unicorn.mips_const import UC_MIPS_REG_A0, UC_MIPS_REG_RA, UC_MIPS_REG_SP, UC_MIPS_REG_V0

    u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
    u.mem_map(0, 0x200000)
    u.mem_map(0x10000000, 0x30000)
    u.mem_map(0x15000000, 0x200000)
    u.mem_write(ENTRY, code)
    u.mem_write(0xA2250, struct.pack('>14f', *range(1,15)))
    u.mem_write(0x41000, struct.pack('>6f', 1,2,-3,-4,5,6))
    u.mem_write(0x4023D, b'\x07')
    sp = 0x180000
    stop = 0x15000100

    def word(value):
        row.append(('I', 4, (value,)))

    def hook(cpu, pc, size, user):
        word(pc)
        argc, blocks = SERVICES[pc]
        args = [cpu.reg_read(UC_MIPS_REG_A0+i) if i < 4 else
                struct.unpack('>I', cpu.mem_read(cpu.reg_read(UC_MIPS_REG_SP)+4*i,4))[0]
                for i in range(argc)]
        result = 0xACED
        if pc == 0x10022EC0:
            dst, src, n = args
            word(dst)
            word(n)
            data = bytes(cpu.mem_read(src,n))
            row.append((COPIES[n], n, struct.unpack('>'+COPIES[n], data)))
            cpu.mem_write(dst,data)
            result = dst
        elif pc == 0x150ADA20:
            result = k >> next(bits)
        elif pc == 0x150ADA68:
            result = struct.unpack('>I', struct.pack('>f', next(draws)*0.125))[0]
        else:
            for i, value in enumerate(args):
                if i not in blocks:
                    word(value)
            for i, (fmt,n) in blocks.items():
                row.append((fmt,n,struct.unpack_from('>'+fmt, cpu.mem_read(args[i],n))))
            if blocks:
                slot = next(slots)
                result = 0 if k & (1 << slot) else 0x50000+slot*1024
        cpu.reg_write(UC_MIPS_REG_V0,result)

    for addr in SERVICES:
        stub = ([0x44820000] if addr == 0x150ADA68 else []) + [0x03E00008,0]
        u.mem_write(addr,struct.pack('>%dI'%len(stub),*stub))
        u.hook_add(UC_HOOK_CODE,hook,begin=addr,end=addr)
    for k in range(256):
        row = []
        bits, draws, slots = iter(range(1,5)), iter(range(1,5)), iter(range(6))
        actor = 0xCC2D0 + ((k>>3)&3)*0x32C
        u.mem_write(actor+0x3B, bytes([k]))
        u.mem_write(actor+0x318, struct.pack('>I',0x40000 if k&64 else 0))
        u.mem_write(0x50000,b'\xAA'*6144)
        u.mem_write(sp+16,struct.pack('>i3I4f3I',123 if k&128 else -1,k,254,15,1.25,-2,3,4,k&4,17,0xABCDE))
        u.reg_write(UC_MIPS_REG_RA,stop)
        u.reg_write(UC_MIPS_REG_SP,sp)
        for i,arg in enumerate((actor|0x80000000,0x41000,0x4100C,k)):
            u.reg_write(UC_MIPS_REG_A0+i,arg)
        u.emu_start(ENTRY,stop,count=2000)
        assert u.reg_read(UC_MIPS_REG_SP) == sp
        ret = u.reg_read(UC_MIPS_REG_V0)
        word(ret)
        if ret:
            for link in struct.unpack('>5I',u.mem_read(ret+0x134,20)):
                word(link)
        yield row
