"""Exercise the retail frame call with retail sinf and RNG on both MIPS images."""
from pathlib import Path
import random
import struct
import sys

from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_BIG_ENDIAN
from unicorn.mips_const import *

ENTRY, CALL, SP = 0x151880C0, 0x15174A70, 0x280000
POOL, COUNT, SEED = 0xdf700, 0xdf7b4, 0x91970


def word(x):
    return struct.pack('>I', x & 0xffffffff)


def fl(x):
    return struct.pack('>f', x)


class Runner:
    def __init__(self, rom, code):
        u = self.u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        u.mem_map(0, 0x300000)
        u.mem_map(0x15000000, 0x200000)
        u.mem_write(0x786f0,rom[0x21d1b0:0x248180])
        u.mem_write(ENTRY,code)
        for addr,length in [(CALL,8),(0x15047d60,0x1a0),(0x151ef610,48)]:
            pos=addr-0x15000000+0x2d4b0
            u.mem_write(addr,rom[pos:pos+length])
        assert u.mem_read(CALL,4)==word(0x0c000000 | ((ENTRY>>2)&0x3ffffff))

    def run(self, records, n, seed, ticks):
        u=self.u
        u.mem_write(POOL-8,b'abcdefgh'+records+word(n)+b'ABCDEFGH')
        u.mem_write(SEED,word(seed))
        u.mem_write(0xbe9e4,word(ticks))
        u.mem_write(0xbe9a4,fl(ticks/2))
        u.reg_write(UC_MIPS_REG_SP,SP)
        saved = list(range(UC_MIPS_REG_S0,UC_MIPS_REG_S7+1))
        saved += list(range(UC_MIPS_REG_F20,UC_MIPS_REG_F31+1))
        for i,reg in enumerate(saved):
            u.reg_write(reg,0x123400+i)
        before=[u.reg_read(r) for r in saved]
        u.emu_start(CALL,CALL+8,count=8000)
        assert u.reg_read(UC_MIPS_REG_PC)==CALL+8 and u.reg_read(UC_MIPS_REG_SP)==SP
        assert [u.reg_read(r) for r in saved]==before
        assert u.mem_read(POOL-8,8)==b'abcdefgh'
        assert u.mem_read(COUNT,12)==word(n)+b'ABCDEFGH'
        out=bytes(u.mem_read(POOL,180))
        assert out[36*n:]==records[36*n:]
        for i in range(0,36*n,36):
            assert out[i:i+6]==records[i:i+6] and out[i+16:i+28]==records[i+16:i+28]
            blend,=struct.unpack_from('>f',out,i+12)
            for c in range(3):
                start=records[i+c]
                delta=records[i+c+3]-start
                part,=struct.unpack('>f',fl(delta*blend))
                expected,=struct.unpack('>f',fl(start+part))
                assert out[i+6+c]==int(expected)
        return out,bytes(u.mem_read(SEED,4))


def cases():
    rng=random.Random(0x151880c0)
    for k in range(1200):
        data=bytearray()
        for i in range(5):
            mode=(k+i)%5
            step=rng.randrange(8 if mode==2 else 4)
            timer=rng.choice([-8,-1,0,1,8,30,60]) if mode==2 else rng.choice([1,3,35])
            data+=rng.randbytes(12)+fl(rng.choice([0,0.25,0.5,0.875,1]))+word(mode)
            data+=fl(rng.choice([0,0.125,0.25]))+word(123)
            data+=fl(rng.choice([0,1,3.14,6.25])) if mode==1 else word(step)
            data+=fl(rng.choice([0,0.5,1])) if mode==3 and step in (0,2) else word(timer)
        yield bytes(data),k%6,rng.getrandbits(32),rng.choice([0,1,2,4])


if __name__ == '__main__':
    rom=(Path(__file__).resolve().parents[2]/'conker/conker.us.bin').read_bytes()
    retail=Runner(rom,rom[0x1b5570:0x1b5cc0])
    code=Path(sys.argv[1]).read_bytes()
    raw=Runner(rom,code)
    for count,args in enumerate(cases(),1):
        assert retail.run(*args)==raw.run(*args),count
    broken=bytearray(code)
    broken[356*4:357*4]=word(0)  # Remove the red-channel write.
    probe=Runner(rom,bytes(broken))
    try:
        probe.run(*next(args for args in cases() if args[1]==5))
    except AssertionError:
        pass
    else:
        raise AssertionError('missing red-channel store accepted')
    print(count,'paired color pool cases passed, missing store detected')
