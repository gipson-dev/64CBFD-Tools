"""Compare the free camera entry directly with retail, including retail sine and cosine."""
import random
import struct
import sys
from pathlib import Path
from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE
from unicorn.mips_const import *

ENTRY, STACK, CAMERA, PAD = 0x15129c30, 0x280000, 0x100000, 0x110000
QUERY, STOP = 0x1510e7a4, 0x15001000


def word(n):
    return struct.pack('>I',n)


class Runner:
    def __init__(self,rom,code):
        u=self.u=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        u.mem_map(0,0x300000)
        u.mem_map(0x15000000,0x200000)
        u.mem_write(ENTRY,code)
        u.mem_write(0x15047c00,rom[0x750b0:0x753b0])
        u.mem_write(0x786f0,rom[0x21d1b0:0x248110])
        u.mem_write(QUERY,word(0x03e00008)+word(0))
        u.hook_add(UC_HOOK_CODE,self.call,begin=QUERY,end=QUERY)

    def call(self,u,pc,size,data):
        args=tuple(u.reg_read(UC_MIPS_REG_A0+i) for i in range(4))
        tail=struct.unpack('>10I',u.mem_read(STACK-144+16,40))
        assert args==(CAMERA+0x644,CAMERA+0x648,STACK-40,CAMERA+0x360)
        x,y,z=struct.unpack('>III',u.mem_read(CAMERA+760,12))
        assert tail==(CAMERA+0x640,0,x,y,z,y,0,0,0xc61c4000,y)
        self.queries.append((args,tail))

    def run(self,seed):
        self.queries=[]
        r=random.Random(seed)
        u=self.u
        w=u.mem_write
        idx=seed%4
        freeze=seed//4%2
        toggle=seed//8%2
        axes=(-128,-80,-5,-4,-1,0,1,4,5,80,127)
        buttons=(seed//16%16) | ((seed//256%8)<<13)
        w(PAD,struct.pack('>Hbb',buttons,r.choice(axes),r.choice(axes)))
        w(CAMERA,r.randbytes(0x9a0))
        w(CAMERA+573,bytes([idx]))
        w(CAMERA+874,struct.pack('>HI',toggle*0x400,PAD))
        w(CAMERA+1520,word((freeze<<31)|123))
        w(CAMERA+760,struct.pack('>fff',100,-20,30))
        w(CAMERA+892,struct.pack('>f',r.uniform(-540,540)))
        w(CAMERA+904,struct.pack('>f',r.choice([-90,-89,0,89,90])))
        w(CAMERA+1516,struct.pack('>f',r.choice([-46,-44,0,44,46])))
        w(0xbea08,word(seed%5))
        w(0x89560,struct.pack('>12f',*[r.uniform(0,cap+1) for cap in (40,100,8) for i in range(4)]))
        held_yaw=u.mem_read(CAMERA+916,4)
        old=u.mem_read(CAMERA+760,12)
        rates=u.mem_read(0x89560,48)
        saved=[UC_MIPS_REG_S0+i for i in range(8)]
        for reg in saved:
            u.reg_write(reg,reg*17)
        u.reg_write(UC_MIPS_REG_A0,CAMERA)
        u.reg_write(UC_MIPS_REG_RA,STOP)
        u.reg_write(UC_MIPS_REG_SP,STACK)
        u.emu_start(ENTRY,STOP,count=4000)
        assert u.reg_read(UC_MIPS_REG_PC)==STOP and u.reg_read(UC_MIPS_REG_SP)==STACK
        assert all(u.reg_read(reg)==reg*17 for reg in saved)
        assert len(self.queries)==1
        assert u.mem_read(CAMERA+1520,4)==word(((freeze^toggle)<<31)|123)
        if freeze^toggle:
            assert u.mem_read(CAMERA+916,4)==u.mem_read(CAMERA+892,4)
            assert u.mem_read(CAMERA+760,12)==old and u.mem_read(0x89560,48)==rates
        else:
            assert u.mem_read(CAMERA+916,4)==held_yaw
            assert u.mem_read(CAMERA+676,12)==u.mem_read(CAMERA+700,12)
        return self.queries,u.mem_read(CAMERA,0x9a0),u.mem_read(0x89560,48),u.mem_read(PAD,4)


if __name__=='__main__':
    rom=(Path(__file__).resolve().parents[2]/'conker/conker.us.bin').read_bytes()
    raw=Path(sys.argv[1]).read_bytes()
    a,b=Runner(rom,rom[0x1570e0:0x157810]),Runner(rom,raw)
    for seed in range(2048):
        assert a.run(seed)==b.run(seed),seed
    bad=raw.replace(word(0x3c014416),word(0x3c014415),1)
    assert bad!=raw and Runner(rom,bad).run(0)!=a.run(0)
    print('2048 paired runs passed and projection distance mutation detected')
