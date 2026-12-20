"""Compare raw IDO and retail effect callbacks with deterministic helper returns."""
from pathlib import Path
import struct
import sys

from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE
from unicorn.mips_const import *

ENTRY, STOP, SP, RECORD = 0x15169C70, 0x151FF000, 0x280000, 0x200000
ARGC = {0x15048A40:1,0x150484A0:2,0x1510F800:1,0x1510F8D8:4,
        0x15171200:14,0x151718F0:10,0x151709B4:7,0x150ADA20:0,
        0x1518CA04:1,0x1516972C:1}


def word(v):
    return struct.pack('>I',v)


class Runner:
    def __init__(self,rom,code):
        u=self.u=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        u.mem_map(0,0x300000)
        u.mem_map(0x15000000,0x200000)
        u.mem_write(0x786f0,rom[0x21d1b0:0x248180])
        assert u.mem_read(0x8ca20+2*4,4)==word(ENTRY)
        u.mem_write(ENTRY,code)
        for pc in ARGC:
            # Save f12/f14 before returning a controlled 0.5f in f0.
            u.mem_write(pc,struct.pack('>6I',0xe7ac0060,0xe7ae0064,0x3c013f00,
                                        0x44810000,0x03e00008,0))
            u.hook_add(UC_HOOK_CODE,self.call,pc,begin=pc+8,end=pc+8)

    def call(self,u,address,size,pc):
        sp=u.reg_read(UC_MIPS_REG_SP)
        n=ARGC[pc]
        args=[u.reg_read(UC_MIPS_REG_A0+i) for i in range(4)]
        if pc in (0x150484A0,0x151718F0):
            args[:2]=struct.unpack('>2I',u.mem_read(sp+96,8))
        if n>4:
            args.extend(struct.unpack('>'+str(n-4)+'I',u.mem_read(sp+16,4*(n-4))))
        self.calls.append((pc,args[:n]))
        u.reg_write(UC_MIPS_REG_V0,self.random if pc==0x150ADA20 else 0)

    def run(self,impact,motion,scenario,life,alpha):
        u=self.u
        self.calls=[]
        y,vy,step,self.random=scenario
        rec=bytearray(256)
        rec[1]=13
        rec[12]=17
        struct.pack_into('>12f',rec,144,3,y,-5,1,2,3,4,vy,-3,1,-2,3)
        struct.pack_into('>i4xf3f',rec,204,life,2,0.75,-0.5,0.25)
        rec[229:237]=bytes([alpha,0,254,motion,2,7,impact,1])
        u.mem_write(RECORD,bytes(rec))
        u.mem_write(0xbe9e4,word(step))
        u.reg_write(UC_MIPS_REG_A0,RECORD)
        u.reg_write(UC_MIPS_REG_SP,SP)
        u.reg_write(UC_MIPS_REG_RA,STOP)
        u.emu_start(ENTRY,STOP,count=1000)
        assert u.reg_read(UC_MIPS_REG_PC)==STOP and u.reg_read(UC_MIPS_REG_SP)==SP
        return self.calls,u.mem_read(RECORD,256)


if __name__=='__main__':
    rom=(Path(__file__).resolve().parents[2]/'conker/conker.us.bin').read_bytes()
    ref=Runner(rom,rom[0x197120:0x1978a4])
    raw=Path(sys.argv[1]).read_bytes()
    test=Runner(rom,raw)
    seen=set()
    count=0
    scenarios=[(1,-6,1,0xffff8000),(1,-3,2,0),(1,-1,1,0),(-5,2,1,0),
               (100,-6,1,0),(3,-0.5,1,0)]
    for impact in range(10):
        for motion in range(4):
            for scenario in scenarios:
                for life,alpha in [(0,0),(12,128),(1,4),(1,20)]:
                    args=(impact,motion,scenario,life,alpha)
                    expected=ref.run(*args)
                    assert expected==test.run(*args),args
                    seen.update(pc for pc,values in expected[0])
                    count+=1
    assert seen==set(ARGC)
    mutant=Runner(rom,raw[:36]+word(0x3c01bf80)+raw[40:])
    assert mutant.run(*args)!=ref.run(*args)
    print(count,'effect cases passed, gravity mutation rejected')
