"""Compare unguarded IDO and retail through the original overlay update call."""
from pathlib import Path
import random
import struct
import sys

from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE
from unicorn.mips_const import *

ENTRY, CALL, SP = 0x151814FC, 0x1501938C, 0x280000
ACTORS, EFFECTS, MATRIX = 0xcc2d0, 0x130000, 0x150000
TRANSFORM, PROJECT = 0x150A7960, 0x1517F814


def word(v):
    return struct.pack('>I', v & 0xffffffff)


def fl(v):
    return struct.pack('>f', v)


class Runner:
    def __init__(self, rom, code):
        u = self.u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        u.mem_map(0,0x300000)
        u.mem_map(0x15000000,0x200000)
        u.mem_write(0x786f0,rom[0x21d1b0:0x248180])
        u.mem_write(ENTRY,code)
        u.mem_write(0x150489b0,rom[0x75e60:0x76060])
        u.mem_write(CALL,rom[0x4683c:0x46844])
        assert u.mem_read(CALL,8)==word(0xc000000 | ((ENTRY>>2)&0x3ffffff))+word(0)
        for pc in (TRANSFORM,PROJECT):
            u.mem_write(pc,word(0x03e00008)+word(0))
            u.hook_add(UC_HOOK_CODE,self.call,begin=pc,end=pc)

    def call(self,u,pc,size,_):
        args=tuple(u.reg_read(r) for r in (UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3))
        sp=u.reg_read(UC_MIPS_REG_SP)
        assert sp==SP-224
        if pc==TRANSFORM:
            self.trace.append((pc,args))
            assert args[0] in (MATRIX,MATRIX+768)
            assert args[1:]==(0,0x42a00000,0)
            for addr,value in zip(struct.unpack('>III',u.mem_read(sp+16,12)),(220,-70,9)):
                u.mem_write(addr,fl(value))
        else:
            i,=struct.unpack('>I',u.mem_read(sp+16,4))
            self.trace.append((pc,args,i))
            assert i<4 and args[0]==0
            u.mem_write(0xddde8+8*i,word(args[1])+word(args[2]))

    def run(self,k):
        u=self.u
        w=u.mem_write
        self.trace=[]
        rng=random.Random(k)
        views=k%5
        w(0x82fa0,word(views-1))
        w(0xbe9e4,word(rng.choice([0,1,2,5,30])))
        w(0xbe9b4,bytes([k%2]))
        w(0xddd70,bytes(0xd0))
        w(EFFECTS,bytes(0x800))
        w(ACTORS,bytes(0x32c*4))
        for i in range(4):
            p=ACTORS+0x32c*i
            effect=EFFECTS+0x200*i
            mode=rng.randrange(3)
            w(p,word(rng.randrange(3)))
            w(p+0x14,struct.pack('>fff',rng.randrange(-60,60),rng.randrange(-40,40),-10))
            w(p+0x150,fl(2))
            w(p+0x1d4,word(rng.choice([0,MATRIX])))
            w(p+0x31c,word(rng.choice([effect,effect,effect,0])))
            w(effect+0x120,bytes([rng.randrange(3,10)]))
            w(0xdde20+i,bytes([mode==1]))
            w(0xdde3c+i,bytes([rng.randrange(1,5) if mode==2 else 0]))
            w(0xddd70+i,bytes([rng.choice([0,1,2,15,30,40])]))
            w(0xddd74+i,bytes([rng.randrange(256)]))
            w(0xddd80+2*i,struct.pack('>H',rng.randrange(40)))
            w(0xdddc8+4*i,fl(rng.choice([-0.1,0,0.7,0.9,0.965,1,1.1])))
            w(0xdddd8+4*i,fl(rng.choice([-0.01,0,0.02])))
            w(0xddde8+8*i,struct.pack('>ff',rng.randrange(-10,10),rng.randrange(-10,10)))
        u.reg_write(UC_MIPS_REG_SP,SP)
        saved=list(range(UC_MIPS_REG_S0,UC_MIPS_REG_S7+1))+[UC_MIPS_REG_FP]
        saved+=list(range(UC_MIPS_REG_F20,UC_MIPS_REG_F27+1))
        for i,r in enumerate(saved):
            u.reg_write(r,0x440000+i)
        before=[u.reg_read(r) for r in saved]
        u.emu_start(CALL,CALL+8,count=5000)
        assert u.reg_read(UC_MIPS_REG_PC)==CALL+8 and u.reg_read(UC_MIPS_REG_SP)==SP
        assert [u.reg_read(r) for r in saved]==before
        return self.trace,u.mem_read(0xddd70,0xd0),u.mem_read(EFFECTS,0x800),u.mem_read(ACTORS,0x32c*4)


if __name__ == '__main__':
    rom=(Path(__file__).resolve().parents[2]/'conker/conker.us.bin').read_bytes()
    retail=Runner(rom,rom[0x1ae9ac:0x1af178])
    code=Path(sys.argv[1]).read_bytes()
    raw=Runner(rom,code)
    for k in range(1500):
        assert retail.run(k)==raw.run(k),k
    broken=bytearray(code)
    broken[68*4:69*4]=word(0)
    bad=Runner(rom,bytes(broken))
    assert any(retail.run(k)!=bad.run(k) for k in range(200))
    print('1500 paired overlay cases passed and missing fallback store detected')
