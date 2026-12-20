"""Exercise the ring renderer through the retail indirect call with deterministic helpers."""
from pathlib import Path
import struct, random, sys
from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE
from unicorn.mips_const import *

ENTRY, DISPATCH, STOP, STACK = 0x1515C6F4, 0x15147CE0, 0x15147D00, 0x280000
OWNER, OUT, VIEW = 0x100000, 0x110000, 0x120000
POINTS, PARAMS, VERT = 0x130000, 0x140000, 0x150000
CALLS = (0x151D5D60, 0x151441A4, 0x151442FC, 0x15142E24, 0x1513F4E4,
         0x15142B7C, 0x15142CF0, 0x15142C10, 0x15142FBC)


def word(x):
    return struct.pack(">I", x & 0xffffffff)


class Runner:
    def __init__(self, rom, code):
        u = self.u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        u.mem_map(0, 0x300000)
        u.mem_map(0x15000000, 0x200000)
        u.mem_write(ENTRY, code)
        u.mem_write(DISPATCH, rom[0x175190:0x1751b0])
        u.mem_write(0x8a2a4, rom[0x22ed64:0x22edb0])
        for addr in CALLS:
            u.mem_write(addr, word(0x03e00008)+word(0))
            u.hook_add(UC_HOOK_CODE, self.call, begin=addr, end=addr)

    def call(self, u, pc, size, data):
        idx = CALLS.index(pc)
        assert idx == len(self.trace)
        args = [u.reg_read(UC_MIPS_REG_A0+i) for i in range(4)]
        sp = u.reg_read(UC_MIPS_REG_SP)
        args += list(struct.unpack(">10I", u.mem_read(sp+16, 40)))
        self.trace.append((pc, *args[:(5,14,14,11,3,3,8,6,4)[idx]]))
        if idx == 0:
            assert args[:5] == [OWNER+132, self.view, 32*self.capacity+160, STACK-4, 0]
            u.mem_write(args[3], word(self.buffer))
        elif idx in (1,2):
            for i, addr in enumerate(args[:4]):
                u.mem_write(addr, struct.pack(">h", args[4+i]-args[8+i]))
        else:
            assert args[0] == OUT+8*(idx-3)
            u.reg_write(UC_MIPS_REG_V0, args[0]+8)
        for i in range(10):
            u.reg_write(UC_MIPS_REG_T0+i if i<8 else UC_MIPS_REG_T8+i-8, 0xa0a0+i)

    def run(self, seed):
        u = self.u
        r = random.Random(seed)
        self.trace = []
        self.capacity = cap = r.randrange(3, 34)
        self.view = seed%4
        self.buffer = 0 if seed%16==3 else VERT
        count = (-1,0,1,2,cap-1)[seed%16] if seed%16<5 else r.randrange(2,cap)
        head = (0,1,r.randrange(cap))[seed%3]
        w = u.mem_write
        w(OWNER, b'\xa5'*256)
        w(OWNER+37, bytes([cap]))
        w(OWNER+44, bytes([count&255,(head-count)%cap,head]))
        w(OWNER+148, word(POINTS)+word(PARAMS))
        w(OUT, b'\x55'*1024)
        w(VERT, b'\xa5'*1200)
        w(STACK-400, b'\xcd'*500)
        w(STACK+66, struct.pack('>h',self.view))
        w(0xdbff0, word(VIEW))
        w(VIEW+self.view*0x9a0+760, struct.pack(">fff", 10.,25.,0.))
        w(0xd2c9c, word(0x100))
        w(0xa4ac8, r.randbytes(64))
        w(PARAMS, r.randbytes(60))
        w(PARAMS, struct.pack(">f", (0.,2.,-3.,10.5)[seed//4%4]))
        w(PARAMS+20, bytes([seed%2]))
        w(PARAMS+32, bytes([seed%8]))
        for i in range(cap):
            point = (10.,25.,0.) if seed%7==0 else [r.uniform(-500.,500.) for _ in range(3)]
            w(POINTS+16*i, struct.pack('>fff', *point))
        u.reg_write(UC_MIPS_REG_V1, 8)
        saved = [UC_MIPS_REG_S0+i for i in range(8)] + [UC_MIPS_REG_S8]
        initial = [OWNER, OUT, *range(7)]
        for reg,val in zip(saved, initial):
            u.reg_write(reg,val)
        u.reg_write(UC_MIPS_REG_SP, STACK)
        u.emu_start(DISPATCH, STOP, count=12000)
        assert u.reg_read(UC_MIPS_REG_PC)==STOP and u.reg_read(UC_MIPS_REG_SP)==STACK
        assert [u.reg_read(reg) for reg in saved] == initial
        active = count>=2 and self.buffer
        assert len(self.trace)==(9 if active else int(count>=2))
        assert u.reg_read(UC_MIPS_REG_V0)==OUT+(48+24*(count-1) if active else 0)
        return self.trace, u.mem_read(VERT,1200), u.mem_read(OUT,1024), u.mem_read(OWNER,256)


def compare(rom, raw):
    assert rom[0x22ed84:0x22ed88] == word(ENTRY)
    a,b = Runner(rom,rom[0x189ba4:0x18a44c]), Runner(rom,raw)
    for seed in range(1024):
        assert a.run(seed)==b.run(seed), seed
    bad = raw.replace(word(0x241403ff), word(0x241403fe))
    assert bad!=raw and Runner(rom,bad).run(5)!=a.run(5)


if __name__ == '__main__':
    root = Path(__file__).resolve().parents[2]
    compare((root/'conker/conker.us.bin').read_bytes(), Path(sys.argv[1]).read_bytes())
    print('1024 paired trail cases and texture mutation passed')
