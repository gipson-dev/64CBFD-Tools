"""Compare trail updates through retail's callback table with deterministic helper responses."""
from pathlib import Path
import struct, random, sys
from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE
from unicorn.mips_const import *


ENTRY, DISPATCH, STOP, STACK = 0x150DCEA0, 0x15147808, 0x15147828, 0x280000
OWNER, POINTS, PARAMS = 0x100000, 0x130000, 0x140000
CALLS = (0x150ADA20, 0x150ADA68, 0x151423D8, 0x15167D84)


def word(x):
    return struct.pack(">I", x & 0xffffffff)


class Runner:
    def __init__(self, rom, code):
        u = self.u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        u.mem_map(0, 0x300000)
        u.mem_map(0x15000000, 0x200000)
        u.mem_write(ENTRY, code)
        u.mem_write(DISPATCH, rom[0x174cb8:0x174cd8])
        u.mem_write(0x8a24c, rom[0x22ed0c:0x22ed10])
        u.mem_write(0xa0cf4, rom[0x2457b4:0x2457b8])
        for addr in CALLS:
            u.mem_write(addr, word(0x03e00008)+word(0))
            u.hook_add(UC_HOOK_CODE, self.call, begin=addr, end=addr)

    def call(self, u, pc, size, data):
        args = [u.reg_read(UC_MIPS_REG_A0+i) for i in range(4)]
        sp = u.reg_read(UC_MIPS_REG_SP)
        if pc == CALLS[3]:
            assert args == [sp+168,0,0,0xffffffff]
            assert struct.unpack(">II", u.mem_read(sp+16,8)) == (7,9)
            self.trace.append((pc, bytes(u.mem_read(args[0],56))))
            u.reg_write(UC_MIPS_REG_V0, 0 if self.fail else 0x180000)
            self.fail = False
        elif pc == CALLS[0]:
            self.trace.append(pc)
            u.reg_write(UC_MIPS_REG_V0, self.r.getrandbits(32))
        else:
            angle = args[0] if pc == CALLS[2] else None
            self.trace.append((pc,angle))
            value = self.r.random() if angle is None else (angle-128)/128
            u.reg_write(UC_MIPS_REG_F0, int.from_bytes(struct.pack(">f",value),'big'))

    def run(self, seed):
        u = self.u
        w = u.mem_write
        self.trace, self.r, self.fail = [], random.Random(seed), seed%3==1
        head, count = seed%8, seed//8%8
        w(STACK-400, b'\xcd'*500)
        w(OWNER, b'\xff'*256)
        w(OWNER+1,b'\x09')
        w(OWNER+12,b'\x07')
        w(OWNER+16,struct.pack('>fff',-20,11,9))
        w(OWNER+37,bytes([8]))
        w(OWNER+44,bytes([count,(head-count)%8,head,0,1]))
        w(OWNER+148,word(POINTS)+word(PARAMS))
        w(POINTS,b'\xa5'*192)
        w(PARAMS,self.r.randbytes(288))
        w(0xbe9a4,struct.pack('>f',(0.,.5,1.,1.5)[seed//64%4]))
        w(0xbe9e4,word(1))
        for off in (6,14,54,62,112,114,124,126,132,134,136):
            w(PARAMS+off,struct.pack('>h',self.r.randrange(32)))
        w(PARAMS+280,struct.pack('>h',seed%3))
        for off in (0,8,16,20,24,28,32,44,48,56,100,104,108,116,120,128,140):
            val = self.r.uniform(.1,3.)
            if off==32:
                val = (0.,1.,1.001,2.5)[seed//256]
            w(PARAMS+off,struct.pack('>f',val))
        u.reg_write(UC_MIPS_REG_A0,OWNER)
        u.reg_write(UC_MIPS_REG_A1,0)
        u.reg_write(UC_MIPS_REG_V0,4)
        saved = [UC_MIPS_REG_S0+i for i in range(8)] + [UC_MIPS_REG_S8]
        initial = list(range(9))
        for reg,val in zip(saved, initial):
            u.reg_write(reg,val)
        u.reg_write(UC_MIPS_REG_SP, STACK)
        u.emu_start(DISPATCH, STOP, count=40000)
        assert u.reg_read(UC_MIPS_REG_PC)==STOP and u.reg_read(UC_MIPS_REG_SP)==STACK
        assert [u.reg_read(reg) for reg in saved] == initial
        assert u.reg_read(UC_MIPS_REG_V0)==1
        return self.trace,u.mem_read(OWNER,256),u.mem_read(POINTS,192),u.mem_read(PARAMS,288)


def compare(rom, raw):
    assert rom[0x22ed0c:0x22ed10] == word(ENTRY)
    a,b = Runner(rom,rom[0x10a350:0x10aaf0]), Runner(rom,raw)
    for seed in range(1024):
        assert a.run(seed)==b.run(seed), seed
    bad = raw.replace(word(0x240d00be),word(0x240d00bd))
    assert bad!=raw and Runner(rom,bad).run(0)!=a.run(0)


if __name__ == '__main__':
    root = Path(__file__).resolve().parents[2]
    compare((root/'conker/conker.us.bin').read_bytes(), Path(sys.argv[1]).read_bytes())
    print('1024 paired trail cases and expiry alpha mutation passed')
