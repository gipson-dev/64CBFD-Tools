"""Exercise all three retail camera matrix call sites against an unpatched IDO build."""
from pathlib import Path
import random
import struct
import sys

from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE
from unicorn.mips_const import *

ENTRY = 0x1512c490
CALLERS = (0x15122bf4, 0x1512546c, 0x151284cc)
SP, CAMERA, STATE, PLAYER = 0x280000, 0x100000, 0x110000, 0x120000
GAINS, SAMPLES, VIEW = 0x130000, 0x140000, 0x150000
MODES = (0, 1, 32, 64, 128, 256, 0x8000, 0x40000, 0x40020, 0x80000, 0x80080, 0xC0000)


def word(x):
    return struct.pack('>I', x)


def floats(*values):
    return struct.pack('>%df' % len(values), *values)


class Runner:
    def __init__(self, rom, code):
        u = self.u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        u.mem_map(0, 0x300000)
        u.mem_map(0x15000000, 0x200000)
        u.mem_write(ENTRY, code)
        for pc in CALLERS:
            p = pc - 0x15000000 + 0x2d4b0
            assert rom[p:p+4] == word(0x0c000000 | ((ENTRY >> 2) & 0x3ffffff))
            u.mem_write(pc, rom[p:p+8])
        u.mem_write(0x786f0, rom[0x21d1b0:0x248180])
        u.mem_write(0x15047c00, rom[0x750b0:0x753b0])
        for pc in (0x150495b0, 0x1512523c, 0x15125594, 0x150491ec, 0x15047b80,
                   0x1512d070, 0x1512d368, 0x150a7df0, 0x151f00e0, 0x1512d2f8,
                   0x15048fc8, 0x150484a0, 0x150a8050, 0x151f0140, 0x150a7d00):
            u.mem_write(pc, word(0x03e00008) + word(0))
            u.hook_add(UC_HOOK_CODE, self.call, begin=pc, end=pc)

    def call(self, u, pc, size, data):
        a,b,c,d = args = tuple(u.reg_read(UC_MIPS_REG_A0+i) for i in range(4))
        def tail(n):
            return bytes(u.mem_read(SP-408+16, 4*n))
        read = lambda addr,n: bytes(u.mem_read(addr,n))
        w = u.mem_write
        if pc == 0x150495b0:
            self.trace.append((pc, args, tail(2)))
            w(a, word(b))
            w(c, floats(1.25))
        elif pc == 0x150491ec:
            self.trace.append((pc, read(a,12), read(b,12), c))
            w(c, floats(3, -1, 4))
        elif pc == 0x15047b80:
            assert a == VIEW + self.slot*64 and b == 0x800d9b90 + self.buffer*32
            assert word(c)+word(d)+tail(7) == read(STATE+316,24)+floats(0,1,0)
            self.trace.append((pc, args, tail(7)))
            w(a, bytes(range(64)))
        elif pc in (0x150a7df0, 0x150a8050, 0x150a7d00):
            self.trace.append((pc, args))
            w(a, (word(b)+word(c)+word(d)+word(pc))*4)
        elif pc == 0x151f00e0:
            self.trace.append((pc, a,b,c,read(a,64),read(b,64)))
            w(c, bytes(x^y for x,y in zip(read(a,64),read(b,64))))
        elif pc in (0x15048fc8,0x150484a0):
            if pc == 0x15048fc8:
                self.trace.append((pc,read(a,12)))
            else:
                self.trace.append((pc,u.reg_read(UC_MIPS_REG_F12),u.reg_read(UC_MIPS_REG_F14)))
            u.reg_write(UC_MIPS_REG_F0,0x3f400000)
        elif pc == 0x151f0140:
            self.trace.append((pc,args,tail(3),read(a,64)))
            for p,v in zip(struct.unpack('>III',tail(3)),(0.25,-0.5,0.75)):
                w(p,floats(v))
        else:
            assert a == CAMERA
            self.trace.append((pc,read(a,0x900)))

    def run(self, seed):
        self.trace = []
        u = self.u
        r = random.Random(seed)
        w = u.mem_write
        def vector(n):
            return floats(*(r.uniform(-12,12) for _ in range(n)))
        self.slot = slot = seed % 4
        self.buffer = buffer = (seed//4)%2
        mode = MODES[(seed//8)%len(MODES)]
        active = (seed//96)%2
        caller = CALLERS[(seed//192)%3]
        w(SP-408, bytes(416))
        w(CAMERA, vector(0x240))
        w(CAMERA+44,word(mode))
        w(CAMERA+572,bytes((r.randrange(2),slot,r.randrange(2))))
        w(CAMERA+664,struct.pack('>h',r.choice((-1,0,1))))
        w(CAMERA+976,word(PLAYER)+word(STATE))
        w(CAMERA+1520,word(r.randrange(2)<<7))
        w(CAMERA+2125,bytes((r.randrange(3),r.randrange(4))))
        w(CAMERA+2128,word(slot))
        w(PLAYER+196,floats(-7))
        w(PLAYER+258,bytes((r.randrange(2),)))
        w(STATE,bytes(512))
        w(STATE+288,bytes((r.randrange(2),)))
        w(STATE+407,bytes((active,)))
        w(0xbe628,word(GAINS))
        w(GAINS+384*slot+132,floats(r.uniform(0,1)))
        w(0xbe9c0,bytes((buffer,)))
        w(0xdc2a0+4*buffer,word(VIEW))
        w(0xdc280+4*slot,word(SAMPLES))
        w(SAMPLES,vector(24))
        w(0xdcde0+24*slot,vector(6))
        w(0xdc2c0+104*slot,vector(26))
        w(VIEW,bytes(256))
        u.reg_write(UC_MIPS_REG_S0,CAMERA)
        u.reg_write(UC_MIPS_REG_A0,CAMERA if caller==CALLERS[2] else 0)
        u.reg_write(UC_MIPS_REG_SP,SP)
        u.emu_start(caller,caller+8,count=5000)
        assert u.reg_read(UC_MIPS_REG_PC)==caller+8
        assert u.reg_read(UC_MIPS_REG_SP)==SP and u.reg_read(UC_MIPS_REG_S0)==CAMERA
        assert sum(x[0]==0x15047b80 for x in self.trace)==1
        return self.trace,u.mem_read(CAMERA,0x900),u.mem_read(STATE,512),u.mem_read(VIEW,256)


if __name__ == '__main__':
    rom=(Path(__file__).resolve().parents[2]/'conker/conker.us.bin').read_bytes()
    raw=Path(sys.argv[1]).read_bytes()
    assert len(raw)==3040
    a,b=Runner(rom,rom[0x159940:0x15a520]),Runner(rom,raw)
    for seed in range(1152):
        assert a.run(seed)==b.run(seed),seed
    bad=raw.replace(word(0x3c013f00),word(0x3c013e80),1)
    assert bad!=raw and Runner(rom,bad).run(0)!=a.run(0)
    print('1152 paired view matrix cases passed, gain mutation detected')
